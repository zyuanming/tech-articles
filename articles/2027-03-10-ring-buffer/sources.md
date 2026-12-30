# 来源与实验

## 查重及范围
开写前完整 catalog 380 篇：旧稿涉及栈与链表、动态数组扩容、缓存/深度缓冲、Atari 帧缓冲等，未发现环形 FIFO、空满二义性、一空槽/计数/累计序号及跨区段。前置知识为数组下标、取余和队列先入先出；读者可手算固定5槽的跨界流程、三个空满策略、批量跨界分段。本文不提供无锁/并发安全证明、固定宽度序号溢出实现、硬件 DMA 性能或运行时间基准。

## 原始与官方资料
- [Linux Kernel Circular Buffers](https://docs.kernel.org/core-api/circular-buffers.html)，What is a circular buffer?、Measuring power-of-2 buffers、Using memory barriers：双下标和一空槽、跨末尾分成两段、2次幂容量与位掩码、实际并发约束。本文使用 R/W 命名不同于内核 tail/head；只做单线程示例，不复制内核代码。
- [Zephyr ring buffer API](https://docs.zephyrproject.org/latest/doxygen/html/group__ring__buffer__apis.html)，用户可见容量与底层容量、put/get 与 claim API 连续区域长度的边界区别。本文仅介绍基础机制，不运行或复刻Zephyr接口。
- [Python 3.12 collections.deque](https://docs.python.org/3.12/library/collections.html#collections.deque)，无界 deque 用作独立队列参照、有界 deque 添加新元素时可丢弃最早元素的业务对照，以及普通 list.pop(0) 的移动成本。参照不使用 deque(maxlen) 的隐式丢弃，而显式检查长度后拒绝写入。
- [Python 3.12 Built-in Types -- numeric types](https://docs.python.org/3.12/library/stdtypes.html#numeric-types-int-float-complex)，Python int 任意精度含义，不将其直接套用固定宽度整数计数。

## 真实运行与图像
全19张图是原创的 Python 数值/数组状态图；无第三方截图、外部照片或软件界面复制。AI辅助撰写、实验与可视化，代码实际执行。Python 3.12.16、NumPy 2.3.5、Matplotlib 3.10.8、Pillow 与 Noto Sans CJK。运行 `python experiment.py` 重新生成全部图及 results.json。主例固定5个槽，三种环形队列（计数、预留一空槽、无界累计序号）都定义满时拒绝而非覆盖；有效占用与物理旧值分开标记。另有非循环线性指针、跨界逐项写入及有界deque旧值覆盖对照。读取旧值不擦除槽，演示的是数据有效性，不是清理或隐私机制。

随机种子20261231，逻辑容量{1,2,5,8}，各5000次读写尝试（写入概率0.54），三实现共用同一随机操作流，同一逻辑容量下 GapRing 物理槽数加1；oracle 是无界 collections.deque 加独立容量判定，逐步比较成功状态、取值、剩余FIFO及长度。共20,000操作、60,000实现状态比较；结果均无差异。wrap_counts 统计每次成功操作从最后一格回到0（容量1的跳回自身也是一次），本文图不把这个计数当作硬件功耗或时间。移位数为紧凑数组每删队首后剩余长度的模型计数，非实测机器内存拷贝/耗时。Python任意精度序号不断递增，未模拟固定宽度溢出，不宣称并发/无锁正确性。
