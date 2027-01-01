# 出处、实验约定及图像范围

- W. M. McKeeman, [Algorithm 145: Adaptive numerical integration by Simpson's rule](https://doi.org/10.1145/355580.369102), Communications of the ACM, 1962；J. N. Lyness, [Notes on the Adaptive Simpson Quadrature Routine](https://doi.org/10.1145/321526.321537), Journal of the ACM 16(3), 483–495, 1969。支持本算法的历史来源与误差控制研究；没有直接复制论文代码或图像。
- Drexel University 数值分析课程讲义 [Adaptive Quadrature](https://www.math.drexel.edu/~rboyer/courses/math300_05/adaptive_int.pdf) 支持Simpson单段与两半差、约16倍的光滑误差缩放、除以15的误差估计、修正与容差递归；研究 [Automatic integration using asymptotically optimal adaptive Simpson quadrature](https://pmc.ncbi.nlm.nih.gov/articles/PMC5445539/) 给出有关自适应Simpson策略与区间组织的更深入理论。本文仅使用本文列出的教学算法，不等同于任何论文完整例程、可靠误差界或渐近最优策略。
- SciPy 官方 [scipy.integrate.quad](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.quad.html)：实际为QUADPACK接口，支持数值误差估计及预知困难位置，并明确列出相对积分区间很窄的脉冲状函数可能不被正确积分的例子。本文不是QUADPACK实现，也不宣称其采用Simpson算法；不是在比较不同真实库的性能。
- 全19幅为原创数学示意与Python程序实际计算，未使用第三方照片或论文原图。变量无物理单位。手算x⁴的单段、两半、精确积分及修正经Fraction验证。人工Gaussian中心.72、宽度参数.065，区间[0,1]，解析参考由erf得到；Lorentz峰中心.73及系数100，参考由arctan计算；折角|x−.37|用解析面积，窄三角峰中心.61、半宽.006，用三角形面积核对。均匀对照与自适应使用相同数量独立采样，均以Simpson粗细结果作1/15修正；这不是硬件速度比较。均匀网格也可比自适应更准确。
- 实际代码同时报告估计与解析参考的真实误差：Gaussian tol=1e−7满足教学停止判据但真实误差3.1057393e−7，主要来自[0,.5]叶；窄峰初始5次求值均为0，估计与返回值均0但解析积分.006，预知断点分段可改善，不是自动发现任意峰的保证。另有深度限制及相邻float64端点分辨率限制，均显式失败而非冒称满足容差。接口范围、误差与停止语义见正文；有限标量与float64安全教学范围是实现约定。
- 固定种子20270102：150随机0–7次有理系数多项式、精确Fraction反导积分独立参考、调用无重复及4L+1/叶区间覆盖核查，17非法输入拒绝，顺逆（包含叶方向）、零区间、两ULP分辨率及合法NumPy整数通过；平台支持扩展精度时额外验证longdouble容差边界与端点合并。完整实算数值、叶区间与样本在results.json；reproduce.py可重生成图，figure-metadata.json记录各图尺寸及独立职责。AI辅助研究、原创写作、程序与图像生成；没有伪造实物、实机测量或人工采集记录。
- 核查470已有目录条目；与先前Simpson三点积分公式本身区别是粗细近似误差估计、局部分配、实际停止失败与边界；不是对一般积分误差的无条件数学保证。

