# 来源与复现

- [SciPy 1.17.0 Signal Processing User Guide](https://docs.scipy.org/doc/scipy-1.17.0/tutorial/signal.html)，Spectral Analysis、Short-Time Fourier Transform章节：频格、补零、时频窗口、步长、边界及频谱归一化差别；本篇独立选择完整窗及算术中点时间约定。
- [NumPy 2.3 DFT documentation](https://numpy.org/doc/2.3/reference/routines.fft.html)：DFT复指数定义、默认归一化和实信号单边频格。
- 18图均为原创程序构造的数值信号或教学示意，不生成、保存或播放音频，不涉及任何外部音乐或受保护录音。运行 python reproduce.py，依赖NumPy 2.3.5、SciPy（局部峰值检测）、Matplotlib、Pillow和Noto Sans CJK。固定采样率256、1024点，周期型Hann，完整窗口，rfft单边幅度按窗权重和归一化，DC/偶数奈奎斯特格不加倍；频谱图为20log10幅度相对1的dB，非PSD。独立直接DFT复数矩阵比较五种配置的20280个系数，结果文件包含检查计数与最大误差及各主峰指标。
