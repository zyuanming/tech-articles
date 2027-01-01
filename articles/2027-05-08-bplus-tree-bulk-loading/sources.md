# 来源、实验和查重说明

- MySQL 8.0 Reference Manual, [Sorted Index Builds](https://dev.mysql.com/doc/refman/8.0/en/sorted-index-builds.html)，官方说明InnoDB收集索引记录、内存排序及临时段归并、自底向上批量构建、填充率作为提示。本文没有复刻实际引擎的右端页面、日志或并发机制，也没有使用官方图或代码。
- MySQL官方设计工作记录 [WL#7277 InnoDB: Bulk Load for Create Index](https://dev.mysql.com/worklog/task/?id=7277) 支持批量建树、自底向上及外部排序设计动机；这是工作规范而不是运行性能承诺，产品行为以上述手册为准。
- PostgreSQL 17 [CREATE INDEX](https://www.postgresql.org/docs/17/sql-createindex.html)，支持B树索引初次建立时的fillfactor和未来写入空间取舍。本文的80%目标和固定整数字段并非对其实现的模拟。
- Python [bisect](https://docs.python.org/3/library/bisect.html) 官方说明bisect_left、bisect_right的分界约定。模型只使用普通唯一整数键；查询校验用独立排序列表加bisect的边界，实际树以递归结构及完整叶链另行校验。
- 所有20图均为本文原创数学示意或实际Python教学实验。数据为人工整数键，没有第三方照片、图表或代码复用；Python/NumPy/Pillow/Matplotlib实际运行，种子264（小树）及901（10万偶数键随机顺序和新增奇数键），计数是模型逻辑页访问/修改、非真实磁盘I/O或性能基准，页字节预算仅用于确定容量。AI辅助写作、资料研究与绘图，程序真实执行。
- 核心去重：开稿时436篇，旧[数据库为什么少读页](../2026-10-10-btree-disk-pages/read.md)解释B/B+树的扇出、通常分裂与范围/删除；本文不重写其核心，而是专门讨论已有整批数据的排序后自底向上构建、叶与内部层的合法尾页均衡、目标装填和后续写入的对照实验。相邻旧LSM删除/WAL不属于本篇核心。前置为有序列表和简单整数除法，贯穿20键/7叶/2父/1根例，读者可独立构建和核验范围查找。无法推出任何具体数据库的实际I/O或通用最优fillfactor。
