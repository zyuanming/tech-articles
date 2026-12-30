# 技术来源、真实实验与图片许可

- Ecma International，[ECMA-130, Data interchange on read-only 120 mm optical data disks (CD-ROM), 2nd edition, June 1996](https://ecma-international.org/wp-content/uploads/ECMA-130_2nd_edition_june_1996.pdf)，[官方标准主页](https://ecma-international.org/publications-and-standards/standards/ecma-130/)。5.1.1测试光波长780±10nm；8.6介质折射率1.55±0.10；11.1至11.4轨道形状、间距、速度、4.3218Mbit/s；12节光电高频信号、衍射及检测；19节EFM、合并、同步和信道帧、翻转/不翻转规则；Annex D Table D.1提供0x00/0x01/0x05三个示例；Annex E给合并位限制、同步头唯一位置及低频分量考虑。本文未复制任何标准插图或整张标准码表。
- [US5638064A, Digital modulating/demodulating method and apparatus using same](https://patents.google.com/patent/US5638064A/en)，技术背景论述CD EFM以及d=2/k=10、3T与11T、8位数据到14位加3位的转换与连接位。没有转载专利图。
- draw.py 计算两束等振幅、相干、同反射初相光的理想干涉强度，λ0真空波长780nm，n=1.55为标准标称值（非实测），h=λ0/(4n)≈125.806nm；不等同于实际CD-ROM pit深度检测或精确衍射/伺服模型。对8至14位的全部二元字符串穷举满足内部相邻1间0数在2至10且不存在11个连续0的条件，只为说明受限码空间。使用标准表中三个示例检验0x01、0x05直拼跨界13个0错误，各合并串的游程由实际计算确认；010仅是游程可行选项（非实际DSV优化的唯一结果）；两种起始状态分别通过翻转读回确定性信道串，calculation.json保留计算结果。全部数据为原创建模示例，不读取用户或第三方音乐、光盘文件或实际轨道编码。1.2米/秒是标准速度范围的低端，用于理论长度换算。
- 12幅自制图及正文 CC BY 4.0；AI辅助研究、写作、绘图与验证。三张第三方原图的许可保留如下。

## 原图来源

- originals/photos/sem.jpg — [CD-ROM pressed pits.jpg](https://commons.wikimedia.org/wiki/File:CD-ROM_pressed_pits.jpg)，Shansov.net（[Tycho]），2023-01-03，CC0 1.0，1280×960，762711字节，原页对应文件SHA1 0a831ba4f0d0b3e84ea52f7289582f0bf981fbab；下载的是当前版本（上传者已调整亮度、对比度、降噪和添加比例尺，本文未再次改动）。作者说明铝层已剥离，SEM显示压制在聚碳酸酯上的凹坑。
- originals/photos/pits.jpg — [CD digital coding pits.jpg](https://commons.wikimedia.org/wiki/File:CD_digital_coding_pits.jpg)，Jan1959（J. Koopstra），2025-10-11，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，2036×2035，SHA1 9d0dafa33426bd4ec19ab91ecfe8fe4da1e44e53；未修改。
- originals/photos/drive.jpg — [CD drive lens.jpg](https://commons.wikimedia.org/wiki/File:CD_drive_lens.jpg)，Ioan Sameli，2004-02-29，[CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/)，1896×1315，SHA1 44dc1e27665b1f754b65a69e967723419973a757；原Flickr许可已获Commons复核，未修改。
