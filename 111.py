import os
import csv

def create_folders_from_csv(csv_filename, output_base_dir="生成的文件夹"):
    """
    根据CSV文件内容批量生成文件夹
    :param csv_filename: CSV文件的路径
    :param output_base_dir: 生成文件夹的父目录名称
    """
    # 如果存放文件夹的基础目录不存在，则创建它
    if not os.path.exists(output_base_dir):
        os.makedirs(output_base_dir)
        print(f"已创建基础目录: {output_base_dir}\n")

    # 打开并读取CSV文件
    # 注意：如果运行时出现编码报错，可以将 encoding='utf-8' 改为 encoding='gbk'
    try:
        with open(csv_filename, mode='r', encoding='utf-8') as file:
            reader = csv.reader(file)
            
            count = 0
            for row in reader:
                # 确保该行至少有2列数据
                if len(row) >= 2:
                    # 提取序号(第1列)和姓名(第2列)并去除多余的空格
                    seq_num = row[0].strip()
                    name = row[1].strip()
                    
                    # 拼接文件夹名称，例如 "1张富义"
                    folder_name = f"{seq_num}{name}"
                    
                    # 生成完整的文件夹路径
                    folder_path = os.path.join(output_base_dir, folder_name)
                    
                    # 创建文件夹
                    if not os.path.exists(folder_path):
                        os.makedirs(folder_path)
                        print(f"成功创建: {folder_name}")
                        count += 1
                    else:
                        print(f"跳过已存在: {folder_name}")
                        
            print(f"\n执行完毕！共成功创建了 {count} 个文件夹。")
            
    except FileNotFoundError:
        print(f"错误：找不到文件 '{csv_filename}'，请检查文件名和路径是否正确。")
    except Exception as e:
        print(f"发生错误: {e}")

# 执行代码
if __name__ == "__main__":
    # 将这里替换为您实际的CSV文件名
    # 根据您上传的文件，文件名似乎是 "新建 XLSX 工作表.xlsx - Sheet1.csv"
    target_csv_file = "1.CSV" 
    
    create_folders_from_csv(target_csv_file)