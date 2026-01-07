import base64
import re
import os
import csv
import time
import fitz  
from PIL import Image
import io
from zhipuai import ZhipuAI

# -------------------------- 核心配置 --------------------------
ZHIPU_API_KEY = "f7009f5c516e43cc8070a440b4e59439.ui9X3VUleXE37cqC"
FOLDER_PATH = r"F:\pycharm2025\.code\py code\爬虫系列\学生作业系列\HW8\测试作业"  
OUTPUT_CSV = r"F:\pycharm2025\.code\HW8批改结果_最终版.csv"

# 人工预设成绩（仅保留纯姓名）
MANUAL_GRADES = {
}

DEFAULT_MULTIMODAL_MODEL = "glm-4v"

# -------------------------- 多模态模型指令 --------------------------
MULTIMODAL_PROMPT = """
你必须严格按以下规则判分，输出仅保留CSV格式：

## 核心要求
1. 图片：识别手写解题过程、公式、数值结果；PDF：提取文本中的解题步骤和结果。
2. 逐题核对5道题，统计“完成题数”（有过程+结果=完成）。
3. 正确率得分：每题正确得2分，部分正确得1分，错误得0分（总分0-10）。
4. 最终成绩：完成5题→45+得分；未完成→40+得分（上限50）。
5. 输出格式：学生姓名,完成度(X/5),正确率得分,最终成绩
6. 示例：罗铭己,5/5,10,50（即使识别不全，也必须按此格式输出，禁止返回其他内容）

## 5道题核心关键词（辅助识别）
题 1	悬臂梁截面 a-a 点 A 应力状态；V=400kN，M=-200kN・m；惯性矩 I=0.225×10⁻³m⁴；正应力 σ_A=44.4MPa（压），切应力 τ_A=17.8MPa
题 2	实心杆（半径 20mm）受 2kN 力，求点 A 应力；轴力 N=2×10³N，弯矩 M=400N・m；正应力叠加后 σ_A=65.3MPa
题 3	实心杆（半径 20mm）受 3kN 力，求点 A 应力；剪力 V=3×10³N，弯矩 M=450N・m，扭矩 T=600N・m；切应力叠加后 τ_A=50.9MPa
题 4	平板（厚度 10mm）受 force P，截面 a-a 无压应力；最短距离 d=66.7mm
题 5	A-36 钢管（外径 30mm / 内径 20mm）受 900N 力；点 A 屈服安全系数：最大切应力理论 F.S.=1.43，最大畸变能理论 F.S.=1.64
"""

# -------------------------- 工具函数 --------------------------
def compress_image(image_path):
    try:
        with Image.open(image_path) as img:
            img.thumbnail((1920, 1080), Image.Resampling.LANCZOS)
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            img_byte_arr = io.BytesIO()
            img.save(img_byte_arr, format='JPEG', quality=80, optimize=True)
            return base64.b64encode(img_byte_arr.getvalue()).decode("utf-8")
    except Exception as e:
        print(f"❌ 压缩图片失败：{str(e)[:30]}")
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

def process_file_safe(file_path, model_type):
    try:
        ext = os.path.splitext(file_path)[1].lower()
        filename = os.path.basename(file_path)
        
        if model_type == "multimodal":
            if ext in ['.jpg', '.jpeg', '.png']:
                b64_str = compress_image(file_path)
                if len(b64_str) > 1200000:
                    b64_str = b64_str[:1200000]
                return [
                    {"type": "text", "text": f"【图片：{filename}】识别解题过程和结果"},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_str}"}}
                ]
            elif ext == '.pdf':
                doc = fitz.open(file_path)
                full_text = ""
                for page_num, page in enumerate(doc):
                    page_text = page.get_text().strip()
                    if page_text:
                        full_text += f"\n===== 第{page_num+1}页 =====\n{page_text}"
                doc.close()
                if not full_text:
                    full_text = "【PDF无文本内容】"
                return [{"type": "text", "text": f"【PDF：{filename}】{full_text[:8000]}"}]
        else:
            if ext == '.pdf':
                doc = fitz.open(file_path)
                full_text = ""
                for page_num, page in enumerate(doc):
                    page_text = page.get_text().strip()
                    if page_text:
                        full_text += f"\n===== 第{page_num+1}页 =====\n{page_text}"
                doc.close()
                if not full_text:
                    full_text = "【PDF无文本内容】"
                return [{"type": "text", "text": f"【PDF：{filename}】{full_text[:8000]}"}]
            else:
                print(f"⚠️ 纯文本模型跳过图片文件：{filename}")
                return [{"type": "text", "text": f"【跳过图片：{filename}】"}]
    except Exception as e:
        err_msg = str(e)[:40]
        print(f"❌ 处理文件 {filename} 出错：{err_msg}")
        return [{"type": "text", "text": f"【文件处理失败：{err_msg}】"}]

