# 出处、实验约定及图像范围

- Gerald Goertzel, [An Algorithm for the Evaluation of Finite Trigonometric Series](https://doi.org/10.2307/2310304), American Mathematical Monthly 65(1), 34–35, 1958。支持历史出处；本文独立从复数递推与欧拉公式推导二阶状态、最终复数旋转及平方模，没有复制论文图或代码。
- MathWorks 官方 [Discrete-Time Fourier transform with second-order Goertzel algorithm](https://www.mathworks.com/help/signal/ref/goertzel.html)，支持任意整数或非整数频率编号的有限序列投影及FFT/Goertzel取舍；本文采用自己明确的正向变换符号、最终相位因子、对称Hann与直流/Nyquist单独分支，不复制官方示例信号或图。
- ITU-T [Q.23 Technical features of push-button telephone sets](https://www.itu.int/rec/T-REC-Q.23-198811-I)（1988）官方名义双频组数值697/770/852/941及1209/1336/1477/1633 Hz。本文只以公开频率数值说明少数预定投影的情境，使用人工数值数组与原创静态图，无实际按键音频、电话连接、信号传输或实际接收标准实现。简化分组最大值规则实验不是合规性、信号存在性或真实接收能力测试。
- 全19幅均为原创数值/数学示意与真实CPU计算。8点手算余弦、正弦为基础离散数列，理想2cos(π/2)=0；实际float64微小相位误差见results.json。人工1230 Hz、幅值.8、相位.37、fs=8000、N=160，真实5 Hz查询与50 Hz FFT格点对照；64/160/640矩形、对称Hann实际值，幅值2|X|/Σw为估计且不适用于边缘频率的乘2。所有信号仅作数值实验，非录音、非音乐、无音频输出、非实际传感器。
- 人工双频试验320点窗口、数值余弦幅值.55/.45，固定种子20270102；五组σ=0/.2/.5/1/2的高斯噪声，每160条确定已知的两组频率并随机相位，简化argmax评价；另有单频、纯噪声、全零反例。无真实用户、通信或实机数据。不同频率投影的数量、状态数、时间复杂度为逻辑计数，非运行速度测量。
- 65536个1与多个近直流频率的浮点压力测试；确切0及Nyquist单独直接求和。8窗口尺寸×30随机×4频率共960直接复数参考，240 FFT格点；15非法输入及2扩展精度越界（支持的平台）与合法unsigned、N=2 Hann零和拒绝/N=3归一化及端点顺序累加抵消反例通过。接口范围、单次迭代器消费和精度有限见正文。完整实算及图职责reproduce.py、results.json、figure-metadata.json。AI辅助研究、原创写作、程序、静态图。
- 核查474已有文章。与FFT/DFT谱泄漏、STFT、电话脉冲等不同，本文重点是单给定频率的二阶状态递推、正确复相位与非整数格点、有限窗易错幅值及数值反例。

