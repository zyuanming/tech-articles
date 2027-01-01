# 来源与实验范围

- [Harris, C. & Stephens, M. (1988), A Combined Corner and Edge Detector](https://www.bmva.org/bmvc/1988/avc-88-023.html)，DOI 10.5244/C.2.23，[论文](https://bmva-archive.org.uk/bmvc/1988/avc-88-023.pdf)。本文独立推导及作图，未使用原论文图。
- [OpenCV 4.12 Harris Corner Detection](https://docs.opencv.org/4.12.0/dc/d0d/tutorial_py_features_harris.html)支持SSD、局部梯度矩阵、特征值、Harris响应及亚像素定位；未复用其附图。
- [SciPy correlate](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.correlate.html)、[gaussian_filter](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.gaussian_filter.html)、[maximum_filter](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.maximum_filter.html)为实际算法实现参照。
- 真实照片：United States Coast Guard, [USCGJones Point 2.jpg](https://commons.wikimedia.org/w/index.php?title=File:USCGJones_Point_2.jpg&oldid=1318388919)，档案日期1961-10-09，修复前Jones Point灯塔，美国弗吉尼亚州Alexandria。美国联邦政府作品，[PD-USGov-USCG](https://commons.wikimedia.org/wiki/Template:PD-USGov-USCG)，公有领域。原件 [JPEG](https://upload.wikimedia.org/wikipedia/commons/2/29/USCGJones_Point_2.jpg) 801×617，SHA1 c7392271a3d198a7fbf5f428ac310adb322b1a93，沿用本库[原件](../2027-03-09-sobel-scharr/originals/photos/jones-point.jpg)并在程序中实际核验字节。图1、13、14、15为原照片上的算法处理、局部裁图和标记，原照未改。图1上部为原照显示；其他分析结果并非原史料图片。
- 其他图为原创教学示意或数值结果。本文没有宣称照片上真实角点精度、特征追踪成功率或GPU/硬件性能。人工窗口与特征值模型、随机噪声实验明确为人工构造。AI辅助研究、撰写和绘图，程序实际运行。
- 查重：开稿时418篇catalog中有Sobel/Scharr、图像匹配的傅里叶平移、网格尖角等主题，未见Harris角点矩阵、局部窗口方向代价及响应局部峰的独立专题。
