# 来源与实验范围

- Ramer, Urs (1972). An iterative procedure for the polygonal approximation of plane curves. Computer Graphics and Image Processing, 1(3), 244–256. DOI：<https://doi.org/10.1016/S0146-664X(72)80017-0>；[原始论文页面](https://www.sciencedirect.com/science/article/pii/S0146664X72800170)。论文指出目标是少量顶点而非必然最少；本文未复刻原始实现。
- Douglas, David H.; Peucker, Thomas K. (1973). Algorithms for the Reduction of the Number of Points Required to Represent a Digitized Line or its Caricature. Cartographica, 10(2), 112–122. 原论文 DOI：<https://doi.org/10.3138/FM57-6770-U75U-7727>。支持1973年发表与数字线条简化的历史背景。本篇采用自己的点到有限线段距离版本，未引用原文图像，不声称原论文全部实现细节与此完全一致。
- PostGIS ST_Simplify：<https://postgis.net/docs/ST_Simplify.html>；ST_SimplifyPreserveTopology：<https://postgis.net/docs/ST_SimplifyPreserveTopology.html>。官方接口文档用于一般简化不保证拓扑、保拓扑方法另有约束的说明。本篇未运行PostGIS。
- 所有18图由本篇原创代码直接计算或绘制（结构图、合成坐标）；没有真实GPS、地图或第三方照片。作者以AI辅助写作、程序、图表和校验；实际运行程序获得数据。图像及正文原创许可遵循仓库 LICENSE-CONTENT，不复制引用来源图表。
- 复现环境 Python 3.12.16、NumPy 2.3.5、Matplotlib 3.10.8、Pillow、Noto Sans CJK Regular。运行 `python reproduce.py`。默认用float64有限坐标；容差比较为浮点运算。随机种子381，300组；每个接受区间的原折线边均采11个位置，允许1e-10浮点余量。最大局部距离为原顶点到对应简化弦的最大距离，连续折线的上界来自凸性；不保证时间参数误差、最短线路、拓扑或全局最少顶点。
- 核心去重：当前408篇目录，旧文QEM聚焦三维三角网格简化，Bezier是连续曲线构造，未覆盖二维开折线的容差简化、线段投影、递归分割与误差胶囊。检索完整旧正文仅出现姓名 Douglas McIlroy 的无关命中。
