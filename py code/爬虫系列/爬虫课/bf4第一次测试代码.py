from pathlib import Path
from lxml import etree
import re

# 查找文件并读取
f = Path(".").glob("**/25.11.21学生名单列表信息.html")
html = open(next(f), 'r', encoding='utf-8', errors='ignore').read()

# 解析HTML并定位<th>标签
tree = etree.HTML(html)
studentifo = tree.xpath('//th[@scope="row"]')

# 遍历每个<th>，提取子<a>的文本（核心：相对路径）
for student in studentifo:
    # 相对路径.//a：从当前<th>节点查找子<a>，text()取文本，strip()去空格/换行
    name_list = student.xpath('.//a[@class="gradeAttempt"]/text()')

    obj = re.compile(r'attemptId="(?P<ID>.*?)"')
    result1 = obj.finditer(student) 
    
    for it1 in result1 :
        ID = it1.group('ID')
        print(ID)

    # 处理文本不存在的情况
    if name_list:
        student_info = name_list[0].strip()
    else:
        student_info = "无信息"
    print(student_info)