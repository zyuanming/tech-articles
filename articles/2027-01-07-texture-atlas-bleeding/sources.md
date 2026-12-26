# 来源与图像权利

- [Khronos OpenGL 4.6 Core Specification](https://registry.khronos.org/OpenGL/specs/gl/glspec46.core.pdf)：纹理采样、过滤与整图 wrap 语义。本篇以规则相同的简化软件模型教学，不声称执行真实 OpenGL/GPU 渲染或精确模拟全部规范。
- [Unity 2022.3 Sprite Atlas](https://docs.unity3d.com/cn/2022.3/Manual/class-SpriteAtlas.html) 与 [Unity 6 Sprites.AtlasSettings.paddingPower](https://docs.unity3d.com/cn/6000.0/ScriptReference/Sprites.AtlasSettings-paddingPower.html)：精灵间距、低 mip 串色的缓解。不声称本文间距参数与某个 Unity 版本的具体打包实现等同。
- experiment.py：原创 AI 辅助数值模拟，17×16 原创星形和圆形图标、64×16图集、线性数字RGB双线性取样、不透明颜色；每级2×2盒式下采样、边缘区域分离、相邻区域相向边缘的每侧0/2/8列填充（A左边也复制相同宽度，B右侧为剩余空间），黑色空白填充对照，邻图改绿只比较固定边界点最大通道差。测量存浮点值及模型数组（显示结果转为8位），并非实际GPU输出。
- 8幅图完全由上述真实合成数据与坐标示意绘制，无第三方游戏截图或来源图像复制；全部原创图标、实验与正文按仓库 CC BY 4.0 内容许可，字体 Noto CJK。
