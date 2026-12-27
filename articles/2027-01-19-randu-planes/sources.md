# 来源、实验、图像权利

- George Marsaglia, *Random Numbers Fall Mainly in the Planes*, PNAS 61(1), 1968, 25–28，[论文原始DOI](https://doi.org/10.1073/pnas.61.1.25)、[PMC原论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC285899/)。论文研究乘同余序列产生多维规则超平面结构，不复制论文原图，不声称其专门推导本文 RANDU 例子的每一步。
- [CDC 收录的原始技术资料](https://stacks.cdc.gov/view/cdc/206491/cdc_206491_DS1.pdf#page=95)，印刷页91例程 FUNCTION RANGEN 记录 IBM 360/370 及 IBM SSP Programmer’s Manual 引用、65539 与 2147483648 的整数更新。本文自行采用数学定义，不复用报告代码或图，不主张原设备性能或汇编实现。照片仅说明机器系列背景。
- [NumPy PCG64 官方文档](https://numpy.org/doc/stable/reference/random/bit_generators/pcg64.html)，[Generator 官方文档](https://numpy.org/doc/stable/reference/random/generator.html)；本次实际 NumPy 2.3.5，显式 PCG64(1)。
- [IBM System360 main frame](https://commons.wikimedia.org/wiki/File:IBM_System360_main_frame.jpg)，Elizabeth K. Joseph，2019，[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)，1836×3264，源Flickr授权2021确认。照片在 Commons 归入 System/360 Model 65；只称 System/360 主机。原文件保留不修改。
- [IBM System 360 model 40 panel](https://commons.wikimedia.org/wiki/File:IBM_System_360_model_40_panel.jpg)，Darklanlan，2024，京都KCG Museum实物面板，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)，2112×1600；原文件不修改。

## 数值实验

- RANDU seed=1（不含种子作为输出），Xn+1=(65539 Xn) mod 2³¹，整数用精确整数，归一化用 float64。取15000个数，每三个为非重叠三元组5000个。
- PCG64 NumPy Generator seed=1，取5000×3；种子只为复现，不作为实际科研或安全随机种子推荐。
- 单值直方图20个等宽箱；2D对照使用每点x,y；斜视三维前1500点正交投影；开头、重排对照横x、纵9x−6y+z（不是绕相机的透视截图）。实际整数判据断言每组三元组9X−6Y+Z可被m整除；图12实际计数。
- 重排用独立 PCG64(2026) permutation 原RANDU整数数组，然后重新分组；直方图逐箱完全一致。诊断实验而非修复建议。
- 近整数测试 abs(v−round(v))<0.01；连续独立均匀理想模型固定 x,y 后 z 覆盖一整单位，模1均匀故理论概率0.02。所有图为可重跑的整数/浮点计算与原创教学示意，不代表实际硬件跑分。原稿正文与原创图 CC BY 4.0；第三方原照保留自身许可。AI 辅助检索、撰写、绘图，数值由程序执行。
