# 出处、实验及图像身份

- 国际电信联盟，2015，[Recommendation ITU-R BT.709-6](https://www.itu.int/dms_pubrec/itu-r/rec/bt/r-rec-bt.709-6-201506-i%21%21pdf-e.pdf)，3.2—3.5：非线性编码亮度和色差信号矩阵、8位名义有限范围及取整定义。本文从这些系数独立推导反变换；实验仅采用浮点编码域矩阵，不实现数字有限范围映射、BT.709传递函数或设备显示色彩管理，不涉及JPEG默认矩阵的假定；§4给出的逐行水平960色度/1920亮度同址关系，与本文4:2:0几何独立讨论。
- [FFmpeg libavutil/pixfmt.h](https://www.ffmpeg.org/doxygen/trunk/pixfmt_8h_source.html) AVChromaLocation说明具体位置约定及LEFT、CENTER所列格式例子，支持横向半像素的坐标区别，不能据此断言每段视频都遵守某个位置；本文只解释逐行示意。图11、12的错误位置由故意误读居中样本产生，不是合法左置编码器的画面。
- [W3C WebCodecs 像素格式](https://www.w3.org/TR/webcodecs/Overview.html#pixel-format) 支持平面、水平垂直子采样和奇数宽高向上取整的例子，以及I420P10采用16位小端整数容器存储10位样本。本文边沿复制和夹紧是自己的模型约定，不宣称所有容器、编解码器或滤镜如此。
- [TIFF 6.0 Specification, 1992](https://www.itu.int/itudoc/itu-t/com16/tiff-fx/docs/tiff6.pdf)，Section 21说明色差子采样的感知目的、各维采样率、采样位置和抗混叠滤波。该早期规范自有矩阵及尺寸条件，本文不使用其早期BT.709系数，也未复现TIFF编码。
- Apple Developer，[Converting chroma-subsampled images](https://developer.apple.com/documentation/accelerate/converting-chroma-subsampled-images) 实际视频图像处理中的平面转换与4:2:0使用场景背景。本文未运行其示例代码或采用其图像。
- 全19幅图均为人工生成原创教学图或本模型实际计算结果，不含第三方图像、用户个人数据、商用软件截图。像素字图为宽34×高24，用5×7自制字模与给定颜色构造；蓝、橙同Y′=.5，Cb为±.18，Cr为∓.18；另有12×8色块、12×12条纹和97×65正余弦色场。色度下采样为分块均值，边缘复制、最近邻（等距取较大索引）或线性恢复（边界夹紧）；输出RGB仅在可视化及计算度量时夹紧，统计记录另保留超显示范围计数。颜色显示为浮点码值直接转8位RGB的示意，未进行显示器色彩管理；图01中的字不是任何真实设备或编码器实测。
- reproduce.py、results.json包含实验数值，figure-metadata.json列图身份、尺寸和职责。随机种子20270102，64种小图尺寸、768组算法配置，显式逐项标量独立参考，最大绝对差约4.44e−16；10常规非法输入拒绝，另有扩展精度越界与合法极小值转换回归，平台支持时执行。AI辅助研究、写作与原创图制作，程序真实执行。
- 开稿核对464篇目录；与既有JPEG变换量化、CMYK、白平衡、Bayer插值主题区别，本篇核心问题是相同输出亮度网格下色差空间降采样和位置约定导致的信息损失及彩边。读者可独立计算2×2均值、逆转换及一维线性插值；模型不能推出所有视频编码器、真实显示器、各种内容上的观感及码率结论。

