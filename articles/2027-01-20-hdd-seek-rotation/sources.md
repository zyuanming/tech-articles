# 来源、模型边界与权利

- [Seagate Barracuda 7200.7 Serial ATA Product Manual](https://www.seagate.com/content/dam/seagate/migrated-assets/staticfiles/support/disc/manuals/sata/100270024n.pdf#page=15)，Table 3 读取平均寻道8.5ms、平均旋转延迟4.16ms，§2.5同型号规格外圈最大持续读取58 MB/s，文章100 MB/s明确为另设教学参数，performance mode、驱动诊断测量与实际命令开销差异。文章引用指定旧款设备的规格，不泛化至所有硬盘。
- Remzi H. Arpaci-Dusseau, Andrea C. Arpaci-Dusseau, [Operating Systems: Three Easy Pieces, Hard Disk Drives](https://pages.cs.wisc.edu/~remzi/OSTEP/file-disks)，磁道、寻道、旋转和传输、SSTF/电梯变体和考虑旋转的 SPTF、现代OS对物理盘面映射的限制。本文独立画图，不复用教材图表。[MIT Martin Rinard OS课程笔记](https://people.csail.mit.edu/rinard/teaching/osnotes/h16.html)补充LOOK按最远未处理请求折返与SCAN到盘边界的命名区别。
- [IBM History: RAMAC](https://www.ibm.com/history/ramac)，首次随机访问磁盘、1956历史背景；[IBM Storage Innovation Executive Summit](https://www.ibm.com/support/pages/node/6159213)，350 Disk Unit 容量为500万个7位字符，正文不把历史字符单位直接等同现代字节。
- [IBM: What is a solid-state drive?](https://www.ibm.com/think/topics/solid-state-drives)，固态通常使用NAND闪存，本文不引用型号性能比较。

## 数值与示意

- 7200 RPM 单圈为60000/7200毫秒。均匀独立的相对角度平均半圈，单次平均8.5ms seek采用手册典型值，顺序数据传输速度假设十进制100,000,000 B/s（不是厂商实测值），4KiB=4096 B。模型不含缓存、控制、排队、跨磁道、接口限制，也不保证独立性，用同一参数比较连续16块与完全分散16块。几何结构示意不是工厂图纸，径向寻道线表示编号变化非实际机械弧形，磁道示例不代表具体LBA。
- 玩具队列：初始50，已全部到达的独立请求[130,20,160,55,90,5]；FIFO原到达顺序，SSTF按绝对编号差最小（平局较小编号），LOOK先服务较大号再反转到较小；每段绝对差求和，不当作真实时间；不模拟不断到达、读写依赖、设备内部调度、角度和LBA映射。反例A/B的寻道和旋转时间为人为选取且与7200RPM单圈8.333ms不矛盾。
- 11幅原创教学图、5幅真实图像，各图职责见figure-metadata.json。数值取自Fraction和实际队列计算。正文原创CC BY 4.0，不改变第三方权利。AI 辅助检索、撰写和绘图，数值代码实际执行。

## 原始照片

- [Open hard-drive.jpg](https://commons.wikimedia.org/wiki/File:Open_hard-drive.jpg)，Zzubnik，2008，作者释入公有领域（无法放弃版权的地区无条件授权），2428×2116，已开盖 IDE 盘，原图未改。
- [Rwheadmacro.jpg](https://commons.wikimedia.org/wiki/File:Rwheadmacro.jpg)，Alexdi（English Wikipedia），原上传2009，[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)，3702×2592；约1998富士通硬盘头，画面约2.0×3.0mm，原图未改。
- [Samsung HD753LJ 04-Actuator.jpg](https://commons.wikimedia.org/wiki/File:Samsung_HD753LJ_04-Actuator.jpg)，Christian Jansky，2008，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)，3872×2592，原图未改。
- [BRL61-IBM 305 RAMAC.jpeg](https://commons.wikimedia.org/wiki/File:BRL61-IBM_305_RAMAC.jpeg)，U.S. Army Red River Arsenal，PD-USGov，647×439；现行2006年Commons版本经上传者旋正和对比度调整，本次原样保存，不冒称未经任何历史处理的底片。
- [M.2 2230 M-key SSD in comparison with Micro-SD card.jpg](https://commons.wikimedia.org/wiki/File:M.2_2230_M-key_SSD_in_comparison_with_Micro-SD_card.jpg)，Phiarc，2021，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，4000×2848；现行文件2022年修改白平衡/畸变，本文原样保存。图片显示集成闪存与NVMe控制器的M.2 2230 SSD与MicroSD卡，不对速度作结论。
