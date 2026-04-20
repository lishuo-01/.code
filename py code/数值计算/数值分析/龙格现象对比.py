import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import lagrange

# 设置中文支持
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

def runge(x):
    return 1 / (1 + 25 * x**2)

# 准备绘图数据
x_fine = np.linspace(-1, 1, 1000)
y_true = runge(x_fine)
n_values = [6, 10, 14, 18] # 不同的阶数对比

fig, axes = plt.subplots(2, 2, figsize=(15, 10))
axes = axes.flatten()

for i, n in enumerate(n_values):
    ax = axes[i]
    
    # 1. 等距节点插值
    x_equi = np.linspace(-1, 1, n + 1)
    y_equi = runge(x_equi)
    poly_equi = lagrange(x_equi, y_equi)
    
    # 2. 切比雪夫节点插值
    # 公式：x_i = cos((2i+1)/(2n+2) * pi)
    k = np.arange(n + 1)
    x_cheb = np.cos((2 * k + 1) * np.pi / (2 * (n + 1)))
    y_cheb = runge(x_cheb)
    poly_cheb = lagrange(x_cheb, y_cheb)
    
    # 绘图
    ax.plot(x_fine, y_true, 'k--', label='真值', alpha=0.5)
    ax.plot(x_fine, poly_equi(x_fine), 'r-', label=f'等距插值 (n={n})')
    ax.plot(x_fine, poly_cheb(x_fine), 'g-', label=f'切比雪夫 (n={n})', lw=2)
    ax.scatter(x_equi, y_equi, color='red', s=15)
    
    # 细节修饰
    ax.set_ylim(-0.5, 1.5) # 固定显示范围，否则震荡会把坐标轴撑爆
    ax.set_title(f"多项式阶数 n = {n}", fontsize=12)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right', fontsize=9)

plt.suptitle("龙格现象深度对比：阶数越高，等距插值越‘崩’", fontsize=16)
plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.show()