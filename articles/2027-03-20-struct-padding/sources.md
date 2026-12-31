# 资料、实验与配图许可

- ISO C WG14 [N1570公开委员会草案](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf)，§6.7.2.1 结构成员顺序与未命名填充、§6.2.8 对齐、§6.5.3.4 sizeof/_Alignof、§7.19 offsetof、§6.2.5 数组连续元素。这里引用的是公开 C11 草案的背景条款，并非冒称 C17 正式文本。
- [System V AMD64 ABI](https://gitlab.com/x86-psABIs/x86-64-ABI/-/blob/master/x86-64-ABI/low-level-sys-info.tex) 公开源文档中的 scalar/aggregate 布局规定，支持本篇普通结构体成员对齐、整体对齐及尾填充的解释。本文另外实际测量本地目标的全部布局。
- GCC 14.2 [Common Type Attributes](https://gcc.gnu.org/onlinedocs/gcc-14.2.0/gcc/Common-Type-Attributes.html) 对整个结构体应用 packed 的语义；GCC [Common Variable Attributes](https://gcc.gnu.org/onlinedocs/gcc/Common-Variable-Attributes.html) 关于成员的 packed 与 aligned 扩展；本篇不把该扩展推广成 C 标准通用语义。
- 本地真实实验：GCC Debian 14.2.0-19，x86_64-linux-gnu，Linux，CHAR_BIT=8；编译参数 -std=c17 -O2 -Wall -Wextra。layout.c 由 reproduce.py 生成，compiler-output.txt 是程序实际输出数据、results.json 是解析和模型验算结果。未读取未初始化的 padding，未测硬件性能，64字节缓存行图为明确假设下的地址模型。

全部16张图由原创程序结合真实编译结果或明确的教学模型绘制；无网络图片或设备截图。正文、配图、实验代码经 AI 辅助撰写和实际运行，按仓库相应许可管理。
