# 来源与复现

- [NASA Apollo 15 AS15-88-11901](https://images.nasa.gov/details/as15-88-11901)，月球车于Hadley-Apennine着陆区的真实照片，1971-08-02，NASA/Dave Scott，美国政府作品公有领域（PD-USGov-NASA）。实际使用 [Wikimedia Commons Lunar Rover.jpg](https://commons.wikimedia.org/wiki/File:Lunar_Rover.jpg)，https://upload.wikimedia.org/wikipedia/commons/d/db/Lunar_Rover.jpg ，1280×849，263950B，SHA1 737074750c4df164d4d71129c966b7ceef8a0618，与Commons API核对一致。图片保留下载的当前版本未本地改动。其余含月球车图均是原照灰度转换、Lanczos缩放、线性映射及人工噪声/滤波等计算结果，非实拍故障和非原照。
- [OpenCV 4.13.0 Periodic Noise Removing Filter](https://docs.opencv.org/4.13.0/d2/d0b/tutorial_periodic_noise_removing_filter.html)：原理、频谱峰值及预定邻域陷波思路；本文自主计算，不转载教程的图或代码。
- [NumPy 2.3 DFT documentation](https://numpy.org/doc/2.3/reference/routines.fft.html)：变换归一化、实数输入频谱共轭对称及多维DFT定义。
- 17幅原创数值图/结果、1幅真照片。运行 python reproduce.py，使用NumPy 2.3.5、Matplotlib、Pillow和Noto Sans CJK字体。全部模型基准数据为0.2到0.8，噪声为精确指定的二维余弦；实图实验使用浮点灰度数据而非物理测量，显示时固定范围0..1。频谱用共同log10归一化/显示范围。掩码距离按DFT下标周期取模，正负频率共轭对称；独立复投影及Parseval核对主例，原始系数、误差分解及非整数频率统计保存在results.json。
