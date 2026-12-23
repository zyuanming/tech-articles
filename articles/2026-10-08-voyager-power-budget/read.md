# 旅行者 1 号关掉科学仪器后，为何还要给里面的马达供电？

2026 年 4 月，NASA 决定关掉旅行者 1 号上一台工作了近 49 年的仪器。指令要飞大约 23 小时，关停过程还要三个多小时。等这一切结束，仪器里负责转动传感器的马达却不会停。它仍要从本来就不够用的电里拿走半瓦。

如果只盯着用电表，这半瓦看起来省得不够彻底。但假如以后腾出了电，让马达继续转，能给整台仪器重新开起来多留一点机会。没人保证那一天会来；工程师还是决定付这半瓦。

[4 月 17 日的 NASA 公告](https://science.nasa.gov/blogs/voyager/2026/04/17/nasa-shuts-off-instrument-on-voyager-1-to-keep-spacecraft-operating/)说，2 月 27 日一次例行滚转中，旅行者 1 号的电力意外下降。再来一次，欠压保护可能自行切掉设备，恢复起来耗时且有风险。所以地面得先选一台关。科学和工程团队多年前已经排过关停顺序；这一次轮到低能带电粒子仪 LECP。它测的是离子和电子等带电粒子，和看更高能粒子的宇宙线仪有重叠，却不能拿一台的读数去替代另一台。

![旅行者号的官方艺术概念图，可见碟形天线、仪器和伸展的支臂](assets/images/voyager-artist-concept.jpg)

这张是艺术概念图。两艘探测器都在 1977 年出发，各靠一面碟形天线与地面通信；天线指不准，再好的仪器也没法把读数带回来。

## 省四瓦，为什么能多出一年？

太阳离得太远了，两艘旅行者各靠三台放射性同位素热电发生器（RTG）发电。钚-238 自然衰变产生热量，装置用温差发电，不靠阳光，也不需要发电部件转动。问题是热在变少，转换效率也在下降。按任务团队公布的近年量级，每艘探测器能供应的功率，每年大约少 4 瓦。

![旅行者任务使用的放射性同位素热电发生器硬件照片](assets/images/rtg-hardware.jpg)

这是旅行者任务用到的那类电源。想象的不是手机右上角一格一格掉的电量，而是同一时刻能带得动多少设备：计算机、通信、维持朝向的系统、加热器和科学仪器一起用电，需求一旦超过供给，钚还在发热也没用。

旅行者项目经理 Suzanne Dodd 在 [2022 年的访谈](https://www.nasa.gov/podcasts/small-steps-giant-leaps/small-steps-giant-leaps-episode-98-voyager/)里给过一组好记的数字：有些加热器要用 4 到 6 瓦。假如能关掉一台 4 瓦的加热器，其他需求不动，电源又照每年少 4 瓦的速度走，那就相当于把下一次供不应求往后推一年。下面这张图画的是两条线什么时候碰上，不是飞船的实测曲线，也不能反过来拿它算后来哪次调整究竟省了多少电。

![供电能力逐渐降低，需求下调后，供需相交的时间向后移动](assets/images/power-budget-explainer.png)

## 能关的，要先问一句会冷到哪里

2019 年，团队关掉了旅行者 2 号宇宙线仪的一台加热器。发射前，这台仪器的低温测试做到约零下 45 摄氏度。当它真的冷到约零下 59 摄氏度时，地面还是收到了数据。[那一年的任务报道](https://www.nasa.gov/missions/voyager-program/a-new-plan-for-keeping-nasas-oldest-explorers-going/)记录的是一次具体的结果，不是说整个飞船都能承受那个温度。

但这次结果不能照搬到推进器的燃料管路。燃料管路一旦冻住，小推进器可能无法把天线转回地球方向。关一台加热器能省多少电不难算；难的是少了这块地方的热，哪一段管子会先受不了。看耗电排名，回答不了这个问题。

2023 年，二号还动过另一笔原本不打算花的钱：为应付电压波动留的一小部分供电能力。[当时的 NASA 报道](https://www.nasa.gov/missions/voyager-program/voyager-2/nasas-voyager-will-do-more-science-with-new-power-strategy/)说，长年的运行记录让团队愿意承担电压不再受到原先那般严格调节的风险，同时继续监测。发电机没有变强；他们只是把留给保护机制的份额借给了科学仪器。那篇报道预测可把一次关停推迟到 2026 年，后来的安排有变，不能把当时的计划当成实际发生的事。

## 三样东西得一起换

一号关掉粒子仪，当时预计能争取约一年的缓冲时间。团队没打算等满这一年。他们还有一项调整：让某些机上设备下线，换成机上已有、用电更少的替代设备。团队先选二号做，因为它更近，电力余量也稍多。

[2026 年 8 月 4 日](https://science.nasa.gov/blogs/voyager/2026/08/04/nasa-engineers-help-prolong-voyager-2s-science-mission/)，NASA 确认二号调整成功：原本 2026 年底前得再关一台仪器；调整后，三台预计至少能额外一起工作一年。至于一号，[10 月 29 日的公告](https://science.nasa.gov/blogs/voyager/2026/10/29/nasas-voyager-1-conserves-power-resolves-brief-communications-pause/)给出了后来才知道的结果：九月初，三组设备已经完成切换。若不这样做，一号最早可能要在 2027 年夏天再关一台仪器。

团队管这叫“Big Bang”，因为需要把几组设备同时切换。只省电还不够；新安排得让热留在该留的地方。NASA 解释了为什么不能把切换拆开做，没有公布每个部件具体省了几瓦。这里多争取的是可以继续观测的机会，不是保证飞船还能健康运行一年。

![旅行者1号与2号的现役科学仪器对照，磁强计与等离子体波仪均运行，宇宙线仪只在2号运行](assets/images/instrument-status.png)

图记录的是 2026 年 4 月到 8 月公布的仪器配置，不是实时回传状态。一号剩磁强计和等离子体波仪，二号还留了宇宙线仪。到 [12 月 10 日的更新](https://science.nasa.gov/blogs/voyager/2026/12/10/nasas-voyager-1-sending-data-to-earth-again/)，一号在另一次通信故障后恢复了工程数据回传。任务团队检查飞船状况期间，仍让它停在不回传科学数据的模式。收到数据、收到科学数据、重新打开 LECP，是三件不同的事；节电调整完成并不等于后两件也完成了。

## 半瓦究竟想留下什么？

旅行者 1 号在 2012 年越过日球层边界，2 号在 2018 年越过。太阳吹出的带电粒子和磁场撑起了这片区域；越过边界后，到现场采样的仍只有这两艘飞船。[任务概览](https://science.nasa.gov/mission/voyager/mission-overview/)和[仪器状态表](https://science.nasa.gov/mission/voyager/where-are-voyager-1-and-voyager-2-now/)解释了它们能测什么。磁强计看磁场，等离子体波仪测带电粒子气体里的波动，宇宙线仪数高能粒子。少一种读数，今天飞船经过的地方就少一种观察，而飞船不会沿原路回来再测一遍。

我觉得这也是那半瓦值得记住的地方。电实在不够，就先关掉仪器；只要还付得起马达的电，就留一个往后再开的可能。对一艘得花近两天才能和地球打一次来回的飞船，这比一句“还能撑多久”更接近工程师真正要做的决定。

## 参考资料与图片出处

- [NASA 任务公告，2026 年 8 月 4 日：二号完成新的节电调整](https://science.nasa.gov/blogs/voyager/2026/08/04/nasa-engineers-help-prolong-voyager-2s-science-mission/)；[2026 年 4 月 17 日：一号关停 LECP](https://science.nasa.gov/blogs/voyager/2026/04/17/nasa-shuts-off-instrument-on-voyager-1-to-keep-spacecraft-operating/)。
- [Voyager 任务状态及仪器表](https://science.nasa.gov/mission/voyager/where-are-voyager-1-and-voyager-2-now/)、[航天器资料](https://science.nasa.gov/mission/voyager/spacecraft/)、[任务概览](https://science.nasa.gov/mission/voyager/mission-overview/)。仪器配置与实际回传请分开看。
- [2019 年电力与热管理报道](https://www.nasa.gov/missions/voyager-program/a-new-plan-for-keeping-nasas-oldest-explorers-going/)、[2023 年供电策略报道](https://www.nasa.gov/missions/voyager-program/voyager-2/nasas-voyager-will-do-more-science-with-new-power-strategy/)。
- [Suzanne Dodd 的 2022 年访谈](https://www.nasa.gov/podcasts/small-steps-giant-leaps/small-steps-giant-leaps-episode-98-voyager/)、[RTG 工作原理资料](https://science.nasa.gov/planetary-science/programs/radioisotope-power-systems/power-radioisotope-thermoelectric-generators/)。
- 旅行者号概念图：NASA/JPL-Caltech，见 8 月 4 日公告。RTG 照片：NASA/JPL-Caltech，见[硬件图片页](https://science.nasa.gov/resource/voyagers-radioisotope-thermoelectric-generator-rtg-2/)。Courtesy NASA/JPL-Caltech；按 [NASA 媒体使用指南](https://www.nasa.gov/nasa-brand-center/images-and-media/)与 [JPL 图片使用政策](https://www.jpl.nasa.gov/jpl-image-use-policy/)用于新闻与知识说明，不表示 NASA、JPL 或 Caltech 对本文的认可。
- 电力关系图和仪器对照图为本文绘制；关系图没有使用遥测数据。

[资料核查与图片许可](sources.md)
