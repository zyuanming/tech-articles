# 来源与实验

## 选题去重
开写时全 catalog 376 篇，旧 PLL 讲相位锁定、HDD 寻道与旋转延迟讲存取时间，其他编码稿不讨论软盘磁记录 MFM 的位格交织和时钟标记。本文以连续零无转变矛盾、11001011 的 FM/MFM 对照、8192 段穷举和特定同步标记展开。读者前置知识为二进制、简单时间间隔与频率；读后能手算任意普通位串的 C、D 及相邻转变距离。本文不能推出实际 bit error rate、现代 HDD 编码、真实软驱 PLL 性能或所有磁盘格式容量。

## 原始技术资料
- Ecma International, [ECMA-99 1st edition, September 1985](https://ecma-international.org/wp-content/uploads/ECMA-99_1st_edition_september_1985.pdf)，第 6.1.1.1 节给出双频 FM 模式，第 6.1.1.2 与第 7.1 节给出普通 MFM 条件；第 6.1.4.1 记录同一标准的两种模式位格长度差一倍（151／75.5 微弧度），第 7.5.1–7.5.3 给出特定普通编码模式的实际间距允许区间，§7.12 定义 A1* 缺失 B3/B4 边界转变。正文计算另行自建，未转载标准图。另见[标准介绍页](https://ecma-international.org/publications-and-standards/standards/ecma-99/)。
- IBM, [IBM 5114 Maintenance Information Manual, Jan 1979, SY31-0551-1](https://computermuseum.informatik.uni-stuttgart.de/ftp/ibm/ibm5110/SY31-0551-1_IBM5114_MaintenanceInformationManual_Jan1979.pdf)，MFM Format Principles（PDF 第90页）说明 clock 抑制与磁化转变记录。原版厂商手册由 Stuttgart Computer Museum 保存，仅作事实参考未复制图。
- IBM, [5280 Diskette Drive Maintenance Information Manual, March 1980](https://bitsavers.org/pdf/ibm/5280/ce/SY31-0602-0_5280_Diskette_Drive_MIM_Mar80.pdf)，Theory / MFM Format Principles（PDF 第76页）：FM/MFM 转变、clock/data timing、密度关系。仅作事实参考。
- Ecma International, [ECMA-125 (1987)](https://ecma-international.org/publications-and-standards/standards/ecma-125/)，90 mm 软盘 MFM 记录标准，支持这里所讲技术与照片 3.5 英寸形式的关联；照片本身不证明拍摄对象按哪个标准格式化。

## 真实图像（原始 JPEG，不做任何编辑或压缩）
- originals/photos/01-floppy.jpg。Trav1085 / Travis，[Floppy disk 300 dpi.jpg](https://commons.wikimedia.org/w/index.php?title=File:Floppy_disk_300_dpi.jpg&oldid=1316008531)，2008 原始上传记录；作者公有领域声明（[许可说明](https://commons.wikimedia.org/wiki/Template:PD-user)），实际 1052×1104，540273 bytes，[原图文件](https://upload.wikimedia.org/wikipedia/commons/7/7e/Floppy_disk_300_dpi.jpg)，SHA-1 9fc3e2a6d4bddb7ae733b7854e368cdf33a5d63e。正面扫描实物。
- originals/photos/02-magnetic-disk.jpg。Peter Astbury / Wing045，[Magnetic disk.jpg](https://commons.wikimedia.org/w/index.php?title=File:Magnetic_disk.jpg&oldid=1180740202)，2011-05-19，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)，732×679，344345 bytes，[原图文件](https://upload.wikimedia.org/wikipedia/commons/7/79/Magnetic_disk.jpg)，SHA-1 63388671c286b1d81c63c91f96a2aed33dd6a4ce。3.5英寸软盘内部盘片。
- originals/photos/03-head.jpg。Sebastian Koppehel / SKopp，[Floppy disk drive read-write head.jpg](https://commons.wikimedia.org/w/index.php?title=File:Floppy_disk_drive_read-write_head.jpg&oldid=1254972383)，2007-09-14，[CC BY 3.0 Unported](https://creativecommons.org/licenses/by/3.0/)，1600×1200，258287 bytes，[原图文件](https://upload.wikimedia.org/wikipedia/commons/3/33/Floppy_disk_drive_read-write_head.jpg)，SHA-1 9afef730fb8fab504a17ef57e5628391daab541f。TEAC 3.5英寸软驱磁头。此照片按原许可保留，不属于文章自有内容许可。

其余14幅图片均为本次原创数值示意。图5以 tanh 台阶的导数示意可正可负的读回变化，不是实际模拟驱动器电磁参数；其余计算属于理想整数时间位格。固定 3% 的时钟周期误差采用 Python Fraction，已知训练零前缀、无 jitter、无缺脉冲；与真实数据分离器的模拟不同，不声称实现 PLL。枚举 2×2^12 普通片段、独立解码仅按转变位置集合读取并验证 C，无丢失/多插转变，统计内部相邻转变，不跨独立片段边界。A1* 普通解码拒绝是预期同步例。AI 辅助解释、研究、程序和图表；实验真实执行并验证。Python3、NumPy 2.3.5、Matplotlib 3.10.8、Pillow、Noto Sans CJK；运行 `python experiment.py` 即核验三张本地照片 SHA-1、生成图与 JSON。
