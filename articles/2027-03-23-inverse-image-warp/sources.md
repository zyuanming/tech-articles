# 来源及复现记录

- NASA 图像记录：[AS17-148-22727](https://images.nasa.gov/details/as17-148-22727)，Apollo 17, 1972-12-07。实际输入来自 [Wikimedia Commons Earth apollo17.jpg](https://commons.wikimedia.org/wiki/File:Earth_apollo17.jpg)，NASA 美国政府作品公有领域（PD-USGov-NASA）；Commons 原图下载 https://upload.wikimedia.org/wikipedia/commons/a/ab/Earth_apollo17.jpg ，512×507，45846 bytes，SHA1 f0819d13a38e76038e8b0b31a253ba6224de903b，与 Commons API 元数据一致。文章保留字节不变的原件 originals/photos/earth-apollo17.jpg。图01、11、12、14系该原件经程序缩放为192×192后计算，并添加教学标记或裁剪；图15及17为对应实验结果掩码/统计，不是新照片。
- OpenCV 4.13.0 官方文档：[Geometric Image Transformations](https://docs.opencv.org/4.13.0/da/d54/group__imgproc__transform.html)，总述解释源到目标变换先计算逆映射，warpAffine 定义矩阵、WARP_INVERSE_MAP 插值及边界模式。本文实验是独立 NumPy 实现，不声称使用或复刻 OpenCV 的内部舍入规则。
- 其余图为程序实际计算或根据本文坐标数学构造的原创示意。程序执行 `python reproduce.py`，依赖 NumPy、Pillow、Matplotlib、Noto Sans CJK 字体，输出16幅 PNG、figure-metadata.json、results.json。直接前向遍历按源 y、x 顺序，最后写覆盖；最近邻采用 floor(q+0.5)，有效域按半开区间约定，双线性在有效域内做最近边界延拓，外部固定背景，全部使用存储 RGB 数值。
