import requests
import re
import csv

import urllib3

# 禁用SSL证书验证的警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

domain ='https://www.dygod.net/'

headers = {
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36 Edg/142.0.0.0'
    }

respond1 = requests.get(domain ,headers=headers,verify=False)
respond1.encoding  =  'gb2312'
respond1.close()

obj1 = re.compile(r'''迅雷电影资源.*?<ul>(?P<allmovielist>.*?)</ul>''' , re.S)  #粗略筛选电影链接
obj2 = re.compile(r'''<li><a href='(?P<href>.*?)' title=''' , re.S)   #筛选每个电影子页面链接

obj3 = re.compile(r'''下载地址.*?<tr>.*?<a href="(?P<downloadwebsite>.*?)">.*?<tr>''' , re.S)   #子页面链接的下载地址


number = 1

# 新增：打开CSV文件并写入表头
with open('电影下载链接.csv', 'w', newline='', encoding='utf-8') as csvfile:
    csv_writer = csv.writer(csvfile)
    csv_writer.writerow(['子页面序号', '下载地址'])  # 写入表头

    result1 = obj1.finditer(respond1.text)   #第一次筛选，结果为一个摇号机（迭代器），直接打印是迭代器的地址

    for it1 in result1 :              #用循环摇号（服务于迭代器）
        allmovielist = it1.group('allmovielist')     #这才是从迭代器里面一个一个取数据

        result2 = obj2.finditer(allmovielist)    #筛选一遍数据变干净了，不需要加text

        for it2 in result2 :
            href = domain + it2.group('href')    #子页面的完整链接  =  domain + herf  =  域名 + 服务器目录

            respond2 = requests.get(href ,headers=headers,verify=False)    #子页面的完整源代码
            respond2.encoding  =  'gb2312'

            print('找到子页面' , number)
            number += 1

            result3 = obj3.finditer(respond2.text)       #子页面的源代码，还需要转为text 

            respond2.close()
            
            for it3 in result3 :
                downloadwebsite = it3.group('downloadwebsite')
                print(downloadwebsite)
                # 新增：将数据写入CSV
                csv_writer.writerow([number, downloadwebsite])

        #break    