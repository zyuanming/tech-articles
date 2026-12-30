# 来源与复算

## 查重与范围
开写时完整 catalog 381 篇，旧 FFT 两篇讲运算复用、四点手算；新频谱泄漏讲有限窗、补零密采样；旧滤波稿涉及Q15定点和其他滤波；未发现 FFT 的 OLA 分块及线性/循环卷积边界的具体主题。本文用单一合成有限实数序列、固定因果FIR、手算跨界贡献、FFT补零和全局重叠累加解释多块流式计算。读者可复算位置n=4、5、局部循环折回、对不同块长度确定K的下界，不能推出具体加速倍数、所有边界条件、任意IIR或实时系统的延迟保证。本篇不生成音乐、音频文件或播放。

## 官方与原始文献
- Thomas G. Stockham Jr., [High-speed convolution and correlation](https://doi.org/10.1145/1464182.1464209), AFIPS Spring Joint Computer Conference, 1966, pp. 229–233；[作者原论文保存件](https://angelofarina.it/Public/Dolby-Convolution-Patent/stockham.pdf)。支持FFT周期性/时域卷积及高速处理思想。本文没有复制论文图、长句或实测速度数字。
- MathWorks, [Linear and Circular Convolution](https://www.mathworks.com/help/signal/ug/linear-and-circular-convolution.html)，DFT乘积对应循环卷积、L+M−1补零条件。
- MathWorks, [Overlap-Add/Save](https://www.mathworks.com/help/dsp/ug/overlap-add-save.html)，输入块独立线性卷积、输出相邻重叠累加、分块延迟等；本文只讲OLA，不将 overlap-save 的舍弃规则混用。
- SciPy 官方 [oaconvolve](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.oaconvolve.html) 与 [fftconvolve](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.fftconvolve.html)，full 模式及不同输入尺寸的性能适用边界；实际实验中 oaconvolve 仅作第二套参考。
- NumPy 官方 [FFT](https://numpy.org/doc/stable/reference/routines.fft.html) 与 [irfft](https://numpy.org/doc/stable/reference/generated/numpy.fft.irfft.html)，实数输入FFT及指定逆变换长度。

## 实验与图片
19幅正文图均为原创有限数值序列和实际计算结果，不使用外部图片、录音、音频文件或真实硬件记录。AI辅助写作、编写实验与图表，实际执行。Python 3、NumPy 2.3.5、SciPy 1.17.0、Matplotlib 3.10.8、Pillow 与 Noto Sans CJK。运行 `python experiment.py` 生成全部图及 results.json。主例整数值在FFT输出中可能有接近整数的浮点误差；表格/图示为阅读清晰对已知整数结果显示整数，JSON保留原始浮点。独立直接卷积由 math.fsum 对输入、系数逐索引乘加（非FFT/非分块）。错误截尾对照仅裁掉非末块的后续卷积贡献，末块保留全部输出以隔离内部边界缺项；错误循环对照用4点FFT，避免将滤波器系数本身截掉，独立整数折回检验第一块。

固定随机种子20261231，13个不同(n,m,L)组合各用合法最短K和2次幂长度K一次，共26个结果，独立直接卷积比较累计4840项，另检查SciPy oaconvolve。误差曲线将低于1e−16的值显示在该下限，JSON保留真实值。单点输入/滤波器、尾块不足、L<M及边界均覆盖。第二个L2/M5合成例展示三个块同时提供贡献。从4,096长度/65系数例推导的工作量代理为(2B+1)K log₂K，非实际FFT库计数、指令数或计时；不据此认定某个块长通用最佳。
