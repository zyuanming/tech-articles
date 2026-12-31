# 来源与复现

- [W3C Compositing and Blending Level 1](https://www.w3.org/TR/compositing-1/)，Porter-Duff source-over及简单alpha合成、预乘颜色公式。
- [Khronos OpenGL Wiki: Transparency Sorting](https://wikis.khronos.org/opengl/Transparency_Sorting)，透明与不透明深度测试/写入、排序及交叉多边形问题。
- [Morgan McGuire and Louis Bavoil, Weighted Blended Order-Independent Transparency, JCGT 2(2), 122–141 (2013)](https://jcgt.org/published/0002/02/09/)，原论文及[PDF](https://jcgt.org/published/0002/02/09/paper.pdf)介绍颜色权重累加和背景透过率累乘等近似；本篇使用明确的简化单位权重示意，不采用论文调优方案、不复刻论文图或源码。
- 所有18幅图均由自建CPU教学程序实际合成或原创绘制，不是游戏截屏/GPU实测/实拍。运行 python reproduce.py 需NumPy、Matplotlib、Pillow、Noto Sans CJK。计算使用float64线性RGB、显示由sRGB传递函数编码、alpha线性。Fractions独立精确验证简单像素公式与结合性，另用标量近到远累加透过率验证数值参照。
