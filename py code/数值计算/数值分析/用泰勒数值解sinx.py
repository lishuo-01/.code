import math

from numpy import angle

def my_sin(x, n):
    """
    使用泰勒级数计算 sin(x) 的近似值
    x: 输入的弧度 (例如 math.pi / 6 表示 30度)
    n: 计算的项数，项数越多越精确
    """
    result = 0
    for i in range(n):
        # 1. 计算符号：第一项 i=0 为正，第二项 i=1 为负...
        sign = (-1) ** i
        
        # 2. 计算幂次和阶乘的下标：1, 3, 5, 7... 即 2*i + 1
        power = 2 * i + 1
        
        # 3. 计算这一项的值：符号 * (x的幂 / 阶乘)
        term = sign * (x ** power) / math.factorial(power)
        
        # 4. 累加到结果中
        result += term
        
    return result
    """
    使用泰勒级数计算 cos(x) 的近似值
    x: 输入的弧度 (例如 math.pi / 6 表示 30度)
    n: 计算的项数，项数越多越精确
    """
    result = 0
    for i in range(n):
        # 1. 计算符号：第一项 i=0 为正，第二项 i=1 为负...
        sign = (-1) ** i

        # 2. 计算幂次和阶乘的下标：0, 2, 4, 6... 即 2*i
        power = 2 * i 
        
        # 3. 计算这一项的值：符号 * (x的幂 / 阶乘)
        term = sign * (x ** power) / math.factorial(power)
        
        # 4. 累加到结果中
        result += term
        
    return result

# --- 测试一下 ---
angle_sin = math.pi /6  # 30度
print(f"--- 弧度为 {angle_sin:.4f} (30°) 的计算结果 ---")

# 尝试不同的项数 n，看看精度变化
for n_terms in [1, 2, 3, 5]:
    approx = my_sin(angle_sin, n_terms)
    true_val = math.sin(angle_sin)
    error = abs(approx - true_val)
    print(f"项数 n={n_terms}: 近似值={approx:.8f}, 误差={error:.8e}")