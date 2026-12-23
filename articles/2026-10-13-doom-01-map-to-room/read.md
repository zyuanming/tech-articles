# Doom 入门①：一张平面地图怎样变成可以探索的三维房间？

想象你站在一段台阶前。前面的地板比脚下高，顶也压低了，可中间偏偏还留了一条路。把屋顶掀开、从正上方看，台阶、上面压下来的一截墙，还有中间的空隙，却全挤在同一条线上。这条线究竟要变成什么？这是读 Doom 地图时最值得拿来手算的一道题。

![Freedoom 在 Chocolate Doom 上运行的实际画面：灰色地板、竖直墙面和向远处收缩的空间](assets/01-freedoom-gameplay.png)

*这是 Freedoom 官方的实际游戏截图，由 Chocolate Doom 引擎运行，不是 1993 年 Doom 原版关卡或美术。官方把 320 × 200 的渲染结果调到显示比例，再放大到 1600 × 1200。[截图原页与许可](https://freedoom.github.io/screenshots.html)*

本文用 id Software 公开的 Linux Doom 1.10 代码核对文件结构，另画两间小房来算。小房与这张截图无关。如果想先认认原版关卡，可以看看 [Doom 第一关 E1M1 的地图原页](https://doomwiki.org/wiki/File:E1M1_map.png)。

## 在方格纸上画两间房

A 在左，B 在右。每间在纸上都是横向 256 格、纵向 192 格。玩家站在 A 的中心，朝 B 看。这里一格就是一个地图单位，不必换算成米。

![原创两房间俯视图：A与B之间是一条共享边，玩家从A朝B看](assets/02-two-room-plan.png)

*后面一直用这张原创小地图。虚线标出两间房共用的一条边。*

先给角上的点写地址。沿纸面向右是 x，向上是 y。比如 (256, 192) 指的是从左下原点往右 256 格、再向上 192 格。这里的 y 只管纸上位置，不是屋子里的高度。

![同一双房间的六个顶点坐标，以及向右为x、向上为y的坐标约定](assets/03-vertices-and-lines.png)

从 (256, 0) 连到 (256, 192)，就画出 A、B 共用的那条线。Doom 文件把点叫作顶点（vertex），用两个顶点定义的有向边叫 linedef。边上可以记阻挡标志和触发动作；在这个例子里，我们先顺着它找两边是谁。[1]

![有向边左右两侧：左边是A，右边是B；沿箭头看右侧叫正面、左侧叫背面](assets/04-linedef-sides.png)

沿图上的箭头向上看，右手边是 B，左手边是 A。地图约定右侧叫正面、左侧叫背面；倒转箭头，称呼也会调换，和玩家当时面朝哪边无关。顺着这根线找：右侧的记录指向 B，左侧的记录指向 A。Doom 把这份记录叫边侧定义（sidedef）。它记的是区域编号，以及这一侧墙面用什么图案、从哪里开始贴。要找地板和天花板的高度，就顺着编号去读 A 或 B 的属性。[1][2]

外圈的边背后没有另一间房，画成实墙很自然。中间那根线最有意思。把它当实墙，A 和 B 就封死了；直接删掉，地图又不知道从哪儿开始上台阶。它更像一道交接线：脚跨过去，接下来就用 B 的地板、天花板和亮度。有时换的只是地砖，站在那里甚至看不见墙。

## 给地板和天花板各写一个数

现在给 x、y 之外的高度取个名字：z。A 的地板在高度 0，天花板在 128。B 的地板在 24，天花板在 96。于是 A 的内部净高是 128，B 的是 96 − 24 = 72。

![A的空气范围从0到128，B从24到96；A净高128，B净高72](assets/05-height-intervals.png)

*只看两条色带的上下端。色带画多宽，不表示房间有多宽。*

Doom 把这样一组属性存在 sector 记录里：除了上下两个高度，还有地板和天花板用的图、亮度和特殊效果。[1] sector 常译成“扇区”，这里叫它“区域”，因为它可以是长方形，也可以拐好几个弯。一间屋子里有台阶、坑或明暗不同的地面时，可以拆成多个 sector；隔开的地图片段也可能引用同一条 sector 记录。[2]

![Ultimate Doom Builder文档中的真实区域信息面板，显示Ceiling 128、Floor 0、Height 128以及亮度192](assets/06-editor-sector-panel.jpg)

*这是真实的 Ultimate Doom Builder 文档界面，不是教学房间，也不是 1993 年的编辑器截图。前三项就够用：Ceiling 128 是天花板，Floor 0 是地板，Height 128 是两者相减。[界面原图](https://github.com/UltimateDoomBuilder/UltimateDoomBuilder/blob/bfb9653951445c7a4e4c46b1600e14358e901e44/Help/gzdb/features/sectors_mode/sector_info.jpg)*

![同一两房间的立体剖开示意：A较高，B地板抬高且天花板降低](assets/07-room-cutaway.png)

*把教学房间临近读者的一侧剖开来看。A 的地板低、天花板高，B 的地板抬起来了，天花板又压低了一截。*

看着剖面，你可以把地板和天花板之间想成“有空气的地方”。这个想法等会儿很管用。文件只存边界和高度，程序需要画图或检查碰撞时再拿这些值算，并不用在地图里逐格存空气。

## 站在 A，比较 B 改了哪儿

先让 B 和 A 一样，地板都在 0、天花板都在 128。中间没放栏杆或其他物件时，视线能从底到顶穿过共享边。下图用不同颜色区分两边，方便认出那条边；真做关卡时，它可以完全看不出来。

![同一相机下的教学模型第一步：两边地板天花板等高，共享边不出现上下墙段](assets/08a-model-level.png)

*以下三张都是从同一观察位置算出来的教学图，不是 Doom 实机截图，也不演示经典引擎的绘制代码。*

先把 B 的地板抬到 24。原来视线能从 0～24 这段高度穿过，现在被抬高的地板侧面挡住了。你在边界处看到的台阶，就从高度 0 延伸到 24。Doom 把它作为下墙段，并使用该边侧记录里的下部纹理。[3]

![第二步只抬高B地板，共享边下方出现橙色台阶侧面](assets/08b-model-step.png)

接着把 B 的天花板降到 96。A 的顶还在 128，从 A 看，96～128 这一截现在也过不去，眼前又露出一条上墙段。它取上部纹理。边侧还可以另配中间纹理，比如有透明缝隙的栏杆；这个例子没有放。

![第三步降低B天花板，共享边上方增加橙色上墙段，中间仍保留开口](assets/08c-model-opening.png)

![A与B的高度剖面：共享边底部0到24为下墙，上部96到128为上墙，24到96是开口](assets/09-shared-opening-section.png)

*横向是从 A 走向 B，竖向才是房间里的高度。看中间那条竖线：下方是台阶，上方是上墙，只有中间的 24～96 通着。*

开口好比把两边的空气带叠在一起，只留下都有空气的那一截。底边要过得了两边地板，所以取较高的 24；顶边要低于两边天花板，所以取较低的 96。两者相减，开口高 72。

![把A和B的两条空气高度带重叠，得到24到96的共同部分](assets/10-overlap-formula.png)

换一组数也一样算：

- 开口底部 = 两块地板中较高的那个。
- 开口顶部 = 两块天花板中较低的那个。
- 顶部减底部；结果不大于零，便没有开口。

源码的 `P_LineOpening` 会直接保留相减的结果，所以也可能得到负数。[4] 比如只把 B 的天花板压到地板一样高的 24，开口正好归零。第五篇讲门时会用到这个变化；真正的门通常还要有专门的狭长区域、触发和运动规则。

## 去真的关卡里找一遍

Doom 把地图、图像和声音等资料装在 WAD 文件里。它有一份目录，告诉程序每段字节存的是什么。下图直接从固定版本的 Freedoom MAP01 里读出 LINEDEFS，画出 1,272 条边；文件里还存有 206 条 sector 记录。[1][2][5]

![直接从Freedoom实际MAP01 WAD读取并绘出的平面地图，包含1272条边和206个sector](assets/11-real-map01-plan.png)

*依据 Freedoom 提交 3ac0196 的实际数据绘制，按 BSD-3-Clause 使用。图中未混入地图预处理产生的分割线；也不是自动地图截图。*

再单独找第 0 条 sector。读到的地板是 0、天花板是 128，恰好与教学里的 A 一样，形状却差得很远。

![从真实MAP01文件提取的sector 0边界；该记录的地板0，天花板128](assets/12-real-sector0.png)

*图中不规则的轮廓是从实际关卡提取的；0 是文件记录编号。为看清边界，未叠加怪物和道具。*

这一步也能倒着自己推一遍：sector 记录里只有区域属性，没有把所有角点再抄一次。找出哪些边侧指向它，再找这些边侧属于哪一条边，最后去取边两端的顶点，就能在纸上描出这条轮廓。

## 形状确定后，再贴上砖纹

下面三张小图分别是墙用图块、地板图块和怪物精灵。它们来自 Freedoom 的实际素材，不是从截图里裁出来的，也不是给本文仿画的。

![Freedoom的实际墙用图块、地板图块和怪物精灵，最近邻放大以保留像素边缘](assets/13-real-assets.png)

*展示图采用最近邻放大，保留小色块的边缘。[墙图块](assets/13a-brick-original.png)、[地板图块](assets/13b-floor-original.png)、[精灵](assets/13c-sprite-original.png)保留原尺寸，按 Freedoom 的 BSD-3-Clause 使用。[5]*

纹理负责表面的一片片颜色。经典 Doom 的墙纹理可以由一个或多个 patch 图块组成，所以这里的小砖图块只是可用的材料。[6] 地板和天花板的图像常称为 flat。怪物和道具有自己的位置，常用精灵（sprite）表示；精灵上的透明部分会露出背后的房间。第四篇再看这些颜色怎么落到屏幕上。

![Freedoom官方实际游戏截图：怪物位于画面中间，周围是连续的墙与地板](assets/17-freedoom-creature-scene.png)

*Freedoom Phase 1 / Chocolate Doom 官方实际截图，1600 × 1200。图里可以同时看到怪物和房间表面，但不能据此认定怪物正用了上面展示的那一帧。[来源与许可](https://freedoom.github.io/screenshots.html)*

![同一A与B几何模型采用Freedoom实际砖和地板图块后的计算画面](assets/14-model-textured.png)

*把真实的砖和地板图块用在教学房间上。还是同一个视角和同一个 24～96 的开口；这是原创模型的计算画面。*

## 两个高度够用到哪里？

在一张普通经典 Doom 地图里，每个 sector 只有一对地板和天花板高度。足够做出台阶，也足够让房间有高低变化；但要在完全相同的平面位置上加一间独立的楼上房间，中间还要隔着一层楼板，那就得有两段分开的空气和四个高度。

![同一平面位置上，一段空气只需一对高度；上下两层独立房间需要两段分离空气和中间夹层](assets/15-room-over-room.png)

一条连续斜坡也超出这对数字的能力：同一个 sector 的地板只填一个高度，做不出沿路连续升高的变化。人们说这里是“2.5D”，指的是这种地图结构有约束。它照样能画出透视，也能表现不同高度。现代移植的斜坡、三维地板等扩展，要与经典格式和原版中的视觉技巧分开看。[7]

最后还有个容易吃亏的地方：开口够大，并不能单凭这个数判断角色能否过去。得检查台阶能否跨上去、角色能不能放进去、边有没有单独的阻挡标志，附近还有没有别的物体或边界妨碍移动。[8]

![开口的视觉存在和角色通行是两件事：还要检查高度、阻挡标志与其他物体](assets/16-visible-vs-walkable.png)

如果想把这套算法用熟，拿纸把 A 固定在 0～128，让 B 分别用 0～128、24～96 和 24～24。三个开口的净高应该是 128、72、0。也可以运行附带的 [Python 小脚本](examples/opening.py)，它只用标准库来算几何开口，不启动游戏，也不做完整碰撞检测。

纸上那根线现在有了三截：脚边一块台阶，头顶一段墙，中间还能看过去。下一篇不换房间，只把视点放回玩家眼睛的位置：台阶上那个点，到底该落在屏幕哪一格？

## 源码和图片出处

1. id Software，[doomdata.h：地图文件结构](https://github.com/id-Software/DOOM/blob/master/linuxdoom-1.10/doomdata.h)。对应顶点、边、边侧与 sector 的记录；可先找 mapvertex_t、maplinedef_t、mapsidedef_t、mapsector_t。
2. Ultimate Doom Builder，[项目术语说明](https://github.com/UltimateDoomBuilder/UltimateDoomBuilder/blob/master/Help/terminology.html)。核对边的方向、两侧关系，以及 sector 可以包含多个封闭区域的含义。
3. id Software，[r_segs.c：墙段处理](https://github.com/id-Software/DOOM/blob/master/linuxdoom-1.10/r_segs.c)。上下墙段的判断和绘制比这里的小例复杂；这里没有覆盖天空等特殊处理。
4. id Software，[p_maputl.c：P_LineOpening](https://github.com/id-Software/DOOM/blob/master/linuxdoom-1.10/p_maputl.c)。核对开口顶部取较低天花板，底部取较高地板。
5. Freedoom，[项目与素材许可](https://github.com/freedoom/freedoom)、[所用固定版本的 MAP01 数据](https://github.com/freedoom/freedoom/blob/3ac019628d70b812ffb722f7f2365771b76a9d29/levels/map01.wad)、[截图与截图许可](https://freedoom.github.io/screenshots.html)。
6. id Software，[r_data.c：纹理与图块的组织](https://github.com/id-Software/DOOM/blob/master/linuxdoom-1.10/r_data.c)。用于区分墙纹理与组成它的 patch 图块。
7. John Carmack，[1997 年源码发布说明](https://github.com/id-Software/DOOM/blob/master/README.TXT)。其中将斜坡等列为可增加的特性；这里不把现代端口扩展混入普通经典格式。
8. id Software，[p_map.c：移动检测](https://github.com/id-Software/DOOM/blob/master/linuxdoom-1.10/p_map.c)。可在 P_TryMove 里看到高度空间和台阶等检查。

素材归属、许可证与模型范围见 [sources.md](sources.md)。
