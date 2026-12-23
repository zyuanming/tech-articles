# 香农的迷宫鼠只记住每个路口下一步往哪走，第二次就能避开死路

手指在纸上画好的九格迷宫里走到 D，向南进了 G，碰壁，又退回 D。终于找到目标以后，再把手指放回起点。这次来到 D，直接向东。不是谁把「往南、退回来」从一卷录像上剪走了；只要用一个新箭头盖掉 D 上那一个旧箭头，整段弯路一下就没了。

![Claude Shannon 的历史肖像，Konrad Jacobs 摄](assets/00-shannon.jpg)

这是克劳德·香农（Claude Shannon），Konrad Jacobs 摄；Commons 标注权利人为 MFO，保留 284×400 原文件，未更改。许可 [CC BY-SA 2.0 DE](https://creativecommons.org/licenses/by-sa/2.0/de/)，见[文件页与 VRT 授权记录](https://commons.wikimedia.org/wiki/File:ClaudeShannon_MFO3807.jpg)。未核实拍摄日期。

20 世纪 50 年代，香农展示过这样一台迷宫机器。后来大家常用 Theseus（忒修斯）称呼那只鼠形装置。[Bell Labs 的实物照片](https://www.nokia.com/about-us/newsroom/media-resources/nokia-bell-labs-centennial/)和[影片入口](https://www.nokia.com/bell-labs/about/history/innovation-stories/information-theory-turns-75/#the-brilliance-of-claude-shannon)可看历史外观；下面走规则，主要根据[香农的报告重印本，681—687 页](https://www.jonglage.net/theorie/notation/siteswap-avancee/refs/books/Claude%20Shannon%20-%20Collected%20Papers.pdf#page=717)。报告讲会碰隔板的感知触头，不能拿它给每个后来的鼠形版本报精确外观和继电器数量。

## 迷宫下面，是什么在记？

报告里的迷宫有 5×5 个格子。隔板可以挪，目标插到相应的格子。两台电机分别沿东西、南北方向移动触头。碰到隔板，触头先退回格子中心，再决定往哪里试。没有现代处理器芯片，依然需要电路来认输、重试和记下新的状态。

![触头、可改隔板、两个方向的电机以及继电器电路的功能关系](assets/01-machine.png)

这是功能图，原机的[电机、丝杠、感知触头和插孔见图 1](https://www.jonglage.net/theorie/notation/siteswap-avancee/refs/books/Claude%20Shannon%20-%20Collected%20Papers.pdf#page=718)，[香农与装置的照片见图 2](https://www.jonglage.net/theorie/notation/siteswap-avancee/refs/books/Claude%20Shannon%20-%20Collected%20Papers.pdf#page=719)。图和历史照片不是同一种材料。

继电器可以先当一个用电控制的开关。线圈通电，磁作用让触点改接；触点的开合，又决定下一段电路有没有电。[OMRON 的继电器原理说明](https://www.ia.omron.com/support/guide/36/introduction.html)

![断电与通电时，线圈和触点状态的原理示意](assets/02-relay.png)

把触点跟其他电路接好，就能让一个状态一直维持到另一个信号来改它。不能据此就说所有继电器都断电不忘。香农演示关机后，那批继电器回到不再保存迷宫知识的状态。

两个能各取 0 或 1 的状态，可以写出 00、01、10、11，够为四个方向各留一个号。图上编号只是教学约定，不是考证出的原接线。香农报告说每个格子用两个继电器，25 格就是 50 个记忆继电器；整机还负责控制和计数，他回答的总数是约 75 个。[原报告第 684 页](https://www.jonglage.net/theorie/notation/siteswap-avancee/refs/books/Claude%20Shannon%20-%20Collected%20Papers.pdf#page=720)

![两个二态量表示四个方向的教学编码](assets/03-two-relays.png)

一个格子只装一个方向：你会拿它记一堵墙，还是记一条路？香农选择把方向在尝试时更新，走出去就留下刚走的那个方向。往后又来一次，再用新的离开方向覆盖旧的。不问「曾经试过哪些」，只剩「最后一次怎么走」。

## 把 D 下面那个死胡同走一遍

我们自己画九格，A 起步，C 是目标，缺口可通。初始箭头一律向西，这是为手算选的，不是历史装置默认参数。你可能一眼就看到 A→B→C 两步可达。暂且别告诉机器，等它自己走。

![九格教学迷宫，起点 A、目标 C，带墙与通道](assets/04-maze.png)

探路也不用掷骰子。读出本格原有方向，逆时针旋转 90° 再试，顺序是东→北→西→南→东。刚进一格时，首选若正好原路退回，就跳过它；随后继续轮转时不再禁止回头，不然死胡同无从退出。下面模型按这个解释记离散动作，撞墙与退回合为一个失败事件，不模拟电机运动、触点抖动和线路时序。[规则依据，原报告第 684 页](https://www.jonglage.net/theorie/notation/siteswap-avancee/refs/books/Claude%20Shannon%20-%20Collected%20Papers.pdf#page=720)

A 的旧箭头向西，转一下是南，走到 D。D 同样转成南，走到 G。G 往南是外墙，往东也是，转到北才回得去 D。到了 D 再看，它已经不是原来那张西向纸条了：刚才南下时覆盖成了南。现在由南转到东，就能去 E。

![从 A 到 D、进入 G 死胡同、再返回 D 改走 E 的逐步记忆变化](assets/05-exploration.png)

这段里有尝试方向而没有跨进下一格的时刻。把它们分两列记：碰墙时方向可以更新，但位置没变；跨格时才多走一步。同一条完整路线是 A→D→G→D→E→H→I→F→C，跨格 8 次、碰墙 6 次。

![程序记录的首次探索位置 0 到位置 8](assets/06-first-trace.png)

[事件表](examples/events.csv)逐条保留了两种动作。到 F 时尤其能看出首选规则的影响：旧箭头是西，转成南会返回刚来的 I，先跳到东；东是墙，再转北，才进 C。B 从没走到过，别把它原先那张西向纸条也算学习成果。

![首次到达目标后各格最终方向，未访问的 B 灰色标出](assets/07-memory.png)

再看 D。D→G 时，D 写下南；G→D 时改的是 G；D→E 时，D 才换成东。退回起点后，换用目标策略，不先按探索方式旋转，先读本格的箭头。于是 D 不再分心去 G。A→D→E→H→I→F→C，跨格 6 次，不碰墙。这里说的直接，是不再探旧弯路，并不是走直线或找到了最短路。

![D 格先记南，再在最后一次离开时改记东](assets/08-overwrite.png)

![按最终方向重跑，绕过 G 死胡同](assets/09-replay.png)

## 给每张纸条补一个写入时间

「最后一次」到底凭什么把环去掉？先固定墙和目标，而且已经走完一趟，到目标就停。给每次跨格的出发编号：这个例子里 A 最后离开编号 0，D 是 3，E、H、I、F 分别是 4、5、6、7，然后进 C。

![最终路径上最后离开序号严格递增的例子](assets/10-proof.png)

用手指沿着最后箭头从 U 走到 V。写那张纸条时，机器确实从 U 进了 V。V 若不是终点，当时就还得从 V 离开。所以 V 的最后离开一定比 U 的晚。沿着箭头时间只能越来越晚；要回到同一格，又得回到同一张纸条的时间，不可能。这证明了成功一趟、墙和终点不变时，任何访问过的非终点都能沿最后出口到目标。它没证明随便找一套探索规则，第一趟就一定成功，更没测历史装置的导线。香农报告解释的是他那一套探索策略在有限可解迷宫里的性质。

记得刚才从 A 望见的近路吗？A→B→C 两步。箭头带你走六步，是好用，却不是最短。那次探路压根没访问 B，谈不上比较两条路。香农在问答里也说，要挑更好的路线，得再存候选、再添比较电路。[原报告第 685—686 页](https://www.jonglage.net/theorie/notation/siteswap-avancee/refs/books/Claude%20Shannon%20-%20Collected%20Papers.pdf#page=721) 配套里用广度优先搜索验两步，它只是拿来当尺，没放进机器帮它选路。

![同一迷宫中，记忆路径 6 步与更短路径 2 步的对照](assets/11-not-shortest.png)

换到 G 开始，则可以按旧箭头先到 D，再接上余下的路。留在各格的纸条不用从 A 逐字背起。若从没来过的 B 出发，初始西向碰巧通到 A，这一组会走 B→A→D→E→H→I→F→C，7 次跨格、0 次碰壁。换个初始方向，这个好运就可能没了。[报告第 686 页](https://www.jonglage.net/theorie/notation/siteswap-avancee/refs/books/Claude%20Shannon%20-%20Collected%20Papers.pdf#page=722)说，目标策略遇到墙会转 90° 再试，不会一碰就清空所有记忆。陌生地方有机会借这个办法接上熟路。

![从未访问过的 B 开始，先走到 A，再接上熟悉路线](assets/12-unfamiliar.png)

## 只加一堵墙，试试看旧纸条还敢不敢信

堵住 F—C 之间的出口，目标仍在 C，A→B→C 仍通。让机器从 A 照旧走。F 向北撞到新墙，转到西，进 E。问题不只是一声碰响：E 指向 H，H 指向 I，I 指向 F；F 已经把北改成西，于是又回 E。之后尽走合法通道，也可以兜同一个圈。

![改墙后 E、H、I、F 形成旧记忆的循环](assets/13-changed-wall.png)

这不推翻编号证明。眼前的箭头有旧有新，已经不属于同一趟成功行走，墙也变过。关闭策略切换，程序截到 24 次跨格仍没到 C；24 是停止观察的位置，不是成功用时。环本身可以从四张纸条直接读到。

香农给装置留了个退出旧办法的机会：目标策略下走过一段还没到，就切回探索。报告里的计数门槛是 24。[原报告第 684—685 页](https://www.jonglage.net/theorie/notation/siteswap-avancee/refs/books/Claude%20Shannon%20-%20Collected%20Papers.pdf#page=720) 在 25 格里，一条不重复格子的路线最多跨 24 条边，这是我们给数字做的数学解释，不冒称香农选择计数值的私人动机。九格模型用 8 次跨格当门槛，不数撞墙，跨入目标先判成功；这三项是模拟定义，不还原每个硬件事件。

![实际事件日志绘出的策略切换轨迹，8 次跨格后进入探索，14 次到目标](assets/14-switch-trace.png)

在第 8 次跨格后，程序在 I 切回探索。后来 I→F→E→D→A→B→C，合计 14 次跨格、7 次碰墙。详细动作在[结果文件](examples/results.json)。它没有先抹掉全部纸条，只是改回「旋转、试错、更新」，允许旧记录被新尝试覆盖。计数器并不知道谁加了墙，只知道这样走了够久，还没到。

用[示例程序](examples/run_model.py)复跑，可得到 [results.json](examples/results.json) 和 [events.csv](examples/events.csv)。九格原例有十条开放通道，第二个版本只关 F—C。程序跑首次探索、重跑、从 B 开始、改墙不切换、改墙后切换五种情形：

```bash
python examples/run_model.py
```

![五种情况中成功跨格与碰墙次数的实际模型结果](assets/15-results.png)

另外，程序枚举了 2×2 里最多跨 8 次、初次到 D 即停止的 30 趟，核最后出口的时间严格递增；又把 3×3 的 4,096 种墙布局枚举一遍。1,494 种 A 到 C 可达的布局，在统一初始向西与这套语义下都找到 C，最慢跨 20 次；每次沿最终箭头重跑最多 8 次到 C。没穷尽所有初始向，也没给所有规模的搜索上界。这些数是离散程序跑出来的，不是历史机器的实测步数。

想再玩两下，把目标从 C 改到 B。原来的保证现在还管用吗？又或者只给你最终那几张纸条，你能数出它第一次到底进过几回死胡同吗？换了终点，原来的保证就不再适用；早期的碰壁次数也还原不出来。香农在报告末尾称这些小箭头是格子上的向量场，我喜欢这个起点。想让一次走错下次有用，并不非要记住整段旅程。先在分岔的地方保住那个最后走对的方向。

---

原始资料、图片范围与许可见 [sources.md](sources.md)；运行方法、模型约定和全部输出见 [examples/README.md](examples/README.md)。正文与原创教学图以 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 提供，署名 zyuanming；原创代码使用 MIT 许可。链接史料、照片和影片仍归各自权利人，不属于本文再授权范围。
