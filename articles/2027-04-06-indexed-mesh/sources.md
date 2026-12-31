# 来源与实验范围

- Khronos glTF 2.0 Specification，Meshes / Mesh Primitives / Primitive Attributes / Geometry：<https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html>。用于逐顶点属性访问器 count 一致、同一索引范围、无索引时隐含序列、索引整数类型及不得含该类型最大值的限制。本文非 glTF 文件生成器。
- Khronos OpenGL Wiki, Vertex Specification：<https://wikis.khronos.org/opengl/Vertex_Specification>。用于 OpenGL 的逐顶点属性与索引数组关系、共享同一索引；此为 Khronos 维护的原始 API 解释资料。
- 本文的数值、照片替代对象均为本篇原创程序计算/绘制的教学模型，无第三方图像或照片。无真实GPU或游戏性能实测。作者使用 AI 辅助写作、代码、实验绘图和校验，数学与数组实验实际执行。正文原创许可遵循仓库 LICENSE-CONTENT；图像由原程序绘制，不复制上述文档图。
- 可复现：Python 3.12.16、NumPy 2.3.5、Matplotlib 3.10.8、Pillow 与 Noto Sans CJK Regular，运行 `python reproduce.py`，生成 assets/、results.json、figure-metadata.json。顶点记录 float32，索引字节测量实际构造 NumPy uint16 或 uint32 数组，排除数组对象元数据。随机测试种子928、150组。法线方向由各面几何定义，光方向为(1,2,3)/√14，亮度为截断的点积；UV重心插值为三角形上位于平均顶点坐标的线性插值。
- 去重边界：旧稿《法线贴图为什么依赖切线空间》谈切线基、镜像和法线方向，提及索引拆分，但未以完整顶点记录的精确重建、索引空间代价及法线/UV反例为核心。本文重点为索引缓冲数据表示，不再推导切线基。
