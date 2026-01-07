import matplotlib.pyplot as plt
import numpy as np
import platform

# ==========================================
# 0. 【关键修改】设置中文字体
# ==========================================
system_name = platform.system()
if system_name == "Windows":
    # Windows系统通常使用 SimHei (黑体) 或 Microsoft YaHei (微软雅黑)
    plt.rcParams['font.sans-serif'] = ['SimHei'] 
elif system_name == "Darwin":
    # Mac系统通常使用 Heiti TC
    plt.rcParams['font.sans-serif'] = ['Heiti TC'] 
else:
    # Linux或其他系统
    plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei']

# 解决负号显示为方块的问题
plt.rcParams['axes.unicode_minus'] = False 

# ==========================================
# 1. 数据准备 (来自之前的计算结果)
# ==========================================
# 楼层高度坐标
floor_levels = np.array([0, 1, 2])
floor_labels = ['地面 (Ground)', '第一层 (m1)', '第二层 (m2)']

# 第一振型向量 (补上地面的0位移)
phi1_plot = np.array([0, 1.0, 1.618])
omega1 = 12.61 # rad/s

# 第二振型向量 (补上地面的0位移)
phi2_plot = np.array([0, 1.0, -0.618])
omega2 = 33.00 # rad/s

# ==========================================
# 2. 绘图函数定义
# ==========================================
def plot_mode_shape(ax, displacements, levels, title, color_code):
    # 1. 绘制中心平衡线 (虚线)
    ax.axvline(x=0, color='black', linestyle='--', linewidth=1, alpha=0.6, label='平衡位置')

    # 2. 绘制振型线和质点 (实线 + 圆点)
    ax.plot(displacements, levels, 'o-', color=color_code, linewidth=3, markersize=12, label='变形形状')

    # 3. 在质点旁边标注具体的位移数值
    for i, (disp, level) in enumerate(zip(displacements, levels)):
        if level == 0: continue # 地面不标注
        offset = 0.1 if disp >= 0 else -0.5
        ax.text(disp + offset, level, f'{disp:.3f}', 
                color=color_code, fontsize=12, fontweight='bold', va='center')

    # 4. 设置坐标轴属性
    ax.set_title(title, fontsize=14, pad=15)
    ax.set_xlabel('相对位移 (归一化)', fontsize=12)
    ax.set_yticks(levels)
    ax.set_yticklabels(floor_labels, fontsize=11)
    ax.grid(True, which='major', linestyle=':', alpha=0.7)
    ax.set_xlim(-1.5, 2.5)
    
    # 标出节点 (仅对第二振型有效)
    if np.any(displacements < 0) and np.any(displacements > 0):
        for i in range(len(levels)-1):
            if displacements[i] * displacements[i+1] < 0:
                x1, y1 = displacements[i], levels[i]
                x2, y2 = displacements[i+1], levels[i+1]
                node_y = y1 + (0 - x1) * (y2 - y1) / (x2 - x1)
                ax.plot(0, node_y, 'rx', markersize=10, label='节点 (Node)')
                ax.annotate('节点', xy=(0, node_y), xytext=(0.5, node_y - 0.2),
                            arrowprops=dict(facecolor='red', arrowstyle='->'), color='red')

# ==========================================
# 3. 创建画布并执行绘制
# ==========================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 7), sharey=True)
fig.suptitle('二层剪切框架结构 - 自由振动主振型图', fontsize=18, fontweight='bold', y=0.98)

# 绘制第一振型
title1 = f'第一主振型 (基频)\n$\omega_1 = {omega1:.2f}$ rad/s'
plot_mode_shape(ax1, phi1_plot, floor_levels, title1, 'tab:blue')
ax1.set_ylabel('楼层高度示意', fontsize=12)

# 绘制第二振型
title2 = f'第二主振型\n$\omega_2 = {omega2:.2f}$ rad/s'
plot_mode_shape(ax2, phi2_plot, floor_levels, title2, 'tab:orange')

ax1.legend(loc='upper left')
ax2.legend(loc='upper right')

plt.tight_layout()
plt.subplots_adjust(top=0.88) 
plt.show()