# 出处、实验及图像范围

- Udi Manber and Gene Myers, [Suffix Arrays: A New Method for On-Line String Searches](https://doi.org/10.1137/0222058), SIAM Journal on Computing 22(5), 935–948, 1993 年 10 月。[论文保存版](https://users.cs.fiu.edu/~giri/teach/6936/S10/SuffixArrays_MyersManber.pdf)。支持后缀数组及前缀区间搜索、基于秩排序的构建、加入额外 LCP 信息后的改进检索复杂度。本文使用独立编写的比较排序版倍增 O(n log²n)，以及普通两次二分 O(m log n)，未将原论文的优化复杂度直接归到本文实跑程序。
- Toru Kasai, Gunho Lee, Hiroki Arimura, Setsuo Arikawa, Kunsoo Park, [Linear-Time Longest-Common-Prefix Computation in Suffix Arrays and Its Applications](https://doi.org/10.1007/3-540-48194-X_17), CPM 2001, LNCS 2089, 181–192；[圣保罗大学课程保存的原论文](https://users.ime.usp.br/~cris/aulas/19_1_6957/KasaiLAAP2001-LCP.pdf)。支持线性时间相邻 LCP 计算及公共前缀复用。本文按 LCP[0]=0、LCP[r]=前驱公共前缀长度的非空后缀数组约定独立推导实现，不复制论文图或正文。
- [James Aspnes, Yale University: Suffix Arrays](https://www.cs.yale.edu/homes/aspnes/pinewiki/SuffixArrays.html) 课程材料可交叉理解后缀数组空间、LCP 与重复片段、BWT 的相邻关系。本文不声称借后缀数组复现压缩算法。
- [Python Unicode HOWTO](https://docs.python.org/3/howto/unicode.html) 支持字符编码与 UTF-8 的变长表示。本文使用原始字节字母表，模式按字节精确匹配，示例中“香蕉香蕉”与裸 99 字节的偏移由程序实际计算，不实现 Unicode 规范化、字素簇或自然语言语义搜索。
- 全 20 幅均为原创数据结构图或实际计算结果，无外来图像。输入 banana、aaaaa、4096 个 a、00 FF 00、UTF-8 文本及固定种子 20270102 的 32768 字节四字母人工文本均明确记录；48 个长为 8 字节的模式生成规则、实际字节比较次数、命中计数和原文 SHA-256 保存于 results.json；没有下载或使用真实个人日志。紧凑 32 位索引及复制后缀的理论净字节体积是算术模型，并非 Python 对象内存或机器测速。查询比较统计不含构建索引时间，也没有将朴素扫描视作最优化单模式算法。
- 511 份二元短文本全部穷举模式，200 份种子 2001 的随机二进制短文本，共 18241 次查询；对照直接逐位置匹配、显式复制后缀独立排序、朴素相邻 LCP、所有起点对暴力求最长重复长度。测试、数值、图尺寸及角色见 reproduce.py、results.json、figure-metadata.json。AI 辅助选题研究、写作和绘图，程序实际执行。
- 开稿核对 454 篇 catalog，旧有 KMP/Boyer–Moore 单模式、Aho–Corasick 多模式自动机和 BWT 可逆聚簇等相关主题；本文核心是静态文本后缀起点排列、前缀区间索引、倍增秩与 Kasai 公共前缀复用，不重新讲解旧算法。

