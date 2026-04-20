import numpy as np

class CSTElement:
    def __init__(self, node_indices, all_nodes, E, nu, t):
        self.node_indices = node_indices
        self.coords = all_nodes[node_indices]
        self.E = E
        self.nu = nu
        self.t = t
        self.dofs = self._compute_dofs()

    def _compute_dofs(self):
        """生成全局自由度索引"""
        indices = []
        for idx in self.node_indices:
            indices.extend([2 * idx, 2 * idx + 1])
        return indices

    def get_stiffness(self):
        """计算 Ke = B.T * D * B * t * Area"""
        x, y = self.coords[:, 0], self.coords[:, 1]
        
        # 面积 A
        area = 0.5 * abs(x[0]*(y[1]-y[2]) + x[1]*(y[2]-y[0]) + x[2]*(y[0]-y[1]))
        
        # B 矩阵 (应变-位移)
        b = np.array([y[1]-y[2], y[2]-y[0], y[0]-y[1]])
        c = np.array([x[2]-x[1], x[0]-x[2], x[1]-x[0]])
        B = np.zeros((3, 6))
        for i in range(3):
            B[0, 2*i], B[1, 2*i+1] = b[i], c[i]
            B[2, 2*i], B[2, 2*i+1] = c[i], b[i]
        B /= (2 * area)

        # D 矩阵 (平面应力)
        D = (self.E / (1 - self.nu**2)) * np.array([
            [1, self.nu, 0], [self.nu, 1, 0], [0, 0, (1-self.nu)/2]
        ])
        
        return (B.T @ D @ B) * self.t * area