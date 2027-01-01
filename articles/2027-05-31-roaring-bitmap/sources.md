# 出处、实验及图像范围

- Samy Chambi, Daniel Lemire, Owen Kaser, Robert Godin, [Better bitmap performance with Roaring bitmaps](https://arxiv.org/abs/1402.6407)，2014年预印本，Software: Practice and Experience 46(5), 2016；[作者论文发表页](https://lemire.me/en/publication/arxiv14026407/)。支持32位编号高低16位分块、有序数组/位图混合、4096界限、交并逻辑与基数计数。本文独立教学实现，未复用论文图、源代码或论文测速数字。
- Daniel Lemire, Gregory Ssi-Yan-Kai, Owen Kaser, [Consistently faster and smaller compressed bitmaps with Roaring](https://arxiv.org/abs/1603.06549), Software: Practice and Experience 46(11), 1547–1569, 2016。支持run混合扩展与不同容器间运算。本文实际仅实现数组/位图求交并及成员查询、rank、select，run用于净数据及便携格式字节预算，不声称完整run算子。
- [Roaring Bitmap Format Specification](https://roaringbitmap.github.io/RoaringFormatSpec/)（[官方仓库](https://github.com/RoaringBitmap/RoaringFormatSpec)）支持32位无符号键与基数减1、非run 4096界限、8KiB位图及64位字偏移、run起点与长度减1、run推荐段数2047及合法格式允许更多段、两类cookie和有条件offset的序列化规则。本文按明确的非run头部8+8n+P、选择run时的相应头和载荷计算理论便携字节预算，不生成真实文件；仅净载荷更小才选run，非全局最优策略，实际格式有多种合法表示。未隐含选择特定第三方库的实际输出尺寸或Python内存使用。
- 实际人工数据：贯穿小集合A/B、6000对6000同key稠密偶数低值、六个低值混合查询、随机种子20270102下五种分布，种子45下120组随机集合交并及1888次成员/rank对照、1005次有效select排序参考及252次无效排名拒绝、6个容器基数边界和输入拒绝。数据全部人为生成，无真实个人编号、日志或其它敏感信息。Python list/int模拟64位机器字、内置set独立校验。计数分别是高位键比较、低位数组比较、64位字逻辑运算、小数组位探测/置位；不含排序/规范化、字分配、计数、抽取、复制等操作，不是设备测速。
- 全19幅原创教学和实际计算图；所有数据及操作计数、代码见 results.json、reproduce.py，角色及尺寸见 figure-metadata.json。AI辅助选题、研究、写作及绘图，实际程序执行。没有外来图。
- 开稿核对459篇 catalog，与现有Bloom/HyperLogLog、bitboard、CSR、哈希等相邻主题不同；本文核心为高16位精确分桶、16位容器策略与精确集合交并。


