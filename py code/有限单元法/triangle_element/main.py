import json
import numpy as np
from solver import FEASolver

# 请确保这里的路径与你电脑上的实际路径一致
JSON_path = r'F:\pycharm2025\.code\py code\有限单元法\triangle_element\20ELEMENT.json'

def run_simulation(config_path):
    # ====================== 1. 加载 JSON 接口数据 ======================
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)

    # 提取材料与几何参数
    mat = config['material']
    geo = config['geometry']
    bc  = config['boundary_conditions']

    nodes = np.array(geo['nodes'], dtype=np.float64)
    elements_connect = np.array(geo['elements'], dtype=np.int32)

    # ====================== 2. 初始化求解器 ======================
    # 利用解构赋值传入参数
    solver = FEASolver(
        nodes, 
        elements_connect, 
        E=mat['E'], 
        nu=mat['nu'], 
        t=mat['t']
    )

    # ====================== 3. 组装与施加载荷 ======================
    solver.assemble()

    # 从 JSON 循环读取载荷定义（修复了全局自由度索引与力被覆盖的 Bug）
    for load in bc['loads']:
        # 二维模型中，全局自由度索引 = 2 * 节点ID + 局部DOF(0为x, 1为y)
        global_dof_index = 2 * load['node'] + load['dof']
        # 必须使用 +=，防止同一个节点有多个力时被互相覆盖
        solver.F_global[global_dof_index] += load['value']

    # ====================== 4. 执行求解 ======================
    # 传入需要固定的自由度列表
    U = solver.solve(bc['fixed_dofs'])

    # ====================== 5. 结果展示 ======================
    print(f"数据源: {config_path}")
    print("=" * 45)
    print(f"{'节点ID':<8} | {'ux (m)':<15} | {'uy (m)':<15}")
    print("-" * 45)
    for i in range(len(nodes)):
        # 提取每个节点的 x 和 y 方向位移
        print(f"{i:<8} | {U[2*i]:>15.6e} | {U[2*i+1]:>15.6e}")
    print("=" * 45)

    # 如果你的 solver 中有可视化代码，这行会画出变形图
    if hasattr(solver, 'visualize'):
        solver.visualize()

if __name__ == "__main__":
    run_simulation(JSON_path)