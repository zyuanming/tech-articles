# 资料与实验范围

- Analog Devices, MT-015: Basic DAC Architectures II: Binary DACs：<https://www.analog.com/media/en/training-seminars/tutorials/MT-015.pdf>。原厂教学文档，用于电压模式R-2R的二值阻值结构、每位切换参考/地、输出阻抗及参考源阻抗问题。本文电路图为自己绘制，不转载文档图。
- Analog Devices, Data Conversion Handbook, Chapter 3：<https://www.analog.com/media/en/training-seminars/design-handbooks/Data-Conversion-Handbook/Chapter3.pdf>。用于实际高分辨率R-2R电阻匹配、单调性与修调的设计限制。
- Analog Devices, CN0079 reference circuit：<https://www.analog.com/en/resources/reference-designs/circuits-from-the-lab/cn0079.html>。支持输出缓冲级与参考输入阻抗区别；本文不复制该具体电路，也不声称是实际产品或实测。
- 18幅图均为本篇原创电路示意或实际节点方程计算，无实物照片或历史设备图。程序以理想电压源Vref=4V，R=10kΩ，精确的2R终端，最左输出为电压模式R-2R；N节点由基尔霍夫电流定律组装导纳矩阵，浮点线性方程解出所有节点，输出阻抗通过将源置零并注入单位电流算得。加载时result中effective_output_resistance表示包括该外接RL后的等效并联电阻。额外独立右向左递推使用戴维南等效比较。只做静态电路，无实际硬件或物理测量。
- Python 3.12.16、NumPy 2.3.5、Matplotlib 3.10.8、Pillow、Noto Sans CJK Regular。右侧每一级的等效电压及阻抗逐级由电阻并串联获得；随机种子901，300组8位±1%独立均匀误差，每组256码，1800次对照；故意设置最高位单支路偏20%的非单调反例。
- 411篇去重：未发现R-2R、梯形电阻DAC直接主题。旧ADC/数字信号处理不同核心。本篇只研究理想与阻性误差直流数模转换，非电路加工/真实性能/音频生成。正文与图为原创，AI辅助写作与实际运算校验，许可遵循仓库LICENSE-CONTENT。
