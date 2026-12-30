# 资料与实验

## 查重及范围

开写时完整 catalog 374 篇；旧稿 FFT 两篇讲计算节省及四点手算，混叠讲采样率，锁相环讲同步，梳状滤波讲延迟叠加。本文关心有限观测窗口、频谱泄漏与分辨率，不复述其主题。前置知识为正弦波、周期、频率和基本矢量；统一从 fs=128, f=16, N=128/132 的合成例入门，最后另设有明确相位的双频控制。读者可以复算改变记录长度、窗及 FFT 点数的效果。不能推出噪声下的频率估计保证、真实硬件性能或音频测量。

## 官方参考

- [SciPy Signal Processing 教程](https://docs.scipy.org/doc/scipy/tutorial/signal.html)，Spectral Analysis、Spectral Leakage、Windowing、Zero Padding。支撑有限记录窗口频率响应、主瓣旁瓣权衡、幅值归一化及零填充网格间距。本文采用与官方教程不同的自建数字、图表、实验。
- [NumPy FFT 参考](https://numpy.org/doc/stable/reference/routines.fft.html)，DFT 复指数约定、rfft 正频谱、频率格点、默认归一规则。
- [NumPy rfft](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfft.html) 与 [rfftfreq](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfftfreq.html)，实序列输出、补零和对应频率。
- [SciPy Hann](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.windows.hann.html)，Hann 的对称与周期版本；本文直接使用周期形式，不使用 NumPy hanning 的对称窗口。
- [SciPy Fourier transforms](https://docs.scipy.org/doc/scipy/tutorial/fft.html)，有限记录乘矩形窗及频域卷积解释。

## 复算与素材

所有16幅正文图均为原创 NumPy/Matplotlib 合成数值实验；无外部照片、第三方复制图或音频文件。绘图与代码由 AI 辅助编写，数据来自实际执行并经直接求和/几何级数独立复算。位相、采样率、频率、窗口、补零长度及结果均在公开 experiment.py 和 results.json。运行 Python 3（NumPy 2.3.5、Matplotlib 3.10.8、Pillow、Noto Sans CJK 字体）执行 `python experiment.py`。原始数值输入可由固定公式完整再生，无随机性。dB 图使用幅值 20log10，数值显示下限 −140 dB，主响应图可视范围 −85 dB。图的数值为合成计算，不冒充传感器或 GPU 的实测。
