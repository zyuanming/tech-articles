# 来源与实验范围

- MIT OpenCourseWare, 6.046J Introduction to Algorithms, Lecture 11: Augmenting Data Structures, Dynamic Order Statistics, Interval Trees：<https://www.ocw.mit.edu/courses/6-046j-introduction-to-algorithms-sma-5503-fall-2005/resources/lecture-11-augmenting-data-structures-dynamic-order-statistics-interval-trees/>。支持在平衡搜索树中增广子树最大结束位置的区间树思想；本篇实现自己的AVL版本、半开区间语义和枚举全部相交的剪枝，不逐字复制讲义或其图。
- Python bisect 3.12 官方文档：<https://docs.python.org/3.12/library/bisect.html>，用于排序起点后二分只划分按键顺序的概念。本篇不运行bisect，反例用实际时间轴展示只查询起点会漏掉长片段。
- 全部18图为本文原创人工时间轴/数据结构实际仿真，不是真实剪辑软件的运行截图或性能实测。AI辅助写作、图、程序与校验，数值实际执行，原创许可遵循仓库LICENSE-CONTENT。
- 环境：Python 3.12.16、NumPy 2.3.5、Matplotlib 3.10.8、Pillow、Noto Sans CJK Regular。运行 `python reproduce.py`。数据为有限整数时间刻度、合法半开区间、使用唯一ID，产品语义需独立设计；批量构建跳过空片段、insert拒绝空片段；空查询返回空，唯一ID由调用方维护，insert仅拦相同(s,ID)键。初始AVL平衡树由排序后中位数构造，动态插入删除维护高度与子树最大结束位置。随机种子894，3000次混合操作检查全部树不变量并核验867次查询，实际暴力检查237317条有效记录；比较完整中序记录和查询排序结果。另四种AVL失衡旋转、双子节点删除的确定性测试。额外包含相同起止不同ID、空片段、边界相接、稀疏规模、所有区间重叠、退化链、实际旋转的对照。计数指非空节点进入检查次数（包括剪枝根），非耗时或帧率。复杂度按固定成本的比较与字段更新、静态/AVL树结构计算。
- 416篇查重：无interval tree、区间树、maxEnd核心条目。旧扫描线讲事件处理先后，旧Fenwick/线段树聚合或区间更新，本篇为记录级重叠搜索、开始键与最大结束值增广、动态AVL维护，目标不同。
