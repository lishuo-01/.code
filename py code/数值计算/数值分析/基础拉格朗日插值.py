import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import lagrange

# 设置中文字体（根据系统环境可能需要调整，这里使用常用设置）
plt.rcParams['font.sans-serif'] = ['SimHei'] 
plt.rcParams['axes.unicode_minus'] = False

def plot_interpolation():
    # --- 1. 基础拉格朗日插值演示 ---
    x_points = np.array([1, 2, 3, 5])
    y_points = np.array([2, 3, 5, 4])
    
    # 计算拉格朗日多项式
    poly = lagrange(x_points, y_points)
    
    # 生成平滑的曲线点
    x_fine = np.linspace(1, 5, 100)
    y_fine = poly(x_fine)
    
    plt.figure(figsize=(12, 5))
    
    plt.subplot(1, 2, 1)
    plt.plot(x_points, y_points, 'ro', label='已知数据点')
    plt.plot(x_fine, y_fine, 'b-', label='拉格朗日插值曲线')
    plt.title("基础拉格朗日插值")
    plt.legend()
    plt.grid(True)

    # --- 2. 龙格现象演示 (Runge Phenomenon) ---
    # 使用著名的 Runge 函数: f(x) = 1 / (1 + 25x^2)
    def runge_func(x):
        return 1 / (1 + 25 * x**2)

    x_runge = np.linspace(-1, 1, 10) # 11个等距点
    y_runge = runge_func(x_runge)
    
    poly_runge = lagrange(x_runge, y_runge)
    
    x_val = np.linspace(-1, 1, 200)
    plt.subplot(1, 2, 2)
    plt.plot(x_val, runge_func(x_val), 'g--', label='真实函数 (Runge)')
    plt.plot(x_runge, y_runge, 'ro', label='插值节点')
    plt.plot(x_val, poly_runge(x_val), 'b-', label='10次插值多项式')
    plt.ylim(-0.2, 1.2) # 限制y轴范围以便观察边缘震荡
    plt.title("高次插值的风险：龙格现象")
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    plot_interpolation()