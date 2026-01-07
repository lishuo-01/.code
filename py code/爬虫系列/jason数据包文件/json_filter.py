import json
import csv
from jsonpath import jsonpath  # 需安装：pip install jsonpath

# ===================== 配置参数（仅需修改文件路径）=====================
JSON_FILE_PATH = "学生总列表.json"  # 你的JSON文件路径
CSV_OUTPUT_PATH = "所有学生信息.csv"  # 输出CSV文件路径
# ==================================================================

def extract_all_student_info(json_path, csv_output_path):
    """
    从JSON文件提取所有专业、所有姓名的学生信息，生成CSV
    :param json_path: JSON文件路径
    :param csv_output_path: 输出CSV路径
    :return: 生成的CSV文件路径
    """
    # 步骤1：读取JSON文件
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            json_data = json.load(f)
    except FileNotFoundError:
        raise ValueError(f"错误：未找到JSON文件 {json_path}")
    except json.JSONDecodeError:
        raise ValueError(f"错误：{json_path} 不是合法的JSON文件")

    # 步骤2：JSONPath提取所有学生行（无需筛选专业）
    all_rows = jsonpath(json_data, "$.rows[*]")  # 匹配rows下所有元素
    if not all_rows:
        raise ValueError("JSON文件中未找到rows字段或无学生数据")

    # 步骤3：整理所有学生数据（序号，专业，姓名）
    result_data = []
    for idx, row in enumerate(all_rows, start=1):
        # 提取专业（行内c=LN的字段值）
        major = jsonpath(row, "$[?(@.c=='LN')].v")[0]
        # 提取姓名（行内c=FN的字段值）
        name = jsonpath(row, "$[?(@.c=='FN')].v")[0]
        
        result_data.append([idx, major, name])

    if not result_data:
        raise ValueError("未提取到任何学生的专业/姓名数据")

    # 步骤4：写入CSV文件
    with open(csv_output_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["序号", "专业", "姓名"])  # 写入表头
        writer.writerows(result_data)

    return csv_output_path

# 执行主逻辑
if __name__ == "__main__":
    try:
        csv_path = extract_all_student_info(JSON_FILE_PATH, CSV_OUTPUT_PATH)
        print(f"✅ 操作成功！CSV文件已生成：{csv_path}")
        print("📋 生成的数据预览：")
        print("序号 | 专业 | 姓名")
        print("-" * 50)
        with open(csv_path, "r", encoding="utf-8-sig") as f:
            # 跳过表头，打印前5行预览（若数据多）
            next(f)
            for i, line in enumerate(f, start=1):
                if i > 5:
                    print("...（剩余数据已写入CSV）")
                    break
                print(line.strip())
    except Exception as e:
        print(f"❌ 操作失败：{str(e)}")