# 资料、范围与复算

## 查重和范围
开写前读取 catalog 377 篇：KMP/Boyer–Moore 命题是精确子串查找，Diff 讲文件行差异对齐，UTF-8 讲码元解析，TF-IDF 讲文档词频权重。本文关注按单位编辑成本给拼错的整个单词候选排序、动态规划和最少操作回溯，不等同词频排名、真实搜索引擎技术栈或行级 Diff。前置知识为字符串下标、加法、取最小；读后可手算一个表格状态、写出递推与回溯，理解代价和字符单位的边界。不推出拼写纠错的真实准确率、用户意图、完整 Damerau–Levenshtein 或 Unicode 字素簇实现。

## 官方/原始资料
- NIST DADS, [Levenshtein distance](https://xlinux.nist.gov/dads/HTML/Levenshtein.html)，三类编辑与 O(mn) 经典算法定义。
- Robert A. Wagner and Michael J. Fischer, [The String-to-String Correction Problem](https://doi.org/10.1145/321796.321811), Journal of the ACM 21(1), 168–173 (January 1974)；作者原文可在[公开学术存档](https://computingbiology.github.io/docs/wagner1974.pdf)阅读。支持任意编辑序列与有序对齐的关系、前缀递推、回溯与加权成本，不复制论文图或代码。
- Unicode Consortium, [UAX #15 – Unicode Normalization Forms](https://www.unicode.org/reports/tr15/) 与 [Normalization FAQ](https://www.unicode.org/faq/normalization.html)，规范等价序列与 NFC。
- Unicode Consortium, [UAX #29 – Unicode Text Segmentation](https://www.unicode.org/reports/tr29/)，扩展字素簇和用户感知字符边界；本篇只解释这一不同层次，不实现分割。
- Fred J. Damerau, [A Technique for Computer Detection and Correction of Spelling Errors](https://doi.org/10.1145/363958.363994), Communications of the ACM 7(3), 171–176 (1964)，经典相邻互换等拼写错误类型。本文只检查 form/from 的单个互换反例，不声称实现完整带交换距离算法。

## 实验与图像
实际 Python 3.12.16、Unicode 数据库 15.0.0、NumPy 2.3.5、Matplotlib 3.10.8，需 Pillow 和 Noto Sans CJK 字体。运行 `python experiment.py` 重新生成 JSON 和全部18图；词库八项固定，无随机数、无外部搜索服务。单位成本 DP 与 BFS 分别采用前缀矩阵与直接编辑整串状态，不共享递推算法；BFS 在二元字母表对全部长度0–4的31个字符串分别搜索到深度4，覆盖所有961有序对。任何这种长度的输入到目标，最多4步替换+插入/删除，搜索深度足以发现真正的最短路径，不限制中间串长度。对于主例代码回溯核对拼合输入/目标与编辑次数；朴素三分支递归不缓存且不提前匹配剪枝，1021是包含边界的调用数，30为完整表状态数，不是时间或性能倍数。带权插入2、删除/替换1的方向性对照实算输入→候选2、反向1，首行与首列按各自成本初始化。Unicode NFC 由标准库 unicodedata 实际执行，字节以 UTF-8 编码后进入同一距离函数，未实现字素簇分割；示例完全合成。

全部18幅图为本篇原创数学/算法计算图，无第三方截图、照片或授课图复制。图中的排行榜来自实际固定词库实验，不是仿造真实产品结果。AI 辅助研究、文字、程序及可视化，数据实际运行并复核。
