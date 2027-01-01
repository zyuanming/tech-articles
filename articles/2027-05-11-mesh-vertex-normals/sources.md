# 来源、实验与查重说明

- Nelson Max (1999), [Weights for Computing Vertex Normals from Facet Normals](https://www.tandfonline.com/doi/abs/10.1080/10867651.1999.10487501), Journal of Graphics Tools 4(2), 1–6, DOI 10.1080/10867651.1999.10487501；[作者机构可读稿](https://escholarship.org/uc/item/7657d8h3)。支持由相邻面加权估计顶点法线、均匀/角度等既有方法和权重问题背景；本文独立计算三种普通权重与原创球网格，不复制Max特有权重公式、论文实验或附图。
- Microsoft Direct3D官方 [Face and Vertex Normal Vectors](https://learn.microsoft.com/en-us/windows/desktop/direct3d9/face-and-vertex-normal-vectors)，支持面/顶点法线、绕序和光照方向；文中采用正交CPU插值法线模型，不冒称Direct3D 9的顶点颜色插值管线。
- Microsoft官方 [D3DXVec3TransformNormal](https://learn.microsoft.com/en-us/windows/win32/direct3d10/d3d10-d3dxvec3transformnormal)，以及 [Khronos OpenGL specification 1.5, Section 2.11.3](https://registry.khronos.org/OpenGL/specs/gl/glspec15.pdf)支持法线逆转置及归一化，本文用列向量独立推导和测试。未使用API代码或图片。
- [W3C sRGB Specification](https://www.w3.org/Graphics/Color/srgb) 支持显示的非线性编码。线性Lambert教学光照和编码独立编写。
- 20幅全部为原创数学图或实际Python和NumPy CPU渲染结果，未使用真实游戏、模型、照片、第三方代码或论文图。AI辅助研究、写作和绘图，程序实际运行，单像素中心正交渲染240×240，独立顶点枚举、81个投影线性方程核验、100组逆转置正交核对，固定种子678。真实径向参考与解析球轮廓的范围见正文，非物理完整照明或真实GPU基准。
- 核心去重：开稿439篇已有法线贴图切线空间、八面体方向编码、Catmull–Clark几何细分、索引网格属性拆分等，分别关注表面细节映射、法线压缩、真实几何变化、顶点属性复用；本文核心是从邻接三角面估计顶点法线的权重选择、逐片元插值、非均匀采样与法线变换。前置只需向量、点积与加权平均，贯穿两个共享点三角形手算，可复算权重、插值或逆转置。不能推出任何权重在所有网格上普遍最优。
