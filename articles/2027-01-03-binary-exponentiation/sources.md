# 来源与图像权利

- [NIST Dictionary of Algorithms and Data Structures: repeated squaring](https://xlinux.nist.gov/dads/HTML/repeatedSquaring.html)：重复平方、基于二进制指数及乘法操作数复杂度；由本文独立编写推导与代码，不复制原文长段落或配图。
- [Python 3.12 官方文档 pow](https://docs.python.org/3.12/library/functions.html#pow)：三参数模幂语义。
- experiment.py：AI 辅助编写的原创实际整数模运算实验，逐次乘法与快速幂每次实际计数，比较 Python pow；所有边界测试和完整计算记录写入 measurements.json。十进制位数先用 floor(n log10(7))+1 计算，再在独立控制项中创建精确整数、断言 10^(d−1)≤7^n<10^d；这一控制不计入两种模幂算法的运算次数，不创建完整巨型十进制文本。
- actual-count、actual-small-steps、million-bits、growth-counts：实际计算或二进制数据；doubling-power、binary-thirteen、modular-reduction：原创示意及算例。非截屏，未复制第三方图。
- 本篇原创正文、实验与图示由 AI 辅助编写/绘制，按仓库 CC BY 4.0 内容许可发布；字体 Noto CJK。外部资料另有权利。
