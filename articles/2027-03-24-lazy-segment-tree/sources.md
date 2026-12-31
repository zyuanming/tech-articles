# 来源与复现

- [AtCoder AC Library: Lazy Segtree](https://atcoder.github.io/ac-library/master/document_en/lazysegtree.html)：官方文档定义聚合结构、映射在结合运算上的分配性质、映射的闭包与恒等、函数组合顺序及 O(log n) 单次操作的前提。
- [AtCoder AC Library: Appendix](https://atcoder.github.io/ac-library/master/document_en/appendix.html)：固定大小整数溢出及数学结构的约束说明。
- 本篇使用自主编写的 Python 区间树，并未拷贝官方实现；所有16幅图是模型快照、数值示意及运行结果的原创绘制，无第三方照片或外部图像。运行 python reproduce.py（NumPy、Pillow、Matplotlib、Noto Sans CJK）。
- 随机参照为独立普通列表逐格更新，根总和每次核对，所有最终叶子逐个核对。访问数只计递归进入的相交节点；下传子节点应用映射计为常数工作，不单独算访问。随机列表元素数为所有操作区间长度总计（包含查询与更新），不是运行时间。图1中65536为直接逐项更新元素数而非列表的实测纳秒。
