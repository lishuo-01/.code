import numpy as np
from scipy import linalg

# 1. 定义矩阵/向量（Matrix/Vector definition）
M = np.array([[2, 0 ,0], [0, 1.5,0], [0, 0,1]])  # 3x3 matrix
fai = np.array([0.3018, 0.6485 , 1 ])            # 1D vector
U = np.array([ 1, 1 , 1 ])            # 1D vector



# 4. 矩阵乘法（Matrix multiplication）
mat_mul = fai @ M @ U                 # Matrix-vector multiplication
mat_mat_mul = fai @ M @ fai         # Matrix-matrix multiplication (result: identity matrix)

ans = mat_mul/mat_mat_mul
print(ans)