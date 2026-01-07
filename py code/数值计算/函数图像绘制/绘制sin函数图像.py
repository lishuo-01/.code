# 1. 导入需要的工具库（类似“工具箱”，后续绘图、计算需要用到）
# numpy：Python 中专门用于数值计算的库，这里用来生成x轴数据、计算正弦/余弦值
import numpy as np
# matplotlib.pyplot：Python 中最常用的绘图库，负责绘制图形、设置样式等
import matplotlib.pyplot as plt

# 2. 全局配置设置（对整个图表的样式统一调整，避免重复设置）
# 设置图表中所有文字的默认字体大小为14号（让文字清晰不拥挤）
plt.rcParams['font.size'] = 12  
# 设置坐标轴标签（xlabel/ylabel）的字体大小为14号（比默认文字略突出）
# plt.rcParams['axes.labelsize'] = 14  

# 3. 定义x轴的数据点（确定绘图的“横轴范围”和“数据密度”）
# np.linspace：生成一组均匀分布的数值（等差数列）
# 参数1：起始值（0），参数2：结束值（4*np.pi，即4π，对应360°*2=720°）
# 参数3：数据点个数（200个），个数越多，曲线越平滑（不会出现“锯齿”）
x = np.linspace(0, 4 * np.pi, 200) 

# 4. 计算对应x的y值（根据函数公式计算，得到“纵轴数据”）
# 正弦函数：y=sin(x)
y_sin = np.sin(x)
# 新增：余弦函数：y=cos(x)（和sin(x)共用同一个x轴数据，计算逻辑一致）
y_cos = np.cos(x)

# 5. 创建绘图窗口（相当于“画纸”，设置画纸大小）
# plt.figure：创建一个新的绘图窗口
# figsize=(10, 4)：设置画纸的宽10英寸、高4英寸（英寸是绘图默认单位，数值越大画面越大）
plt.figure(1 , figsize=(10, 4)) 

# 6. 绘制正弦曲线（核心步骤：将x和y_sin的关系画成线图）
# plt.plot：绘制线图的核心函数，连接(x[i], y_sin[i])所有点形成曲线
# color='blue'：曲线颜色设为蓝色，linewidth=2：线宽2，label='y = sin(x)'：曲线标签（用于图例）
plt.plot(x, y_sin, color='blue', linewidth=2, label='y = sin(x)') 

# 新增：绘制余弦曲线（和正弦曲线语法完全一致，仅修改3个关键参数）
# color='red'：余弦曲线设为红色（和正弦曲线区分）
# linewidth=2：线宽保持2（和正弦曲线一致，图表更协调）
# label='y = cos(x)'：余弦曲线的标签（图例中会显示这条线的含义）
plt.plot(x, y_cos, color='red', linewidth=2, label='y = cos(x)') 

# 7. 设置图表标题、坐标轴标签（让读者知道图表表达的内容）
# 标题修改为“正弦函数与余弦函数对比曲线”（适配两条曲线的主题）
plt.title("正弦函数与余弦函数对比曲线", fontname='SimHei', fontsize=18) 

# plt.xlabel：设置x轴的标签（说明x轴代表什么）
plt.xlabel("角度 / 时间 x", fontname='SimHei', fontsize=16)

# plt.ylabel：设置y轴的标签（说明y轴代表什么）
plt.ylabel("函数值 y", fontname='SimHei', fontsize=12)

# 8. 调整x轴、y轴的刻度（让坐标轴上的数字更易读，贴合函数特性）
x_ticks = [0, np.pi, 3*np.pi, 4*np.pi, 5*np.pi]
x_labels = ['0', 'π', '3π', '4π', '5π']
plt.xticks(x_ticks, x_labels )
plt.yticks([-1, 0, 1]  ,['负一','零','正一'] ,fontname='SimHei')  # 余弦函数的值域也是[-1,1]，无需修改

# 9. 添加辅助线（让曲线趋势更易观察，图表更专业）
plt.axhline(0, color='gray', linestyle='--', linewidth=0.5) 
plt.grid(True, linestyle=':', alpha=0.7) 

plt.plot([0, 1], [0, 1], color='green', linewidth=2, linestyle='--', label='y = x (0→1)')

# plt.legend：显示图例（自动包含两条曲线的label，中文用黑体避免乱码）
# 图例会自动区分蓝色正弦线和红色余弦线，读者能快速识别
plt.legend(prop={'family': 'SimHei'}) 

# 10. 显示绘制好的图表（将“画纸”展示出来）
plt.show()