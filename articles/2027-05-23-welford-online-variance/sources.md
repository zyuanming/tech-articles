# 出处、实验和素材范围

- B. P. Welford, [Note on a Method for Calculating Corrected Sums of Squares and Products](https://doi.org/10.1080/00401706.1962.10490022), Technometrics 4(3), 419–420, 1962 年 8 月。历史归属依据原论文元数据，本文使用独立的均值与中心平方和递推推导，没有复用论文图。
- T. F. Chan, G. H. Golub, R. J. LeVeque, [Algorithms for Computing the Sample Variance: Analysis and Recommendations](https://doi.org/10.1080/00031305.1983.10483115), The American Statistician 37(3), 242–247, 1983 年；[Yale 技术报告](https://www.cs.yale.edu/publications/techreports/tr222.pdf)。支持朴素公式的抵消风险、两遍法与成对更新方差的计算分析。本文独立推导组间校正项、提供分组合并的具体数据。
- Philippe Pébay, [Formulas for Robust, One-Pass Parallel Computation of Covariances and Arbitrary-Order Statistical Moments](https://www.sandia.gov/research/publications/details/formulas-for-robust-one-pass-parallel-computation-of-covariances-and-arbitr-2008-09-01/), Sandia Report SAND2008-6212, 2008。支持单遍、并行中心矩更新及分组合并的一般背景。
- [Python 官方统计文档](https://docs.python.org/3/library/statistics.html) 中 pvariance、variance、pstdev 和 stdev 的定义支持总体与校正样本方差口径；[浮点数运算说明](https://docs.python.org/3/tutorial/floatingpoint.html) 支持有限精度和输入舍入解释。本文以 Python 浮点操作与 Fraction 有理数执行，而非把库的实现冒充本文算法。
- 全部 19 幅图均为原创数值实验或手算示意，无第三方图像。帧耗时中的 120 帧稳定/抖动组、五点小例、180 帧负载切换都由明确给定的模拟数值生成，非真实手机、游戏或传感器性能记录；高偏置 10^12 和 10^16 仅为人工数值压力测试。图中单位按毫秒与毫秒平方定义；没有用模拟实验推出真实设备卡顿率或性能。
- reproduce.py 实际执行生成 results.json 及 figure-metadata.json。400 组有理数输入，包含空数据、单项、常量、随机切分；逐点更新和合并与独立两遍精确参考逐组相符。同输入转为可精确表示的 binary64，另记有限浮点误差样本最大值；它不是普适误差上界。随机基准、种子 1962、八分之一扰动、所有手算数据和实际示例见脚本与结果。AI 辅助研究、写作和程序绘图；计算实际运行。
- 开稿时核对 451 篇 catalog，相关旧稿有 PCA 方差解释、2027-04-05-compensated-summation 浮点补偿求和、2027-05-10-exponential-smoothing-time-constant 指数平滑；未见 Welford 一遍校正平方和与 Chan 合并组间项的独立主题。读者从均值、平方及完全平方公式出发，可以完成逐点手算、分组合并并识别浮点限制。

