# 资料、案例身份及许可
- E. H. Simpson 1951 [The Interpretation of Interaction in Contingency Tables](https://academic.oup.com/jrsssb/article/13/2/238/7026675)，原始论文的书目信息。历史背景参考 [Hernán、Clayton、Keiding 2011 原始研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC3147074/) 及 [Judea Pearl：Simpson’s Paradox: An Anatomy，R-264（1999年4月）](https://bayes.cs.ucla.edu/R264.pdf)。本文未复制来源内的图表或数据。
- [The Simpson's paradox unraveled（PubMed）](https://pubmed.ncbi.nlm.nih.gov/21454324/) 与 [Pearl report](https://bayes.cs.ucla.edu/R264.pdf)：不能从统计反转本身判断哪种调整适合因果问题，应明确影响关系、时序和分析目的。
- 本文 A/B、新老用户的全部人数为人工构造，仅用于解释数学；不是线上产品数据、随机试验、因果估计或效果承诺。experiment.py 使用 Python Fraction 精确验证汇总反转、分解和标准化；对共同目标老用户权重0%至100%取101个值验证 B>A。measurements.json 为实际计算输出。
- reversal、counts、mix、weighted、contributions、standardization、target 从实际输入和测量数据绘图；causal 为标明假想身份的时序与因果概念示意，不是统计推断出的关系图。
- 正文与原创素材依本库 CC BY 4.0；不使用第三方图片或产品数据。Noto CJK 字体只用于图中文字。AI 辅助资料研究、代码实现、绘图与编辑。
