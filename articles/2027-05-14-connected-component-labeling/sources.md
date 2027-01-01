# 来源、查重和实验说明

- Azriel Rosenfeld、John L. Pfaltz (1966), [Sequential Operations in Digital Picture Processing](https://doi.org/10.1145/321356.321357), Journal of the ACM 13(4), 471–494，[作者公开论文阅读副本](https://www.cs.virginia.edu/~jlp/66.sequential.op.pdf)。支持栅格顺序访问、临时标签、等价关系表与最后一次替换标签的思想；本篇独立实现现代并查集方法，不复刻论文附图或历史算法具体实现。
- [OpenCV 4.13.0 Structural Analysis and Shape Descriptors](https://docs.opencv.org/4.13.0/d3/dc0/group__imgproc__shape.html) connectedComponentsWithStats官方接口文档，支持4/8连通、返回数量含0背景、统计及质心、不同算法编号顺序约定、输出标签类型。本文程序独立编写，不调用OpenCV接口，也不冒称其内部算法或性能测试。
- 全部20幅图为原创二值几何形状、实际标签输出、统计数据与栅格示意，没有真实人物、照片、外部数据或识别/跟踪。AI辅助研究、写作、独立程序和原创静态绘图；程序实际执行，Python/NumPy/Pillow/Matplotlib。随机种子727；3×4及4×4全二值掩膜×4/8连通，总139264组及180随机掩膜×两连通360组；BFS独立参考核验逐像素标签及实际组件统计。算法复杂度只适用于核心模型，非现实设备速度。
- 核心去重：开稿442篇，旧[并查集通用原理](../2026-10-11-union-find-connected-world/read.md)只简述图像区域应用，旧[洪水填充连通性](../2027-01-12-flood-fill-connectivity/read.md)着重种子填充与4/8连通、漏填现象。本篇聚焦全图扫描的临时标签、等价关系与第二遍归并、面积/包围盒/质心统计、标签上界、阈值实验及BFS独立逐像素对照，不重写并查集/洪水填充核心。前置仅整数网格，贯穿6×8桥形手算，读者可独立复核每个最终编号和统计。不能推出真实物体数量、语义识别或硬件性能。
