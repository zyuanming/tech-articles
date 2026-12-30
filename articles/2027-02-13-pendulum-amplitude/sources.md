# 原始资料、计算与许可证

- NIST, [Everyday Time and Atomic Time: Part 3](https://www.nist.gov/blogs/taking-measure/everyday-time-and-atomic-time-part-3)，历史精密计时与小幅钟摆周期的定义和长度关系。
- Claudio G. Carvalhaes 与 Patrick Suppes（2008）：[Approximations for the period of the simple pendulum based on the arithmetic-geometric mean](https://suppescorpus.stanford.edu/sites/g/files/sbiybj32751/files/media/file/approximations_for_the_period_of_the_simple_pendulum_based_on_the_arithmetic-geometric_mean_431.pdf)，完全椭圆积分及小角度周期；Cornell University [Pendulum Exercises](https://cac.cornell.edu/myers/teaching/ComputationalMethods/ComputerExercises/Pendulum/index.html)，能量守恒推导椭圆积分以及数值求解单摆周期。本文独立计算而未转载其图。
- Christiaan Huygens 1673 [Horologium Oscillatorium 数字馆藏原版](https://www.e-rara.ch/zut/content/titleinfo/3347187)，摆线等时运动历史背景；Commons [Huygens clock](https://commons.wikimedia.org/wiki/File:Huygens_clock.png) 给出原插图、各机械部件指代及数字化版本说明。
- 模型假设：点质量、无质量刚杆、固定悬点，g=9.80665，L=g/π²。draw.py 使用128节点Gauss-Legendre积分完全椭圆积分，并用步长0.001秒经典RK4独立积分角位移方程，线性插值估算同方向过零，calculation.json保留实际周期、过零时刻、偏差和相对5°标定的钟表误差。阻尼曲线为γ=0.12 s⁻¹的理想模拟，非擒纵实际测量；二阶周期近似T0(1+A²/16)，A使用弧度。摆线定义x=a(u+sin u), y=a(1−cos u), s=4a sin(u/2)，底部曲率半径4a，与圆弧绘图比较；假设沿曲线无摩擦，其解析曲线不代表实际机械摆钟的准确度。所有12个原创图与本文 CC BY 4.0；AI辅助研究、写作、绘图与验证。

## 原始图片

- originals/photos/clock.jpg — [Pendeluhr-01.jpg](https://commons.wikimedia.org/wiki/File:Pendeluhr-01.jpg)，Priwo，2004-09-23，自愿放弃版权至公开领域且提供无条件使用，1024×1365 JPEG，SHA1 de0dc039d3519a6db50ffb5eadc14f35c272cde5。未修改。
- originals/photos/escapement.jpg — [Anchor escapement.jpg](https://commons.wikimedia.org/wiki/File:Anchor_escapement.jpg)，Timwether，2008，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)，1704×1587 JPEG，SHA1 a2d305492592415b086426dde915446f5f5a2be8。未修改。
- originals/photos/huygens.png — [Huygens clock.png](https://commons.wikimedia.org/wiki/File:Huygens_clock.png)，Christiaan Huygens，原刊1673，后世书中复制历史原画，作者1695年逝世，公开领域标记及PD-old-100-expired；该Commons数字化文件上游裁去图号并转为32色PNG，818×1417 PNG，SHA1 1688cf71ef759e9931dfefa3abc2c48337a1b6bd。本文保留所下载原档，未再次更改。
