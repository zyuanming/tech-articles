# 来源与复算

## 查重与范围
开写时完整 catalog 378 篇：旧采样主题包括采样混叠、误差扩散抖动、低差异序列、重要性采样等；旧渲染主题包括纹理、Z-buffer、裁剪、阴影贴图等，不讲 TAA 多帧亚像素积累与运动历史重投影/显露验证的组合。本文前置知识为像素网格、线性亮度、坐标与平均；用静止斜边和整数移动矩形两组明确分离的教学模型。读者可复算像素梯形面积、四次平均、重投影位置和错误历史融合，不能推出实际游戏性能或现代引擎画质保证、具体 TAA/TSR/FSR 实现、相机运动/非整数重采样结果。

## 一手/官方参考
- Brian Karis (Epic Games), High Quality Temporal Supersampling, SIGGRAPH 2014 Advances in Real-Time Rendering course, [官方会议信息](https://advances.realtimerendering.com/s2014/)，[原始报告PDF](https://de45xmedrsdbp.cloudfront.net/Resources/files/TemporalAA_small-59732822.pdf)；技术范围为时间超采样、亚像素抖动、历史重投影与相关伪影。未复制幻灯片图像。
- Lei Yang, Shiqiu Liu, Marco Salvi, [A Survey of Temporal Antialiasing Techniques](https://research.nvidia.com/labs/rtr/publication/yang2020survey/), Computer Graphics Forum 39(2), 2020, [出版 DOI](https://doi.org/10.1111/cgf.14018)，[作者公开 PDF](https://www.leiy.cc/publications/TAA/TemporalAA.pdf)。框架与时间积累、重投影、历史验证、显露、颜色与几何置信度及不稳定伪影；用于准确解释模型和现实技术的差异。
- Microsoft Xbox GDK [Temporal AntiAliasing sample](https://learn.microsoft.com/en-us/samples/microsoft/xbox-gdk-samples/temporalantialiasing/)，运动矢量纹理、jitter、历史重采样和邻域范围约束的实际教学实现；本篇不执行或复用它的图像、代码、资源。
- NVIDIA / original research [Adaptive Temporal Antialiasing (2018)](https://research.nvidia.com/sites/default/files/pubs/2018-08_Adaptive-Temporal-Antialiasing/adaptive-temporal-antialiasing-preprint.pdf)，TAA 的指数加权平均、抖动与动态重投影背景。

## 实验与图像
全部18幅图均为本次原创 NumPy/Matplotlib CPU 数值模型，可运行 experiment.py 复现；无外部截图、实拍或第三方素材，不模拟或运行 GPU。AI 辅助解释、编写程序与图表，实际执行并独立复算。环境 NumPy 2.3.5、Matplotlib 3.10.8、Pillow 和 Noto Sans CJK。灰阶示意直接映射线性数值，不是经过具体显示器色彩管理的实测。

静止模型 24×16，屏幕 y 向下，半平面 x+(3/5)y<1337/100，中心或四亚像素取样，所有384个准确面积用有理数积分与同坐标有理数多边形裁剪独立核对，1536个采样取值采用 Fraction 检查。覆盖面积的公式是对宽度 clamp(c−s·y−x,0,1) 在每个像素的 y 区间积分；独立参考则裁剪单位方格和半平面后用鞋带公式求面积。四帧等权和固定75%历史的指数加权处理分开，计算真实误差。

运动模型 48×24，9帧，亮度1的10×10不透明矩形从(5,7)每帧右移3像素，静态背景0.12/0.24条纹，禁用抖动和边缘误差；当前25%/历史75%，首帧历史为当前。三种累积分别是盲混合同坐标、依据当前对象运动查回旧位置、不匹配对象身份则拒绝（重置到当前）。身份与颜色由精确几何给定，不是真实引擎可直接获取的任意场景真值。逐像素 Fraction 标量循环独立核对三算法9帧共31104值，最大误差1.11e−16。每次显露30像素，正确重投影+精确 ID 验证在本理想条件下全帧误差0。所有结果、实际样本点和误差统计在 results.json；不承诺现实中的无残影或性能。
