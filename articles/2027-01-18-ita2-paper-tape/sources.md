# 来源、码元定义、素材权利

- [ITU-T Recommendation S.1 (03/1993), International Telegraph Alphabet No. 2](https://www.itu.int/rec/T-REC-S.1-199303-I)，[英文 PDF](https://www.itu.int/rec/dologin_pub.asp?id=T-REC-S.1-199303-I%21%21PDF-E&lang=e&type=items)；表1列出码元1至5，串行码元1先传。本文仅使用 A/R/O/M/Q/W 对应的数据组合及这几种的符号档对应项，加 LTRS/FIGS。Z=1、A=0（标准中的两个信号条件映射为本演示二进制状态）。标准的 Letter case/Figure case 两档和换档、行进控制要求支持本文；不复制完整标准表或原图。纸带实际方向因设备而异，示意按逻辑码元1至5不是实际装带说明。
- 1922 年《Encyclopædia Britannica》第12版第32卷“Telegraph”p.699 图2，[数字档案页](https://en.wikisource.org/wiki/Page:EB1922_-_Volume_32.djvu/725)、[原图](https://commons.wikimedia.org/wiki/File:EB1922_Telegraph_-_Murray_multiplex_transmitting_tape.jpg)，未知绘者；Commons 标记 PD-Britannica（美国1922出版公有领域）。该图只证早期 Murray multiplex 纸带，不据此断言其全部码型等于 1993 ITA2；原件812×188未修改。
- [ITU 1938 Cairo telegraph regulations, ITA No.2](https://search.itu.int/history/HistoryDigitalCollectionDocLibrary/1.35.48.en.100.pdf)：当时已记录国际电报字母 No.2 和起止元素。本文图09只说明数据元素和起止边界，不主张真实波形、信号电平、各元素时长、线路速率或所有机型实现。

## 实算

脚本 enc/dec 使用示例所需的 ITA2 子集。转换表（整数权重以码元1作为低位）：A=3, R=10, O=24, M=28, Q=23, W=19，数字/符号档对应 -、4、9、.、1、2；LTRS=31，FIGS=27。enc 显式开始发 LTRS，按输入状态决定何时发换档；dec 从字母档开始。该模型不实现国别扩展、空格自动换档、控制符显式打印、换档组合切换大小写系列等设备可选功能、字符起止、控制符全部集合或实际通讯。发送ROOM12A与模拟删除两个换档分别重新解码。测试输出见 experiment.json。图05/图08的孔型/序列计数均来自脚本。10张原创概念或数据教学图，无历史设备实拍伪造；五幅实物照片、一幅真实历史文献插图。正文原创 CC BY 4.0，不改变第三方权利。AI 辅助检索、撰写、绘图；示例代码实际运行。

## 其他原始照片（未修改）

- [Baudot Tape.JPG](https://commons.wikimedia.org/wiki/File:Baudot_Tape.JPG)，Ricardo Ferreira de Oliveira，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)，1280×960；Commons 旧注释指出倒置，现行版本2026-05-10 11:30旋转180度；本文原样保存现行271049字节文件，不逐孔解码。
- [T100S teleprinter.jpg](https://commons.wikimedia.org/wiki/File:T100S_teleprinter.jpg)，Jens Ohlig，2007，[CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/)，971×728；Flickr授权于2012年核验，展示真实五位带。
- [East German Teletype.jpg](https://commons.wikimedia.org/wiki/File:East_German_Teletype.jpg)，Autopilot，2022，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，2939×2204；原作者注明左为五位打孔机，拆壳展示机构。
- [1980-Paper Tape fromTeletype](https://commons.wikimedia.org/wiki/File:1980-Paper_Tape_fromTeletype_%28chadless,_5-level_Baudot%29-02.jpg)，Richstraka，2010，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)，1462×252；真纸带扫描含打印文字，作者仅推测 Model 28 设备。
- [PaperTapes-5and8Hole.jpg](https://commons.wikimedia.org/wiki/File:PaperTapes-5and8Hole.jpg)，TedColes，2010，作者释入公有领域（法律不许可时无条件授权），3484×2323；五与八位纸带真实对照，不推断具体编码。
