import requests
import re
import csv

try:
    headers = {
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36 Edg/142.0.0.0'
    }
    
    # 1. 先打开文件，用 'a+' 模式（追加写入，避免覆盖）
    with open('douban_top250.csv', 'a+', newline='', encoding='utf-8-sig') as f:
        fieldnames = ['电影名称', '年份信息', '评分', '评价人数']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        
        # 2. 移动文件指针到开头，判断是否为空文件（为空则写入表头）
        f.seek(0)
        if not f.read(1):  # 若文件为空
            writer.writeheader()
        
        # 3. 循环爬取10页
        for page in range(10):
            pagenum = page * 25  # 计算偏移量（0,25,50...225）
            url = f'https://movie.douban.com/top250?start={pagenum}&filter='
            response = requests.get(url, headers=headers)
            response.encoding = 'utf-8'  # 确保编码正确
            response.close()
            
            # 正则提取数据
            obj = re.compile(
                r'<li>.*?<div class="item">.*?<span class="title">(?P<name>.*?)</span>'
                r'.*?<div class="bd">.*?<br>(?P<year>.*?)&nbsp.*?'
                r'v:average">(?P<point>.*?)</span>.*?'
                r'<span>(?P<people>.*?)人评价', re.S
            )
            result = obj.finditer(response.text)
            
            # 4. 写入当前页数据（追加到文件）
            for it in result:
                data = {
                    '电影名称': it.group('name').strip(),
                    '年份信息': it.group('year').strip(),
                    '评分': it.group('point').strip(),
                    '评价人数': it.group('people').strip()
                }
                writer.writerow(data)
            
            print(f"第{page+1}页数据已写入，累计{ (page+1)*25 }条")
    
    print("全部10页数据已成功保存到 douban_top250.csv")

except requests.RequestException as e:
    print(f"请求异常：{e}")
except Exception as e:
    print(f"其他异常：{e}")