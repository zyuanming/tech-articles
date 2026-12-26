# 来源与素材许可

- [Linux fork(2)](https://man7.org/linux/man-pages/man2/fork.2.html)：Linux 以写时复制实现 fork，以及父/子进程各自的内存语义；仅链接和自行解释。
- [Linux 内核 proc 文档](https://docs.kernel.org/filesystems/proc.html)：每个进程内存映射统计、RSS、PSS 及共享/私有页面的定义。
- [Linux mmap(2)](https://man7.org/linux/man-pages/man2/mmap.2.html)：MAP_PRIVATE、MAP_SHARED、MAP_ANONYMOUS 的语义与 fork 继承。
- probe.c 和 shared-control.c：AI 辅助编写的原创、可复现实验，只访问各自产生的数据映射及各自 smaps。主实验真实运行于 Linux 6.18.64，GCC 14.2.0，4 KiB 普通页，禁用该映射上的透明大页。两组 CSV 是实际原始字段结果，去除非必要进程地址与标识，仅输出所测目标映射或对照值。
- actual-pss、real-values、pss-accounting、page-granularity、shared-control：基于实际测量或实测参数的原创可视化；shared-mappings、cow-page 为页映射教学示意，并非直接读取硬件页表或真实物理页编号。没有复制第三方插图。
- 正文及原创图、实验均由 AI 辅助制作，按仓库 CC BY 4.0 内容许可发布，排版使用 Noto CJK。外部文献另有权利。
