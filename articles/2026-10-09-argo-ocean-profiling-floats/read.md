# Argo 浮标在千米深海待上九天，回来告诉我们什么？

一支海上仪器被放下船，刚浮了一会儿，很快就消失了。按通常的工作安排，要等它再浮出海面发回消息，差不多要十天。

它不在水面测完温就走。卫星可以帮我们看海面，却不直接告诉我们下面一千米是冷是热。用船吊仪器当然能量，难的是让船在开阔大洋的各个角落年年回来，连冬天风浪大的时候也不漏掉。

Argo项目的办法是把出海任务分给一批不必吃饭、也没有船舱的小仪器。让它们下潜、漂移，带着一次从深到浅的测量浮上来，再用卫星把记录交出去。

![研究船部署Deep SOLO深海浮标的真实场景](assets/deep-solo-deployment.jpg)

照片摄于2018年。研究人员从R/V Kaʻimikai-O-Kanaloa部署深海型号Deep SOLO。它的外形与常见的圆筒型核心Argo不同，但靠自主升降测海水这件事相通。NOAA照片，非本篇实拍。[1](https://www.noaa.gov/news/argo-crown-jewel-of-ocean-observing-systems-turns-25)

## 要等九天，才开始往水面量

这类仪器的全名是剖面浮标。剖面就是把不同深度的读数排在一起，好看出水从深处到海面是怎么变的。「浮标」这个老名字倒容易让人误会：它绝大部分时间都不在水面。

按一次典型核心Argo任务走：先在约1000米处停下来随洋流漂约九天；随后沉到约2000米。从那里起浮，边上升边记温度、电导率和压力。出了水面才定位、发报，又下去做下一轮。[2](https://argo.ucsd.edu/how-do-floats-work/)

九天、1000米和2000米说的都是一类常见任务，具体型号和研究海域不同，程序可以改。

![典型核心Argo十天循环的中文流程示意](assets/ten-day-cycle.png)

本文原创流程示意。海面通信发生在循环的衔接处；“十天”包括整个典型循环，并非先在1000米待满十天，再额外进行全部测量。

把每个深度的温度依次写下来，你才知道上面薄薄一层的暖水下面，是骤然冷下去，还是同样暖了一大段。只看水面，这两种情况几乎分不出来。

还得记住，这根温度曲线不是沿一根钉在海中的竖杆量出来的。浮标从底下上来时会被水搬运。同一趟的读数有时间、最近可用的位置与采样路径的限制。

## 船尾投下的设备不都往深处去

还有一种专门留在海面的浮标。Global Drifter Program把它的天线留在水上，再用绳牵一个海锚，让海面附近的海流带它漂；这类设备并不下去量2000米深的水。[5](https://www.aoml.noaa.gov/technologies-advancing-physical-oceanography/)

![海面漂流浮标结构，非Argo剖面浮标](assets/surface-drifter-anatomy.png)

NOAA原图。上方是海面浮体和天线，下方带孔结构是海锚（drogue），中间由绳索连接。这张图用来区分两类“浮标”，不是Argo内部结构。

![从船尾部署海面漂流浮标，非Argo](assets/surface-drifter-deployment.jpg)

这张照片中，工作人员刚放下海面漂流浮标，卷起的海锚和绳索还没完全展开。要测海面附近怎么流，找它；要知道深处的水温怎样一层一层变，找下面那支会潜水的仪器。

## 不开螺旋桨，靠一袋油穿过水层

先在脑子里掂量两个同样重的东西：其中一个把海水挤开得更多，在水里得到的浮力也更大。浮标能做的，就是改变自己的这点体积。

油原来存在机身里面。泵把一部分推到外面的软囊，囊鼓起来，整个仪器变大了，油却还是那一份，质量基本没变。这样平均密度降低，可以调到上浮。需要沉下去时，把外囊缩回去，排开的水少了，浮力也跟着减小。[2](https://argo.ucsd.edu/how-do-floats-work/)

油一直留在封闭管路里，不往海里放；仪器也不靠反复灌海水变重。图里画得很大的一鼓一缩，是为了让人看清它究竟改了哪一个量。

![用封闭油囊调节浮力的原理示意](assets/buoyancy-oil-bladder.png)

本文原创示意。油囊的大小变化经过夸张，未按真实比例；实际泵、油路和耐压结构随型号而异。

上下走用油泵，横着走搭洋流的便车。这样电池能主要用在泵、控制器、传感器和发报上，不必一路推动机身逆水而行；整趟任务才有机会按年算。[2](https://argo.ucsd.edu/how-do-floats-work/)[3](https://argo.ucsd.edu/about/argos-environmental-impact/)

相应地，地图上哪格恰好少了数据，也没法遥控一支浮标马上游过去。能靠的是长期布放，让不同浮标的路线陆续扫过更多海域。

## 探头不会直接尝出海水有多咸

CTD这三个字母说的是电导率、温度和深度。探头其实读压力，再根据水的条件换算深度；盐度也要由电导率、温度和压力等求得。[2](https://argo.ucsd.edu/how-do-floats-work/)

想知道为什么非量三样，先挑电导率看。盐溶在水中会产生能导电的离子，但同一份水的温度或压力变了，读数也可以变。只抄电导率一列，就把盐度变化和其他影响混在一起了。

温度和盐度又一起影响密度。比如一层较淡的水盖在海面附近，会改变上下交换的条件。量了温度却漏掉盐度，就容易漏掉盐度对水层分布的影响。

卫星能从上空看海面高度等变化，浮标接着量下方各层。Argo这个名字也在说这种搭配：Jason是卫星系列的名字，希腊神话里伊阿宋出航坐的正是阿尔戈号。[1](https://www.noaa.gov/news/argo-crown-jewel-of-ocean-observing-systems-turns-25)[4](https://argo.ucsd.edu/about/)

![西北太平洋洋流的可视化示意](assets/currents-visualization.jpg)

NOAA文章采用的NASA洋流可视化。白色纹路是把流动关系画出来的可视化效果，不是从太空直接拍到的白色海水，也不是Argo浮标的运动轨迹。[5](https://www.aoml.noaa.gov/technologies-advancing-physical-oceanography/)

## 同是28℃，到底哪一片海存的热更多

海面都是28℃，一边的暖水只在最上面，另一边往下很深还是暖的。在其他条件大体相同的情况下，你当然不能给这两边记上相等的热量。

先拿两杯同温、装水量不同的水来想：温度没有变，参与储热的水量变了。到了大海，就要一层一层看各处有多少水、相对于同一个参考温度暖了多少，再把账户合起来。要估一个海区，单支浮标也不够，还要拿其他剖面去补不同位置。[4](https://argo.ucsd.edu/about/)[6](https://argo.ucsd.edu/science/argo-and-climate-change/)

海水会同空气交换能量，变暖时又会膨胀，影响海平面。把Argo和卫星、船测放到一起用，才能更好理解这些变化，也可以给海洋和天气预测供数。[5](https://www.aoml.noaa.gov/technologies-advancing-physical-oceanography/)[6](https://argo.ucsd.edu/science/argo-and-climate-change/)

从几条实测曲线到海区统计，空缺处要估，四季的差异要处理，测量误差也得算进去。下面动图能帮人看到，为什么想做这件事，得先把观测网织得足够久。

![Argo剖面观测在全球海洋中的历史积累](assets/argo-observation-history.gif)

NOAA原始动图，完整保留229帧。图中日期从1999-11-01推进到2018-10-31，颜色表示每个1度网格中的累计剖面数，不是海温，也不是2026年正在工作的浮标数量。它展示的是观测记录如何逐步铺开。[5](https://www.aoml.noaa.gov/technologies-advancing-physical-oceanography/)

看图时我会先找那些长期空白而后开始显色的地方，而不只看颜色最浓的海域。船从那里经过一次当然有价值；有机会在不同季节、多年里重复比较，才能接着问现在和从前差在哪儿。[7](https://argo.ucsd.edu/about/observing-system/)、[7·2](https://doi.org/10.3389/fmars.2020.00700)

## 数据到了，还该问一句：探头有没有漂

盐度变化有两种出处：海水真的变了，或者泡在海里很久的探头变了。差一点点放在同一趟里可能不碍事，连着几年比，便有可能把它读成海的趋势。

所以Argo会较快放出经处理的数据供需要时效的应用；到后面，专家拿更长记录、邻近浮标和船测相互比较，才有条件查持续偏差，并在有依据时调整读数，附上质量和误差说明。[8](https://argo.ucsd.edu/data/data-faq/)

天气预报很难等到整段记录收齐，做长期比较倒宁可慢一点。两条发布路线服务两个问题，延时版本也不是放一阵就自然变准：多出来的是参照、复核和人工判断。

因此，把文件下载下来后先找变量的质量标记，看它用的是原始值还是调整值，以及误差如何标注。最省事的误读往往就是一打开文件，径直抓一列画线。[8](https://argo.ucsd.edu/data/data-faq/)

## 海底更深，海面还可能封了冰

核心任务可以量到约2000米，但不少地方再往下还有大片水体。Deep Argo用4000米或6000米等级的设备去量更深处，外壳、浮力调节与探头都要耐住那里更高的压力。[1](https://www.noaa.gov/news/argo-crown-jewel-of-ocean-observing-systems-turns-25)[9](https://argo.ucsd.edu/how-do-floats-work/technological-innovations/)、[9·2](https://argo.ucsd.edu/expansion/deep-argo-mission/)、[9·3](https://argo.ucsd.edu/faq/)

另一类扩展是BGC-Argo，针对生物地球化学问题。它会在温盐压之外按任务添氧、pH、硝酸盐等传感器。想回答的问题决定带哪几种，并非每台都带着同样的阵容。[5](https://www.aoml.noaa.gov/technologies-advancing-physical-oceanography/)[9](https://argo.ucsd.edu/how-do-floats-work/technological-innovations/)、[9·2](https://argo.ucsd.edu/expansion/deep-argo-mission/)、[9·3](https://argo.ucsd.edu/faq/)

![带生物地球化学传感器的Argo浮标结构示意](assets/argo-anatomy.png)

NOAA原图。上端标出定位、CTD、氧、pH、硝酸盐等传感器，下端还标有光学测量部件；带小圆圈的标签表示BGC附加传感器。图中丰富的配置不代表所有核心Argo的标配。[5](https://www.aoml.noaa.gov/technologies-advancing-physical-oceanography/)

极地更麻烦，到了近水面也可能发不了消息。部分浮标会根据近表层温度等线索判断冰的风险，先停止上升，把记录存住，有浮出机会了再发。能避开撞冰，不代表那些剖面能按时到达；采样当时往往也没有卫星位置。[10](https://argo.ucsd.edu/expansion/polar-argo/polar-argo-technical-challenges/)

加一个深度等级、添一个传感器，都会带来功耗、存储或校准问题；少发一次报，又得想后续怎么配回时间和位置。最好想一遍它在海上数年独自工作的样子，再来数配置表上的加分项。

## 十天一趟，最难的是一直有人接班

NOAA在2024年12月回顾了Argo的25年，记录自1999年前后起步形成国际观测网络的过程。[1](https://www.noaa.gov/news/argo-crown-jewel-of-ocean-observing-systems-turns-25) 上面动图有自己的起止日期，不能拿后来更亮的网格去数现在有多少设备。

电池会用光，设备也会坏或搁浅。多数浮标并不会自己回港；能不能捞回，要看位置和附近有没有船。持续观测就得不断补设备，并考虑材料留在海里的影响。[3](https://argo.ucsd.edu/about/argos-environmental-impact/)

只做一次下潜，记下的是某日某地的水，无法回答这里十年后怎样。把许多份沿途留下的读数积累起来，再校它们之间的差别，才可能分辨季节轮回和更缓慢的变化。

开头那支仪器浮上来时只发一份记录。整张图里多一笔，可能只给一个小格添一点颜色。我喜欢这个项目最不显眼的地方：下一趟还有人等它发来记录，下一个冬天也还有新的设备在水下继续量。

图片来源：[NOAA/AOML](https://www.aoml.noaa.gov/technologies-advancing-physical-oceanography/)（洋流可视化署名NASA）及[NOAA部署照](https://www.noaa.gov/news/argo-crown-jewel-of-ocean-observing-systems-turns-25)；中文示意为本文原创。
