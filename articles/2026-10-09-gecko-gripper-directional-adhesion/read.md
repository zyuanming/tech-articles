# 从壁虎脚到太空抓手：机器人怎样在光滑表面抓牢物体？

想在桌上拿起一只盒子，先碰一下再夹紧也来得及。把桌子抽走，盒子和手都浮在空中，事情就变了：如果第一次接触只是推了盒子一下，下一次就得追着它走。

2025年2月4日，国际空间站把这一关当成了一次实验。Astrobee机器人上的蓝色触手围住一块测试方盒；NASA于2月6日公布照片，把它归为自主探测和捕获演示，供未来在轨服务和碎片处理研究参考。[1](https://www.nasa.gov/image-article/robot-gets-a-grip/)[1·2](https://www.nasa.gov/blogs/spacestation/2025/02/04/robotics-demonstration-air-and-water-quality-checks-aboard-orbital-lab/)

![空间站内的实验抓手抓住捕获方块](assets/astrobee-capture-2025.jpg)

方盒是为了实验准备的，照片没拍到机器人在舱外捡回一颗卫星。更值得盯的是蓝色结构与方盒相遇的地方：怎样碰上就抓得住，又能按需要放开？这条接触策略在壁虎的脚下能找到原型。

## 玻璃上没有看得见的把手

![壁虎脚掌与玻璃接触的近照](assets/gecko-foot-on-glass-original.jpg)

隔着玻璃看壁虎脚掌，能认出趾垫上的一层层褶纹。还要放得更大，才会看见成束的细毛，以及毛尖上分出来的更小结构。它们不用等玻璃上出现一个能挂住的凹口；有用的地方在于，许多细端能跟表面贴得足够近。[2](https://www.nasa.gov/technology/tech-transfer-spinoffs/new-commercial-robot-copies-geckos-toes/)

拿一把硬塑料尺放在玻璃上，肉眼也会说「贴上了」。缩到足够小的尺度，接触的可能只剩零星凸起，别处还是有缝。想象把齐刷刷的一块板换成很多能各自跟随起伏的端头：原来跨着的缝，现在有机会被填上。这个类比只管贴合几何，不是在给壁虎的脚毛指定一套弹簧结构。

足够贴近时，中性原子与分子也会因为电荷分布和极化而相互作用。这类作用里有大家常听到的范德华力。离开一点，它就弱很多；贴上许多细小位置，分散的力才加得到一起。[2](https://www.nasa.gov/technology/tech-transfer-spinoffs/new-commercial-robot-copies-geckos-toes/)

## 顺着表面拉一下，抓手才算上了劲

把手掌贴在桌上，往下按是垂直于桌面的力，沿桌面推则是切向力。某些仿壁虎黏附垫刚碰到物体时，还没拿到最牢的接触。沿设计好的方向拉，倾斜的微结构弯向表面，实际贴住的面积变大。卸掉这股力，或换成释放动作，黏附又会减弱。[2](https://www.nasa.gov/technology/tech-transfer-spinoffs/new-commercial-robot-copies-geckos-toes/)[3](https://pubmed.ncbi.nlm.nih.gov/33157899/)[3·2](https://doi.org/10.1126/scirobotics.aan4545)

![方向性干黏附示意](assets/directional-contact.png)

图只画了一排端头，比例也不是显微照片。做成抓手以后，垫片有几组，每片都要能受力和离开，还要有机构控制它们什么时候拉紧。好处是不必每抓一次涂一次胶，也不要求目标先贴上一片配套材料。灰尘垫开了界面、物体起伏大，或者拉的方向带来了剥离，就不能指望它还像演示时那样工作。

## 桌边的吸盘，到舱外就少了一样东西

在家把吸盘压到瓷砖上，靠的是里面压力低，外面的空气把它往瓷砖上压。空间站的舱内有空气；到了接近真空的舱外，普通吸盘没有这样的压差可用。磁铁要挑材料；两根机械手指想夹物体，也得找得到边缘或能从两侧伸进去。

大片光滑表面恰好在这里变成了机会。2017年的研究把仿壁虎垫、让各片分担载荷的机构和能顺应接触的腕部放在一起，测试微重力条件下对大尺寸平面和曲面目标的抓取与释放。[3](https://pubmed.ncbi.nlm.nih.gov/33157899/)[3·2](https://doi.org/10.1126/scirobotics.aan4545)

不过，别把失重和没质量混在一起。一百公斤的物体不必像放在地面那样由手托住，但你若想让它停下，仍得改变它的速度。偏着碰上去，还可能把直线漂移变成旋转。抓手得尽量减小靠近时的速度差，接触时要接得柔和。光看一块垫片能吊多重，读不出它会不会把目标一把推走。

## 先固定一块夹板

![夹板安装在仿壁虎抓手上的试验照片](assets/imagestechnology20150812tech20150812c-16.jpg)

JPL在2015年展示了一个很小的用途：让宇航员把夹板临时贴到舱壁。照片用的是同类的备用面板，拍于地面。普通魔术贴得提前配好两面；这里想利用一块本来就适合贴合的表面。夹板看起来不值一提，试的却已经是整套动作：接触、承载、拿走、下次再用。[4](https://www.jpl.nasa.gov/news/gecko-grippers-moving-on-up/)

再把夹板换成Astrobee。机器人靠电动风扇在舱内移动；有部件能把它固定下来，就不用一直靠气流维持同一个位置。仿壁虎附件的2020年设计论文写的是地面试验。硬件送往空间站，不表示地面的实验结果已经在那里重复了一遍。NASA到2021年公布了Victor Glover参与舱内黏附试验的记录。[1](https://www.nasa.gov/image-article/robot-gets-a-grip/)[1·2](https://www.nasa.gov/blogs/spacestation/2025/02/04/robotics-demonstration-air-and-water-quality-checks-aboard-orbital-lab/) [5](https://arxiv.org/abs/2009.09151)[6](https://www.nasa.gov/image-article/sticking-around-astrobee-tests-gecko-inspired-adhesives-space/)

![Victor Glover在空间站内配合Astrobee实验](assets/victor-glover-astrobee-2021.jpg)

人与机器人Honey同框，抓手的尺寸一下就有了参照。接下来这段动图同样在舱内，只能用来看当时做了什么试验，不能切出去当作舱外追踪或离轨处置的结果。

![Astrobee仿壁虎抓手测试的官方动图](assets/astrobee-gecko-2021.webp)

## 四块垫，不一定一起吃上劲

NASA在2023年回顾试验时写到：材料表现符合预期，接触是否完整、有没有备用垫片、两面碰得是否对齐、怎么吸收动能，仍是往后要解决的问题。感测也很实际：系统得知道垫片是否都贴到了，才好给它们上张力。[7](https://www.nasa.gov/missions/station/iss-research/science-in-space-robotic-helpers/)[7·2](https://ieeexplore.ieee.org/document/9783137)

把四脚凳放到略斜的地上，一条腿先顶住，剩下三条不见得立刻帮它分担。四片垫也是如此。复制一片很牢的材料，不等于自动得到四倍可靠的夹具。接触先后、各垫之间的传力、腕部能让开多少，决定这只手到底有几片在干活。

![LEMUR外部维护任务的早期概念图](assets/imagestechnology20150812tech20150812-16.jpg)

这是JPL在2015年画的LEMUR舱外作业概念图。它给出了一个可能的用法，没有把这件事提前变成已经完成的任务。

## 回到地面，再问一次什么时候能松手

带孔电路板让吸盘难以密封，某些平板工件又不方便从边缘夹。NASA在2020年的技术转移报道记录了仿壁虎思路进入商业抓手，并提到玻璃、太阳能板等应用。那些报道里的负载、成本和型号都有当时的条件，不能代替今天拿自己的工件试一次。[2](https://www.nasa.gov/technology/tech-transfer-spinoffs/new-commercial-robot-copies-geckos-toes/)

资料能够支撑的是地面的相关研究、空间站舱内的接触与捕获演示，以及技术转移。下次看见那只蓝手围住方块，我会多等一拍，看它什么时候开始拉、又怎样把方块放回自由漂浮。能抓牢的材料不少，把抓住和放开都做成可控动作，才是从壁虎那里值得学走的一步。

图片来源：[JPL](https://www.jpl.nasa.gov/news/gecko-grippers-moving-on-up/)，Courtesy NASA/JPL-Caltech；[2025实验照](https://www.nasa.gov/image-article/robot-gets-a-grip/)，NASA/Suni Williams；[2021照片与动画](https://www.nasa.gov/image-article/sticking-around-astrobee-tests-gecko-inspired-adhesives-space/)，NASA。壁虎脚掌：[Bjørn Christian Tørrissen](https://commons.wikimedia.org/wiki/File:Gecko_foot_on_glass.JPG)，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)，未修改；中文示意为本文原创。
