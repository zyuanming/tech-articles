# 资料、模型和复现

- Stanford CS229, Hidden Markov Models section：<https://cs229.stanford.edu/section/cs229-hmm.pdf>。支持HMM初始/转移/发射结构、前向求和以及求最大路径的Viterbi动态规划，模型独立性假设。
- Stanford Stats366/166, Underlying Algorithms：<https://web.stanford.edu/class/stats366/exs/algos.html>。支持在对数域求Viterbi最佳路径与回溯指针、前向–后向计算边际概率。
- Lawrence Rabiner (1989), A Tutorial on Hidden Markov Models and Selected Applications in Speech Recognition：[1989年原教程PDF（大学课程托管）](https://www.cs.cmu.edu/~guestrin/Class/10701/readings/hmms-rabiner.pdf)。支持逐时刻后验最大与全路径最优的损失目标区别、零转移下逐时刻最大可能无法组成有效路径。本文不涉及语音生成、音乐或真实识别实验。
- 所有18幅图均为本文源码实际生成的人工机械状态与离散观测模型、概率实验或结构示意，无第三方照片和真实故障记录。AI辅助写作及数值校验，原创许可遵循仓库LICENSE-CONTENT。
- 环境 Python 3.12.16、NumPy 2.3.5、Matplotlib 3.10.8、Pillow、Noto Sans CJK Regular。运行 `python reproduce.py`。人工HMM参数π=(.6,.4)，A=((.85,.15),(.2,.8))，E=((.8,.2),(.25,.75))，观察低低低低高低高高。以精确Fraction计算完整路径联合概率与边际后验，对数算法以零概率=-inf、不可达返回None；浮点实际并列时首次最大索引，数学并列可能受舍入影响，不保证字典序最小。随机种子603、180组2–4状态1–6时间长度模型、87221条穷举路径、6组无合法非零路径；主例额外前向/后向计算与精确边际结果对照，2000时刻下溢为实际浮点运算结果，非时间性能测试。另通过带零转移的随机三状态模型找到逐点边际不合法反例，参数完整见JSON。本文仅解码参数固定的离散HMM，不训练参数、不监控人员、不推出现实设备状态。
- 417篇核心查重：Viterbi、维特比、HMM等关键词无直接条目；旧卡尔曼关注连续状态预测/测量，编辑距离关注字符串动态规划，本篇全路径最大后验与逐帧/边际MAP区别为新核心。
