# 来源、查重与复现说明

- T. Y. Zhang and C. Y. Suen (1984), [A fast parallel algorithm for thinning digital patterns](https://doi.org/10.1145/357994.358023), Communications of the ACM, 27(3), 236–239. [该论文在维也纳大学课程网站的公开阅读副本](https://teaching.vda.univie.ac.at/ipa/18w/Lab3/Zhan-Suen_algorithm.pdf)。支持中心及八邻居顺序、两子轮B/A与三邻居乘积条件、同步删除思想。本文独立绘图和代码，未复制原论文图或正文。
- [scikit-image skeletonize official documentation](https://scikit-image.org/docs/stable/api/skimage.morphology.html#skimage.morphology.skeletonize), [Skeletonize example](https://scikit-image.org/docs/stable/auto_examples/edges/plot_skeleton.html)，支持软件接口中的Zhang二维算法、二值形状细化及查找表实现描述；本文不调用该接口，不能由这些资料推出逐像素一致或所有实现均有同样的极小图案反例。
- 20图全部是原创二值人工形状、像素示意或实际程序输出，没有真实个人笔迹、照片、外部图像、识别或追踪，未复用第三方图。A与L仅为程序用数学线段构造的符号状示意，非字体或扫描样本; AI辅助研究、写作、程序与原创静态图，实际程序执行。
- Python/NumPy/Pillow/Matplotlib，前景8连通与背景4连通，图外零边界；独立逐像素参考实现、512种中心/子轮、512张3×3图像、210随机阵列（种子531）及7种人工几何形状轮次逐步验证。真实记录2×2全部删除等限制，非完美拓扑保证或真实应用精度。
- 核心去重：开稿437篇已有二值形态学、距离变换与相关边缘检测，讨论形状结构或距离量，本文聚焦Zhang–Suen局部删除规则、两阶段更新及极小结构反例。前置仅二值网格、邻接和整数加法；贯穿3×3邻域及人工粗笔画迭代。读者可独立复算删除并核验连接与孔洞。不能推出精确几何中轴、去噪、字符/个人识别或真实软件性能。