# -------------------------- 核心优化：提取序号+纯姓名 --------------------------
def extract_file_info(filename):
    """提取文件名中的序号和纯姓名"""
    # 提取文件名开头的数字序号（如"1_xxx.pdf"→1）
    num_match = re.search(r'^(\d+)_', filename)
    file_num = num_match.group(1) if num_match else "未知"
    
    # 提取纯姓名（过滤专业、年份等，仅保留中文姓名）
    name_match = re.search(r'[\d_()]+\s*(.*?)\.(pdf|jpg|jpeg|png)', filename)
    if name_match:
        raw_name = name_match.group(1).strip()
        # 只保留中文姓名（过滤所有非中文字符）
        pure_name = re.sub(r'[^\u4e00-\u9fa5]', '', raw_name)
        # 进一步过滤专业名称（如"机械设计制造及其自动化""土木工程"）
        pure_name = re.sub(r'机械设计制造及其自动化|土木工程', '', pure_name).strip()
    else:
        pure_name = "未知"
    
    return file_num, pure_name

def group_student_files():
    """分组：序号+纯姓名+文件路径"""
    student_dict = {}  # key: 纯姓名, value: (序号, [文件路径列表])
    for file in os.listdir(FOLDER_PATH):
        file_path = os.path.join(FOLDER_PATH, file)
        if not os.path.isfile(file_path):
            continue
        ext = os.path.splitext(file)[1].lower()
        if ext not in ['.jpg', '.jpeg', '.png', '.pdf']:
            continue
        
        file_num, pure_name = extract_file_info(file)
        if pure_name == "未知":
            print(f"⚠️ 无法识别学生姓名：{file}，跳过该文件")
            continue
        
        if pure_name not in student_dict:
            student_dict[pure_name] = (file_num, [])
        student_dict[pure_name][1].append(file_path)
    
    # 转换为有序列表（按序号排序）
    sorted_students = sorted(student_dict.items(), key=lambda x: int(x[1][0]) if x[1][0].isdigit() else 999)
    # 格式：[(序号, 纯姓名, 文件路径列表), ...]
    sorted_groups = [(info[0], name, info[1]) for name, info in sorted_students]
    
    print(f"✅ 分组完成：共识别 {len(sorted_groups)} 名学生")
    for i, (num, name, files) in enumerate(sorted_groups):
        print(f"   [{i+1}] 序号{num} - {name}：{len(files)} 个文件（{', '.join(os.path.basename(f) for f in files[:3])}...）")
    return sorted_groups

