# 来源与计算边界

- [CGAL 2D Polygons：Polygon_2 类参考](https://doc.cgal.org/latest/Polygon/classCGAL_1_1Polygon__2.html)，[polygon_area_2](https://doc.cgal.org/Manual/latest/doc_html/cgal_manual/Polygon_ref/Function_polygon_area_2.html)，用于核对领域术语、有向面积、顺/逆时针正负与简单多边形前置条件；本文梯形推导是独立数学推导，不转载文档代码或图。
- [Apple Developer：View and Window Architecture](https://developer.apple.com/library/archive/documentation/WindowsViews/Conceptual/ViewPG_iPhoneOS/WindowsandViews/WindowsandViews.html)，UIKit 默认左上原点 y 向下。此处只讨论普通视图坐标系，不冒称所有 Core Graphics 上下文方向一致。
- 全文七张原创图由 `render.py` 运行生成，五边形坐标 (1,1),(5,1),(6,4),(3,3),(1,5)，有向面积为12，实际每格边长1，表格、梯形图与栅格化实验由同一数据绘制。蝴蝶结是独立反例 (1,1),(5,5),(1,5),(5,1)，面积方向相消，奇偶填充面积8。实际栅格实验用半开区间射线穿越方式决定中心点内外，1×1 与8×8 等距采样得到11 与11.875；不是某款软件或设备截图。Python/NumPy 2.3.5/Pillow 13.0.0，字体 Noto Sans CJK。
- 正文及原创图 CC BY 4.0，未转载第三方图片。AI 辅助研究、撰写、程序绘图，作者核验公式及来源。
