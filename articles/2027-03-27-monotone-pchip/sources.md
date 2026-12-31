# 来源与复现

- [Fritsch, F. N. & Butland, J. (1984), A Method for Constructing Local Monotone Piecewise Cubic Interpolants, SIAM Journal on Scientific and Statistical Computing 5(2), 300–304, DOI:10.1137/0905021](https://epubs.siam.org/doi/10.1137/0905021)：原创论文，局部单调三次构造。
- [SciPy 1.17.0 PchipInterpolator](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.interpolate.PchipInterpolator.html)：官方公式、零/异号割线处理、端点单侧估计、一阶导连续、二阶导可跳变、外推。
- [SciPy 1.17.0 CubicSpline](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.interpolate.CubicSpline.html)：自然边界条件及二阶连续的分段三次样条。端点公式与截断可参见 [SciPy v1.17.0 源码 scipy/interpolate/_cubic.py](https://github.com/scipy/scipy/blob/v1.17.0/scipy/interpolate/_cubic.py) 中 PchipInterpolator._edge_case；本文自行用 Fraction 实现数学公式，不复制库实现。
- 全部17图原创，用自行构造的校准表示例（不是设备测量）及实际数值程序，运行 `python reproduce.py`，依赖SciPy 1.17.0、NumPy、Matplotlib、Pillow、Noto Sans CJK。所有确切分数、数值极值、随机种子及分类、九节点局部修改结果保存在 results.json。无外部图像。
