# 来源与图像权利

- SciPy 官方 [softmax](https://docs.scipy.org/doc/scipy/reference/generated/scipy.special.softmax.html) 与 [log_softmax](https://docs.scipy.org/doc/scipy/reference/generated/scipy.special.log_softmax.html) 文档：公式、平移避免正向溢出、轴选择及对数概率。
- P. Blanchard, D. J. Higham, N. J. Higham, [Accurately Computing the Log-Sum-Exp and Softmax Functions](https://arxiv.org/abs/1909.03469)，IMA J. Numer. Anal. 41(4), 2311–2330 (2021)。作者原始论文与数值分析，本文自行推导和实验，无复用论文图或长段文字。
- experiment.py：AI 辅助编写的原创实际浮点实验（NumPy 2.3.5, SciPy 1.17.0），输入是手工构造的分类分数并非真实训练或模型输出；主要计算 float32 与 float64，特殊值用字符串记录；逐项检查稳定结果、分母溢出、低精度输入、对数概率与归一化轴。
- 8幅正文图均由实际测量或其中的代数关系程序绘制，没有第三方图片或伪造模型截图。原创正文、示例与图按仓库 CC BY 4.0 内容许可，Noto CJK 字体排版。
