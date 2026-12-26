# 来源与复现实验

- Chris Green, Valve, *Improved Alpha-Tested Magnification for Vector Textures and Special Effects*, SIGGRAPH 2007. [原始 PDF](https://cdn.fastly.steamstatic.com/apps/valve/2007/SIGGRAPH2007_AlphaTestedMagnification.pdf)。支撑历史归属、距离编码、双线性过滤后阈值、描边及单通道局限。原论文版权页保留权利，未获明确再发布许可，正文链接原件，不复制论文插图。
- [Valve 官方出版物索引](https://www.valvesoftware.com/en/publications)，核对作者、论文题名和课程背景。
- 原有四幅圆形实验相关图（comparison、textures、zero-crossing、thresholds）是按 `render.py` 运行所得原创图（原创圆与数值例）。Python 依赖 NumPy 2.3.5、SciPy 1.17.0、Pillow 13.0.0；字体为 Noto Sans CJK。覆盖率按每格 32×32 的等距采样估计；SDF 直接计算圆形解析距离，编码范围 ±3。两张纹理均四舍五入到单通道 8 位，插值前还原至 0～1。重建从 16×16 放大到 384×384，再统一缩放嵌入展示图。参考图是解析距离的约一屏幕像素线性过渡，不宣称是严格的像素面积积分。阈值图和第二图真实数值与同一程序一致；第三图为独立一维示意，数值是示范，不是对圆图取样。
- [SciPy map_coordinates 文档](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.map_coordinates.html)，使用 order=1，mode='nearest'。
- 补充三图：`extra_figures.py` 中实算字体字形，采用 Noto Sans CJK Regular（[官方 OFL 许可证](https://github.com/notofonts/noto-cjk/blob/main/Sans/LICENSE)），576×576 画布、24×24 8位覆盖率与SDF、16倍重建；有符号距离使用两次欧氏距离变换之差近似，不是到连续曲线的精确距离（[SciPy EDT 文档](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.distance_transform_edt.html)）。另两图是文中单维数值示意，非实测：−0.2/+0.8 与覆盖率阈值偏差、中心宽0.2格的细笔画两侧距离−0.4。未附字体文件。
- 正文及原创图为 CC BY 4.0，不给第三方论文、原图、字体文件再授权。AI 辅助选题、写作、程序绘图，来源由写作者核验。
