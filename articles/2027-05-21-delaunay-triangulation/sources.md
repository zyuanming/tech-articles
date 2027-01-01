# 出处、实验与图片范围

- [ETH Zürich, Geometry: C&A 2024, Chapter 6: Delaunay Triangulations](https://ti.inf.ethz.ch/ew/courses/Geo24/lecture/gca24-6.pdf)，点集剖分定义、空圆性质、凸四边形翻边、Lawson 算法与角度最优性定理、Voronoi 对偶及重心插值。本文用独立构造的四点与 23 点集，不复用讲义图或正文。
- [CGAL 2D Triangulations User Manual](https://doc.cgal.org/latest/Triangulation_2/index.html) 支持普通及约束剖分定义、空圆、局部操作与退化输入的相关实现讨论。下文 L 形内部网格为手工构造示意，不声称运行了 CGAL 或约束 Delaunay 求解器。
- Jonathan Richard Shewchuk, [Adaptive Precision Floating-Point Arithmetic and Fast Robust Predicates for Computational Geometry](https://www.cs.cmu.edu/~quake/robust.html)，原作者论文与说明页，支持方向判定、圆内判定的浮点误差及自适应精确谓词。本文实现为 Python 整数模型，未复制其实现。
- [SciPy 1.17.0 spatial.Delaunay](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.spatial.Delaunay.html) 及 [Qhull FAQ](https://www.qhull.org/html/qh-faq.htm) 支持顶点索引、重心坐标变换和 QJ 输入扰动等工具说明。本文实际运行 NumPy 2.3.5、SciPy 1.17.0，使用自写精确整数判定、翻边、独立圆心整数交叉乘法穷举与 SciPy 三路比对，并未将教学算法当作 Qhull 内部实现。
- 18 幅图均为原创几何示意或实跑数值模型，并非真实地形测量、产品截图或外来源图片；图 1 的散点与高度函数固定，实际在最终网格上进行分片线性插值，图 17 上部为普通 SciPy Delaunay 结果、下部为手工合法区域网，图 16 下部特意把纵坐标放大 20 倍以可视化极细三角形（已经标注）。图像尺寸与最小字号记录在 figure-metadata.json。完整输入、种子、网格与实验数字由 reproduce.py 实际运行后保存在 results.json 中。AI 辅助研究、写作和程序绘图；算法与对照实际运行。
- 开稿时核对 449 篇 catalog：旧稿 2026-10-11-voronoi-nearest-neighbor 是最近邻区域，不是点网翻边；2026-10-14-robust-orientation-sign 讨论方向符号的数值健壮性；2027-03-28-ear-clipping 是有序凹多边形内部剖分。未见固定点集空圆、incircle 翻边与全局最小角的独立主题。读者能从坐标、点积/叉积、垂直平分线出发完成一次明确的空圆判定和局部合法翻边。本文不声称有普适最小角下界，不估计真实地形误差，也未测硬件速度。

