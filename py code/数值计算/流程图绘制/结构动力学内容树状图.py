from graphviz import Digraph

# 1. 创建横向树状图对象
dot = Digraph('结构动力学内容树状图', format='png', encoding='utf-8')
  
# 核心全局配置
dot.attr(rankdir='LR', fontname='Microsoft YaHei', nodesep='0.8', ranksep='1.2', )
dot.attr('edge', color='gray', fontname='Microsoft YaHei', fontsize='10')

# 根节点样式（单独定义，仅1个）
root_style = {'fillcolor':'lightcoral', 'shape':'rectangle', 'style':'filled,bold', 'fontname':'Microsoft YaHei', 'fontweight':'bold'}
# 一级节点样式
level1 = {'fillcolor':'lightgreen', 'shape':'rectangle', 'style':'filled', 'fontname':'Microsoft YaHei'}
# 二级节点样式
level2 = {'fillcolor':'lightblue', 'shape':'rectangle', 'style':'filled', 'fontname':'Microsoft YaHei'}
# 三级节点样式
level3 = {'fillcolor':'lightyellow', 'shape':'rectangle', 'style':'filled', 'fontname':'Microsoft YaHei'}
# 四级节点样式
level4 = {'fillcolor':'lavender', 'shape':'rectangle', 'style':'filled', 'fontname':'Microsoft YaHei'}
# 图片节点样式（删除image键，避免重复赋值）
img_style = {'shape':'none', 'fontname':'Microsoft YaHei'}

# 2. 节点定义（调用样式字典，简化代码）
# 根节点
dot.node('root', '结构动力学\n动力学和静力学的本质区别：\n是否考虑惯性力的影响', **root_style)
# 一级节点
dot.node('A', '单自由度体系\n只有一个质量点\n不用考虑质量点之间的互相影响', **level1)
dot.node('B', '多自由度体系', **level1)
# 二级节点
dot.node('A1', '自由振动 (第2章)\nFp为0 微分方程是齐次只有通解', **level2)
dot.node('A2', '受迫振动 (第3章)\nFp不为0 微分方程解为 通解+特解\n通解的常数的A、B应由(全解)确定' , **level2)
dot.node('B1', '自由振动 (第4章)', **level2)
dot.node('B2', '受迫振动 (第5章)\n振型叠加法', **level2)
# 三级节点
dot.node('A11', '无阻尼自由振动\n阻尼系数C=0的特殊情况', **level3)
dot.node('A12', '有阻尼自由振动', **level3)
dot.node('A13', '确定体系阻尼比\n(自由振动法)', **level3)
dot.node('A21', '简谐荷载\n外荷载θ与自振频率ω\n频率比 β= θ/ω', **level3)
dot.node('A22', '任意周期荷载\n分解为 静荷载 正弦荷载 余弦荷载\n结果符合三部分叠加', **level3)
dot.node('A23', '一般动力荷载', **level3)
dot.node('B11', '自振频率 振型\n结构按某一阶自振频率振动时\n结构各自由度（位移）变化的比例关系。', **level3)
dot.node('B12', '振型的正交性', **level3)
dot.node('B21', '将物理坐标以振型坐标拆开', **level3)
# 四级节点
dot.node('A121', '低阻尼\n阻尼比 C/Cc < 1\n振幅随时间呈指数衰减', **level4)
dot.node('A122', '临界阻尼 Cc=2mω\n不震荡最小阻尼值', **level4)
dot.node('A123', '过阻尼\n阻尼比 C/Cc > 1\n能量消耗快 无震荡', **level4)
dot.node('A131', '对数衰减率法', **level4)
dot.node('A211', '无阻尼\nDAF = 1 / |1 - (θ/ωₙ)²|', **level4)
dot.node('A212', '有阻尼\n关心稳态解(特解)\nDAF = 1 / √[(1 - β²)² + (2ξβ)²]', **level4)
dot.node('A213', '简谐振动试验确定体系的阻尼比\n(2) 共振放大法\n(3)半功率点法', **level4)
dot.node('A231', '时域分析方法 Duhamel积分法', **level4)
dot.node('A232', '频域分析方法 Fourier变换法', **level4)
# 图片节点（复用图片样式字典，单独传image参数）
dot.node('A1311', '' , image=r'formula_image\log_decay_damping.png' ,** img_style)
dot.node('A111', '' , image=r'formula_image\undamped_free_vibration.png' ,** img_style)
dot.node('A1211', '' , image=r'formula_image\low_damping.png' ,** img_style)
dot.node('A1221', '' , image=r'formula_image\critical_damping.png' ,** img_style)
dot.node('A2111', '' , image=r'formula_image\Undamped_HarmonicLoading.png' ,** img_style)
dot.node('A2121', '' , image=r'formula_image\damped_HarmonicLoading.png' ,** img_style)
dot.node('A21211', '' , image=r'formula_image\damped_HarmonicLoading1.png' ,** img_style)
dot.node('A2131', '' , image=r'formula_image\resonance_amplificatio_method.png' ,** img_style)
dot.node('A2132', '' , image=r'formula_image\half_power_point_method.png' ,** img_style)
dot.node('A21321', '' , image=r'formula_image\half_power_point_method1.png' ,** img_style)
dot.node('A221', '' , image=r'formula_image\arbitrary_periodic_load.png' ,** img_style)
dot.node('B111', '' , image=r'formula_image\frequency_equation.png' ,** img_style)
dot.node('B121', '' , image=r'formula_image\Orthogonality_of_vibration_modes.png' ,** img_style)

# 3. 优化后的连线逻辑（核心改进点标注）
dot.edges([
    # ---------------- 基础层级：根→一级→二级 ----------------
    ('root','A'), ('root','B'),
    ('A','A1'), ('A','A2'), 
    ('B','B1'), ('B','B2'),
    ('B1','B11'), ('B1','B12'), ('B12','B121'), ('B11','B111') ,
    
    # ---------------- 单自由度自由振动：A1→三级→四级 ----------------
    ('A1','A11'), ('A1','A12'), ('A1','A13'),
    ('A12','A121'), ('A12','A122'), ('A12','A123'),  # 有阻尼自由振动分支
    ('A13','A131'),  # 阻尼比确定分支
    
    # ---------------- 单自由度受迫振动：A2→三级→四级 ----------------
    ('A2','A21'), ('A2','A22'), ('A2','A23'), ('A23','A231') , ('A23','A232'),
    ('A21','A211'), ('A21','A212'), ('A21','A213') , # 简谐荷载分支
    
    # ---------------- 补充：五级节点关联（公式图片节点） ----------------
    ('A131','A1311'),  # 对数衰减率法→公式图片
    ('A11','A111'),  
    ('A121','A1211'),   
    ('A122','A1221'),  
    ('A211','A2111'),  
    ('A2121','A21211'),  
    ('A212','A2121'),  
    ('A213','A2131'),  
    ('A213','A2132'),  
    ('A2132','A21321'),  
    ('A22','A221'),  

])

# 4. 生成文件
dot.render('结构动力学内容树状图', view=True, cleanup=True)