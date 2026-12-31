# 资料和许可

- Cigolle, Donow, Evangelakos, Mara, McGuire, Meyer, [A Survey of Efficient Representations for Independent Unit Vectors](https://jcgt.org/published/0003/02/01/), JCGT vol.3 no.2, 2014, 1–30. 支撑单位方向编码、八面体投影/折叠以及误差比较的背景；正文并未将论文精确舍入优化等同于此处简单的最近整数方案，也未复制其图或逐字代码。
- Microsoft, [Data Conversion Rules](https://learn.microsoft.com/en-us/windows/win32/direct3d10/d3d10-graphics-programming-guide-resources-data-conversion). 支撑 UNORM 整数范围的语义；本实验明确采用 NumPy 软件量化而非宣称 GPU 转换逐位一致。
- Microsoft [DXGI_FORMAT](https://learn.microsoft.com/en-us/windows/win32/api/dxgiformat/ne-dxgiformat-dxgi_format) 支撑图形资源有多种分量位宽的一般背景；本实验的 16 位/24 位仅指独立方向的理论打包总位数，未测量任何真实资源对齐或缓冲区带宽。

正文16图都是原创数学/CPU数值模型输出，无第三方图片。reproduce.py 使用 NumPy 2.3.5；无真实GPU、游戏截图、材质资产或声称运行性能，软件着色是正交球面简单线性灰度模型。正文、代码与图像经 AI 辅助制作并实际数值运行，代码和图片遵守仓库适用许可。所有有限样本均可依据同一程序重算。
