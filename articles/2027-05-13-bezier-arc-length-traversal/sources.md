# 来源、实验和查重说明

- Michigan Technological University, C.-K. Shene, [Derivatives of a Bézier Curve](https://pages.mtu.edu/~shene/COURSES/cs3621/NOTES/spline/Bezier/bezier-der.html)，支持普通n次Bezier导数由n倍相邻控制点之差构成的低一阶Bezier及接点连续性。本文自行逐项微分、原创图形与程序，没有复制课程图。
- Eric W. Weisstein, [Arc Length](https://mathworld.wolfram.com/ArcLength.html)，Wolfram MathWorld，支持参数曲线弧长是速度大小积分的定义。其图像未复用。
- [SciPy integrate.quad](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.quad.html)，官方文档，支持QUADPACK实现及绝对/相对容差意义；该调用仅作独立数值参考。实际环境Python 3、NumPy、SciPy 1.17.0、Pillow、Matplotlib，固定随机种子818。
- 20幅图全部为原创数学曲线、静态路径标点与真实程序结果；无真实游戏、素材或外部图像，AI辅助研究、写作、程序和原创图，实际运行。自适应Simpson每表总绝对预算1e−9，局部细分深度24，逆解残差1e−9及最多64迭代，数值分支和异常条件见程序。48随机曲线/816反解位置以幂基导数和QUADPACK独立积分核对，控制多边形长度和弦长另作几何界验证。仅普通有限坐标二维三次Bezier教学模型，非引擎性能或真实物理运动测试。
- 核心去重：开稿441篇，旧[Bezier从插值出发](../2026-10-09-bezier-from-lerp/read.md)、[汽车曲线与控制点](../2026-10-10-bezier-car-curves/read.md)已简述等参数速度问题与里程表方法，但核心为曲线生成、控制点和连接；[辛普森公式](../2026-10-24-simpson-three-samples/read.md)解释权重来源。本篇专门解决弧长积分估计、单调逆解、两类误差、等弧与等弦区别、尖点和多段零长边界，带独立数值和几何检验，非重复曲线基础或积分公式推导。前置仅向量与简单导数；贯穿x=8t³及完整主三次曲线，读者可复现真实里程和反查t。不能推出加速度连续、真实设备匀速或通用误差保证。
