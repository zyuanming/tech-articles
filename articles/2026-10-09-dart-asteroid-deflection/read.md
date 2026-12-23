# NASA 撞击小行星后，科学家怎样测出它绕伴星的周期缩短了 33 分钟？

飞船的画面中断了，地面上的观测却刚刚进入最有意思的部分。2022 年 9 月 26 日 23:14 UTC，NASA 的 DART 撞上 Dimorphos。接下来，望远镜等的不是第二次碰撞，而是两颗小行星再度互相遮挡时，亮度会不会在预期的时间变暗。

结果比原先早了：Dimorphos 绕伴星一圈的时间缩短约 33 分钟。[试验结果论文](https://arxiv.org/abs/2303.02077) 这不是拦下一颗原本会撞上地球的天体。试验对象不威胁地球，NASA 刻意选了一对绕着彼此的石头，让一次行星防御实验有可以反复读出的结果。[试验背景](https://www.jpl.nasa.gov/edu/resources/teachable-moment/the-science-behind-nasas-first-attempt-at-redirecting-an-asteroid/)

*回看 2022 年事件与后续研究；历史叙述采用原稿资料截点 2026 年 10 月 8 日。*

![洁净室中的 DART 实物航天器，两侧的卷展式太阳翼尚未展开](assets/dart-spacecraft.jpg)

这是真实的 DART 航天器。照片里金色包覆的本体两侧，太阳翼还没有展开。但最值得追的数字不在飞船身上，而在远处那两颗石头之间。

## 望远镜读哪一只钟？

先认清照片里的大小。大的是 Didymos，直径约 780 米；较小的是 Dimorphos，尺度约 150—160 米。石头不是球，各种轴长和等效直径可以给出不同的尺寸，别把区间读成用尺子测同一个方向的误差。[任务报告](https://ntrs.nasa.gov/api/citations/20230015804/downloads/DART%20Final%20Technical%20Report.pdf)、[接近目标的原始影像说明](https://www.nasa.gov/solar-system/darts-final-images-prior-to-impact/)

![DART 接近目标时拍到的 Didymos 与 Dimorphos](assets/didymos-dimorphos.png)

两颗天体还能完整同框时，大星在左下、小星在右上。把场景缩小看，整个双星系统绕太阳转；放近看，两颗又绕共同质心转，大的一颗只摆动一点点。所谓短了 33 分钟，说的是里面这圈，而不是它们合起来绕太阳的周期。

从地球望过去，望远镜不必每次都分辨出两块石头的轮廓。合适的角度下，小星从大星前后经过，发生遮挡或进入阴影，整对天体就会比平常暗一点。测出这些亮度低谷何时重复，就可以给那一圈计时；再用雷达交叉检查，不必把一个偶然变暗当成新轨道。原先约 11 小时 55 分钟，后来约 11 小时 22 分钟。[轨道周期研究](https://arxiv.org/abs/2303.02077)

![绕日轨道与双小行星内部轨道的关系示意](assets/two-orbit-scales.svg)

图上两根线各画一件事，不按实际尺寸或相对位置绘制。DART 在双星的内部运动里读出了实验结果，绝不能把这 33 分钟直接用在地球与某颗小行星的相遇预测里。

## 撞到的是一片乱石，不是光滑球面

DART 的 DRACO 相机最后送回的照片，和那张双星同框照片判若两地。小星铺满了视野，这时你才看得见表面到处是岩块。

![撞击前 11 秒，Dimorphos 的完整外形及满布巨石的表面](assets/dimorphos-full.png)

照片约拍于碰撞前 11 秒，最后一次容下了整颗 Dimorphos。再看后一张，画面不再给你整个天体，只留下约 31 米宽的一块地面。

![撞击前两秒拍到的 Dimorphos 表面特写](assets/dimorphos-surface.png)

这是倒数约两秒时最后一张完整传回的照片，里面的岩石是相机拍到的，不是模拟的。任务实测发生在相对速度约 6.1 千米/秒、飞船质量 579 千克的条件下；但两个数不能回答「飞船碰到的是地面上的哪一部分」，更不能告诉我们有多少岩块飞出去」。

![DART 航天器及太阳翼的轮廓叠加在真实撞击区影像上](assets/impact-footprint.jpg)

研究团队把航天器和太阳翼的白色轮廓叠到末段的真实地形影像上，又根据影像重建出另一种视角。

![DART 即将接触 Dimorphos 表面的数字地形重建](assets/impact-terrain-model.jpg)

这张是数字重建，不是旁边另有一台相机看见了碰撞。图里本体在两块大石头之间，展开的太阳翼与两旁岩块接触。把这两幅看在一起，更容易明白为什么「一个质点碰另一个质点」只能给人第一层直觉。[撞击重建与研究概述](https://www.nasa.gov/science-research/planetary-science/nasas-dart-data-validates-kinetic-impact-as-planetary-defense-method/)

## 慢了一点，反而先绕回来

听到一圈用时变短，我以为最容易读错的就是「加了速」。研究者从轨道周期变化推回去，算到原先沿绕行方向的速度分量反而减了约 2.70 毫米/秒。[动量研究](https://arxiv.org/abs/2303.03464)

不妨想象小天体本来绕一个近圆。它当场慢了一下，轨道能量也降低，后面就不再沿同一条圆跑。更小的椭圆有更小的半长轴；在中心天体质量相同的两体模型里，周期的平方与半长轴的立方成正比。整体占的空间小了，一圈才会早回来。那一瞬间慢了，不等于之后在原来的圈里全程慢跑。

![逆向冲量使近圆轨道变为较小椭圆轨道的示意](assets/slower-shorter-orbit.svg)

为了好看，图把两条轨道之间的差拉开了，真实系统还得算上两颗不规则天体的形状、姿态和引力。早期结果缩短 33.0 ± 1.0 分钟（论文口径为 3σ）；后续较长观测得到约 33 分 15 秒，还要处理形状与轨道在撞后的演化。它们给的是各阶段的研究结果，不需要把一个当作另一个测错了。[早期周期论文](https://arxiv.org/abs/2303.02077)、[后续轨道与形状研究说明](https://www.nasa.gov/missions/dart/nasa-study-asteroids-orbit-shape-changed-after-dart-impact/)

## 飞出去的岩屑也在推

你站在滑冰场上往前丢一样东西，鞋底没有多少摩擦，自己会向后滑。Dimorphos 没有主动丢东西，但是碰撞从它表面甩出去的尘埃和岩屑，也会带走动量。逃出去的东西往一边走，剩下的小行星因此得到反方向的反冲。

![碰撞前后飞船、剩余小行星与抛射物的动量关系](assets/ejecta-momentum.svg)

图画的是随目标运动的局部参考系。飞船向右进入，岩屑向左逃逸，剩下的石头便能取得比入射飞船更大的向右动量。把岩屑算回去，总动量没多出一丁点。其中也有个容易被跳过的条件：喷出的物质速度、方向各异，彼此不仅可以相加，也可以抵消；回落的东西还可能改变后续演化。看见飞灰多，不能直接读成有用方向上的反冲大。

![哈勃记录的 DART 撞击后抛射物形态演化，三幅按时间排列](assets/hubble-ejecta.webp)

哈勃看到的三幅图，依次是撞后约 1.9 小时、1.7 天、11.9 天。蓝色是对灰度图配色。起初向外扩的锥形尘埃，后来受双星引力影响卷曲，太阳辐射压又拉出了长尾。[哈勃观测图与说明](https://science.nasa.gov/asset/hubble/didymos-dimorphos-system-after-dart-impact/) 飞船已不在了，扬起的尘埃还在运动，读结果不能只盯碰撞结束的那一刻。

## 3.6 倍之前，要先说天体有多重

论文把动量增强记为 β。在两边运动恰好共线的简化图里，接近 1 是少有额外反冲，大于 1 表示反冲帮了忙。正式研究比较的则是指定方向上的分量，不能拿一张平面示意包办三维计算。

报道里常见的 3.6，是在两颗天体的体密度都取 2400 千克/立方米时算出来的；让小星密度在 1500—3300 千克/立方米之间变动，结果约为 2.2—4.9。[原始动量论文](https://arxiv.org/abs/2303.03464) 这不难理解：观测先让我们知道速度变了多少，想知道动量又得乘质量。两块外形一样的石头，内部一块更疏松，便不能用同一个质量。因此 3.6 不是哈勃直接量到的数，更不是以后每次都能拿到的加成。

## 为什么真正的防御还得从发现开始？

想象只是两辆小车，不受引力、始终相差 1 毫米/秒。一天会拉开约 86 米；十年约 316 千米。这个算例解释的是「一点点差异为什么值得提早发现」，不模仿 DART 轨道。真的小行星绕太阳走，还会受到其他天体的引力。知道它在此刻慢了一点，不等于已经知道未来与地球相遇的位置。

预警时间也并非全用来积累那点差异。观测要做，轨道要多次确定，探测器要制造、发射、飞过去。任务报告把多年到数十年级别的充分预警视作重要前提。[DART 最终技术报告](https://ntrs.nasa.gov/api/citations/20230015804/downloads/DART%20Final%20Technical%20Report.pdf)

所以这次真正算清的是，在一对已知不威胁地球的小行星上，人能改变其中一颗的运动，并用不同观测确认。若换一颗石头，它的质量、内部孔隙、表面材料、自转和可用时间都要重新了解，尘埃云不等于世界已经安全。后续的 Hera 于 2024 年 10 月 7 日发射；原稿截至 2026 年 10 月 8 日，任务页面当时列出的会合时间是 2026 年 11 月，这里不把后来数据倒填进当时的认识。[Hera 任务概览](https://www.esa.int/Space_Safety/Hera/Hera_mission_overview)、[任务时间信息](https://www.esa.int/Space_Safety/Hera)

我最愿意停在那幅没法直接拍到的画面：一场碰撞之后，地球上的人还盯着一小点光，等它下一次暗下去。那一瞬间提前到来，比一朵更大的尘埃云更能告诉我们究竟有什么变了。

图片来源：[航天器](https://www.nasa.gov/solar-system/dart-gets-its-wings-spacecraft-integrated-with-innovative-solar-array-technology-and-camera/)，NASA/Johns Hopkins APL/Ed Whitman；[末端影像](https://www.nasa.gov/solar-system/darts-final-images-prior-to-impact/)与[撞击区重建](https://www.nasa.gov/science-research/planetary-science/nasas-dart-data-validates-kinetic-impact-as-planetary-defense-method/)，NASA/Johns Hopkins APL；[哈勃图](https://science.nasa.gov/asset/hubble/didymos-dimorphos-system-after-dart-impact/)，NASA/ESA/STScI/Jian-Yang Li (PSI)，处理：Joseph DePasquale (STScI)；中文示意为本文原创。
