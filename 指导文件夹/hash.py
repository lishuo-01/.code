import hashlib
import os

def get_file_hash(file_path, algorithm="sha256"):
    """
    计算文件的哈希值
    :param file_path: 文件路径
    :param algorithm: 哈希算法 (md5, sha1, sha256 等)
    :return: 哈希十六进制字符串
    """
    if not os.path.isfile(file_path):
        return "错误：文件路径不存在！"

    # 创建哈希对象
    hash_obj = hashlib.new(algorithm)
    
    try:
        with open(file_path, "rb") as f:
            # 分块读取（每次 4KB），避免大文件占用过多内存
            for chunk in iter(lambda: f.read(4096), b""):
                hash_obj.update(chunk)
        return hash_obj.hexdigest()
    except Exception as e:
        return f"读取文件时出错: {e}"

if __name__ == "__main__":
    path = input("请输入文件路径: ").strip().strip('"') # 去掉可能的空格和引号
    
    # 你可以换成 "md5" 或 "sha1"
    result = get_file_hash(path, "sha256")
    
    print(f"\n算法: SHA-256")
    print(f"哈希值: {result}")