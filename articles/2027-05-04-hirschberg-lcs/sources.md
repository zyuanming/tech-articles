# 来源与复现

- D. S. Hirschberg (1975), [A linear space algorithm for computing maximal common subsequences（作者公开原论文）](https://ics.uci.edu/~dhirschb/pubs/p341-hirschberg.pdf)，Communications of the ACM 18(6), 341–343，[ACM DOI 10.1145/360825.360861](https://doi.org/10.1145/360825.360861)。原作者的论文支持普通DP、线性空间长度行、正反向切点最大值、递归恢复及时间空间复杂度。本文自行选虚构短串、独立手算推导/例子、代码与插图，不复制论文图、代码和文本。
- [Dan Hirschberg's Publications（作者本人书目）](https://ics.uci.edu/~dhirschb/topic.html)，支持原论文发表背景。本文不宣称特定编辑器或Git的diff算法使用Hirschberg。
- 20幅原创Pillow计算教学图。Python 3.12.16，实际独立穷举所有0–5长度二值串3969对、400固定随机对、10特殊边界对以及1200×600实例；种子3151。逻辑空间统计仅计实际保留工作行单元，大测试关闭小例追踪副本；不测运行时间、内存字节/RSS。AI辅助研究、撰写和绘图。
- 开稿时432篇catalog查重：已有2027-03-07-edit-distance、2026-12-31-git-bisect-regression等不同核心问题。此前内容不同于Hirschberg恢复共同子序列。本篇以同一A/B短串手算前缀DP与正/反向行，展示非唯一最优切点；读后能复现递归和空间/时间账本。无需任何私密或外部文本。