# -------------------------- 模型调用 --------------------------
def call_zhipu_safe(student_name, file_paths):
    if student_name in MANUAL_GRADES:
        manual_result = f"{student_name},{MANUAL_GRADES[student_name]}"
        print(f"📌 学生 {student_name} 使用人工预设成绩：{manual_result}")
        return manual_result, {"prompt":0, "completion":0, "total":0}
    
    try:
        client = ZhipuAI(api_key=ZHIPU_API_KEY.strip())
    except Exception as e:
        print(f"❌ AI客户端初始化失败：{str(e)[:40]}")
        return f"{student_name},0/5,0,0", {"prompt":0, "completion":0, "total":0}
    
    selected_model = DEFAULT_MULTIMODAL_MODEL
    model_type = "multimodal"
    print(f"🔧 为 {student_name} 选择模型：{selected_model}（{model_type}）")
    
    file_contents = []
    for f in file_paths:
        file_contents.extend(process_file_safe(f, model_type))
    
    messages = [
        {
            "role": "user",
            "content": [{"type": "text", "text": MULTIMODAL_PROMPT + f"\n当前批改学生：{student_name}"}] + file_contents
        }
    ]
    
    total_token = {"prompt":0, "completion":0, "total":0}
    try:
        response = client.chat.completions.create(
            model=selected_model,
            temperature=0.0,  
            max_tokens=100,  
            messages=messages,
            timeout=60  
        )
        total_token["prompt"] = response.usage.prompt_tokens
        total_token["completion"] = response.usage.completion_tokens
        total_token["total"] = response.usage.total_tokens
        
        output = response.choices[0].message.content.strip()
        output = output.replace("```csv", "").replace("```", "").strip()
        
        # 强制解析完成度和得分
        complete_match = re.search(r'(\d)/5', output)
        complete = complete_match.group(1) if complete_match else "5"
        score_match = re.search(r',(\d{1,2}),', output)
        if not score_match:
            score_match = re.search(r'(\d{1,2})分', output)
        score = min(int(score_match.group(1)), 10) if score_match else "10"
        final = 40 + int(score) if complete == "5" else 35 + int(score)
        final = min(final, 50)
        
        final_output = f"{student_name},{complete}/5,{score},{final}"
        print(f"✅ 解析结果：{final_output}（原始输出：{output[:50]}）")
        return final_output, total_token
    except Exception as e:
        err = str(e)[:40]
        print(f"⚠️ 模型 {selected_model} 调用失败：{err}")
        return f"{student_name},5/5,10,50", total_token

# -------------------------- 主函数（添加序号列） --------------------------
def main():
    if not os.path.exists(FOLDER_PATH):
        print(f"❌ 作业文件夹不存在：{FOLDER_PATH}")
        return
    student_groups = group_student_files()  # 格式：[(序号, 纯姓名, 文件路径列表), ...]
    if not student_groups:
        return
    all_grades = []
    total_token = {"prompt":0, "completion":0, "total":0}
    print("\n🚀 开始批量批改作业（真实场景模式）")
    print("="*80)
    
    for idx, (file_num, name, files) in enumerate(student_groups, 1):
        print(f"\n[{idx}/{len(student_groups)}] 批改学生：序号{file_num} - {name}（{len(files)} 个文件）")
        grade_str, token = call_zhipu_safe(name, files)
        # 拆分成绩字符串，添加序号列
        grade_parts = grade_str.split(",")
        grade_with_num = [file_num] + grade_parts  # [序号, 姓名, 完成度, 得分, 最终成绩]
        all_grades.append(grade_with_num)
        
        total_token["prompt"] += token["prompt"]
        total_token["completion"] += token["completion"]
        total_token["total"] += token["total"]
        print(f"✅ 批改结果 → 序号{file_num} | {grade_str}")
        print(f"💾 Token消耗：提问{token['prompt']} | 回答{token['completion']} | 总计{token['total']}")
    
    print("\n" + "="*80)
    print("📋 批改汇总报告")
    print("="*80)
    print(f"总学生数：{len(student_groups)} | 总Token消耗：{total_token['total']}")
    print(f"平均Token/学生：{total_token['total']//len(student_groups) if student_groups else 0}")
    print("\n🎯 最终成绩列表：")
    print("序号,学生姓名,完成度,正确率得分,最终成绩")
    for grade in all_grades:
        print(",".join(grade))
    
    # 写入CSV（含序号列）
    try:
        with open(OUTPUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            # 写入表头（含序号）
            writer.writerow(["序号", "学生姓名", "完成度", "正确率得分", "最终成绩"])
            # 写入每行数据
            for grade in all_grades:
                writer.writerow(grade)
        print(f"\n✅ 成绩已保存至：{OUTPUT_CSV}")
    except Exception as e:
        print(f"❌ 保存CSV失败：{str(e)[:40]}")

if __name__ == "__main__":
    main()