# 来源与图示权利

- OpenCV 官方文档：https://docs.opencv.org/4.13.0/d4/d86/group__imgproc__filter.html （4.13.0 文档，核归一化、sepFilter2D 与 getGaussianKernel；实验未使用 OpenCV）。
- SciPy 官方文档：https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.convolve.html 和 https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.convolve1d.html （实际采用 scipy 1.17.0、numpy 2.3.5；官方说明支持 nearest 边界延拓、每轴卷积）。
- Foundations of Computer Vision: Blur Filters：https://visionbook.mit.edu/blurring_2.html （教材作者原文的高斯可分离性和二项式近似）。仅引用链接及自行推导，不复制源文档图片或大段原文。
- experiment.py：原创 AI 辅助数值实验，Pillow 实际绘制 320×220 单通道测试卡，使用 float64 在同一输入上执行 SciPy 直接卷积及分离卷积，nearest 延拓；输出实际数组及统计。
- same-result、two-passes、gaussian-weights、quantization、rotated-kernel：实际计算数组或说明它们的可视化。outer-product、operation-count：原创教学示意及数学运算量模型，非性能实测。
- 图形为程序排版，没有实际照片、终端截图、第三方照片或资料插图；原始测试卡由代码生成，字体 Noto CJK；新增内容按本仓库 CC BY 4.0 内容许可发布。外部文献的权利属于原作者。
