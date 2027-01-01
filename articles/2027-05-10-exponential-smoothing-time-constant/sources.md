# 来源、实验条件与查重

- MIT OpenCourseWare, [ESD.00 Introduction to Systems Engineering, Lecture 4 Notes](https://ocw.mit.edu/courses/esd-00-introduction-to-engineering-systems-spring-2011/7271d52202426478111d17535e41ad8e_MITESD_00S11_lec04.pdf)，一阶线性负反馈、指数响应与时间常数达到约63%的性质。本文独立推导连续ODE、零阶保持精确离散化以及离散频响，不使用讲义图片或文本。
- Python 3.12 [math documentation / expm1](https://docs.python.org/3.12/library/math.html#math.expm1) 说明小参数下用expm1避免直接exp(x)−1的消减误差。本文实际使用Python 3双精度、NumPy、Matplotlib、Pillow、Decimal 70位参考，独立计算。
- 20幅均为原创数值数学信号与曲线图；没有第三方照片、代码、数据或音乐音频文件。AI辅助研究、撰写及程序绘图，全部实验实际执行。时间戳、区间目标与输入索引约定见正文及代码；随机种子874（白噪声）、294（独立积分与卷积）。仅数学模拟，不是设备传感器、屏幕或硬件性能测试，不涉及医疗建议或实际人物数据。
- 核心去重：开稿438篇，已有高阶IIR SOS浮点稳定性、FFT/采样、Kalman估计、游戏VSync及数学样条等；本文核心是单极指数平滑固定更新次数与真实时间响应的区别，连续时间常数、零阶保持与不规则间隔，非高阶滤波器实现或状态估计。前置为加权平均及几何级数，贯穿从0追到1例，可自己代入不同更新率和τ并验证响应。不推出不同设备实际跟手性能或通用最优系数。
