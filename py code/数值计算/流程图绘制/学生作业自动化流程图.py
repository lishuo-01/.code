from graphviz import Digraph

# 1. 创建流程图对象，全局设置中文字体
dot = Digraph(
    '学生作业自动化流程图',
    comment='学生作业自动化流程图',
    format='png'
)
# 核心：设置节点/连线的中文字体（选系统有的字体）
dot.attr('node', shape='rectangle', style='filled', fillcolor='lightblue', fontname='Microsoft YaHei')  # 节点字体
dot.attr('edge', color='gray', fontcolor='red' , fontsize ='13' , fontname='Microsoft YaHei')  # 连线标签箭头，字体
dot.attr(fontname='Microsoft YaHei')  # 标题字体

# 2. 定义节点（中文正常显示）
dot.node('A', '需要评分总网站\n【备注：此页面包含学生 专业 ID等关键信息】')
dot.node('B', '总网站源代码')
dot.node('C', '学生ID信息.CSV')
dot.node('D1', '学生个人页面\n【备注：包含作业下载链接，输入成绩】\n 不同学生只随URL的ID而变化，没必要再去总网站获取')
dot.node('D2', '获取作业下载链接.CSV\n[注意查询参数分隔符为&  不是&amp！]')
dot.node('E', '下载作业到本地')
dot.node('F', '调用API接口给作业评分')
dot.node('G', '最终分数.CSV')
dot.node('H', '调用playwright库自动输入成绩\n【学生个人页面URL改ID实现遍历学生】')


# 3. 关键：设置节点 C 和 D 同一排（使用 {rank=same; C D;} 语法）
with dot.subgraph() as s:
    s.attr(rank='same')  # 同一层级
    s.node('C')  # 加入节点 C
    s.node('D1')  # 加入节点 D2


dot.edge('A', 'B', 
         taillabel='爬虫request',    # 在连线起始端（A附近）放置标签文本。
         labeldistance='1.5',        # 标签距离连线起点 'A' 的距离（值越小越靠近 'A'，即越往上提）。
)

dot.edge('B', 'C', taillabel='路径表达式Xpath筛选源码，选出 姓名 ID',  labeldistance='2')
dot.edge('C', 'D1' , label='传入不同ID改变个人页面')
dot.edge('D1', 'D2' , taillabel='通过正则表达式筛选出下载链接' , labeldistance='2')
dot.edge('D2', 'E' , taillabel='爬虫来实现下载和规范命名', labeldistance='2')
dot.edge('E', 'F' )
dot.edge('F', 'G' )
dot.edge('G', 'H' )
dot.edge('C', 'H' , taillabel='传入不同ID改变个人页面' ,  labeldistance='10')

# 4. 生成图片（无乱码）
dot.render('学生作业自动化流程图', view=True , cleanup=True)

