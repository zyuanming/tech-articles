# 来源、数值范围与图像权利

- Rayleigh, Lord. *X. On pin-hole photography*. Philosophical Magazine Series 5 的 31 卷，1891 年，87–99 页，[DOI](https://doi.org/10.1080/14786449108620080)、[出版社](https://www.tandfonline.com/doi/abs/10.1080/14786449108620080)、[原文数字存档](https://zenodo.org/records/1786469)。文中只使用论文题目、发表时间及其主题，不复用论文图片、不虚构历史情节。
- [NIST K. D. Mielenz, Numerical Evaluation of Diffraction Integrals](https://pmc.ncbi.nlm.nih.gov/articles/PMC4877156/)、[NIST 原文 PDF](https://nvlpubs.nist.gov/nistpubs/jres/105/4/j54mie1.pdf)，直接支持圆孔标量菲涅耳积分及计算方法；[Optica, Diffraction of Gaussian and Laguerre–Gauss beams from a circular aperture using the moment expansion method](https://opg.optica.org/viewmedia.cfm?seq=0&uri=josaa-40-1-27)，式（1）–（3）给出旋转对称圆孔菲涅耳传播的 Hankel/Bessel 积分形式。
- [OpenStax University Physics Volume 3, 4.5 Circular Apertures and Resolution](https://openstax.org/books/university-physics-volume-3/pages/4-5-circular-apertures-and-resolution)：圆孔远场第一衍射最低点角度近似 1.22λ/d；本文图像原创，未复用教材图。
- [Kjell Carlsson, KTH, Pinhole camera](https://www.kth.se/social/files/5c8675e856be5bdc4e5c4033/Pinhole.camera.pdf)：报告真实孔径与光斑测量，并区分按分辨率和 MTF 优化。文中不把本文数值实验冒称该测量。

## 数值实验

标量近轴衍射、准单色光、不相干物点、均匀圆孔。圆孔半径 a，波长 λ，传播距离 z。横向距离 r 处复振幅忽略不改变归一化强度的共同因子，按

```
A(r) ∝ ∫[0,a] ρ exp(iπρ²/(λz)) J0(2πrρ/(λz)) dρ
I(r) ∝ |A(r)|²
```

用 801 个径向孔内节点梯形积分，0–5.7 mm 以 2301 个径向位置计算，插值到间隔 0.01 mm、横纵均为 [-4,4] mm 的裁剪矩阵。核除以离散总和。测试图为 208×328 样点合成条纹与 F、不代表实物；零边界 FFT 卷积。结果裁剪到 [0,1]。强度对比固定选零基 y=54，x=157..224；图08显示 x=145..243。不是光学台实拍，不含绝对曝光、真实传感器、色散、有限物距、像差、散射或噪声。径向强度图各自峰值归一。远场 Airy 图用 (2J1(πr)/(πr))² 的无量纲半径变量，左侧显示 gamma=0.38 以展示暗环。无实际照片被混入模拟。

原创 11 张教学图、合成测试输入和可复算脚本使用 Pillow、NumPy、SciPy 和 Noto Sans CJK，均为解释光学过程；具体图作用见 figure-metadata.json。正文和原创图 CC BY 4.0。AI 辅助检索、撰写和绘图，实验数值由代码实际计算。

## 第三方照片（原件未修改）

- [Pinhole.jpg](https://commons.wikimedia.org/wiki/File:Pinhole.jpg)，Prosthetic Head（EXIF Crispin Cooper），2018，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，800×533；真实无镜头针孔拍摄，展示可能的成像。
- [Dormitorio estenopeico 1](https://commons.wikimedia.org/wiki/File:Dormitorio_estenopeico_1.jpg)，Popeanton，2025，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，2417×3021；房间当作暗箱，外景倒置。该照片是对墙面投影的拍摄，不是针孔相机直接输出的数据。
- [Matchbox pinhole camera](https://commons.wikimedia.org/wiki/File:Matchbox_pinhole_camera.jpg)，Ian，2007，[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)，1536×1536；Flickr 授权于 2010 年核验，展示火柴盒外壳。
- [Polaroid pinhole camera - top](https://commons.wikimedia.org/wiki/File:Polaroid_pinhole_camera_-_top_-_Flickr_-_Robbie1.jpg)，Robbie Sproule，2005，[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)，2048×1536；Flickr 授权于 2020 年核验，展示针孔侧。
- [PinholeCameraImage.jpg](https://commons.wikimedia.org/wiki/File:PinholeCameraImage.jpg)，Willspear1564，作者自行释入公有领域（法律不支持放弃的国家，无条件授权使用），640×480，作者标注曝光 2 秒。保留原许可，不推断典型曝光时间。
