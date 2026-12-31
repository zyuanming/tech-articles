# 来源与复现

- [Linux Kernel documentation: Memory management concepts](https://docs.kernel.org/admin-guide/mm/concepts.html)：页表、TLB缓存、翻译工作集与较大页覆盖。实际平台的TLB和页表组织不同。
- [Linux Kernel documentation: Transparent Hugepage Support](https://docs.kernel.org/admin-guide/mm/transhuge.html)：大页翻译覆盖、mTHP、稀疏映射和分配权衡；本文不实施任何系统配置或真实大页分配。
- [Linux Kernel documentation: HugeTLB Pages](https://docs.kernel.org/admin-guide/mm/hugetlbpage.html)：不同体系结构所支持的页大小示例；不直接推导实际设备的TLB容量。
- [Operating Systems: Three Easy Pieces, Chapter: Paging: Faster Translations (TLBs)](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-tlbs.pdf)，Remzi与Andrea Arpaci-Dusseau，作者官方公开章节，解释地址翻译缓存和局部性；没有转载图文。
- 全部18图为原创模型计算/结构示意。运行 `python reproduce.py`，依赖NumPy、Matplotlib、Pillow、Noto Sans CJK。模型每组均从空TLB开始，只对虚构的整数偏移做整除并用OrderedDict做全相联LRU；主例基址0满足所有四种页参数对齐，8字节元素对齐且不跨页；随机偏移只查询所属页号，不代表可能跨页的未对齐8字节访问，独立参照以相邻重访间的不同页数为判据；所有映射假定有效，不涉及现实硬件的映射、实际内存操作、权限问题、攻击或侧信道、事件计数、时间测量。4KiB或更大的页大小参数及固定8条容量并非任何具体CPU的规格。
