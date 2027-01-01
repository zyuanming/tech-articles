# 出处、实验及图像范围

- Hiroaki Sakoe and Seibi Chiba, [Dynamic programming algorithm optimization for spoken word recognition](https://doi.org/10.1109/TASSP.1978.1163055), IEEE Transactions on Acoustics, Speech, and Signal Processing, 26(1), 43–49, 1978年2月；[原论文存档](https://jeffe.cs.illinois.edu/teaching/compgeom/refs/Sakoe-Chiba-DTW.pdf)。支持动态规划时间正规化、局部时间伸缩及过度伸缩需要约束的历史与方法。本文不使用语音或音乐素材，不复现原论文识别测试、局部步型权重或附图。
- Toni Giorgino, [Computing and Visualizing Dynamic Time Warping Alignments in R: The dtw Package](https://doi.org/10.18637/jss.v031.i07), Journal of Statistical Software 31(7), 2009年。支持不同DTW匹配路径、局部距离、连续性、限制窗口、端点、规范化等不同定义。本文用独立实现的固定端点三邻步平方差代价和（每个点配对等权）、可选固定原索引带宽 |i−j|≤w，并不宣称所有库直接采用相同定义。
- [tslearn DTW说明](https://tslearn.readthedocs.io/en/stable/user_guide/dtw.html) 支持常见平方代价开根、动态规划复杂度、三角不等式失败、Sakoe–Chiba窗口和Itakura局部/全局约束。本文公式、路径、反例自行推导计算，与实际API的不同长度窗口约定相区分。
- 全19幅原创人工运动模型及数值计算图，完全无真实传感器、人声、音频或其它外部素材。80点20ms位移信号用归一化时间t和两高斯形峰，γ=1.6的示例、种子20270102、每项噪声0.03 cm；分类2类各40条，γ在0.6至1.8、幅值系数在0.9至1.1随机变化，模板均无噪，测试样本直接由模板函数生成，不代表真实识别精度。真实前向匹配与各窗口递推访问格子数仅表示该教学程序实际匹配状态数，不是运行时间。完整矩阵函数仍分配全矩阵，滚动行版只保留当前活动列字典；可比较但不混淆。
- 4500个配置的短二元序列全路径枚举独立参考，共88964条合法路径；随机种子71的640个配置完整DP/滚动版本对照、24次非法输入拒绝、2次合法不可达检验、14次有符号/无符号及超大整数带宽回归、不同长度和窗口不可达、端点、并列前驱、平方和/开根非度量反例。真实分类和幅值标准化实验见 results.json、reproduce.py，图的角色与尺寸见 figure-metadata.json。AI辅助选题、研究、写作及绘图，程序实际执行。
- 开稿核对460篇 catalog；与编辑距离、Hirschberg/LCS、Viterbi、光流及相位相关相邻旧题不同，本文核心为数值时间序列之间不乱序的局部伸缩配对及受限路径最优化。


