# 来源与复现说明

- [WG21 C++ 工作草案 N4950，2023](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2023/n4950.pdf)，[vector.overview]、[vector.capacity]、[vector.modifiers]：末端摊还复杂度、容量与 reserve、重新分配的引用指针迭代器失效规则。标准不要求具体翻倍策略；并核对 [在线公开草案条款](https://eel.is/c++draft/vector.overview)、[容量](https://eel.is/c++draft/vector.capacity)、[插入规则](https://eel.is/c++draft/vector.modifiers)。N4950 PDF 链接作为历史出版物来源，本次直接核对的是在线公开草案文本。
- [GCC libstdc++ 官方接口文档](https://gcc.gnu.org/onlinedocs/libstdc%2B%2B/latest-doxygen/a07426.html)，辅助核对 size、capacity、reserve 语义。实际增长因子以本文运行记录为准。
- 实验在 Debian G++ 14.2.0-19 / libstdc++ 环境运行，命令 `g++ -std=c++20 -O2 probe.cpp -o vector-probe && ./vector-probe > measurements.csv`；自定义 Item 中 copy/move 都计数，新元素直接构造，每步元素值自检。本次普通追加 32 元素，总迁移构造计数 31；reserve(32) 后为 0。该计数不代表时间、内存字节搬运量或任何其他实现的行为。
- 原有三幅原创图由 `render.py` 使用计数 CSV 及教学模型生成，capacity.png、moves.png 的实际数据来自 measurements.csv，moves.png 中每次增加一格的 496 为算术模型；move.png 示意存储关系，不表示实际构造执行顺序。补充三幅图由 `extra_figures.py` 生成；per-event.png 与 reserved-unused.png 分别直接读取 measurements.csv 的单次搬迁计数、两组容量减去 size 的空位数；address.png 为地址关系示意，不表示实际内存地址。字体 Noto Sans CJK；Pillow 13.0.0。正文及原创图 CC BY 4.0，不重新授权第三方文档。AI 辅助研究、撰写及程序绘图。
