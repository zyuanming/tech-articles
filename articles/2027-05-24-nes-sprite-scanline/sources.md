# 出处、素材和模型范围

- [NESdev Wiki: PPU sprite evaluation](https://www.nesdev.org/wiki/PPU_sprite_evaluation)：NESdev 社区依据硬件逆向整理的求值流程、次 OAM 32 字节、八个精灵输出单元、可见扫描线中的清表（点号1–64）、求值（65–256）、精灵抓取（257–320）及下一行使用信息；包含根据 Visual 2C02 研究提出的溢出标志硬件缺陷解释。本文不是逐时钟复刻，未模拟异常 OAM 地址、开关渲染、硬件错误、溢出标志等。
- [NESdev Wiki: OAM](https://www.nesdev.org/wiki/OAM) 及 [PPU programmer reference](https://www.nesdev.org/wiki/PPU_programmer_reference)：主表 64 条四字节记录、Y 坐标相差一行、图块编号/属性/X、8×8 与 8×16、次表、sprite 0 hit 等；本文不将 sprite 0 hit 冒称一般精灵碰撞。普通渲染范围和精灵获取时序、每条可见扫描线 341 PPU 点及 256 可见像素参照 [PPU rendering](https://www.nesdev.org/wiki/PPU_rendering)。
- [NESdev Wiki: PPU sprite priority](https://www.nesdev.org/wiki/PPU_sprite_priority)：较低 OAM 索引的非透明精灵像素优先、精灵颜色索引 0 透明，以及先确定精灵像素再决定与背景优先级的关系。本文简化的背景遮挡和透明模型仅测试所讨论的普通坐标场景。
- [Quietust: Visual 2C02](https://www.nesdev.org/wiki/Visual_2C02)，NTSC 2C02 PPU 晶体管级模拟器的说明和可追溯硬件逆向研究。本文只参考说明，未执行该模拟器或实机 ROM、卡带；仅原创几何图样与简化选择模型。
- 图 2 真实照片：Evan-Amos, [NES-Console-Set.jpg](https://commons.wikimedia.org/wiki/File:NES-Console-Set.jpg)，2013-10-13 摄影记录，当前文件为 2020-12-31 的去黄与恢复裁切版；Wikimedia Commons 页面权利人明确将作品发布到全球公有领域（若当地法律不允许，许可任何用途，不附额外条件）。实物为北美 Nintendo Entertainment System 主机及连接的手柄，而非日本红白外壳 Famicom。原始文件 [JPEG](https://upload.wikimedia.org/wikipedia/commons/8/82/NES-Console-Set.jpg)，5560×3020，3,042,449 字节，SHA-1 8d0cf0ec525cbd6ee1d38f2df5df29497455e61a、SHA-256 107254c2682fc3ae5f18dc35c7d8661711f4cd4e76931033538da19e4b22a17b，保留在 originals/photos/nes-console-set.jpg；图 2 对照片等比例缩放排版，不改变原件。照片只用于说明实际硬件外形，不作为精灵现象、芯片内部结构的实测依据。
- 其余 19 幅图为原创几何形状、抽象硬件结构或实际程序结果，没有取用商用游戏截图、图块、音频或 ROM。示意调色板为任意选色，不宣称是真实 NES RGB 值。原 9 个图块 8×8，X=8+24i，前八条 top=40，第九条 top=44，按每扫描线 8 条选择；9 帧软件顺序轮转、5 个组合物、透明条目和逻辑碰撞均为独立原创实验。选择模型仅覆盖正常 NTSC 渲染可见行，忽略左裁剪、调色板、溢出状态、异常寄存器操作、时序或 DMA 行为，不宣称逐时钟准确。
- reproduce.py 独立生成 20 图、results.json 以及 figure-metadata.json。以种子 6502 生成 200 组 0 至 64 项不同大小、顺序和坐标的记录，48000 条可见行选择与独立布尔矩阵累计计数算法完全一致；另对四幅具体图逐像素检验 245760 个颜色与选中归属一致。AABB 使用独立的半开矩形规则，检查有面积重叠和仅接触边界。验证为教学模型内部校验，不等同真实硬件测试。AI 辅助研究、写作与程序绘图，程序实际运行。
- 开稿时核对 452 篇 catalog：旧有光栅扫描线计算几何、骨骼/图集/抗锯齿，以及 vector-display 的显示方式等相邻题材；未见 NES 64 条 OAM、每扫描线八条选择及部分精灵漏画的独立问题。读者借助 9 个手算精灵从位置和属性表走到逐行选择、透明与优先合成，不用商业游戏素材；不能推出某个特定游戏或兼容硬件上漏画的原因。

