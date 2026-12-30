# 来源与配图说明

1. Scott Le Grand, NVIDIA, *GPU Gems 3*, Chapter 32, “Broad-Phase Collision Detection with CUDA”. [官方原章](https://developer.nvidia.com/gpugems/gpugems3/part-v-physics-simulation/chapter-32-broad-phase-collision-detection-cuda)。广相位与窄相位、空间细分、保守包围盒筛选及最坏情况。原章并行算法附有尺寸限制和其他约定；本文自行构建可跨任意格数的二维串行逻辑模型，不声称复现CUDA或其性能。
2. Matthias Teschner 等，*Optimized Spatial Hashing for Collision Detection of Deformable Objects* (Vision, Modeling, and Visualization 2003)。[作者公开论文](https://matthias-research.github.io/pages/publications/tetraederCollision.pdf)。空间网格、有限哈希表索引冲突、格尺寸及对象近邻筛选的工程背景。本文不使用该论文的图片、代码、具体实验结果。

全部18张配图 `assets/01.png` 至 `assets/18.png` 为本篇原创几何和真实数值实验图，由 `experiment.py` 生成；不是游戏截图、商业引擎实际性能测量或GPU并行实测。地图、圆盘、随机种子和玩具哈希例均独立构造。`figure-metadata.json` 记录每图尺寸及不同的解释职责。算法明确使用闭圆盘相交定义；按半开格坐标归属登记闭AABB所覆盖全部格，包括最大边界；去重后用 `math.hypot` 逐对判定，另以整数平方距离穷尽全对作为独立oracle。`results.json` 保存实际200物体输入、分散及聚集场景、网格尺寸试验及40×4组核验记录。候选数、登记条目与生成次数均为实际计数，非执行时间或内存字节数。生成需要Python、NumPy、Matplotlib、Pillow与Noto Sans CJK字体。

原创文字及图按仓库正文许可 CC BY 4.0；外部文献仅供链接阅读，保留权利人原许可。
