# 来源和复现

- [G. H. Meisters, Polygons Have Ears, American Mathematical Monthly 82 (1975), 648–651](https://digitalcommons.unl.edu/mathfacpub/54/)；[原出版页面](https://www.tandfonline.com/doi/abs/10.1080/00029890.1975.11993898)。原始两耳定理及三角剖分的几何依据。
- [David Eberly, Triangulation by Ear Clipping, Geometric Tools](https://www.geometrictools.com/Documentation/TriangulationByEarClipping.pdf)，第2节：简单多边形的n−2个三角形、凸角及候选三角包含测试、维护局部邻接使复杂度O(n²)。
- [Khronos OpenGL Wiki: Primitive](https://wikis.khronos.org/opengl/Primitive)：三角形及三角扇图元的顶点组合意义；本文仅为软件几何演示，不声称用GPU实际绘制。
- 图片全部为自编程序生成的原创计算几何示意和数据结果，未转载源文档图形。运行 `python reproduce.py`，依赖NumPy、Pillow、Matplotlib、Noto Sans CJK；几何判断和面积运算采用Python整数和Fraction有理数，不采用浮点几何容差。精确裁剪交集与射线奇偶采样为独立核查方法。随机数据限定八方向整数半径，筛除共线候选，不是所有多边形的穷尽。results.json包含详细逐轮轨迹与随机数据。
