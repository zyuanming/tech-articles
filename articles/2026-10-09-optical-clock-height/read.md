# 为什么高度相差一毫米，原子钟走时也会不同？

看照片圆窗里那一点蓝光。2022年，JILA团队读出同一团毫米大小的锶原子上部和下部的频率差。较高的区域走得略快。没有人把两只台钟垫高一点来比，也没有看到蓝光里的指针转快；是原子对激光的响应，给出了各处的走时信息。[1](https://www.nist.gov/news-events/news/2022/02/jila-atomic-clocks-measure-einsteins-general-relativity-millimeter-scale)[2](https://www.nature.com/articles/s41586-021-04349-7)[2·2](https://arxiv.org/abs/2109.12238)

![2022年毫米尺度引力红移实验的锶原子装置](assets/atom-cloud-2022.jpg)

我最想追问的不只是这团原子有多小，而是它怎么变成一把测量工具：原子负责定准频率，激光把频率带出来；先分清每一步在做什么，才能知道最后那一丁点差别是不是高度留下的。

## 原子给出参照，激光才是那个不停振荡的东西

摆钟数摆，石英钟数晶体的振荡。到了原子钟，仍需要一个振荡器，只是现在有一套各地都可以认得的准星。相同种类和量子态的原子，在同样的理想条件下有一样的能级间隔。

想象只看原子的两档能量。能推动它从一档到另一档的光，频率 ν 等于能量差 ΔE 除以普朗克常数 h。实验者让波照到原子上，探测有多少原子改变了能态，再用这些信号把振荡器调回共振附近。激光的电场振荡一次，原子不必就跳上去、再下来一次。要累计的是振荡器的周期或相位，原子在旁边校它准不准。

国际单位制的秒目前以铯-133的微波跃迁为基准：在不受扰动的定义条件下，9,192,631,770个周期就是一秒。这个整数是定义，不是拿钟测出来的近似值。实际装置有磁场、温度、原子运动和测量噪声；需要估出偏差的是它所实现的频率。[3](https://www.bipm.org/en/history-si/second)[3·2](https://www.nist.gov/how-do-you-measure-it/how-do-you-measure-second)

## 刻度变密，还得按住那把尺

锶-87的钟跃迁对应约698纳米的红光，频率约429太赫兹，每秒约429万亿次，是铯定义频率的约4.7万倍。刻度一下子细了许多，可一把会变形的尺子，刻度再细也照样量错。钟激光要稳定，原子要尽量不受扰动，读出来的信号还要能追溯。[4](https://www.bipm.org/en/publications/mises-en-pratique/standard-frequencies-second)

![NIST与JILA物理学家叶军](assets/jun-ye-portrait.jpg)

叶军在博尔德的JILA从事这类研究。JILA由美国国家标准与技术研究院（NIST）和科罗拉多大学博尔德分校共同运营。NIST在2023年的人物文章里提到，他早年做过电子电路和光学，也参与频率梳的发展。光钟恰好把这些看似分开的活连起来：可以把一个离子关起来测，也可以用光晶格同时约束很多中性原子。这里沿着后一条路走。[5](https://www.nist.gov/news-events/news/2023/06/jun-ye-timely-profile)

## 搭一个光做的架子，然后检查它有没有挪动刻度

原子动得太快，会跑出观测区域，也改变实验室看到的频率。先用激光冷却放慢它们，再用相向传播的光形成驻波。光强沿空间一层层起伏，原子感受到一连串势阱。2022年用的是一维竖直晶格，可以把一层层原子想成叠起来的薄片；每一层竖向很薄，合起来才是毫米尺度的原子团。[6](https://www.nist.gov/atomic-clocks/how-atomic-clocks-work/optical-clocks-future-time)

![光晶格俘获与能级读出示意](assets/lattice-and-levels.svg)

图左是俘获用光，图右是探测能级差的钟激光，别把它们当成同一把灯。用光把原子拴住，会反过来改变能级。一个实用办法是挑一种俘获光波长，让两档能量的主要位移几乎一样：两条刻度线一起挪，两线之间的距离就几乎没动。这就是「魔术波长」的用处。光强、密度、高阶位移和环境的影响仍要逐项估计，没有一键清零。[6](https://www.nist.gov/atomic-clocks/how-atomic-clocks-work/optical-clocks-future-time)[7](https://www.nist.gov/optical-physics-and-communications/optical-lattices)

![2024年NIST公开的光晶格钟装置原图](assets/lattice-clock-2024.jpg)

这张装置照由NIST在2024年公开，不是上面的2022年实验照；红点是产生俘获光的激光反射，别在里面找单个原子。超高真空减少碰撞，光学系统稳定激光，探测器回报原子状态，反馈再调振荡器。室温的窗口也会发出热辐射，改变能级。看到一点频率差时，先得问：原子的处境不同了，还是我们关心的走时不同了？[8](https://www.nist.gov/image/atomic-clock-optical-lattice)

## 四百多万亿次，不必让电路硬数

![NIST频率梳研究中的飞秒激光设备](assets/frequency-comb-lab.jpg)

照片里的桌面没有梳子，梳齿在光谱上。一种常见的频率梳来自锁模激光器：从时间看，它每隔相同时间吐出一个极短的光脉冲；从频率看，则是一列等间隔的谱线。脉冲的重复频率 fᵣₑₚ 就是齿距。[9](https://www.nist.gov/programs-projects/femtosecond-laser-frequency-combs-optical-clocks)

![频率梳的时间域和频率域原创示意](assets/frequency-comb.svg)

还要知道整把梳子偏了多少 f₀，才可以发给每一根齿准确的号码。第 n 根的频率写成 n×fᵣₑₚ＋f₀。有了齿号、齿距和偏移，再把钟激光与邻近的一根齿叠加，测两束光之间慢许多的拍频，就能找回电子设备直接数不到的那个频率。像听两个很接近的音调时听到的起伏，你读的是差，而不是硬追每一次振荡。反过来，也可以把梳锁到钟激光，从脉冲重复频率取得较低频的输出。它负责把准星接到电路上，并不替原子变得更准。[9](https://www.nist.gov/programs-projects/femtosecond-laser-frequency-combs-optical-clocks)

## 先问那串小数是怎样比出来的

「多少亿年才差一秒」通常是把一个相对频率上的数按时间摊开；没有人真的等了那么多年。稳定性问的是重复读数彼此有多抖，多测多平均常能压低随机噪声。系统性不确定度问的是已做校正之后，还可能整体偏多远。如果窗口的温度从一开始就估错了，漂亮地重复读一百次并不会修好那项偏差。

回到照片里的蓝光。2022年实验用了约10万个超冷锶原子，以成像方式同时读取同一团原子不同位置的响应。两处经历相同的许多激光噪声，相减之后会大幅抵消，不必先把每一处的绝对频率都测到这份精度。[1](https://www.nist.gov/news-events/news/2022/02/jila-atomic-clocks-measure-einsteins-general-relativity-millimeter-scale)

约37秒的相干时间，说的是参与比较的量子相位关系能维持多久；不是钟只运行了37秒。论文还报告了累计92小时数据下两区域的相对频率测量不确定度 7.6×10⁻²¹。这个数属于同步的差分比较，不能摘下来写成整台钟对国际标准秒的绝对准确度。[1](https://www.nist.gov/news-events/news/2022/02/jila-atomic-clocks-measure-einsteins-general-relativity-millimeter-scale)[2](https://www.nature.com/articles/s41586-021-04349-7)[2·2](https://arxiv.org/abs/2109.12238) [2](https://www.nature.com/articles/s41586-021-04349-7)[2·2](https://arxiv.org/abs/2109.12238)

## 一毫米究竟差多少

在这批锶原子上，频率随竖直位置的变化，跟广义相对论预言的引力红移一致。毫米尺度的相对差约是10⁻¹⁹。[1](https://www.nist.gov/news-events/news/2022/02/jila-atomic-clocks-measure-einsteins-general-relativity-millimeter-scale)[2](https://www.nature.com/articles/s41586-021-04349-7)[2·2](https://arxiv.org/abs/2109.12238)

在地表附近任选两处相距很近的位置，把两只钟都留在当地静止，先用 g×Δh/c² 估算速率的相对差。g 取 9.8 米每二次方秒，Δh 放进 0.001 米，分子是 0.0098；再除以光速平方约 9×10¹⁶，便是 1.1×10⁻¹⁹。换一厘米，差大十倍；换一米，约 1.1×10⁻¹⁶。[10](https://tf.nist.gov/general/pdf/2963.pdf)

![高度差与相对走时差原创示意](assets/clock-as-height-sensor.svg)

图画的是理论数量级，不是实测点。较高处的人不会发现自家钟突然走快，日常动作也不会突然变快。要把两边读数送到一起，或者拿两段经历各自累计的时间作比较，才会显出差别。

NIST还用30年的简化模型讲过两个更大的数。按它取的珠峰约8,848米高度，相比海平面多累计约0.91毫秒；木星例子约少18.4秒。那是只考虑所在星体自身引力、忽略其他天体的说明，既不是载人实验，也没有把往返运动完整算进去。[11](https://www.nist.gov/education/resources-for-parents%252C-teachers-and-students/einsteins-general-relativity-and-your-age)

![NIST关于珠峰高度与30年累计时间差的原始科普图](assets/everest-relativity.png)

![NIST关于木星与30年累计时间差的原始科普图](assets/jupiter-relativity.png)

不能把地球表面的小高度公式直接拿去算木星；相关的是重力位差，不是单看某一处的 g。毫米实验的趣味恰恰在于不用去远处或等上几十年，钟读得足够细，在同一团原子里也看到了差异。

## 想对钟，就拿地势校正；信任钟，反过来问地势

计时的人知道两地的重力位差，就能把它带来的走时差校正掉。做相对论测地，则用可靠的钟比较走时，反推两地重力位差。要把这个差换成地图上的高程，还得说清基准、地球自转、当地的重力场。水往哪儿流也看重力位，不只看哪边离地心更远。[10](https://tf.nist.gov/general/pdf/2963.pdf)[12](https://www.nist.gov/atomic-clocks/a-powerful-tool-for-science/mapping-earth) [12](https://www.nist.gov/atomic-clocks/a-powerful-tool-for-science/mapping-earth)

![博尔德的NIST园区及后方山地](assets/boulder-campus.jpg)

这是博尔德的NIST园区和山地，不是前文实验具体所在的那间屋。野外要比较两只钟，还得扛住运输、振动、温度变化和信号传递的噪声。实验室看见毫米级信号，不表示现在拿起钟到哪儿都能报毫米级高程。地下水和地壳变化是人们想追踪的对象，却不能凭一个频差就猜出地下发生了哪件事。[12](https://www.nist.gov/atomic-clocks/a-powerful-tool-for-science/mapping-earth)

## 换定义，和造一只更好的钟不是一回事

要换掉铯基准，不能挑一间实验室跑分最高的机器就拍板。别处也得能复现、能比对、接得上今天的秒，还要能持续支撑大家实际使用的时间尺度。两只光钟可以直接比频率的比值；要把某条光跃迁写成今天的赫兹数，却仍得和现行秒的实现接起来。[13](https://www.bipm.org/en/faq-redefinition-second) [13](https://www.bipm.org/en/faq-redefinition-second)

2026年第28届国际计量大会继续要求为2030年会议准备新定义的提案。2030年是计划中的决策节点，不是承诺切换的年份；能否决定以及何时实施，要看各方能否达成共识、必要条件是否满足。[大会决议](https://www.bipm.org/en/cgpm-2026/resolution-4) [13](https://www.bipm.org/en/faq-redefinition-second)

即使日后改用光作为参照，生活里也不会突然平白多出半拍。回到开头那团锶原子：对只想让两只钟对上的人，一毫米高低得从比较中扣掉；对想知道两地相差多少重力位的人，却要特意把它留下来。我觉得这才是仪器变灵敏之后最有意思的变化：昨天还只是差错预算里的一行小字，今天可以成为单独要测的东西。

图片来源：[实验与科普图](https://www.nist.gov/news-events/news/2022/02/jila-atomic-clocks-measure-einsteins-general-relativity-millimeter-scale)，R. Jacobson、N. Hanacek/NIST；[叶军肖像](https://www.nist.gov/news-events/news/2023/06/jun-ye-timely-profile)，Rebecca Jacobson/NIST；[光晶格钟](https://www.nist.gov/image/atomic-clock-optical-lattice)，K. Palubicki/NIST；[频率梳](https://www.nist.gov/programs-projects/femtosecond-laser-frequency-combs-optical-clocks)，NIST；[园区](https://www.nist.gov/image-gallery/boulder-campus-photos)，R. Jacobson/NIST；中文示意为本文原创。
