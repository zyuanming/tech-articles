# 来源与复现

- J. L. Flanagan、R. M. Golden (1966), [Phase Vocoder](https://onlinelibrary.wiley.com/doi/10.1002/j.1538-7305.1966.tb01706.x)，Bell System Technical Journal 45(9), 1493–1509，DOI 10.1002/j.1538-7305.1966.tb01706.x。出版社摘要支持早期语音信号短时相位/幅度表示的历史背景。本文非历史设备复刻。
- Dan Ellis, Columbia University, [A Phase Vocoder in Matlab](https://www.ee.columbia.edu/~dpwe/resources/matlab/pvoc/)，作者公开教学说明解释名义频率、实际相位残差、合成帧移修正。本文自行编写数值代码，未使用其代码、图、音频、音源或音乐示例。
- [librosa.phase_vocoder官方说明](https://librosa.org/doc/main/api/generated/librosa.phase_vocoder.html)，描述基础参考实现的时间伸缩、瞬态限制与时间轴路径参数；本文没有调用该库，不声称与其数据接口和输出完全等价。
- SciPy官方 [istft说明](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.istft.html)与 [check_NOLA](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.check_NOLA.html)，支持窗口平方和归一化、非零重叠条件及修改STFT不一定存在完全一致信号的说明。
- 所有20幅图均为原创数学曲线或程序实际静态计算结果，全部输入是原创公式正弦、双频及非音乐单样本脉冲或固定随机数学数组，不含任何音频、音乐、录音文件或受保护乐曲素材；程序不生成音频。实际数值实验Python3.12.16、NumPy/Pillow/Matplotlib，复指数和任意长度验证种子113/114；所有数值见results.json。AI辅助研究、写作和制图；无第三方附图、代码、音频或乐谱。
- 开稿时429篇catalog已有STFT时频、FFT泄漏及overlap-add。本文核心是不同分析/合成帧移时的名义相位推进、残差包裹、实际局部频率估计与相位累积，非重复讲述普通STFT或块卷积。前置为正弦周期和复数极坐标，读后能手算并理解基础PV，不能推断生产级音质、真实复杂音频、任意速率变化或库性能。
