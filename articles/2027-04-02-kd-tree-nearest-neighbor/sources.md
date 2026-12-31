# 来源与复现

- [Jon Louis Bentley (1975), Multidimensional Binary Search Trees Used for Associative Searching, Communications of the ACM 18(9), 509–517, DOI 10.1145/361002.361007](https://doi.org/10.1145/361002.361007)：k-d树原始论文与多维搜索思想；本文独立采用中位数、循环切分轴的简单实现，未复制论文代码、文字或图片。
- [SciPy 1.17.0 cKDTree](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.spatial.cKDTree.html)：多维索引、数据划分、查询接口与高维局限；[query](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.spatial.cKDTree.query.html)：欧氏距离p=2、eps=0精确最近邻参数。SciPy用于距离交叉核对，不假定其内部也使用本文划分或并列编号规则。
- 全17图为原创实际几何/数值实验。运行 python reproduce.py，依赖SciPy 1.17.0、NumPy、Matplotlib、Pillow、Noto Sans CJK。所有点与查询坐标是程序构造的整数，Python任意精度整数欧氏距离平方作为精确比较，暴力逐点参照并列时取最小编号。访问量是本教学代码进入非空节点并计算点距离的次数，不是设备速度、硬件事件或SciPy查询访问量。随机种子、全部点集和查询轨迹保存在results.json。
