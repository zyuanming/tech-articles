# 出处、实验及图像范围

- Diederik P. Kingma and Jimmy Ba, [Adam: A Method for Stochastic Optimization](https://arxiv.org/abs/1412.6980)，2014年预印本、ICLR 2015。[论文存档](https://www.cl.cam.ac.uk/~ey204/teaching/ACS/R244_2018_2019/papers/kingma_ICLR_2015.pdf)。支持算法1逐参数一阶/二阶原始矩、从0开始的偏差修正、epsilon置于修正后平方根外、常用默认参数以及相关优化器关系。本文独立编写算法1实例、有限历史权重参考和凸二次函数，未复制原论文图、代码或训练数据，也不将论文结论泛化到所有模型/超参数。
- [PyTorch Adam](https://docs.pytorch.org/docs/stable/generated/torch.optim.Adam.html)、[PyTorch RMSprop](https://docs.pytorch.org/docs/stable/generated/torch.optim.RMSprop.html)、[PyTorch AdamW](https://docs.pytorch.org/docs/stable/generated/torch.optim.AdamW.html) 为算法及epsilon、动量、权重衰减约定参照。实际实验为NumPy独立实现，不调用这些库，不宣称复现其全部选项/版本边界。动量明确定义为EMA版，RMSProp式无均值中心化、动量及偏差修正，所有方法均无正则化。
- Sashank J. Reddi, Satyen Kale and Sanjiv Kumar, [On the Convergence of Adam and Beyond](https://arxiv.org/abs/1904.09237), ICLR 2018；[研究发表页](https://research.google/pubs/on-the-convergence-of-adam-and-beyond/) 支持部分优化场景存在Adam收敛问题及长期记忆变体的研究。本文不重现论文反例、不宣称任意损失/学习率都收敛。
- 全19幅原创教学数学图和真实计算结果，无真实训练模型/数据/个人信息。四步给定梯度[4,2,−3,0]，手算β1=.8、β2=.9、α=.1、ε=.01；尺度与正负反转等均为固定输入，非实际模型训练。2D凸二次目标L=10x²+0.1y²，初始(3,3)，基础学习率.09、120次准确梯度，EMA动量.9、RMSProp平方EMA及Adam β2=.99；对比仅在指定人工函数、名义学习率及迭代预算下成立，不代表算法充分调参后的全局排名。对数损失图仅显示下限1e−15（log10为−15），实际计算不截断。梯度噪声示意种子31、40项固定外部梯度，比较β1=.5/.9。
- 80份种子20270102的随机多维梯度序列，共1753步独立有限加权历史公式参考；13种非法输入拒绝；实现明确数值安全域及状态异常处理，实际数值/路径见reproduce.py、results.json，图的尺寸及职责见figure-metadata.json。AI辅助选题、研究、写作及原创绘图，程序真实执行。
- 开稿核对463篇 catalog；与旧共轭梯度、指数平滑、reverse autodiff等相邻内容不同，本篇核心为Adam的两个历史原始矩估计、零初始化偏差修正、按坐标自适应更新及其条件。


