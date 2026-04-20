import numpy as np
import matplotlib.pyplot as plt

class FEASolver:
    def __init__(self, nodes, elements_connect, E, nu, t):
        from elements import CSTElement
        self.nodes = nodes
        self.elements_connect = elements_connect # 保存拓扑用于绘图
        self.num_dofs = 2 * len(nodes)
        self.elements = [CSTElement(el, nodes, E, nu, t) for el in elements_connect]
        self.K_global = np.zeros((self.num_dofs, self.num_dofs))
        self.F_global = np.zeros(self.num_dofs)
        self.U_global = np.zeros(self.num_dofs)

    def assemble(self):
        for el in self.elements:
            self.K_global[np.ix_(el.dofs, el.dofs)] += el.get_stiffness()

    def solve(self, fixed_dofs):
        free_dofs = np.setdiff1d(np.arange(self.num_dofs), fixed_dofs)
        K_ff = self.K_global[np.ix_(free_dofs, free_dofs)]
        F_f = self.F_global[free_dofs]
        print(f"当前矩阵的 10 进制条件数为: {np.linalg.cond(K_ff):.2f}")
        self.U_global[free_dofs] = np.linalg.solve(K_ff, F_f)
        return self.U_global

    def visualize(self):
        """还原可视化逻辑"""
        plt.figure(figsize=(8, 6))
        # 1. 计算缩放系数 (让变形可见)
        model_size = np.max(self.nodes.max(axis=0) - self.nodes.min(axis=0))
        max_disp = np.max(np.abs(self.U_global))
        factor = (model_size * 0.2) / max_disp if max_disp > 0 else 1.0
        print(f"可视化缩放系数: {factor:.2e}")

        # 2. 变形后的坐标
        nodes_def = self.nodes + self.U_global.reshape(-1, 2) * factor

        # 3. 绘图
        plt.triplot(self.nodes[:, 0], self.nodes[:, 1], self.elements_connect, 'go--', alpha=0.3, label='Original')
        plt.triplot(nodes_def[:, 0], nodes_def[:, 1], self.elements_connect, 'rs-', label=f'Deformed (Scale: {factor:.1e})')
        
        plt.gca().set_aspect('equal')
        plt.legend()
        plt.title("CST Element Visualization (OOP Version)")
        plt.grid(True, linestyle=':', alpha=0.5)
        plt.show()