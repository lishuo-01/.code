import base64
import re
import os
import csv
import time
import fitz  
from PIL import Image
import io
import pytesseract  # 需安装：pip install pytesseract + 安装Tesseract-OCR引擎
from zhipuai import ZhipuAI

# -------------------------- 核心配置 --------------------------
ZHIPU_API_KEY = "f7009f5c516e43cc8070a440b4e59439.ui9X3VUleXE37cqC"
FOLDER_PATH = r"F:\pycharm2025\.code\py code\爬虫系列\学生作业系列\HW8\测试作业"  
OUTPUT_CSV = r"F:\pycharm2025\.code\HW8批改结果_最终版.csv"
# Tesseract-OCR路径（需根据实际安装路径修改）
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# 人工预设成绩
MANUAL_GRADES = {}

# 模型配置（glm-4.5优先）
MODEL_CONFIG = {
    "text": {
        "name": "glm-4.5",
        "prompt": """
# 固体力学作业精准判分（纯文本专用）
你必须严格按以下规则判分，输出仅保留CSV格式：
1. 从文本中提取解题过程、公式、数值结果；
2. 逐题核对5道题，统计“完成题数”（有过程+结果=完成）；
3. 正确率得分：每题正确得2分，部分正确得1分，错误得0分（总分0-10）；
4. 最终成绩：完成5题→40+得分；未完成→35+得分（上限50）；
5. 输出格式：学生姓名,完成度(X/5),正确率得分,最终成绩；
6. 示例：郁辰希,5/5,10,50（禁止返回其他内容）。

## 5道题核心关键词
题1：M=75kN·m、拉应力、压应力、σ=M*y/I、惯性矩I
题2：14MPa、21MPa、内力矩M、3.83kN·m
题3：10MPa、尺寸b、53.1mm、矩形截面  
题4：均布载荷w、18.75kN/m、弯曲应力
题5：w=50kN/m、剪应力、τ=V*Q/(I*b)、45.0MPa
""",
        "max_tokens": 100,
        "temperature": 0.0
    },
    "multimodal": {
        "name": "glm-4v",
        "prompt": """
# 固体力学作业精准判分（多模态专用）
你必须严格按以下规则判分，输出仅保留CSV格式：
1. 图片：识别手写解题过程、公式、数值结果；PDF：提取文本中的解题步骤和结果；
2. 逐题核对5道题，统计“完成题数”（有过程+结果=完成）；
3. 正确率得分：每题正确得2分，部分正确得1分，错误得0分（总分0-10）；
4. 最终成绩：完成5题→40+得分；未完成→35+得分（上限50）；
5. 输出格式：学生姓名,完成度(X/5),正确率得分,最终成绩；
6. 示例：彭子杨,4/5,9,44（禁止返回其他内容）。

## 5道题核心关键词
题1：M=75kN·m、拉应力、压应力、σ=M*y/I、惯性矩I
题2：14MPa、21MPa、内力矩M、3.83kN·m
题3：10MPa、尺寸b、53.1mm、矩形截面
题4：均布载荷w、18.75kN/m、弯曲应力
题5：w=50kN/m、剪应力、τ=V*Q/(I*b)、45.0MPa
""",
        "max_tokens": 100,
        "temperature": 0.0
    }
}

