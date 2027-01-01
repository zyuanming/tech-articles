# 出处、实验及图片范围

- Abraham Savitzky and Marcel J. E. Golay, [Smoothing and Differentiation of Data by Simplified Least Squares Procedures](https://doi.org/10.1021/ac60214a047), Analytical Chemistry 36(8), 1627–1639, 1964 年 7 月。支持从局部最小二乘计算平滑及微分的历史、方法及离散实验数据动机；本文的五点手算独立推导，不引用原论文图或大段文字。[ACS 发布页](https://pubs.acs.org/doi/10.1021/ac60214a047)。
- [SciPy savgol_filter 参考](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.savgol_filter.html) 支持窗口长度及次数、deriv、delta、镜像和默认 interp 边缘拟合的现代 API 规则；本文实际用 SciPy 1.17.0 对人工输入运行，默认 interp 模式。
- [SciPy savgol_coeffs 参考](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.savgol_coeffs.html) 支持点积和卷积顺序、导数阶数、delta、目标位置 pos，本文的核由 NumPy 最小二乘独立算出再与 API 对照。并不声称 SciPy 内部每次都用本文手解正规方程。
- 全19幅为原创计算图，图1及图2实际绘制人工模拟数据，并非真实仪器采集照片或实验。手算输入为 6、9、11、8、6 V；大实验输入401点、25 ms、两个已知高斯形峰、噪声标准差0.20 V、NumPy default_rng 种子20270102；统一内部索引20至380进行 MSE，避免窗口边界不同。峰值统计是 t=3 s 的固定真峰中心而非噪声最大值，另用无噪输入估计失真。频响、阶跃、边界、非均匀采样和在线等待均是明示的教学模型。
- 1500次独立随机向量与拟合求导比较，全部通过；另核对矩及 SciPy 系数。程序 NumPy 2.3.5、SciPy 1.17.0、Pillow 13；数据、权重、误差见 results.json，图角色及尺寸见 figure-metadata.json。AI 辅助选题、研究、写作及绘图，程序实际执行。没有外来图像、真实个人数据或音频。
- 开稿在455篇 catalog 核对相邻平滑、滤波、插值与差分相关主题；本文的独立核心是局部最小二乘多项式中心估计、矩约束、求导及保留曲率的条件，不重复普通滑动平均或样条、IIR、图像中值平滑。


