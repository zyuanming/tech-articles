# 来源与复算

## 查重与范围
开写时完整 catalog 379 篇，旧稿有高斯模糊、中值滤波、积分图、插值振铃、自动微分和梯度优化，但未发现 Sobel/Scharr 滤波、带符号图像梯度方向及旋转响应。本文面向初学者，主线从真实历史照片、灰度变化、3×3手算到方向性/噪声/边界，并区分边缘检测与分割。读者可复算梯度、按方向/强度解释图片以及相同归一化下的核比较。本文不提供真实语义分割准确率、任意频率/相位下Scharr优越证明、感光照度或GPU性能。

## 一手/官方资料
- [OpenCV 4.10 Sobel Derivatives](https://docs.opencv.org/4.10.0/d2/d2c/tutorial_sobel_derivatives.html)：一阶导数近似、Sobel x/y系数及3×3 Scharr更准确的近似建议。本文使用自编 CPU 互相关并明确除8、32，不使用OpenCV实际函数，不复制教程图片。
- [OpenCV Image Gradients](https://docs.opencv.org/3.4.11/d5/d0f/tutorial_py_gradients.html)：带符号梯度的输出数据类型与相反极性处理。
- [SciPy ndimage.correlate](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.correlate.html)：互相关、边界方式及独立参照实现；[SciPy ndimage.gaussian_filter](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.gaussian_filter.html)：预平滑及标准差。

## 真实照片
originals/photos/jones-point.jpg：United States Coast Guard, [USCGJones Point 2.jpg](https://commons.wikimedia.org/w/index.php?title=File:USCGJones_Point_2.jpg&oldid=1318388919)，档案记录日期1961-10-09，修复前的Jones Point灯塔，Alexandria, Virginia。美国联邦政府作品，[PD-USGov-USCG](https://commons.wikimedia.org/wiki/Template:PD-USGov-USCG)，公有领域。原始[文件](https://upload.wikimedia.org/wikipedia/commons/2/29/USCGJones_Point_2.jpg)801×617，JPEG单通道灰度，59447 bytes，SHA-1 c7392271a3d198a7fbf5f428ac310adb322b1a93；实际下载比对Commons结构化哈希，无编辑，无重复存储。正文直接引用原图。技术图中的照片局部、梯度、阈值等属于本次从原件派生的数值分析图，首图中原图局部切 x=190..754、y=95..509，末图局部 x=245..604、y=260..464；实际梯度先在完整原片上计算再裁图，原像素值为编码灰度并非物理线性光照度。

## 实验与复算
全部19幅非照片图为本篇原创算法输出或说明，无复制其他作者图像。AI辅助研究、文章、代码、图表，实际运行并复核。Python 3、NumPy 2.3.5、SciPy 1.17.0、Matplotlib 3.10.8、Pillow/Noto Sans CJK。运行 `python experiment.py`，核验本地原图SHA，重新生成19幅图和JSON。

主算法以显式边界填充+sliding_window_view+einsum实现3×3互相关；SciPy ndimage.correlate作为独立参考，float64保留符号。全10种输入/核/边界组合、2,009,218个Gx/Gy值独核最大误差1.42e−14。噪声种子20261231，标准差8，剪切0..255；高斯平滑sigma=1使用SciPy nearest模式。正弦方向测试91样本，空间角频率π/2，幅值100，连续真实梯度在中心相位为0处；归一化核评估方向及幅值相对比例，用独立可分离响应推导验证，最大分量差2.84e−14。三方向条带图直接按同公式生成13×13采样值，中心相位、幅值及空间频率固定、仅改变θ；箭头表示真实梯度方向而非长度。

可分离响应：设 a=ωcosθ、b=ωsinθ，平滑核权重(w, v, w)及差分[-1,0,1]，则归一化中心 Gx=A sin(a)(v+2w cos(b))/(v+2w)，Gy=A sin(b)(v+2w cos(a))/(v+2w)。对 Sobel (w,v)=(1,2)、Scharr=(3,10)。结果仅在指定空间频率与相位下有效。
