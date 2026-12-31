# 来源与复现

- [SciPy 1.17.0 csr_array](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.sparse.csr_array.html)：官方描述CSR三数组、shape、行切片、nnz、规范格式及方法。
- [SciPy 1.17.0 Sparse Arrays tutorial](https://docs.scipy.org/doc/scipy-1.17.0/tutorial/sparse.html)：稀疏结构隐式0与显式0、格式选择、规范表示及高效操作。
- [SciPy 1.17.0 coo_matrix](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.sparse.coo_matrix.html)：坐标表示、COO转CSR时重复坐标求和。
- 全部18图原创程序计算、教学图，无外部图像。运行 python reproduce.py，依赖SciPy1.17.0、NumPy、Matplotlib、Pillow、Noto Sans CJK。所有矩阵由程序构造，数值用float64、索引int32，固定种子随机小整数运算在准确范围内，与独立整数点积、SciPy重建和乘法核对。内存计数仅原始数组缓冲区字节，CSR由实际nbytes取得，扫参矩阵无重复坐标和显式零，存储项数等于非零数；dense/COO按指定元素宽度计算，不代表全部对象内存或性能。无设备测量。
