# 出处、实验、图片及实现边界

- [CGAL Halfedge Data Structures 手册](https://doc.cgal.org/latest/HalfedgeDS/index.html) 支持半边为面/顶点/边连接关系的表示；对可定向二维流形及边界的适用范围。本文采用独立的整数索引方式，显式边界半边、origin为起点，而某些库使用终点字段或额外prev；并非声称各库字段完全相同。
- [CGAL HalfedgeDSHalfedge Concept Reference](https://doc.cgal.org/latest/HalfedgeDS/classHalfedgeDSHalfedge.html) 支持相反方向半边、沿面或开放区域的next、可选字段；[CGAL HalfedgeDS_items_decorator](https://doc.cgal.org/5.2.2/HalfedgeDS/classCGAL_1_1HalfedgeDS__items__decorator.html) 支持半边局部翻边操作的现代参考。本文独立推导局部重连，未复制官方图、源码或 API 实现。
- 全19幅原创拓扑示意与实际计算结果：两个单位方形三角面、显式边缘半边、局部翻边、4×4带孔规则网格、非流形示意及64×64人工格网实际访问计数。不是任何软件的真实操作截图，也无外来图像、真实个人数据或商业模型。图的坐标以数学逆时针为准，显示时将y轴反转使正y向上。图像角色与尺寸见 figure-metadata.json。
- 代码只处理本文明确的可定向、逆时针二维三角形网格，显式边界半边，检查退化、方向、重复有向边、非流形顶点扇区、翻边候选；不检测全局几何交叠，不声称完整的任意三维流形验证。64×64格网访问统计采用种子22的100个不同顶点；100次随机小网格合法翻边与往返采用种子20270102。对照独立由面顶点编号建立的无向边、顶点及面邻接集合、边界集合，以及全表扫描查邻居。访问记录数并非设备耗时；净索引字节模型不计 Python 容器或真实硬件布局。原始输入与测试输出见 reproduce.py、results.json。AI 辅助选题、写作及原创绘图，程序实际执行。
- 开稿核对456篇 catalog；与既有 Delaunay 生成、Euler 计数、mesh normals、indexed mesh、QEM 等几何或渲染问题不同，本文的核心是半边方向配对、next 环导航、顶点一环、边界表示及局部翻边的索引更新。


