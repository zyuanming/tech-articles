# 出处、实验及图像范围

- [MIT 6.854 Advanced Algorithms: Min Cost Flow](https://courses.csail.mit.edu/6.854/21/Notes/n10-mincostflow.html) 支持固定流量最优的负残量环判据、逐次最短增广、负环不变量、以势能重标边权及加速最短路。本文针对初始有向无环、整数单位容量的二分任务分配，独立给出1单位最短增广的分解论证。
- [University of Illinois: Minimum-Cost Flows](https://courses.grainger.illinois.edu/cs473/fa2022/notes/G-mincostflow.pdf) 支持最小费用流、残量图及逐次最短路径方法的算法背景。本文使用朴素 Bellman–Ford 每轮最短路，未复用外部代码或图片，不宣称实现势能Dijkstra的完整流程或其它任意图的最优算法。
- [Google OR-Tools Minimum Cost Flows](https://developers.google.com/optimization/flow/mincostflow) 与 [Assignment as a Minimum Cost Flow Problem](https://developers.google.com/optimization/flow/assignment_min_cost_flow) 支持容量、单位费用、源汇及以单位容量网络表达任务分配。本文未调用实际 OR-Tools、未与它比较测速。
- 全19幅原创网络、数值或实际算法记录。两人两任务贯穿人工成本[[1,4],[2,100]]，不是实际工资、工时、真实调度；A/B为工人，X/Y为任务，所有边容量1、费用可加。程序支持带缺边及负原始费用的初始DAG二分网络，不宣称适用任意初始负环、一般供需模型、无界容量、非线性费用或实际外部操作。输入矩阵需非空矩形、整数费用或None，需求非负整数或None，拒绝16种非法输入、8种合法含极端整数需求/费用回归；输入矩阵是代码中明确、已验证的人工值，实际费用最小化按固定需求或最大可行数量区分。不可行返回部分最大流及状态。
- 实际6×6种子111、随机180份种子20270102的1–5人/任务矩阵，含111份原始负费用；独立枚举对照最大数量/最小费用、763次固定需求及不可行状态。每次增广实际校验容量、守恒、成本和全残量负环，结果见reproduce.py/results.json；图中数值和图像角色详见figure-metadata.json。AI辅助研究、写作及编程绘图，实际运行，无真实个人或外部数据。
- 开稿核对461篇 catalog；与已有maxflow剩余容量/反向承诺、稳定匹配和最短路径等邻题不同，本篇核心是固定流量下费用优化、有符号撤销成本、负残量环判据及最便宜增广保持最优。


