import os

def traverse_directory(target_dir):
    """
    遍历指定目录及其所有子目录，返回所有文件名和子目录名列表
    
    Args:
        target_dir (str): 目标目录的绝对路径
    
    Returns:
        tuple: (all_file_names, all_directory_names)
    """
    # 初始化存储列表（全称变量）
    all_file_names = []
    all_directory_names = []
    
    # 检查目标目录是否存在
    if not os.path.exists(target_dir):
        print(f"错误：目标目录 '{target_dir}' 不存在！")
        return all_file_names, all_directory_names
    
    # 检查是否为合法目录（避免传入文件路径）
    if not os.path.isdir(target_dir):
        print(f"错误：'{target_dir}' 不是有效的目录！")
        return all_file_names, all_directory_names
    
    # 遍历目录（全称变量名）
    for current_dir_path, sub_dir_names, sub_file_names in os.walk(target_dir):
        # 可选：如果需要去重（避免不同目录下同名文件/目录重复）
        # all_file_names = list(set(all_file_names + sub_file_names))
        # all_directory_names = list(set(all_directory_names + sub_dir_names))
        
        # 不做去重（保留所有结果）
        all_file_names.extend(sub_file_names)
        all_directory_names.extend(sub_dir_names)
    
    return all_file_names, all_directory_names

# 主执行逻辑
if __name__ == "__main__":
    # 目标目录路径（全称变量）
    target_directory = r'D:\A1考研网课'
    # 调用遍历函数
    file_list, dir_list = traverse_directory(target_directory)
    
    # 打印结果
    print(f"\n在目录 '{target_directory}' 中遍历到：")
    print(f"所有文件（共{len(file_list)}个）：{file_list}")
    print(f"所有子目录（共{len(dir_list)}个）：{dir_list}")