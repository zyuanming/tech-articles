# 来源与复现

- NIST/SEMATECH e-Handbook of Statistical Methods, Autocorrelation Plot：<https://itl.nist.gov/div898/handbook/eda/section3/eda331.htm>。用于样本去均值及固定总能量的滞后相关定义、不同滞后的相关分析；本文没有使用其置信区间或将实验解释成正式显著性检验。
- SciPy 1.18.0 correlate API：<https://docs.scipy.org/doc/scipy-1.18.0/reference/generated/scipy.signal.correlate.html>。线性相关、直接计算或FFT计算及边界零填充；本文自行用NumPy实现，未运行SciPy。NumPy 2.3 FFT：<https://numpy.org/doc/2.3/reference/routines.fft.html>；标准实数序列FFT复系数与逆变换约定。
- statsmodels acf 官方文档：<https://www.statsmodels.org/devel/generated/statsmodels.tsa.stattools.acf.html>。支持adjusted分母考虑有效配对数；本篇自行计算，不使用库默认选项或统计检验。
- 所有18图为本文原创程序的纯数值实验或手算图；没有第三方图、真实传感器测量、音频/音乐，未生成/播放任何声音。AI辅助写作、代码及校验，数值实际运行，正文许可遵循仓库LICENSE-CONTENT。
- Python 3.12.16、NumPy 2.3.5、Matplotlib 3.10.8、Pillow、Noto Sans CJK Regular。运行 `python reproduce.py`。模拟采样率100Hz，480点整数周期60，8次重复，固定seed833，先抽主记录噪声，再针对每个幅度连续抽120次独立正态噪声（σ=0的120次相同干净记录）。主记录与试验采用45..75格先验峰搜索（含端点）；无重叠数修正的固定能量分母为去均值后的全部样本平方和；adjusted仅作教学对比。4组常量输入（480个0.1/0.3/5/0）严格相等检测、ACF NaN与峰拒绝实测。补零FFT选择至少2N−1的最小2幂，直接内积与独立乘积循环验证100个随机整数数组共4355非负滞后，最大差3.4106e−13。所有数据仅用于数值演示，不直接推出现实物理机械转速、准确率或实际运行时间。
- 415篇查重：旧系统辨识残差文章提及自相关用于诊断残差；未说明重复周期估计或有限重叠/峰歧义等核心。本篇区别旧相位相关的两图平移、Shazam录音指纹、FFT泄漏与STFT，研究一段有限时间序列自身重复结构。
