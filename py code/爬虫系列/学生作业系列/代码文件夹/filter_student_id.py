from pathlib import Path
from lxml import etree
import re
import csv  # 引入csv模块

def filterid(htmlfilename: str, csvdate: str):
    """
    从HTML文件提取学生ID、专业、姓名，写入CSV文件
    :param htmlfilename: HTML文件名（不含.html后缀，如"2025-12-04学生名单列表信息"）
    :param csvdate: CSV文件日期前缀（如"2025-12-04"）
    """
    # ========== 修复1：处理glob迭代器，避免StopIteration报错 ==========
    # 1. 拼接完整的文件名匹配规则（兼容传入的htmlfilename带/不带.html后缀）
    if htmlfilename.endswith(".html"):
        match_pattern = f"**/{htmlfilename}"
    else:
        match_pattern = f"**/{htmlfilename}.html"
    
    # 2. 转换为列表，检查是否找到文件
    file_list = list(Path(".").glob(match_pattern))
    if not file_list:
        print(f"❌ 错误：未找到匹配的HTML文件！匹配规则：{match_pattern}")
        print(f"   请检查文件是否存在，或文件名是否正确")
        return
    
    # 3. 取第一个匹配的文件（避免多文件冲突）
    target_file = file_list[0]
    print(f"✅ 找到目标HTML文件：{target_file.absolute()}")

    # ========== 修复2：安全读取HTML文件 ==========
    try:
        with open(target_file, 'r', encoding='utf-8', errors='ignore') as f:
            html = f.read()
    except Exception as e:
        print(f"❌ 读取HTML文件失败：{str(e)}")
        return

    # ========== 解析HTML ==========
    tree = etree.HTML(html)

    # 第一步：一次性获取所有目标<a>节点
    a_nodes = tree.xpath('//th[@scope="row"]/a[@class="gradeAttempt"]')
    if not a_nodes:
        print("⚠️ 警告：未找到任何学生<a>节点，请检查XPath表达式是否正确")
        student_data = []
    else:
        # 存储拆分后的数据（格式：(学生ID, 专业, 姓名)）
        student_data = []
        num = 1  # 序号（可选，代码中未使用，保留便于调试）
        
        # 第二步：循环提取并拆分专业和姓名
        for node in a_nodes:
            # 提取原始文本并去空格
            original_text = node.xpath('string(.)').strip()
            # 提取ID属性
            sid = node.get('attemptid', '未知ID')  # 兜底：无attemptid时设为"未知ID"

            # 核心：拆分专业和姓名（按最后一个空格分割）
            if ' ' in original_text:
                major, name = original_text.rsplit(' ', 1)
            else:
                major = original_text
                name = "未知姓名"

            num += 1

            
            # 将拆分后的数据存入列表
            student_data.append((sid, major, name))

    # ========== 修复3：CSV文件名拼接+写入 ==========
    # 1. 修复CSV文件名（补充.csv后缀，避免无格式）
    csvname = f"{csvdate}学生id信息.csv"
    
    # 2. 写入CSV文件（三列：学生ID、专业、姓名）
    try:
        with open(csvname, "w", newline="", encoding="utf-8-sig") as csvfile:
            writer = csv.writer(csvfile)
            # 写入表头（三列）
            writer.writerow(["学生ID", "专业", "姓名"])
            # 批量写入数据
            writer.writerows(student_data)
        
        print("="*50)
        print(f"✅ 数据已成功写入【{csvname}】文件，共{len(student_data)}条学生信息！")
        print(f"   文件保存路径：{Path(csvname).absolute()}")
    except Exception as e:
        print(f"❌ 写入CSV文件失败：{str(e)}")

if __name__ == "__main__":
    # 测试用例：替换为实际的文件名和日期
    print("正在测试 2.1getstudentinf 模块...")
    test_html_filename = "2025-12-04学生名单列表信息"  # 不含.html后缀（也可传带后缀的）
    test_csv_date = "2025-12-04"
    filterid(test_html_filename, test_csv_date)