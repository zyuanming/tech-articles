# 数学来源与复算说明

- Grinstead & Snell, [Introduction to Probability](https://math.dartmouth.edu/~prob/prob/OLD/prob.pdf)，Chapter 3 birthday problem（独立均匀日期模型、互异结果计数）。
- University of Toronto, [Monte Carlo simulation of the birthday problem](https://utstat.utoronto.ca/keith/papers/birthdayproblem.pdf)，非均匀分布讨论以及随机模拟方法。本文全部模拟和图为原创独立结果，不转载来源插图。
- draw.py 采用 Python Fraction 精确计算，NumPy PCG64 固定随机种子 20261230，200000组各23个独立整数日期，分别排序判定是否重复、比较253对生日统计匹配人对，calculation.json 保留全部结果及精确分数。组六日模型枚举6³种结果并乘各抽取概率。本文不使用真实个人出生信息；第一图仅为首个有重复样本，不以该样本估计总体概率。非均匀模型仅教学反例，未分析真实出生统计。
- 正文及全部15幅原创计算图，CC BY 4.0；AI辅助研究、绘图、写作、验证。
