from google import genai
from PIL import Image
import os
import fitz  # PyMuPDF 库
import time
import re  # 用于解析文件名
from typing import List, Tuple, Dict
import csv  # 引入 CSV 库

# ----------------- 配置区 -----------------

# ⚠️ 1. API 密钥：请替换为您真实的密钥
API_KEY = "AIzaSyAJBhH4sgz22E6MPf54nrNWPRIFgkxG6tk"

# ⚠️ 2. 文件夹路径：替换为您实际要扫描的文件夹路径
FOLDER_PATH = r"F:\pycharm2025\.code\py code\爬虫系列\学生作业系列\HW8\测试作业"

# 3. 核心模型选择 (根据您的配额表，gemini-2.5-flash 是最佳选择)
MODEL_NAME = 'gemini-2.5-flash'

# 4. 速度控制 (每分钟 10 次请求, 建议设置为 10秒 以确保安全)
DELAY_PER_REQUEST = 10
MAX_RETRIES = 3  # 网络不稳定时的最大重试次数

# 5. 系统指令文本
SYSTEM_INSTRUCTION_TEXT = """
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

# ----------------- 辅助函数 -----------------

def get_files_from_folder(folder_path: str) -> list:
    """扫描文件夹并返回支持的文件列表。"""
    supported_extensions = ('.pdf', '.jpg', '.jpeg', '.png')
    file_list = []

    if not os.path.isdir(folder_path):
        print(f"错误: 文件夹路径不存在 -> {folder_path}")
        return file_list

    for filename in os.listdir(folder_path):
        full_path = os.path.join(folder_path, filename)
        # 跳过文件夹
        if os.path.isdir(full_path):
            continue
        if filename.lower().endswith(supported_extensions):
            file_list.append(full_path)
    return file_list


def extract_student_info(filename: str) -> Tuple[str, str]:
    """
    从文件名中提取序号和学生姓名，并去除页码后缀。
    """
    # 提取开头的数字序号
    match_id = re.match(r'(\d+)_', filename)
    student_id = match_id.group(1) if match_id else "N/A"

    # 提取姓名部分
    parts = filename.split(' ')
    if len(parts) > 1:
        name_part = parts[-1]  # 通常在最后
        # 去除扩展名
        student_name = os.path.splitext(name_part)[0]
    else:
        student_name = os.path.splitext(filename)[0]

    # 🚨 关键修正：移除常见的页码后缀 (如 _1, _2, _3)
    # 这确保了 "罗铭己_1" 和 "罗铭己" 被视为同一个人
    student_name = re.sub(r'_\d+$', '', student_name)

    return student_id, student_name


def group_files_by_student(file_list: List[str]) -> Dict[Tuple[str, str], List[str]]:
    """
    根据提取出的 (ID, 姓名) 将文件分组。
    返回字典: {(id, name): [file_path1, file_path2...]}
    """
    student_groups = {}
    for file_path in file_list:
        filename = os.path.basename(file_path)
        student_id, student_name = extract_student_info(filename)

        key = (student_id, student_name)

        if key not in student_groups:
            student_groups[key] = []
        student_groups[key].append(file_path)

    return student_groups

# ----------------- 核心批改函数 -----------------

def grade_assignment_batch(file_list: list, system_instruction: str):
    """
    实际调用 API 批改作业，并收集 CSV 结果。
    注意：不再传入 client，而是在内部为每个学生创建新的 client。
    """
    
    # 1. 对文件进行分组
    student_groups = group_files_by_student(file_list)
    total_groups = len(student_groups)
    
    # 初始化 CSV 文件
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    output_filename = f"学生成绩最终得分_{timestamp}.csv"
    
    # 创建文件并写入表头
    with open(output_filename, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['文件名/学号', '姓名', '最终总分'])

    print(f"\n--- 开始批改任务 (共 {total_groups} 份独立作业) ---")
    print(f"--- 结果将实时保存至: {output_filename} ---\n")

    # 2. 遍历每一份作业（可能包含多个文件）
    for i, ((student_id, student_name), file_paths) in enumerate(student_groups.items()):
        
        print(f"[{i+1}/{total_groups}] 正在处理: {student_name} ({student_id}) - 共 {len(file_paths)} 页文件")

        # 3. 准备内容 Contents
        contents = []
        try:
            # A. 首先放入系统指令 (作为上下文)
            contents.append(system_instruction)
            
            # B. 放入该学生的所有图片/PDF页面
            for file_path in sorted(file_paths): # 排序确保页面顺序正确
                if file_path.lower().endswith(('.jpg', '.jpeg', '.png')):
                    contents.append(Image.open(file_path))
                elif file_path.lower().endswith('.pdf'):
                    doc = fitz.open(file_path)
                    for page_num in range(len(doc)):
                        page = doc.load_page(page_num)
                        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2)) 
                        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                        contents.append(img)
                    doc.close()
            
            # C. 最后放入具体的批改要求 prompt
            short_prompt = f"请根据上述系统指令和附带的 {len(file_paths)} 页作业图片，批改学号{student_id}、姓名{student_name}的作业。仅返回最终的 CSV 格式数据。"
            contents.append(short_prompt)

        except Exception as e:
            print(f"    ❌ 本地文件处理失败，跳过: {e}")
            continue

        # 4. 调用 API (带强制刷新连接和重试逻辑)
        attempt = 0
        current_retry_delay = 10 
        
        while attempt < MAX_RETRIES:
            try:
                # 🚀【核心修改】：每次请求都创建新的 Client，强制建立新连接
                # 这能有效解决 VPN 环境下的长连接中断问题
                current_client = genai.Client(api_key=API_KEY)
                
                # 🚨 修正核心：不传递 config，避免 SDK 报错
                response = current_client.models.generate_content(
                    model=MODEL_NAME,
                    contents=contents 
                )
                
                # 解析结果
                raw_result = response.text.strip()
                
                # 清理 markdown
                raw_result = raw_result.replace('```csv', '').replace('```', '').strip()
                
                # 简单校验
                if ',' in raw_result:
                    # 实时写入 CSV
                    with open(output_filename, 'a', encoding='utf-8-sig', newline='') as f:
                        f.write(raw_result + "\n")
                    print(f"    ✅ 批改成功。已写入: {raw_result}")
                else:
                    print(f"    ⚠️ 格式异常，未写入: {raw_result}")

                break # 成功则退出重试循环

            except Exception as e:
                attempt += 1
                print(f"    ⚠️ API 调用异常 (尝试 {attempt}/{MAX_RETRIES}): {e}")
                if attempt < MAX_RETRIES:
                    print(f"    ⏳ 连接不稳定，等待 {current_retry_delay} 秒后重试...")
                    time.sleep(current_retry_delay)
                    current_retry_delay *= 2
                else:
                    print(f"    ❌ 最终失败，跳过该学生。")

        # 5. 速度控制 (强制等待)
        if i < total_groups - 1:
            # print(f"    ⏳ 等待 {DELAY_PER_REQUEST} 秒...")
            time.sleep(DELAY_PER_REQUEST)

    print(f"\n--- 任务全部完成。请查看文件: {output_filename} ---")


# ----------------- 主运行块 -----------------
if __name__ == "__main__":
    
    try:
        # 1. 获取文件
        files_to_process = get_files_from_folder(FOLDER_PATH)
        
        if not files_to_process:
            print("未找到任何支持的文件。")
        else:
            # 2. 执行批改 (不需要在外面初始化 client 了)
            grade_assignment_batch(files_to_process, SYSTEM_INSTRUCTION_TEXT)
            
    except Exception as e:
        print(f"程序运行错误：{e}")