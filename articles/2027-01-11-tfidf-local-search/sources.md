# 来源与复现实验
- [scikit-learn 文档](https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-term-weighting)：词频、带平滑的 IDF、L2 归一化、词袋法特征。链接为维护中的官方文档；本次实际运行版本固定为 1.8.0。
- [scikit-learn 1.8.0 源码](https://github.com/scikit-learn/scikit-learn/blob/1.8.0/sklearn/feature_extraction/text.py)，[1.8 cosine_similarity](https://scikit-learn.org/1.8/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html)：实现和零向量余弦行为。
- 实验输入：五条人工构造、以空格预分词的虚构笔记关键词序列，非真实项目数据。仅比较同一语料和查询在 use_idf=False/True 时的 L2 归一化余弦分数；权重带平滑，不取次线性 TF。主实验实际运行 scikit-learn 1.8.0、NumPy 2.3.5；实际版本、原始向量、分数与控制查询保存于 measurements.json。experiment.py 用 NumPy 独立矩阵运算校验库行为。
- ranking、corpus、counts、tf-cosine、df、idf、weighted、controls 均为从真实实验输入/数值生成的原创教学数据图；无第三方截图或素材，不是图形应用的实拍或线上搜索表现。render.py 读取 measurements.json 绘图，数字按显示精度舍入。Noto CJK 字体仅用于图中文字。
- 正文及原创图按仓库 CC BY 4.0；不复制 scikit-learn 源码。AI 辅助整理资料、编写实验和绘图、编辑与审读。