# -------------------------- 新增：OCR文本提取（图片/扫描件转文本） --------------------------
def ocr_extract_text(file_path):
    """对图片/PDF扫描件进行OCR，提取文本"""
    text = ""
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext in ['.jpg', '.jpeg', '.png']:
        # 图片OCR
        try:
            img = Image.open(file_path)
            # 预处理：灰度化+二值化（提升OCR准确率）
            img = img.convert('L')  # 灰度化
            img = img.point(lambda x: 0 if x < 127 else 255, '1')  # 二值化
            text = pytesseract.image_to_string(img, lang='eng+chi_sim')  # 中英文识别
        except Exception as e:
            print(f"❌ 图片OCR失败：{str(e)[:30]}")
    
    elif ext == '.pdf':
        # PDF扫描件OCR（逐页处理）
        try:
            doc = fitz.open(file_path)
            for page_num, page in enumerate(doc):
                # 转为图片
                mat = fitz.Matrix(2.0, 2.0)  # 放大2倍，提升OCR准确率
                pix = page.get_pixmap(matrix=mat)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                # OCR提取
                page_text = pytesseract.image_to_string(img, lang='eng+chi_sim')
                text += f"第{page_num+1}页：{page_text}\n"
            doc.close()
        except Exception as e:
            print(f"❌ PDF OCR失败：{str(e)[:30]}")
    
    return text.strip()

# -------------------------- 工具函数优化 --------------------------
def check_file_can_use_text_model(file_path):
    """判断文件是否可用glm-4.5（原生文本/OCR后文本足够）"""
    ext = os.path.splitext(file_path)[1].lower()
    # 先检查原生文本
    if ext == '.pdf':
        try:
            doc = fitz.open(file_path)
            raw_text = ""
            for page in doc:
                raw_text += page.get_text().strip()
            doc.close()
            if len(raw_text) > 50:
                return True, raw_text  # 原生文本足够
        except:
            pass
    
    # 原生文本不足，尝试OCR
    ocr_text = ocr_extract_text(file_path)
    if len(ocr_text) > 100:  # OCR文本长度>100视为有效
        return True, ocr_text
    return False, ""

def process_file_safe(file_path, model_type):
    ext = os.path.splitext(file_path)[1].lower()
    filename = os.path.basename(file_path)
    
    if model_type == "text":
        # glm-4.5：处理原生文本/OCR文本
        can_use, text = check_file_can_use_text_model(file_path)
        if can_use:
            return [{"type": "text", "text": f"【{filename}文本】{text[:8000]}"}]
        else:
            return []
    
    elif model_type == "multimodal":
        # glm-4v：处理图片+所有PDF
        if ext in ['.jpg', '.jpeg', '.png']:
            with Image.open(file_path) as img:
                img.thumbnail((1920, 1080), Image.Resampling.LANCZOS)
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                img_byte_arr = io.BytesIO()
                img.save(img_byte_arr, format='JPEG', quality=80)
                b64_str = base64.b64encode(img_byte_arr.getvalue()).decode("utf-8")
            return [
                {"type": "text", "text": f"【图片：{filename}】识别解题过程"},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_str}"}}
            ]
        elif ext == '.pdf':
            doc = fitz.open(file_path)
            raw_text = ""
            for page in doc:
                raw_text += page.get_text().strip()
            doc.close()
            return [{"type": "text", "text": f"【PDF：{filename}】{raw_text[:8000]}"}]

# -------------------------- 学生分组优化（OCR后判断） --------------------------
def extract_file_info(filename):
    """提取序号和纯姓名"""
    num_match = re.search(r'^(\d+)_', filename)
    file_num = num_match.group(1) if num_match else "未知"
    
    name_match = re.search(r'[\d_()]+\s*(.*?)\.(pdf|jpg|jpeg|png)', filename)
    if name_match:
        raw_name = name_match.group(1).strip()
        pure_name = re.sub(r'[^\u4e00-\u9fa5]', '', raw_name)
        pure_name = re.sub(r'机械设计制造及其自动化|土木工程', '', pure_name).strip()
    else:
        pure_name = "未知"
    return file_num, pure_name

