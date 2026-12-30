# 来源与图像说明

1. Arm, *Condition Codes 1: Condition Flags and Codes*. [官方技术文章](https://developer.arm.com/community/arm-community-blogs/b/architectures-and-processors-blog/posts/condition-codes-1-condition-flags-and-codes)。实际架构的C、V、N、Z及加法有符号与无符号溢出的区别。本文8位串行全加器是独立逻辑模型，非Arm芯片实测。
2. WG14, N3096, ISO/IEC 9899:2023 工作草案（2023-04-01）。[公开标准草案](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3096.pdf)。§6.2.6.2整数表示，§6.3.1.1整数提升，§6.5第5段表达式异常/不可表示结果，§6.2.5 无符号运算。本文讨论 C23 的标准规则而非执行未定义行为。
3. Go, *The Go Programming Language Specification*. [官方规范](https://go.dev/ref/spec)，Integer types、Integer overflow、Constants。运行时固定宽度整数溢出与常量表示规则。
4. Python, *Built-in Types: Numeric Types and int.from_bytes*. [官方文档](https://docs.python.org/3/library/stdtypes.html#int.from_bytes)。Python整数及有符号字节解码，作为独立参考。

## 图片与实验

正文17张 `assets/01.png` 至 `assets/17.png` 全部来自本篇原创Python代码，真实逐位数值运算、算术示意及穷举统计，非芯片照片、游戏截图或任何第三方复制图。`figure-metadata.json` 对应每图职责和尺寸。`experiment.py` 使用明确8位逐位逻辑，精确整数参考使用 Python `int.from_bytes` 与不限位宽整数运算，核验全部65536对加法与减法、256个取反和256个符号扩展。在固定宽度模型中 C 是加法最高位进位（减法实现仅内部验证V，不给出通用架构借位约定），V 与精确数学范围独立校验。`results.json` 保存真实运行输出，Python版本列于其中。生成需要NumPy、Matplotlib、Pillow和Noto Sans CJK字体。

原创正文、数值及配图遵循仓库正文许可 CC BY 4.0；第三方文献只链接，不转存或复制其受版权保护图文。
