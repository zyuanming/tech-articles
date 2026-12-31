# 来源与复现

- [SciPy 1.17.0 butter 官方文档](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.signal.butter.html)：Butterworth 归一化截止点及通带特性、TF系数展开的数值敏感性、高阶和窄带设计的精度风险，以及建议SOS。
- [SciPy 1.17.0 sosfilt 官方文档](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.signal.sosfilt.html)：SOS系数矩阵约定、零初始状态、转置直接II型串联系统和精度考虑。
- [SciPy 1.17.0 lfilter 官方文档](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.signal.lfilter.html)：转置直接II型以及分子分母差分方程。
- 原创实验：运行 `python reproduce.py`，依赖SciPy 1.17.0、NumPy、Matplotlib、Pillow、Noto Sans CJK，具体版本记录在results.json。所有17图由该程序原创计算或绘制，不转载官方示例的代码或图；无其他外部图像、音乐或音频。
- 程序由零极点增益设计独立构造展开与SOS，float32系数为精确可表示的二进制数；Decimal.from_float精确导入这些系数并用90位有效十进制运算，在每个分段直接差分方程递推以做独立算术对照。图中绝对值对数显示下限1e-16，实际值保留在JSON。根为NumPy求根的数值近似，不是符号精确值。
