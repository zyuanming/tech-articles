# 来源与复现

- MIT OpenCourseWare, [6.006 Fall 2011 Lecture 7: Counting Sort, Radix Sort, Lower Bounds for Sorting](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/resources/lecture-7-counting-sort-radix-sort-lower-bounds-for-sorting/)，原课程讲义支持比较决策树下界、逐低位稳定排序、计数排序与时间复杂度模型。本文全部数据与插图自行设计，不复用讲义的例子或图。
- NVIDIA CUDA Core Compute Libraries, [cub::BlockRadixSort](https://nvidia.github.io/cccl/unstable/cub/api/classcub_1_1BlockRadixSort.html)，官方API说明支持稳定性、固定宽有符号整数符号位翻转、浮点位型转换与NaN/正负零的特殊约定。本文没有实际运行CUDA，不推断该库的算法内部轮次、空间或性能，也不复制官方代码与图。文中关于浮点仅说明需要先定义排序语义。
- Python官方 [Sorting HOW TO](https://docs.python.org/3/howto/sorting.html)，内建sorted支持键函数和稳定排序。复现脚本使用它作为独立输出顺序oracle，而非复用自写计数/散布逻辑。
- 原创20幅Pillow教学图，数据、键及记录标签来自本文自设计案例和实际运行的程序，非外部照片、非历史硬件模拟。AI辅助研究、写作与绘图。实际固定种子947的1845组小用例、300000条大实验记录访问对照（同一10万条输入分别运行3种配置）见results.json；3种配置统计指标仅包括计数记录遍历、散布记录遍历、前缀桶遍历，不是所有指令数、真实内存占用或墙钟时间。
- 开稿时主干426篇catalog去重：已有2027-02-23-counting-sort及其他比较排序、外部归并排序主题。本文核心是多轮稳定低位排序的归纳原理、记录scatter和固定宽二补码排序转换，而非重复介绍整键计数排序。前置知识为十进制位值和整数数组，八记录贯穿；读后能手动执行三轮LSD并实现稳定计数scatter。本篇不推断GPU/CPU性能、不实现浮点/语言特定字符串校对。
