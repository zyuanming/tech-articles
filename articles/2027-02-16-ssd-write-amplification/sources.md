# 技术来源、真实模拟与照片许可证

- Hyojun Kim 与 Seongjun Ahn，USENIX FAST 2008，[BPLRU: A Buffer Management Scheme for Improving Random Writes in Flash Storage](https://www.usenix.org/legacy/event/fast08/tech/full_papers/kim/kim_html/)，早期研究论文讨论NAND页读写与块擦除的差异、FTL逻辑到物理地址转换。本文不复制论文图。
- SNIA，[Increasing SSD Performance and Lifetime with Multi-stream Technology](https://www.snia.org/educational-library/increasing-ssd-performance-and-lifetime-multi-stream-technology-2016)，垃圾回收迁移有效页、擦除原块、写放大和数据更新频率分组。Micron技术简报 [Over Provisioning Micron Client SSDs](https://assets.micron.com/adobe/assets/urn%3Aaaid%3Aaem%3Aa9b6c2e2-2570-49b2-8731-6856d293f9f3/original/as/overprovisioning-client-ssds-in-storage-executive-windows-brief.pdf)，预留空间、后台回收与磨损均衡。另见厂商[SSD术语与概述](https://www.micron.com/about/micron-glossary/solid-state-drives)。没有复制相关图。
- draw.py 为作者原创内存仿真（不操作真实磁盘，不测量商业产品）：每块4页，3块8逻辑页示例中2个主机更新、2次内部搬迁、1次擦除；批量实验16逻辑页、5/6/8块，每份2000次改写，固定 Python Random seed 20261231，保存全部逻辑更新序列。初始填充不计入WAF；编程顺序按物理地址从小到大选未编程页，写入新版先更新逻辑映射。每个更新之后若空页≤4，选择有旧页且外部空页足够搬迁全部有效页的块（优先失效页最多、再按块号；每次主机更新最多回收一块）。搬迁先写后更新映射，保证所有16个逻辑页当前最新版及映射一致，再整块擦除旧块。候选块可部分编程；本规则仅为教学模型，不模拟掉电恢复、ECC、真实页字节数、多级存储单元编程、缓存、并行通道、TRIM、磨损均衡或其他产品行为。calculation.json保留全部状态、版本、命令、写入/擦除计数、搬迁统计及逐步写放大；无真实磁盘数据。12幅自制图及正文 CC BY 4.0，AI辅助研究、绘图、写作与验证。

## 真实硬件照片（各原许可保留）

- originals/photos/ssd.jpg — [Sandisk SSD and connectors.jpg](https://commons.wikimedia.org/wiki/File:Sandisk_SSD_and_connectors.jpg)，MichaelOpdenacker，2018-11-21，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，3696×2563 JPEG，SHA1 327d91692911a37ab80a610d2fd7ea69f0f183ab；未修改。
- originals/photos/nand.jpg — [SSD-Samsung-EVO-860-250Gb.jpg](https://commons.wikimedia.org/wiki/File:SSD-Samsung-EVO-860-250Gb.jpg)，Grumbler eburg，2023-02-10，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，1280×949 JPEG，SHA1 c0d24bfb6b2da00e7821a9879149986db7e8bf1e；未修改。
- originals/photos/controller.jpg — [Intel SSD.jpg](https://commons.wikimedia.org/wiki/File:Intel_SSD.jpg)，User5515，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)，1200×1600 JPEG，SHA1 5a214da43cfc748d49b9f5e751d2fb3f67beeae2；未修改。来源日期字段显示明显异常的“1 January 1000”，不据它做任何年代判断；仅依据来源说明用于展示控制器。
