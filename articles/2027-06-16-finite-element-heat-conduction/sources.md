# 出处、实验约定及图像范围

- University of Nebraska–Lincoln [Introduction to Finite Element Method](https://emweb.unl.edu/negahban/fem/fem.html)，一维导热、弱式、二节点线性单元局部矩阵、载荷向量和全局组装教学。N. Sukumar（UC Davis），2007-09-09，University of Houston iMechanica 托管 [Short Introduction to Finite Elements in One Dimension](https://imechanica.egr.uh.edu/sites/default/files/femintro.pdf)，一维Dirichlet边界值问题、测试函数及弱式；MIT Center for Bits and Atoms [Finite Elements](https://compute.cba.mit.edu/classes/864.26/NMM/FiniteElements.html)，局部线性基函数、稀疏矩阵结构与有限元基本思想。本文推导独立使用能量守恒、线性形函数及分部积分，没有复制官方课件图或源码。
- 全19图为原创物理几何示意及实际CPU计算，无第三方照片、设备、实验室测量或真实工程热设计。1D稳态、侧壁无热损失、理想材料接触、给定两端温度；轴向热流率Q单位W、线热源q单位W/m、c=kA单位W·m/K；图温显示°C，温差/梯度以K计。无源两材料模型x=0,1,2 m、c=2,4、T0=80 T1=20；串联热阻0.75 K/W、Q=80 W、界面40°C。
- 均匀热源模型1 m、c=2、q=12 W/m、端温20°C，解析T=20+3x(1−x)（x按米的数值），Q=−6+12x。2..128等分实际三对角求解、三点Gauss对温度L2及能量范数积分，与解析3h²/√30及√6 h的数值核查；这些收敛常数只适用于当前二次模型，非普适误差保证。错位网格0/.75/1.5/2保留材料界面x=1，跨界单元用真实分段c积分所得算术平均10/3，非物理串联等效3，实际节点/界面误差与物理/等效通量分别报告。
- 不均匀网格示例x=[0,.25,.75,1,1.75,2]，c=[2,2,4,4,3]，q=[0,8,−4,12,0]，端温55/20。独立物理解析积分Fraction得Q0=45、Q_end=57 W；实际残差与边界流匹配。种子20270102、240随机案例1711节点，独立有理数分段积分、另一稠密矩阵组装+求解、温度/边界反力/总热量平衡核对；15非法及扩展精度2越界（平台支持时）、合法NumPy无符号通过。数值域与接口契约见正文，没有声称任意极限参数准确、稳定或物理可行；非武器、非真实设备。
- 完整实算代码/结果/图片职责reproduce.py、results.json、figure-metadata.json。核查475旧目录条目；区别旧热传导概述、线性系统消元、Poisson图像编辑与插值主题，本篇聚焦1D稳态热方程的弱式、局部线性有限元形函数、组装、边界和实际离散误差。AI辅助研究、原创写作、程序及图像生成，无虚构实测。

