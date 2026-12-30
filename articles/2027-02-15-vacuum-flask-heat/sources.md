# 原始资料与计算说明

- Royal Institution, [James Dewar's vacuum flask](https://www.rigb.org/explore-science/explore/collection/james-dewars-vacuum-flask) 及 [Six amazing objects from the Ri's Faraday Museum](https://www.rigb.org/explore-science/explore/blog/six-amazing-objects-ris-faraday-museum)，1892年的低温研究双玻璃瓶、部分真空、后来更细颈和银层改进；本文没有复制其馆藏受版权保护图片。
- MIT [19.3 Radiation Heat Transfer Between Planar Surfaces](https://web.mit.edu/16.unified/www/FALL/thermodynamics/notes/node136.html)，两相对平面灰表面换热，本文独立作示意并用同发射率的简化公式。NIST [Stefan–Boltzmann constant](https://physics.nist.gov/cgi-bin/cuu/Value?sigma%7Csearch_for=stefan+boltzmann)，σ = 5.670374419… × 10⁻⁸ W m⁻² K⁻⁴；NASA [Multilayer Insulation for In-Space Cryogenic Applications](https://ntrs.nasa.gov/citations/20240010471) 有真空减弱气体导热/对流与低发射率表面减少辐射的技术背景。没有转载这些资料的配图。
- draw.py 的参数全部用于教学，非真实保温瓶测试：固定环境及外壁293.15K、水温等于内壁且均匀、面积0.04m²、空气夹层0.005m、k=0.026 W/(m·K)作为常量假设，水0.5kg、比热4180 J/(kg·K)，固体综合热导0.015或0.0075 W/K，理想真空气体热导0，双壁ε=0.05或0.9。采用静态一维气体导热、平行灰表面辐射近似、固体线性热导，无自然对流、瓶体热容量、真实残气、盖子漏气/蒸发、空间壁温或实际曲面视角的模型。RK4步长30秒，同时积分三热路能量，calculation.json保存6/12小时温度、分项热量与全过程数值能量守恒残差。5°C的保冷模拟同模型反转热流。不是对任何品牌性能或食品安全的预测。
- 正文及12幅原创图 CC BY4.0；AI辅助研究、绘图、写作与验证。

## 原始照片

- originals/photos/glass.jpg — [Termosy-elementy.jpg](https://commons.wikimedia.org/wiki/File:Termosy-elementy.jpg)，Julo，2006，作者公开领域授权并给予无条件使用，1500×1200 JPEG，SHA1 d371752e1215f3a89a56560639dbe18a678a09a9；未修改。
- originals/photos/steel.jpg — [A stainless steel thermoflask (open).jpg](https://commons.wikimedia.org/wiki/File:A_stainless_steel_thermoflask_(open).jpg)，Shypoetess，2018-07-10，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，JPEG存储4032×3024（源页按EXIF显示3024×4032），SHA1 3cc736aa8798bdf2fbec6aadfd8f34d8925cf210；未修改。
- originals/photos/dewar.jpg — [Dewar Flask.jpg](https://commons.wikimedia.org/wiki/File:Dewar_Flask.jpg)，Seaborg，2012-07-24，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)，2592×1944 JPEG，SHA1 ea5f2c8246f6ed58b0c5602892f71072ebd6b4a6；未修改。
