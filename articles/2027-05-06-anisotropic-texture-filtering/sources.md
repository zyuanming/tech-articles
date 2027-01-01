# 来源与复现

- Paul S. Heckbert (1989), [Fundamentals of Texture Mapping and Image Warping](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/5504.html)，UC Berkeley技术报告UCB/CSD-89-516，[作者公开论文](https://www.cs.cmu.edu/~ph/texfund/texfund.pdf)。支持纹理映射几何与空间变化过滤、非均匀映射和抗混叠背景。本文独立推导到教学Jacobian、主轴和采样模型，不复制原论文附图或代码，也不宣称实现原论文特定EWA算法。
- Khronos [WebGL EXT_texture_filter_anisotropic specification](https://registry.khronos.org/webgl/extensions/EXT_texture_filter_anisotropic/)；Microsoft [Anisotropic Texture Filtering (Direct3D 9)](https://learn.microsoft.com/en-us/windows/win32/direct3d9/anisotropic-texture-filtering)。官方资料支持拉长纹理脚印、与线性/Mipmap组合、各向异性能力与上限参数等概念。本文CPU模型的SVD、LOD规则和等权中心布局为自定义教学近似，非GPU/API内部规定或厂商真实实现。
- W3C [Specification of sRGB](https://www.w3.org/Graphics/Color/srgb.pdf)，支持线性光与sRGB编码之间的分段转换；本文仅对最终灰度展示应用编码。
- 所有20幅原创静态图；512×512原创灰度棋盘周期纹理与分式透视数学坐标，0–1线性灰度过滤、sRGB OETF供显示，实际数值运行Python3.12.16、NumPy/Pillow/Matplotlib/Noto Sans CJK。不使用游戏、厂商或外部图片；未测GPU性能或真实指令/内存访问数。独立屏幕积分参考、64×64抽样复核、解析连续条纹积分和有限差分Jacobian验证固定种子513，所有实际结果见results.json。AI辅助研究、写作及绘图。
- 开稿时434篇catalog去重：已有2026-10-11-mipmaps-prefiltered-textures（普通预滤波Mipmap）与透视、纹理图集等主题。本文核心是非均匀拉伸的纹理脚印、奇异值主轴及沿长轴使用短尺度的各向异性近似，多种实际CPU采样与积分参考差异；非重复Mipmap基本概念。前置为像素单位、矩阵方向和加权平均，读后可手算8×2脚印、LOD和中心位置；不推断厂商内部行为、实际GPU性能或任意纹理质量。
