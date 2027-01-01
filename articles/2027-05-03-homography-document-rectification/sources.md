# 来源与复现

- Richard Hartley、Andrew Zisserman, [Multiple View Geometry in Computer Vision, second edition（作者网站）](https://www.robots.ox.ac.uk/~vgg/hzbook/index.html)，Cambridge University Press, 2004；[Oxford Visual Geometry Group出版介绍](https://robots.ox.ac.uk/~vgg/publications/2004/Hartley04c/)、[Andrew Zisserman作者课程资料《Multiple View Geometry》](https://robots.ox.ac.uk/~az/tutorials/tutoriala.pdf)。支持射影平面、齐次坐标、平面单应矩阵、四点对应及归一化几何估计背景；未复用任何讲义或图书图片、代码或示例。
- OpenCV 4.13.0官方 [Geometric Image Transformations](https://docs.opencv.org/4.13.0/da/d54/group__imgproc__transform.html) 与[Geometric Transformations of Images 3.4.19](https://docs.opencv.org/3.4.19/da/d6e/tutorial_py_geometric_transformations.html)支持getPerspectiveTransform四对点、warpPerspective坐标/反向采样、插值/边界概念。本文自写NumPy与Fraction教学实现，未运行或复用OpenCV代码，无逐像素等价或相机标定承诺。
- 20幅原创图与程序实算数据（自绘测试页、明确人工透视/非单应模拟、手算/几何教学图）。无第三方照片，无真实手机拍摄、相机参数或实际曲面模拟声明。Python3.12.16、NumPy/Pillow/Matplotlib/Noto Sans CJK；图像量化、角点扰动、精确有理数矩阵及独立插值验证固定种子715，结果见results.json。AI辅助研究、撰写与绘图。
- 开稿431篇catalog查重：已有逆向图像重采样、齐次裁剪、透视正确插值、透视深度等。本文核心是平面单应由四对点确定、八未知量完全手算及文档四点反向采样，而非重复一般逆warp或图形渲染的透视除法。读者前置为二维坐标与线性方程，读后可手算四点H并复现；不扩展到文档检测、内容识别、跟踪、真实相机标定或生产级文档扫描性能。
