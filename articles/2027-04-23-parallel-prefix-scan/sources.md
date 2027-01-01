# 来源、实验及选题核查

- W. Daniel Hillis、Guy L. Steele Jr. (1986), [Data Parallel Algorithms](https://doi.org/10.1145/7902.7903)，Communications of the ACM 29(12), 1170–1183，[原论文](https://pages.cs.wisc.edu/~markhill/restricted/cacm86_data_parallel.pdf)。支持数据并行计算与扫描思想，不复制原图或代码。
- Guy E. Blelloch (1990), [Prefix Sums and Their Applications, CMU-CS-90-190](https://www.cs.cmu.edu/afs/cs.cmu.edu/project/scandal/public/papers/CMU-CS-90-190.html)，卡内基梅隆大学技术报告，1990年11月；[作者章节PDF](https://www.cs.cmu.edu/~guyb/papers/Ble93.pdf)。支持有序结合运算的包含/独占扫描、单位元、上扫与下扫、工作与深度模型。
- Mark Harris, Shubhabrata Sengupta, John D. Owens, [GPU Gems 3 第39章 Parallel Prefix Sum (Scan) with CUDA](https://developer.nvidia.com/gpugems/gpugems3/part-vi-gpu-computing/chapter-39-parallel-prefix-sum-scan-cuda)，NVIDIA官方工程文档，支持Hillis–Steele倍增双缓冲、工作高效的树扫描、分块局部扫描/块总和/均匀加法及流紧凑化。本文伪码独立撰写、19幅图均原创示意或复现实测数组，不复用原文图/代码、不引用其历史GPU性能。
- Python3.12.16实际运行；算法用普通循环模拟并行依赖，不运行GPU程序，不测速度。穷举标记、独立前缀sum/slice或join，随机种子490及矩阵种子491，分块及错误更新案例、浮点案例均由reproduce.py执行并记录在results.json。AI辅助研究、写作及作图。
- 查重：开稿catalog共421篇，旧2026-10-12-fenwick-binary-ledger讲动态前缀查询和更新，2027-01-25-parallel-critical-path讲任务调度依赖，非本文静态数组批量并行前缀扫描、紧凑化和GPU块边界。前置只需数组、下标与整数加法；贯穿八个对象小例。读者能手算exclusive/散写、两种扫描、分块映射，并复现测试。不能从模型推出真实GPU耗时、实际引擎实现或浮点逐位一致。
