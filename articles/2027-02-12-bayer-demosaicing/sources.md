# 原始依据与图片许可

- Bryce E. Bayer, Eastman Kodak, US3971065A [Color imaging array](https://patents.google.com/patent/US3971065A/en)，1975年3月5日申请，1976年7月20日公开。原始专利提供交错式亮度与色彩采样阵列及绿色样本较密的理由。没有转载专利图。
- Verma 等，WACV 2021，[Splatty - a Unified Image Demosaicing and Rectification Method](https://openaccess.thecvf.com/content/WACV2021/papers/Verma_Splatty-_a_Unified_Image_Demosaicing_and_Rectification_Method_WACV_2021_paper.pdf)，去马赛克从邻域补齐缺失颜色与双线性/更复杂算法的技术背景。没有转载论文图。
- 本文仅是理想RGGB通道采样、独立通道插值的模型。draw.py 以192×194已处理RGB JPEG参考图的LANCZOS缩小图为输入，用RGGB掩模每格保留一个通道；R/B使用3×3权重 [[1,2,1],[2,4,2],[1,2,1]]，G使用[[0,1,0],[1,4,1],[0,1,0]]，图像范围外样本忽略并依有效权重重新归一。已知分量保持完全一致；输出度量使用浮点值，展示图四舍五入且截断到0–255。8×8线性RGB梯度与16×16黑白棋盘/均匀纯绿两个可产生相同数据的输入是作者原创构造；低通示范仅使用2×2周期边界平均，均值后的目标本身已丢失棋盘纹理。calculation.json 包含实算误差、数据摘要和实际重建字节摘要。不是RAW解码、真实相机测量或去马赛克基准评测；未模拟传感器噪声、光谱重叠、线性RAW、白平衡或实际低通滤镜。
- 蝴蝶照片的真实衍生图（assets/05.png、06.png、10.png、11.png）为原CC0照片缩小、局部裁切、通道抽样、重建和误差可视化结果。原照并未改写，衍生图注明处理方式；原有CC0不变。正文及作者原创绘图 CC BY 4.0；AI辅助研究、绘图、写作与验证。

## 照片原件

- originals/photos/butterfly.jpg — [Butterfly orange.jpg](https://commons.wikimedia.org/wiki/File:Butterfly_orange.jpg)，L1GH7MA5T3R，2025-11-27，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)，3072×3105 JPEG，SHA1 142e476fdd66c59b9c4bc1e3d40501dc16a17891。作者原照未改动。
- originals/photos/sensor.jpg — [CCD sensor.JPG](https://commons.wikimedia.org/wiki/File:CCD_sensor.JPG)，Ahmed2IQ，2009-10-23，作者公开领域授权并给予无条件使用，1024×731 JPEG，SHA1 93e96936295a59caa18d9eeb0811a97fcc3dd41e。未改动。
- originals/photos/afm.jpg — [AFM image of a CCD-Chip.jpg](https://commons.wikimedia.org/wiki/File:AFM_image_of_a_CCD-Chip.jpg)，Stephan Sprinz，2023-10-17，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，608×514 JPEG，SHA1 1d7f0f6069141c396b588fa565054799595ba8b7。未改动。
