# 来源与图像说明

## 原始资料

1. Elijah Emerson, *Crowd Pathfinding and Steering Using Flow Field Tiles*, Game AI Pro, chapter 23 (2013). [作者原章 PDF](https://www.gameaipro.com/GameAIPro/GameAIPro_Chapter23_Crowd_Pathfinding_and_Steering_Using_Flow_Field_Tiles.pdf)。关于代价格、积分场、流向场、共享缓存和实际控制结构。本文是独立数学模型，原章文字、图片、地图与代码均未转载。
2. Cornell University, CS 2110, Graph Traversals. [课程材料](https://www.cs.cornell.edu/courses/cs2110/2026fa/lectures/lec22/)。BFS访问顺序及无权最短路层。
3. Cornell University, CS 4820, Shortest Paths and Bellman-Ford. [课程讲义](https://www.cs.cornell.edu/courses/cs4820/2025sp/notes/08-BellmanFord.pdf)。非负边权使用Dijkstra、带权最短路定义。本文反向更新与例子的计算是独立推导。
4. Godot Engine 4.3, AStarGrid2D. [官方文档](https://docs.godotengine.org/en/4.3/classes/class_astargrid2d.html)。对角移动选项含周边有任意障碍即不允许对角穿越的规则。本文自行实现四邻和八邻图，非Godot实际运行。

## 实验与所有17张图

所有 `assets/01.png` 至 `assets/17.png` 均为本文自有 Python/NumPy/Matplotlib 生成的数值实验图，未复制第三方游戏截图或书籍插图。图示不等于实际GPU、游戏引擎或真实大规模群体运动测试。`figure-metadata.json` 逐图记录图像职责与尺寸。`experiment.py` 独立建图、运行并核对结果，`results.json` 保存真实数值输出。生成需要 Python、NumPy、Matplotlib、Pillow 与 Noto Sans CJK 字体。

主图中的障碍网格、坐标、费用和随机样本均为本文原创。随机验证固定种子20261231，Floyd–Warshall通过逐对顶点重新构造前向边计算全对距离，不依赖BFS或Dijkstra的邻格松弛逻辑。节点出队是操作计数而非性能计时，不能直接换算加速倍数。

原创文字及图按照仓库正文许可 CC BY 4.0 发布；第三方链接文献保留权利人的原有许可。