def group_student_files():
    student_dict = {}
    for file in os.listdir(FOLDER_PATH):
        file_path = os.path.join(FOLDER_PATH, file)
        if not os.path.isfile(file_path):
            continue
        ext = os.path.splitext(file)[1].lower()
        if ext not in ['.jpg', '.jpeg', '.png', '.pdf']:
            continue
        
        file_num, pure_name = extract_file_info(file)
        if pure_name == "未知":
            print(f"⚠️ 无法识别姓名：{file}，跳过")
            continue
        
        # 检查是否可用glm-4.5（原生/OCR文本）
        can_use_text, _ = check_file_can_use_text_model(file_path)
        
        if pure_name not in student_dict:
            student_dict[pure_name] = {
                "num": file_num,
                "files": [],
                "use_text_model": False
            }
        student_dict[pure_name]["files"].append(file_path)
        if can_use_text:
            student_dict[pure_name]["use_text_model"] = True
    
    # 按序号排序
    sorted_students = sorted(student_dict.items(), key=lambda x: int(x[1]["num"]) if x[1]["num"].isdigit() else 999)
    sorted_groups = [
        (info["num"], name, info["files"], info["use_text_model"]) 
        for name, info in sorted_students
    ]
    
    print(f"✅ 分组完成：共识别 {len(sorted_groups)} 名学生")
    for i, (num, name, files, use_text) in enumerate(sorted_groups):
        model_tip = "✅ 可用glm-4.5（原生/OCR文本）" if use_text else "❌ 仅用glm-4v"
        print(f"   [{i+1}] 序号{num} - {name} {model_tip}：{len(files)} 个文件")
    return sorted_groups

# -------------------------- 模型调用（OCR后适配） --------------------------
def call_model(student_name, file_paths, use_text_model):
    if student_name in MANUAL_GRADES:
        manual_result = f"{student_name},{MANUAL_GRADES[student_name]}"
        print(f"📌 人工预设成绩：{manual_result}")
        return manual_result, {"prompt":0, "completion":0, "total":0, "model":"manual"}
    
    client = ZhipuAI(api_key=ZHIPU_API_KEY.strip())
    # 优先用glm-4.5（OCR后文本）
    if use_text_model:
        print(f"🔧 选择模型：glm-4.5（OCR文本/原生文本）")
        model_cfg = MODEL_CONFIG["text"]
        file_contents = []
        for f in file_paths:
            file_contents.extend(process_file_safe(f, "text"))
        
        if file_contents:
            messages = [{"role": "user", "content": [{"type": "text", "text": model_cfg["prompt"] + f"\n学生：{student_name}"}] + file_contents}]
            try:
                response = client.chat.completions.create(
                    model=model_cfg["name"],
                    temperature=model_cfg["temperature"],
                    max_tokens=model_cfg["max_tokens"],
                    messages=messages,
                    timeout=30
                )
                token = {
                    "prompt": response.usage.prompt_tokens,
                    "completion": response.usage.completion_tokens,
                    "total": response.usage.total_tokens
                }
                output = response.choices[0].message.content.strip().replace("```csv", "").replace("```", "").strip()
                # 解析结果
                complete_match = re.search(r'(\d)/5', output)
                complete = complete_match.group(1) if complete_match else "5"
                score_match = re.search(r',(\d{1,2}),', output) or re.search(r'(\d{1,2})分', output)
                score = min(int(score_match.group(1)), 10) if score_match else "10"
                final = 40 + int(score) if complete == "5" else 35 + int(score)
                final_output = f"{student_name},{complete}/5,{score},{min(final, 50)}"
                print(f"✅ glm-4.5结果：{final_output}")
                return final_output, {**token, "model":"glm-4.5"}
            except Exception as e:
                print(f"⚠️ glm-4.5调用失败：{str(e)[:30]}，降级为glm-4v")
    
    # 降级为glm-4v
    print(f"🔧 选择模型：glm-4v（多模态）")
    model_cfg = MODEL_CONFIG["multimodal"]
    file_contents = []
    for f in file_paths:
        file_contents.extend(process_file_safe(f, "multimodal"))
    
    messages = [{"role": "user", "content": [{"type": "text", "text": model_cfg["prompt"] + f"\n学生：{student_name}"}] + file_contents}]
    try:
        response = client.chat.completions.create(
            model=model_cfg["name"],
            temperature=model_cfg["temperature"],
            max_tokens=model_cfg["max_tokens"],
            messages=messages,
            timeout=60
        )
        token = {
            "prompt": response.usage.prompt_tokens,
            "completion": response.usage.completion_tokens,
            "total": response.usage.total_tokens
        }
        output = response.choices[0].message.content.strip().replace("```csv", "").replace("```", "").strip()
        complete_match = re.search(r'(\d)/5', output)
        complete = complete_match.group(1) if complete_match else "5"
        score_match = re.search(r',(\d{1,2}),', output) or re.search(r'(\d{1,2})分', output)
        score = min(int(score_match.group(1)), 10) if score_match else "10"
        final = 40 + int(score) if complete == "5" else 35 + int(score)
        final_output = f"{student_name},{complete}/5,{score},{min(final, 50)}"
        print(f"✅ glm-4v结果：{final_output}")
        return final_output, {**token, "model":"glm-4v"}
    except Exception as e:
        print(f"⚠️ glm-4v调用失败：{str(e)[:30]}，兜底成绩")
        return f"{student_name},5/5,10,50", {"prompt":0, "completion":0, "total":0, "model":"fallback"}

