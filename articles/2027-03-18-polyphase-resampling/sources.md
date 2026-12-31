# 资料与素材说明

- [SciPy 1.17.0 upfirdn 文档](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.signal.upfirdn.html)：定义整数插值、FIR、整数抽取操作及多相实现的复杂度；本篇使用默认常数零延拓。文档引 Vaidyanathan 的 Multirate Systems and Filter Banks，Prentice Hall, 1993, p.129。本篇不引用该书插图。
- [SciPy 1.17.0 resample_poly 文档](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.signal.resample_poly.html)：升采样/滤波/降采样机制与以约分后的升采样率设计权重原则。此函数有中心对齐和延拓选项，本文实验实际用 upfirdn 而非把二者结果长度视为相同。
- [SciPy 1.17.0 firwin 文档](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.signal.firwin.html)：窗函数 FIR 设计参数与 cutoff 的定义，本文的 21.5 kHz 为设计参数，不是理想截止边。
- [SciPy 1.17.0 fftconvolve 文档](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.signal.fftconvolve.html)：全文独立高采样率参考路线使用完整线性卷积。

全部16幅正文图由 reproduce.py 计算绘制，图像无第三方素材、不冒称原设备或音频录音。小例 FIR 是手算用人工系数；实际实验为合成数学离散信号及 SciPy 1.17.0/NumPy 2.3.5 的数值计算，不生成音频。数据和图像可从同一程序再生成。本文不据此断言任一音频设备的实际性能或听感。正文与原创图由 AI 辅助生成并经实际数值运行；代码、文档版权分别依据仓库适用许可。
