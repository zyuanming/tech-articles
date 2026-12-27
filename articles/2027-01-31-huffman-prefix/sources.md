# 来源和实验
- David A. Huffman, 1952 [A Method for the Construction of Minimum-Redundancy Codes, IEEE DOI](https://doi.org/10.1109/JRPROC.1952.273898)，[Stanford托管原文](https://web.stanford.edu/class/ee398a/handouts/papers/Huffman%20-%20Min%20Redundancy%20Codes%20-%20IRE52.pdf)，最少权重符号合并与最优前缀码的递归证明。本文未复制论文图片或段落。
- Cornell University [Recitation 26: Huffman coding](https://www.cs.cornell.edu/courses/cs312/2005sp/lectures/rec26.html)，前缀树、贪心构造与解码；CMU [Source Coding Theorem, Huffman coding](https://www.cs.cmu.edu/~aarti/Class/10704/lec8-srccodingHuffman.pdf)，前缀码最优性；Kraft不等式与树可行性。
- IETF [RFC1951](https://www.rfc-editor.org/rfc/rfc1951.html)，§3.1.1与§3.2.2–3.2.7，位打包顺序、前缀码、LZ77引用、固定/动态Huffman块。本文实验不是DEFLATE文件。
- Python render.py构造40个字母，seed31固定顺序，A16/B10/C6/D4/E4。建树后得到 A0/B10/C110/D1110/E1111；真实payload.bin为11字节（86有效位+2补0），另从实验读取有效位数，恢复原文；对5叶满二叉树最大深4，枚举所有1…4位长度组合并核对Kraft不等式，最低86；均匀8次频数成本96。无完整容器/码表开销、无真实数据压缩率。15幅自制教学图，无第三方图片。实验图按正文顺序有清晰教学功能；图像尺寸及说明见figure-metadata.json。
