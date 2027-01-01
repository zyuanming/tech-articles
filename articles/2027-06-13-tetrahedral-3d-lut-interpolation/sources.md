# 出处、实验约定及图像范围

- Academy Software Foundation OpenColorIO [官方插值枚举](https://opencolorio.readthedocs.io/en/stable/api/enums.html)、[Lut3DOpCPU.cpp](https://github.com/AcademySoftwareFoundation/OpenColorIO/blob/main/src/OpenColorIO/ops/lut3d/Lut3DOpCPU.cpp)、[Using OpenColorIO](https://github.com/AcademySoftwareFoundation/OpenColorIO/blob/main/docs/guides/using_ocio/using_ocio.rst)，支持三线性、四面体的实际色彩处理及LUT工作域/shaper用途。官方说明默认及BEST选择可能变化，指定算法更可靠。本文独立教学实现，不复制其代码、图或示例，也不声称完全重现官方库数据类型、内存布局、溢出/域边界策略、纹理精度和GPU性能。
- FFmpeg [libavfilter/vf_lut3d.c](https://github.com/FFmpeg/FFmpeg/blob/master/libavfilter/vf_lut3d.c) 为另一份实际三线性/四面体实现，区分最近邻和其他插值模式。本文不解析.cube等格式，也不假定其磁盘顺序与教学数组同；算法权重、六区域、共面连续与仿射再现均在正文从坐标推导。未复制官方代码或图。
- 全19幅原创数学示意和实际Python计算结果，无第三方图片、真实照片或摄像机LUT。颜色坡度360×192为人工归一化编码RGB输入，R左至右/G上至下/B=.2+.6(1−r)g；实际颜色输出按8位仅用于显示，内部精度float64。灰阶切片横r、纵g从下到上，b=.25；显示输出红通道并非照片灰度转换。F=(rg,g,b)、F'=(min(r,g),.2+.6g,.1+.8b)、正文三个二次/交叉项混合的非线性目标为特意构造的解析模型，不是标准sRGB传递函数或真实摄影调色。图16编码误差各像素最大通道绝对差，以三方法共同最大误差作归一化后连续开两次平方根显示。
- 固定种子20270102，25000随机RGB、网格2/5/17/33/65、三模式实际RMSE和最大差，解析函数作为真值；不以视觉近似宣称真实相机色彩精度或普适优劣。N³×12字节系三通道float32原始有效载荷，非真实文件或GPU占用，示例数值计算为float64。
- 独立重心线性方程逐个六四面体搜索与独立三阶段lerp，2/3/5/17四尺寸各400随机RGB+7并列/端点+6排序输入共3304比较，所有节点/仿射再现、实际两类边界、合法clamp（极大longdouble先截）/空批次/无符号参数与最近邻两个等距平局、14非法及2扩展精度域外（支持的平台）均通过。接口普通ndarray、有限值、形状与范围、clamp和输出行为见正文。完整代码数据与图职责见reproduce.py、results.json、figure-metadata.json。
- 核查472已有文章。不同于图像空间重采样、HSV环插值、色域与白平衡主题，本篇针对颜色立方体网格的三线性/四面体点权计算及函数假设与误差。AI辅助研究、原创写作、程序与图像生成，无实机实验、真实照片或商业滤镜复制。

