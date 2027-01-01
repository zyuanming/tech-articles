# 出处、实验约定及图像范围

- Chris Okasaki, [Purely Functional Data Structures, Chapter 2: Persistence](https://doi.org/10.1017/CBO9780511530104.003), Cambridge University Press, 1998。支持通过复制受影响节点、共享未改变的不可变节点来保持旧版本的原理。本篇独立设计四叉固定长度向量，不复制或改编书中受保护的图或代码。
- Clojure 官方 [Data Structures](https://clojure.org/reference/data_structures) 及上游 [PersistentVector.java](https://github.com/clojure/clojure/blob/master/src/jvm/clojure/lang/PersistentVector.java) 支持现实持久向量、32槽分支、5位片段及tail、追加、树高度管理等实现细节。本文只使用独立四叉固定长度教学模型，不复制官方源码或声称完整实现Clojure、Swift Array、文件持久化或操作系统COW。
- 全19图为原始数学/程序示意及真实Python实算结果。每节点为4槽不可变元组，内部保存子节点引用、叶保存整数；逻辑n不变，容量为至少n的最小正4次幂（n=0无树），非满尾部None，仅合法整数索引访问。模型使用普通list/tuple构建，最多65536项，元素0..65535只为手例内容，实际允许−10⁹..10⁹整数，NumPy整数转Python int，拒绝布尔及可变对象；合法接口契约见正文。
- 64元素实际修改45、从V0分支更新46、从V1分支更新5；单次新3/共享18节点，四版30唯一节点。同值复用完整向量；图15统计指定根集合可达的独立节点，并非实测Python垃圾回收或进程内存。九个容量级实际对象身份计数及新增逻辑槽数对比；实际list转tuple的临时槽、内存写非逻辑槽计数；槽位只计保留逻辑槽，排除对象头、额外容器、根引用、值对象、引用位宽、对齐与分配器，不能推导实际字节/速度比。
- 随机种子20270102，长度1/3/16/64/127，各220次随机历史分支更新（有意同值约1/5），保留221条历史根引用记录（同值更新可能同一根）；1100更新、3300随机历史读取、46631最终元素位置与独立完整平坦数组参考核对，16非法及空/填充/合法unsigned/原列表修改回归。统计平坦策略每次完整复制、树同值优化，正文另算平坦同值优化对比。真实执行文件reproduce.py、results.json、figure-metadata.json。
- 核查473已有目录条目。区别undo/redo命令记录、piece table、fork/COW、Git Merkle/对象共享、lazy segment tree，本文强调索引位片段、不可变节点的路径复制、同值与多根可达性。AI辅助研究、原创写作、程序及图像生成；没有第三方图片或虚构实机测量。

