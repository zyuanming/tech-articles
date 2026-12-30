# 来源与复算

- NIST Dictionary of Algorithms and Data Structures, [Fisher-Yates shuffle](https://xlinux.nist.gov/dads/HTML/fisherYatesShuffle.html)，索引逐步收缩、原地交换、伪随机周期限制，以及1964年 Durstenfeld 引文。
- Richard Durstenfeld, *Algorithm 235: Random permutation*, Communications of the ACM, 7(7), p.420, July 1964；[原论文 DOI](https://doi.org/10.1145/364520.364540)，另有[含原算法及后续评论的汇编扫描](https://bitsavers.trailing-edge.com/pdf/acm/collected_algorithms_from_acm/Collected_Algorithms_from_ACM_Volume_2_Algorithms_221-492_1980.pdf)。
- Python [random — Generate pseudo-random numbers](https://docs.python.org/3/library/random.html)，randrange、shuffle 与伪随机数不适用安全目的的说明。脚本使用 Python Random 固定种子 20261230，120000 次错误算法后120000次正确算法；两组严格保留真实频数。
- draw.py 枚举3–6张互异牌的全部 n^n 错误选择序列及 n! 正确选择序列。排列频数是由实际交换生成的精确整数；随机模拟与数学枚举分别列于 calculation.json。假设每一步独立、均匀；物理洗牌并不等同于这一模型。
- 正文及15幅原创图表 CC BY 4.0，AI辅助研究、写作、绘制与验证。
