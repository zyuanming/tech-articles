# 来源与实验范围

- Princeton Algorithms, 4th Edition, Directed Graphs：<https://algs4.cs.princeton.edu/42digraph/>；Kosaraju–Sharir SCC API：<https://algs4.cs.princeton.edu/code/javadoc/edu/princeton/cs/algs4/KosarajuSharirSCC.html>。用于强连通分量、反向图、缩点DAG、两遍DFS及线性复杂度。教材代码第一遍反向、第二遍原图；本文采用对称版本第一遍原图、第二遍反向图，自行实现，不复制教材代码或图。
- Python 3.12 graphlib 官方文档：<https://docs.python.org/3.12/library/graphlib.html>。TopologicalSorter 的输入映射为节点到前置节点集合；prepare可能抛CycleError，仍可取不被环阻塞的任务；循环报告是一个检测到的环而非全部环。真实执行此标准库，人工修正后执行玩具数值任务。非GNU Make、真实项目构建或耗时测试。
- Arthur B. Kahn (1962), Topological sorting of large networks, Communications of the ACM 5(11), 558–562：<https://doi.org/10.1145/368996.369025>。背景的入度队列思路；本文不声称本篇核心为Kahn，而是区别循环成员与下游阻塞以及SCC分组。
- 所有18幅原创图来自本篇实际代码或明确的结构示意，没有第三方素材。AI辅助写作、绘图及独立验证，实际运行实验，原创许可遵循仓库LICENSE-CONTENT。
- 环境：Python 3.12.16、NumPy 2.3.5、Matplotlib 3.10.8、Pillow、Noto Sans CJK Regular。运行 `python reproduce.py`。随机种子412，260组0至25点的任意有向图（部分强制DAG、含重复边/自环/空图）。节点对比较含自身、有序；缩点边去重后3259条，余节点集通过真实环成员可达性验证。依赖图为无多重边集合语义，节点及边均事先明确给出。算法日志仅为本文人工教学图，不涉及真实项目或外部系统。
- 412篇核心查重：旧《6个任务合计14秒，为什么4路并行也至少需要8秒？》已用Kahn入度方式和调度讲解依赖，故本篇不重复以拓扑排序为核心；只作为背景，主体是强连通分量、两遍DFS、残余节点不都处于环、以及缩点DAG。旧并查集和Quickselect仅命中Tarjan姓名，无SCC相同核心。
