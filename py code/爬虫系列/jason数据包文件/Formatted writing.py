import json
import os

def format_single_line_json(input_file_path, output_file_path="formatted_json.json"):
    """
    格式化单行JSON文件，生成结构清晰的缩进版JSON
    :param input_file_path: 原始单行JSON文件路径（必填）
    :param output_file_path: 格式化后的文件保存路径（默认当前目录formatted_json.json）
    """
    # 校验输入文件是否存在
    if not os.path.exists(input_file_path):
        print(f"错误：找不到文件 {input_file_path}，请检查路径是否正确！")
        return

    try:
        # 读取并解析单行JSON
        with open(input_file_path, "r", encoding="utf-8") as f:
            json_data = json.load(f)
        print("✅ 成功解析JSON数据")

        # 格式化写入新文件
        with open(output_file_path, "w", encoding="utf-8") as f:
            json.dump(
                json_data,
                f,
                ensure_ascii=False,  # 保留中文、emoji等非ASCII字符
                indent=4,            # 4个空格缩进（符合通用代码规范）
                sort_keys=False      # 不打乱原JSON的键顺序
            )
        print(f"✅ 格式化完成！文件已保存至：{output_file_path}")

    except json.JSONDecodeError:
        print("错误：文件内容不是合法的JSON格式，请检查！")
    except Exception as e:
        print(f"意外错误：{str(e)}")

# ===================== 核心配置区（仅需修改这里的文件路径） =====================
# 替换为你的原始单行JSON文件路径（示例：Windows路径用双反斜杠，Mac/Linux用斜杠）
INPUT_JSON_PATH = "学生总列表.json"  # Windows示例
# INPUT_JSON_PATH = "/Users/your_name/your_folder/your_single_line.json"  # Mac/Linux示例

# 可选：自定义格式化后的文件保存路径
OUTPUT_JSON_PATH = "formatted_json.json"  # Windows示例
# OUTPUT_JSON_PATH = "/Users/your_name/your_folder/formatted_json.json"  # Mac/Linux示例
# ==============================================================================

# 执行格式化函数
if __name__ == "__main__":
    format_single_line_json(INPUT_JSON_PATH, OUTPUT_JSON_PATH)