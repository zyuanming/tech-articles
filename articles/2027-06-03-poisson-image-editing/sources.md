# 出处、实验及图像范围

- Patrick Pérez, Michel Gangnet, Andrew Blake, [Poisson Image Editing](https://doi.org/10.1145/882262.882269), ACM Transactions on Graphics 22(3), 313–318, 2003年。[原论文存档](https://www.cs.princeton.edu/courses/archive/fall10/cos526/papers/perez03.pdf)；[University of Edinburgh 论文记录](https://www.inf.ed.ac.uk/publications/report/1094.html)。支持依据引导梯度和固定Dirichlet边界的最小二乘、泊松方程、离散邻接、源梯度及混合梯度图像编辑。本文独立推导并实现四邻域灰度模型，未复制原论文图、原例图像或源码。
- [SciPy spsolve](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.spsolve.html)、[NumPy lstsq](https://numpy.org/doc/stable/reference/generated/numpy.linalg.lstsq.html)、[SciPy distance_transform_edt](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.distance_transform_edt.html) 是实际稀疏求解、独立基于邻边的稠密最小二乘参考及羽化距离的API。
- 真实公有领域照片：United States Coast Guard, [USCGJones Point 2.jpg](https://commons.wikimedia.org/w/index.php?title=File:USCGJones_Point_2.jpg&oldid=1318388919)，1961-10-09，修复前的Jones Point灯塔，美国弗吉尼亚州Alexandria；美国联邦政府作品 [PD-USGov-USCG](https://commons.wikimedia.org/wiki/Template:PD-USGov-USCG)。[原件JPEG](https://upload.wikimedia.org/wikipedia/commons/2/29/USCGJones_Point_2.jpg) 801×617，沿用本仓库[已存原件](../2027-03-09-sobel-scharr/originals/photos/jones-point.jpg)，实测SHA1 c7392271a3d198a7fbf5f428ac310adb322b1a93。正文图14–17针对照片实际灰度解码、缩小至240×185、人工亮斑硬贴或泊松重建、局部裁切；不改变原件，不是实际现场发生的光照、不伪称实拍物体或历史照片修复。照片及衍生图像数据维持公有领域身份。
- 其余15幅原创人工灰度数据/示意/计算结果。240×160亮斑与线性背景、椭圆遮罩、24像素距离羽化、五点一维手算、二维双未知点、常量源消失和角落边界样例均为人工模型。所有计算用浮点灰度数值，不声称是物理线性光；仅显示截断至0–1。固定遮罩外目标值、仅实际图内四邻边，每条无向边计一次目标，混合梯度按绝对值更大选择（并列源），目标函数不同，不能直接比较两模式的不同目标值。
- 固定种子20270102的160个随机遮罩、普通/混合两种模式共320次独立稠密邻边最小二乘参考；154随机遮罩触及整图边界，均值/最大差等实际记录见results.json；额外测试角落孤立点、空遮罩及9种非法输入（含全图遮罩、非有限与超安全范围绝对值>10⁶）和4次合法灰度边界/超显示范围回归。实际求解和方程残差、合成参考MSE、照片范围等均保存；无真实产品硬件/软件性能测试。AI辅助研究、写作及原创计算图，程序实际执行。
- 开稿核对462篇 catalog，与此前Laplacian pyramid blending、Wiener去卷积、普通图像融合等不同，本篇核心为由引导梯度最小化和固定目标边界推导离散泊松方程、稀疏求解及适用反例。


