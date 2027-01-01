# 来源、查重与实验

- [Charles Crowley, Data Structures for Text Sequences](https://www.cs.unm.edu/~crowley/papers/sds.pdf)，报告封面日期1998-06-10；[片段表章节](https://www.cs.unm.edu/~crowley/papers/sds/node15.html)支持原始区/追加区、三字段引用、插入删除切分及连续插入合并。未复制其图或文字。
- [Peng Lyu, Text Buffer Reimplementation, 2018-03-23](https://code.visualstudio.com/blogs/2018/03/23/text-buffer-reimplementation)，VS Code作者官方工程总结，支持旧行数组的改造、新片段树中的多缓冲区、红黑树、子树长度/换行统计；[VS Code 1.21 release notes](https://code.visualstudio.com/updates/v1_21)印证新实现发布于该版本。未复用其图、代码或性能数字。
- [Unicode UTF FAQ](https://www.unicode.org/faq/utf_bom.html)支持UTF-8/16编码单元；[Unicode UAX #29](https://unicode.org/reports/tr29/)支持码点与用户感知字素簇边界的区分。
- 所有17幅正文图均为自行绘制的示意或由实际运行结果生成的可复现图；真实产品文档直接链接但没有复制未明确授权的图。本教学模型不是VS Code源码或性能基准、不测设备时间、不验证完整Unicode文本编辑。Python实验种子、输入、实际操作计数、状态和版本保存在results.json。AI辅助研究、撰写及绘图，程序实际执行。
- 选题核查：开稿前catalog共419篇，已有2026-10-10-undo-redo-time-machine（编辑历史/栈）、2027-03-10-ring-buffer（队列环状存储）、动态数组与扩容等相邻主题，与本文“原文不搬动的间接描述、片段切分及树索引”核心问题不同。读者仅需了解数组下标；贯穿ABC小例。读者可手算插入/删除与逻辑到物理位置换算，并运行随机对照。不能从模型推出VS Code真实性能、Unicode完整性或安全擦除。
