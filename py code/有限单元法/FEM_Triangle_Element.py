import numpy as np
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# 全局显示设置：对接开发包控制台输出规范
# ---------------------------------------------------------
np.set_printoptions(precision=2, suppress=True, linewidth=150)

# ====================== 1. 物理场与几何定义 ======================
# 参考 IElement.h 接口需求，定义材料本构参数
E = 1           # 弹性模量 (Pa): 模拟弹性模量较低的情况，易产生大位移
nu = 0          # 泊松比: 设置为 0 表示不考虑横向效应
t = 1.0         # 单元厚度 (m): 用于平面应力问题的 Ke 积分

# 节点坐标矩阵 (Coordinates Matrix): 定义结构初始拓扑形状
nodes = np.array([[0, 2],   # Node 0
                  [0, 1],   # Node 1
                  [1, 1],   # Node 2
                  [0, 0],   # Node 3
                  [1, 0],   # Node 4
                  [2, 0]],  # Node 5
                  dtype=np.float64)

# 单元连接关系 (Connectivity/Topology): 定义 CST 三角形单元的节点构成
elements = np.array([[0, 1, 2],
                     [1, 3, 4],
                     [1, 2, 4],
                     [2, 4, 5]]) 

# ====================== 2. 单元刚度算子 (Element Kernel) ======================

def get_cst_element(coords):
    """
    计算 Constant Strain Triangle (CST) 单元的刚度矩阵 Ke。
    逻辑参考教学模板：Q4PlaneElement_Tutorial.cpp。
    """
    x = coords[:, 0]
    y = coords[:, 1]

    # 计算行列式面积 (Jacobian Area): 积分的基础
    area = 0.5 * abs(x[0]*(y[1]-y[2]) + x[1]*(y[2]-y[0]) + x[2]*(y[0]-y[1]))
    
    if area < 1e-12:
        raise ValueError("单元面积趋近于 0，请检查节点坐标是否共线！")

    # --- Step 1: 构造 B 矩阵 (Strain-Displacement Matrix) ---
    # {epsilon} = [B]{u}, 对于 CST 单元，B 是常数矩阵
    b = np.array([y[1]-y[2], y[2]-y[0], y[0]-y[1]])
    c = np.array([x[2]-x[1], x[0]-x[2], x[1]-x[0]])
    
    B = np.zeros((3, 6)) 
    for i in range(3):
        B[0, 2*i]   = b[i]     # ex
        B[1, 2*i+1] = c[i]     # ey
        B[2, 2*i]   = c[i]     # gxy
        B[2, 2*i+1] = b[i]     # gxy
    B /= (2 * area)

    # --- Step 2: 构造 D 矩阵 (Material Constitutive Matrix) ---
    # 基于平面应力 (Plane Stress) 假设
    D = (E / (1 - nu**2)) * np.array([
        [1,  nu, 0],
        [nu, 1,  0],
        [0,  0,  (1-nu)/2]
    ])
    
    # --- Step 3: 数值积分 Ke = B.T * D * B * t * Area ---
    Ke = (B.T @ D @ B) * t * area
    return Ke

# ====================== 3. 全局组装 (Global Assembly) ======================

num_nodes = nodes.shape[0]
num_dofs = 2 * num_nodes
K_global = np.zeros((num_dofs, num_dofs))

for elem in elements:
    # 提取当前单元的 Ke
    Ke = get_cst_element(nodes[elem])

    # 确定自由度映射 (DOF Mapping): 将局部 (0-5) 映射到全局索引
    dofs = []
    for node_idx in elem:
        dofs.extend([2*node_idx, 2*node_idx + 1])
    
    # 刚度叠加 (Stiffness Scattering)
    for i in range(6):
        for j in range(6):
            K_global[dofs[i], dofs[j]] += Ke[i, j]

# ====================== 4. 荷载与边界条件 (BCs) ======================

# 荷载向量 F (Load Vector)
F = np.zeros(num_dofs)
F[1] = -1e5  # 在节点 0 的 y 方向 (DOF 1) 施加垂直向下的力

# 约束处理 (Dirichlet Boundary Conditions): 消除刚体位移
# 索引计算逻辑: Node_i * 2 (x), Node_i * 2 + 1 (y)
fixed_dofs = [0, 2, 6, 7, 9, 11] 
free_dofs = np.setdiff1d(np.arange(num_dofs), fixed_dofs)

# ====================== 5. 方程求解 (System Solving) ======================

K_ff = K_global[np.ix_(free_dofs, free_dofs)]
F_f = F[free_dofs]


# --- 在这里添加打印语句 ---
# 使用 :.2f 强制显示为 10 进制小数，保留两位
print(f"当前矩阵的 10 进制条件数为: {np.linalg.cond(K_ff):.2f}")
# -----------------------


# 鲁棒性检查: 对齐 test_element_quick 的成功标准
cond_num = np.linalg.cond(K_ff)
if cond_num > 1/np.spacing(1):
    print(f"警告：矩阵条件数过大 ({cond_num:.2e})，系统可能奇异！")
    U_f, _, _, _ = np.linalg.lstsq(K_ff, F_f, rcond=None)
else:
    U_f = np.linalg.solve(K_ff, F_f)

# 还原全场位移向量 U
U = np.zeros(num_dofs)
U[free_dofs] = U_f

# ====================== 6. 结果后处理与可视化 (Post-processing) ======================
print("="*45)
print("有限元计算结果 (位移 U)")
print("-"*45)
for i in range(num_nodes):
    # 使用 .6e 科学计数法确保小位移精度
    print(f"节点 {i}: ux = {U[2*i]:.6e} m, uy = {U[2*i+1]:.6e} m")
print("="*45)

# 自动计算可视化缩放系数 (Auto-Scaling Factor)
model_size = np.max(nodes.max(axis=0) - nodes.min(axis=0))
max_disp = np.max(np.abs(U))
factor = (model_size * 0.15) / max_disp if max_disp > 0 else 1.0

print(f"可视化缩放系数: {factor:.2e}")

plt.figure(figsize=(8, 6))
# 原始网格 (网格参考线)
plt.triplot(nodes[:, 0], nodes[:, 1], elements, 'go--', alpha=0.3, label='Original')
# 变形后网格 (物理结果)
plt.triplot(nodes[:, 0] + U[0::2]*factor, nodes[:, 1] + U[1::2]*factor, elements, 'rs-', label=f'Deformed (Scale: {factor:.1e})')

plt.gca().set_aspect('equal') # 保证几何形状不发生长宽比扭曲
plt.legend()
plt.title("CST Element Deformation Visualization")
plt.grid(True, linestyle=':', alpha=0.5)
plt.show()