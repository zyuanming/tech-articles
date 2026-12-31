# 资料与实验范围

- RISC-V International, RV32I Base Integer Instruction Set, Version 2.1：<https://docs.riscv.org/reference/isa/unpriv/rv32.html>。用于ADD与LW的架构语义、x0固定为零、32位寄存器和地址的基本定义；RISC-V ISA不规定本篇采用的五级流水线实现。
- Cornell University CS3410 2018 Spring, Pipelining：<https://www.cs.cornell.edu/courses/cs3410/2018sp/schedule/slides/07-pipeline-pre.pdf>，五级流水线、数据旁路及load-use检测教学资料。图均为本篇程序原创，不复制讲义图。
- 本篇离散教学仿真：每级一周期，单发射/顺序处理/顺序写回，只有ADD和对预设对齐地址的LW，分离指令与数据访问，无异常、分支、中断、缓存未命中或其他结构冒险。每周期W先更新寄存器，D再读取；E输入来自前周期已保存的阶段间结果；M加载结果于周期末可用。无旁路时D等待所有E/M中的匹配生产者完成W，有旁路时D等待E中的匹配LW并在E按最新结果优先选择。D暂停同时保持F，向E插入空槽。
- 实验环境 Python 3.12.16、NumPy 2.3.5、Matplotlib 3.10.8、Pillow、Noto Sans CJK Regular。运行 `python reproduce.py` 生成18幅图、results.json与元数据；固定随机种子822，250组5797条指令，LW固定基址x31=100与0、4、8、12偏移，针对每组两种流水线模型对照顺序执行参考最终寄存器。没有真实CPU运行或基准测试。所有图为原创模型真实仿真/机理示意，无第三方图片。AI辅助写作、绘图与校验；数值实际运行。正文原创许可遵循仓库 LICENSE-CONTENT。
- 409篇旧文去重：旧分支预测文章重点为控制流预测与猜错后的影响，微程序文章重点为微操作；未找到本文主题RAW数据依赖、旁路与加载使用暂停的重复核心。本篇不讨论猜测执行、侧信道或攻击。
