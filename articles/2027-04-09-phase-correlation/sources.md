# 来源、实物与复现

- NASA Apollo 15 AS15-88-11901：<https://images.nasa.gov/details/as15-88-11901>，另有[NASA Earth Observations 官方照片页](https://eol.jsc.nasa.gov/SearchPhotos/photo.pl?frame=11901&mission=AS15&roll=88)。月球车于Hadley-Apennine着陆区的真实照片，1971-08-02，NASA/Dave Scott，美国政府作品公有领域（PD-USGov-NASA）。本文使用仓库此前已核验的 Commons 当前版本 [Lunar Rover.jpg](https://commons.wikimedia.org/wiki/File:Lunar_Rover.jpg)，<https://upload.wikimedia.org/wikipedia/commons/d/db/Lunar_Rover.jpg>，1280×849，263950B，SHA1 737074750c4df164d4d71129c966b7ceef8a0618（本次复制后重新核对）。原照无本地修改；其余照片相关图均是灰度转换、Lanczos缩放、人工周期位移、亮度变换/边界/拼接或频域计算结果，非另一张实拍照片。本篇有18幅原创程序图和1张真实原照，首图两面板只计一图。
- OpenCV 4.13.0 phaseCorrelate API 文档：<https://docs.opencv.org/4.13.0/d7/df3/group__imgproc__motion.html>。支持平移估计、交叉功率谱归一化、逆DFT、加窗等方法；本篇实现自行选择G conj(F)的乘积顺序、整数峰和相对阈值，并非运行OpenCV API。
- scikit-image 0.26 registration 文档：<https://scikit-image.org/docs/0.26.x/api/skimage.registration.html>。其返回对齐moving到reference的校正位移，符号与本文的正向f→g约定相反。用于傅里叶周期位移歧义、相位归一化在不同照明与噪声中的局限和亚像素扩展。NumPy 2.3 DFT定义：<https://numpy.org/doc/2.3/reference/routines.fft.html>。不复制第三方图或代码。
- 复现环境：Python 3.12.16、NumPy 2.3.5、Matplotlib 3.10.8、Pillow、Noto Sans CJK Regular。运行 `python reproduce.py`。固定随机种子449，主图尺寸96×144，原值float64，阈值为交叉谱最大幅值的1e−12，零频格及弱频格置零；直流频格非零仍参与。FFT/直接复指数矩阵对照80组，噪声不裁剪，所估计的是整数周期位移，未实现真实物理运动、亚像素、光流或实时计算性能测量。
- 本篇原创正文与程序绘图由AI辅助写作、真实数值运算与校验，遵循仓库LICENSE-CONTENT；NASA原照按公有领域管理。
- 410篇去重：未找到“phase correlation/相位相关/交叉功率谱”直接核心条目，旧光鼠标SAD、FFT泄漏、二维陷波、STFT处理其他问题；本篇仅聚焦两幅阵列的相对位移估计，区别于光流。
