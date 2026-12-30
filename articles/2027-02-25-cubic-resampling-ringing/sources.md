# 参考资料与图片来源

- [OpenCV 4.13.0 几何变换官方文档](https://docs.opencv.org/4.13.0/da/d54/group__imgproc__transform.html) ：支持逆向定位以及最近邻、线性、三次等 interpolation 算法的用途。本文不是对 OpenCV 内部系数的复刻。
- [ImageMagick 官方重采样说明](https://usage.imagemagick.org/filter/) ：支持重采样核、负瓣及滤波选择；[放大与缩小示例](https://usage.imagemagick.org/resize/) 讨论振铃与限幅。
- Robert G. Keys, Cubic convolution interpolation for digital image processing, IEEE Transactions on Acoustics, Speech, and Signal Processing, 1981, [DOI:10.1109/TASSP.1981.1163711](https://doi.org/10.1109/TASSP.1981.1163711)。数学核采用参数a=-0.5的分段三次多项式。
- 15幅图全部为本文原创程序生成的实验图，使用人工输入数组、NumPy 和 matplotlib，未使用第三方照片或伪造实拍；该主题主要研究人工边界控制，真实照片不是推导前提。脚本与数值结果同目录。正文及自制图采用 CC BY 4.0；AI辅助撰写、计算与绘图。

- 实验横坐标2～9，步长0.01；Python 3.12.16、NumPy 2.3.5。
Matplotlib 3.10.8。
