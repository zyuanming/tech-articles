# 资料、实际实验及素材许可
- [SciPy 二值传播官方文档](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.binary_propagation.html)：允许区域 mask 内迭代传播，邻域结构改变跨对角连通关系。
- [SciPy 邻域结构文档](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.generate_binary_structure.html)：二维 connectivity=1 对应十字 4 邻域，2 对应完整 3×3 的 8 邻域；中心点不是新邻居。
- experiment.py 使用 Python deque 实现 BFS，所有 case 与 SciPy 对应 mask 和结构元素的二值传播逐像素比对。实际运行版本 SciPy 1.17.0、NumPy 2.3.5，准确版本见 measurements.json。输入为人工构造的 31×31 灰度菱形与一行 11 像素；种子坐标、容差、每一格灰度与访问距离均可读。未声称复现任何商业编辑器或实际照片上的抗锯齿。
- results、waves、account、thick、gap、tolerance：从实验实际数组与访问距离生成的像素图/可视化，最近邻放大，颜色用于显示填充或分类；neighbors、corner 是邻域概念图与真实原图 2×2 局部。
- 原创文章、示意及像素素材按本库 CC BY 4.0；不复用第三方图片。Noto CJK 字体只用于图中文字。AI 辅助研究整理、撰写、程序实验与绘图。
