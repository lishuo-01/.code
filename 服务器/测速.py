from pathlib import Path

def get_total_size(folder_path):
    root = Path(folder_path)
    # rglob('*') 会抓取目录下所有的文件和文件夹
    # is_file() 确保我们只统计文件大小，不统计文件夹本身
    total_size = sum(f.stat().st_size for f in root.rglob('*') if f.is_file())
    return total_size

# 你的路径
path = r'F:\pycharm2025\.code\服务器'
size_bytes = get_total_size(path)
size_kb = size_bytes / 1024

print(f"📊 深度扫描结果: {size_kb:.2f} KB")

# 详细清单（让你看看到底统计了哪些深层文件）
print("\n逐个文件明细：")
for f in Path(path).rglob('*'):
    if f.is_file():
        print(f"  - [{f.stat().st_size/1024:.1f} KB] {f.relative_to(path)}")