# 出处及实验范围

- Andrei Z. Broder, 1997, [On the Resemblance and Containment of Documents（论文原文扫描镜像）](https://skeptric.com/resources/broder97resemblance.pdf), Proceedings of Compression and Complexity of Sequences. 支持将文档相似、包含问题转化为特征集合与随机摘要的研究历史。本文讲解的多次独立最小秩方案为教学表示，不声称完全复现论文的所有采样机制、Rabin指纹或真实文档实验。
- A. Z. Broder, M. Charikar, A. M. Frieze, M. Mitzenmacher, [Min-Wise Independent Permutations](https://www.cs.princeton.edu/courses/archive/spring04/cos598B/bib/BroderCFM-minwise.pdf), JCSS 2000（STOC 1998先行版本）；[作者机构成果页](https://www.cs.princeton.edu/cass/publications.htm)。支持min-wise独立排列的精确定义、线性排列族并不自动满足性质。本文的模5例为原创实算穷举，不复制论文图表。
- Stanford CS246, [MinHash/LSH theory](https://snap.stanford.edu/class/cs246-2013/slides/04-lsh_theory.pdf)、[LSH banding](https://snap.stanford.edu/class/cs246-2013/slides/03-lsh.pdf)，支持Jaccard与MinHash相等概率及独立分带模型的推导。本文在正文中自行完整推导，无课件图复用。
- datasketch官方 [MinHash](https://ekzhu.com/datasketch/minhash.html) 与 [MinHash LSH](https://ekzhu.com/datasketch/lsh.html) 文档，支持选择签名长度、共享函数、合并、实际函数族近似、分带候选与精确复筛等说明。本文不调用datasketch，不做其版本实现或性能基准，教学程序仅用有限全集独立均匀排列。
- 19张图均为原创示意或实际计算结果，无外部文档抓取、私人数据或第三方图片。短句为人工创作；小集合A={a,b,c,d}、B={c,d,e}采用手选八次排列教学。其它数值为NumPy伪随机排列真实程序执行：种子20270102；500次独立试验、0至74全集、两个50项集合、交集25，签名前16/64/256格；五种交集10/25/35/40/45，集合各50项、100项全集、每类200次，每次64格，16×4与8×8分别比较。0至4域上的完整排列120种与仿射排列20种均实际穷举。LSH图仅为合成配对随机实验与理论概率，不是文档库实际搜索、设备速度或真实文章抄袭检测结果。直方图使用20等宽箱；比较共用轴。
- 256有序子集对×24排列的全穷举验证、并集签名恒等式、180个随机输入1897格独立标量参考、25无效输入拒绝（6项混合布尔原序列回归）、7项合法原序列/无符号或已转整数数组回归及NumPy有符号/无符号标量合法边界。模型明确有限整数域、空签名哨兵、兼容排列族要求；不等同完整工业哈希索引。脚本、数据、图元信息为reproduce.py、results.json、figure-metadata.json。AI辅助研究、原创撰写与绘图，程序真实运行。
- 开稿核对465篇目录，区别TF-IDF/分词、Bloom过滤器、HyperLogLog/CountMin、编辑距离，核心是共享随机排列最小值相等概率估计Jaccard与独立分带候选概率，读者可独立计算集合交并、一次签名和分带。不能从签名推出原始文档字节、语义、作者身份或抄袭证据。

