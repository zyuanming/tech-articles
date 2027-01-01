# 来源与复现

- Wolfgang Boehm (1980), [Inserting new knots into B-spline curves](https://www.sciencedirect.com/science/article/abs/pii/0010448580901542), Computer-Aided Design 12(4), 199–201, DOI 10.1016/0010-4485(80)90154-2。原始书目及摘要支持节点细化与de Boor相关算法；不复制受保护论文图或文字。
- Carl de Boor, [CS 514 lecture 8apr02](https://pages.cs.wisc.edu/~deboor/514/8apr.pdf)，直接讲解B样条系数在节点细化时的凸组合关系、保持同一个函数与控制多边形解释；[CS 514 lecture 5apr02](https://pages.cs.wisc.edu/~deboor/514/5apr.pdf)，B样条递推、半开底层区间和单位分解；[CS 887 notes](https://pages.cs.wisc.edu/~deboor/887/notes.pdf)包含节点细化和基函数关系。部分资料按order而非degree标号，本文p为degree、order=p+1，所有索引独立按零基定义。未复用讲义插图。
- SciPy官方 [BSpline](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.BSpline.html) 给出基函数递推、有效范围、节点与系数数量及分母0条件；[BSpline.insert_knot](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.BSpline.insert_knot.html)说明节点插入及Boehm来源。程序实际运行SciPy 1.17.0作浮点交叉验证，并使用自写Fraction de Boor和直接递推基函数独立精确检查。本文限定非周期、夹持端点、次数1至4随机试验、内部重数≤p；不声称与库全部输入/外推等价。
- 20幅原创几何图，Matplotlib/Pillow/Noto Sans CJK；主例各层权重、手算系数、1到4次非均匀与重复节点60组独立精确证书、SciPy数值对照、Bezier分段及升次数实例实跑，固定种子1827，结果见results.json。AI辅助研究、写作及绘图。无第三方曲线编辑器素材或截图。
- 开稿425篇catalog去重：已有Bezier从插值、Catmull–Rom插值、Catmull–Clark细分、自然三次插值类及图像三次重采样，均不以B样条基细化恒等式和保持原形的节点插入为核心。本文前置为线性插值，贯穿四控制点二次样条，可手算de Boor、新系数与重复节点并运行非均匀检验；不扩展到NURBS有理权重、全套CAD实现或硬件性能。
