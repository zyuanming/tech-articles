# 来源与复算

## 选题去重和边界

开写前读取 catalog.json（375 篇）：GJK 文章以支持函数/单纯形搜索交集；碰撞冲量讲刚体响应；CCD 讨论帧与帧之间穿过墙；SAT 求解器的 SAT 是布尔可满足性，不是分离轴定理。本文解释二维凸多边形有限候选边法线、两方都检查、投影区间、接触约定与凸性限制，读者可用整数坐标手算一个真实反例。前置知识为平面坐标、点积、直线垂直和凸性。不推出最小穿透向量、接触点个数、3D 候选轴、CCD 或游戏引擎性能。

## 一手/官方资料

- David Eberly, [Intersection of Convex Objects: The Method of Separating Axes](https://www.geometrictools.com/Documentation/MethodOfSeparatingAxes.pdf)，第2节凸性与投影、第3节二维凸多边形分离、第4节实现；用于核对分离轴、边法线候选、投影区间与无需归一即可比较。文件为作者本人发布，正文不转载其图或长篇文字。
- University of Illinois 的 [Robotic Systems – Geometry](https://motion.cs.illinois.edu/RoboticSystems/Geometry.html)，凸多边形测试与边/包含测试方法，候选边法线和简单多边形适用边界。
- Box2D 官方 [Collision](https://box2d.org/documentation/md_collision.html)、[Geometry](https://box2d.org/documentation/group__geometry.html)，实际引擎的凸形状、碰撞接触接口与输入限制；文中没有宣称运行 Box2D 或复刻其内部实现。示例 SAT 不处理 rounded polygon、线段或圆。
- Erin Catto 官方博客 [Ghost Collisions](https://box2d.org/posts/2020/06/ghost-collisions/)，Box2D 的 SAT 与 Sutherland-Hodgman 裁剪背景，供理解相交布尔测试与接触点计算的区别。

## 实验及配图

所有17幅正文图是原创精确整数坐标的几何示意和实际运行结果，无游戏截图、第三方照片、外部图复制。AI 辅助写作、编写实验和可视化，采用实际 Python 整数计算（坐标、点积、叉积、端点判定）；NumPy 2.3.5、Matplotlib 3.10.8 用于可视化。原始输入和数据均由 experiment.py 固定生成。执行 `python experiment.py`；需要 Pillow、Noto Sans CJK 字体。随机种子为 20261231，Python random 生成整数点后取单调链凸包，不足3个非共线点时重新抽样。对 2000 对检查闭合凸多边形，独立几何 oracle 使用线段方向、共线点在段上和绕数包含，不调用 SAT/投影；不把该有限随机样本当成证明。差集凸包为完整 12 个顶点差的精确凸包，所有图形数据来自同一坐标体系。凹 U 形用另一组整数坐标显示缺口的反例，分成三个矩形也实际核对。点积尺度选择不等于实际距离；本篇不声称浮点精度保证。
