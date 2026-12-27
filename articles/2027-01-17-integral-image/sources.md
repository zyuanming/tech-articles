# 来源、实验与权利

- Franklin C. Crow, *Summed-area tables for texture mapping*, SIGGRAPH 1984，207–212，[ACM DOI 10.1145/800031.808600](https://doi.org/10.1145/800031.808600)、[原论文公开副本](https://citeseerx.ist.psu.edu/document?doi=c769616122353ff8f9444ac708cea22fc4032685&repid=rep1&type=pdf)。支撑1984年的面积汇总表纹理过滤用途，不抄用原图。
- Derek Bradley & Gerhard Roth, *Adaptive thresholding using the Integral Image*, 2007，[DOI](https://doi.org/10.1080/2151237X.2007.10129236)、[作者机构论文 PDF](https://www.scs.carleton.ca/~roth/iit-publications-iti/docs/gerh-50002.pdf)。支撑基于积分图求局部平均、光照变化二值化的思路。不声称本例参数完全复现该论文；不复用其照片。
- [OpenCV integral](https://docs.opencv.org/4.x/d7/d1b/group__imgproc__misc.html)：定义 W+1、H+1 的前缀积分图与常数时间区域和，支持不同累积类型。本文独立实现，不依赖 OpenCV。
- [Newton's Principia.jpg](https://commons.wikimedia.org/wiki/File:Newton%27s_Principia.jpg)，Isaac Newton，1687 原书标题页，上传者 Nerd271，从 Internet Archive [原书](https://archive.org/details/philosophiaenat00newt) 上传，原件 434×600，公有领域；原 JPEG 不修改。派生图先使用 Pillow 灰度转换，再从左到右乘以0.42至1线性衰减系数并舍入到uint8，明确为人为渐变，不是原始档案拍摄条件。

## 实验与图像

- 样本数组使用 4×5 手选整数；积分图 int64，行列累加并补零。查询采用半开区间。
- 原图衍生灰度数组 600×434；输入光照渐变上述；二值化黑条件为输入灰度 < 128 / 局部平均 × 0.86。局部窗口以像素为中心，边缘裁剪到图像内并用实际面积作除数。首图、均值图、窗口反例使用固定区域 y=45:260、x=28:390；亮度窗口均值在 y=140:160、x=38:68 与 x=345:375。横截面 y=181（零基）。所有这些图像都由同一真实扫描原件及可重跑程序输出。
- 验证所有 150 个非空轴对齐矩形逐格求和；对 5、41、101 的窗口，使用 SciPy 直接二维卷积（分母卷积全1阵列对应裁剪）独立算法逐像素对比整数积分表平均值。实际结果见 experiment.json。
- 15张原创教学/数值结果图 + 1张公有领域真实档案原件，共16张正文图。图像显示缩放保持近似原始纵横比；不是光学台实拍或真实手机照片。原创正文和图 CC BY 4.0，第三方原件保留其自身权利身份。AI 辅助检索、撰写和绘图，实验代码实际执行。