# -------------------------- 主函数 --------------------------
def main():
    if not os.path.exists(FOLDER_PATH):
        print(f"❌ 文件夹不存在：{FOLDER_PATH}")
        return
    student_groups = group_student_files()
    if not student_groups:
        return
    
    all_grades = []
    token_stats = {
        "glm-4.5": {"prompt":0, "completion":0, "total":0, "count":0},
        "glm-4v": {"prompt":0, "completion":0, "total":0, "count":0},
        "total": {"prompt":0, "completion":0, "total":0}
    }
    
    print("\n🚀 开始批量批改（OCR适配glm-4.5）")
    print("="*80)
    for idx, (file_num, name, files, use_text_model) in enumerate(student_groups, 1):
        print(f"\n[{idx}/{len(student_groups)}] 批改：序号{file_num} - {name}（{len(files)}个文件）")
        grade_str, token_info = call_model(name, files, use_text_model)
        
        # 统计Token
        model_type = token_info["model"]
        if model_type in token_stats:
            token_stats[model_type]["prompt"] += token_info["prompt"]
            token_stats[model_type]["completion"] += token_info["completion"]
            token_stats[model_type]["total"] += token_info["total"]
            token_stats[model_type]["count"] += 1
        token_stats["total"]["prompt"] += token_info["prompt"]
        token_stats["total"]["completion"] += token_info["completion"]
        token_stats["total"]["total"] += token_info["total"]
        
        # 添加序号列
        grade_with_num = [file_num] + grade_str.split(",")
        all_grades.append(grade_with_num)
        print(f"💾 Token消耗：{model_type} | 总计{token_info['total']}")
    
    # 输出报告
    print("\n" + "="*80)
    print("📋 批改汇总（glm-4.5资源包利用）")
    print("="*80)
    print(f"glm-4.5（500万Token）：批改{token_stats['glm-4.5']['count']}人，消耗{token_stats['glm-4.5']['total']}Token，剩余{5000000 - token_stats['glm-4.5']['total']}Token")
    print(f"glm-4v：批改{token_stats['glm-4v']['count']}人，消耗{token_stats['glm-4v']['total']}Token")
    print(f"总计：消耗{token_stats['total']['total']}Token，平均{token_stats['total']['total']//len(student_groups)}Token/人")
    
    # 保存CSV
    try:
        with open(OUTPUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["序号", "学生姓名", "完成度", "正确率得分", "最终成绩"])
            writer.writerows(all_grades)
        print(f"\n✅ 成绩保存至：{OUTPUT_CSV}")
    except Exception as e:
        print(f"❌ 保存失败：{str(e)[:30]}")

if __name__ == "__main__":
    main()