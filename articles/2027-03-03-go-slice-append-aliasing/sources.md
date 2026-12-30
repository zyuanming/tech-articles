# 资料与实验

## 题目范围与查重

已检查本批开写时 catalog.json 共 373 篇标题和 slug。2026-12-28-vector-amortized-growth 讨论 C++ vector 反复扩容的元素迁移量，不是 Go 切片共享底层存储。本文前置知识仅为数组下标与赋值；主例每次从 [10,20,30,40] 开始，追踪 append、容量控制、复制及返回值；读者可独立预测另一段切片的值。本文不推出具体堆栈位置、真实物理地址、固定扩容倍数、跨 goroutine 安全性或深复制保证。

## 一手参考

- Go 语言规范：[Array types](https://go.dev/ref/spec#Array_types)、[Slice types](https://go.dev/ref/spec#Slice_types)、[Slice expressions / Full slice expressions](https://go.dev/ref/spec#Full_slice_expressions)、[Appending to and copying slices](https://go.dev/ref/spec#Appending_and_copying_slices)、[Assignments](https://go.dev/ref/spec#Assignments)。用于数组/切片类型、共享底层数组、len/cap、下标及完整切片公式、append 重用/新存储和 copy 元素数等语义。
- Go 官方博客：[Go Slices: usage and internals](https://go.dev/blog/slices-intro)，用于切片由底层数组引用、长度、容量描述的概念模型。
- Go 官方博客：[Arrays, slices (and strings): The mechanics of 'append'](https://go.dev/blog/slices)，用于数组值语义、切片值传递、返回更新切片。
- Go 官方博客：[Robust generic functions on slices](https://go.dev/blog/generic-slice-functions)，用于函数改变切片长度需返回新切片及共享数据语义。

没有复制以上网站的图片或代码；正文解释、独立示例、实验代码及15张数据图由本次工作原创。图示不等同真实内存地址或调试器截图，使用指针相等性检查而非虚构地址。

## 复现

实验使用官方 Go 1.26.12 Linux amd64，下载发行件 SHA-256 为 625e6b3f7170876645a980a9c5813c1bba8b3182ba2d06f002b8dcbb599b9f1f，与官方 [发布元数据](https://go.dev/dl/?mode=json) 相符。运行 `go run example.go > results.json`；随后 Python 3 + Pillow（中文字体 Noto Sans CJK）执行 `python experiment.py` 生成图像。脚本使用实际 JSON 的值画图。不同实现的 out_cap 可能不同，不影响规范保证的行为。AI 辅助构思、解释、编写实验与可视化，人机审读及实际运行核对。
