# 热泵花一度电送来三度热，另外两度从哪儿来？

冬天开空调取暖，屋里的出风口是暖的，室外机排出来的风反而比周围空气还冷。最容易被忽略的恰恰是外面这股风：有些热在进风时还在空气里，出风时已经被带走了。要算热泵的账，把这股风漏掉，怎么加都加不平。

![空气源热泵室外机的真实照片，可见风扇和四周的换热表面。](assets/outdoor-unit.jpg)

这里说的是常见的电驱动空气源热泵。照片里室外机的风扇让空气掠过换热器，热由管路里的冷媒带走。外面的风并没有被吹进客厅。[美国能源部的设备介绍](https://www.energy.gov/cmei/buildings/articles/cold-climate-air-source-heat-pumps-innovative-technology-stay-warm-winter)

## 电表没算的那两度热

先给它记一笔假想的账：开了一段时间，电表多走了 1 千瓦时，也就是一度电；室外空气交出了 2 千瓦时的热。如果这段时间机器自己没有存下多少热，其他损失也先不算，屋里就收到 3 千瓦时。一度电加两度热，刚好对上三度热。换成电暖器，同样的一度电主要在屋里变成一度热，没有室外那两度来凑。

![热泵能量账本示意：2千瓦时环境热与1千瓦时电能合成3千瓦时室内供热。](assets/energy-ledger.svg)

这就是供暖性能系数 COP 在量的东西：你往屋里送了多少热，用了多少电，两者相除。这笔示范账里 COP 是 3；按同样的运行条件，用供热功率除以耗电功率也能算。[ENERGY STAR 的定义](https://www.energystar.gov/products/air_source_heat_pumps/key-product-criteria) 我更愿意说「每花一度电，屋里收到三度热」，而不说「电被用出了 300% 的效率」。前一种说法让人想起电表只是账的一边，也不会让人以为每一天、每一台机器都能交出这份成绩。

## 外面零下五度，冷媒就再冷一点

两度热既然来自室外，难题就在这儿：外头比屋里冷，热怎么肯往屋里走？热泵把这段路拆成两站。第一站让冷媒比室外空气还冷，空气就肯把热给它；第二站再让冷媒比室内空气热，它就能把热交出来。两次换热都是从暖处到冷处，主要的电花在中间那台压缩机上，风扇、控制等部件也要用电。[美国能源部的技术指南](https://betterbuildingssolutioncenter.energy.gov/sites/default/files/attachments/87812.pdf)和[国家实验室的指南索引](https://research-hub.nlr.gov/en/publications/decarbonizing-building-thermal-systems-a-how-to-guide-for-heat-pu/)都可以对照这条路线看。

顺着管子走一圈。冷媒刚到室外换热器时处在低压、低温的一侧，吸热时液体部分继续汽化，所以这一头叫蒸发器。接下来压缩机对气体做功，把压力和温度抬上去。到了室内换热器，冷媒把热交给空气或水，放热时凝结成液体，这一头就叫冷凝器。最后它经过膨胀阀，压力降下来，一部分液体变成蒸气，其余和蒸气一起回到低温的一侧。这样，下次再碰见同样冷的室外空气，它仍能从对方那里吸热。

![典型蒸气压缩热泵供暖循环：室外蒸发吸热、压缩升温、室内冷凝放热、节流降压。](assets/refrigerant-cycle.svg)

假设外面是 −5°C，把吸热端的冷媒降到 −15°C；屋里是 20°C，就让放热端的冷媒达到 40°C。这些温度只用来说明方向，不是某台机器的运行数据。室外虽然已经零下，−5°C 仍比 −15°C 暖，所以开头那股风经过换热器，出来会更冷。同一套道理也解释了夏天的空调。可逆系统用换向阀改变冷媒的路线，让屋里的换热器吸热，屋外的换热器放热；冬天再把两者的活儿换回来。

![两侧温差示意：室外空气比吸热端冷媒暖，放热端冷媒比室内空气暖。](assets/temperature-steps.svg)

可「还能取热」跟「取起来省力」差得很远。天再冷一点，冷媒的吸热端往往也要降得更低；如果同时还要求室内送出更高温的热，系统就得在温差更大的两端之间搬热，压缩机通常要承担更大的升压幅度。同一台机器这时的 COP 往往会降，具体降多少取决于冷媒、压缩机、换热器和控制方式。

## 省下了电，屋里还是冷，怎么回事？

假设一进寒夜，房子每小时往外丢 6 千瓦时的热，热泵每小时最多补回 4 千瓦时。即使补这 4 份热时 COP 还是 3，按当下这个室温算，每小时还差 2 千瓦时，室温就稳不住。也就是说，COP 回答的是「这一度电花得值不值」，供热能力回答的是「这一小时送得够不够」。买机器时，后一个数字常常跟前一个一样要紧。

![供热能力与房屋需求的概念曲线：天气变冷时，需求可能上升，热泵最大供热量可能下降。](assets/capacity-vs-demand.svg)

图里两条线什么时候交叉，要拿当地冬天的设计温度、这栋房子的热损失和具体型号的性能表来算。拿[美国 ENERGY STAR 的寒冷气候认证](https://www.energystar.gov/products/air_source_heat_pumps/key-product-criteria)作个对照：按规定测试，室外 5°F（−15°C）下，COP 至少为 1.75；同一个低温点的制热量，还要不少于 47°F（约 8.3°C）时标称制热量的 70%。这两道门槛缺一不可，而且即使都过了，也不能保证搬到任何一栋房子都带得动。雪地里能运行、最冷时能暖屋、整个冬天能省电，是三回事。

![积雪环境中的空气源热泵室外机实拍。](assets/snow-unit.jpg)

积雪本身倒不一定是最麻烦的，藏在翅片上的一层霜就够碍事。室外换热器比空气冷，在合适的温湿度下，水汽会在上面结霜，堵住过风的缝，热也更难传过去。有些热泵会短时间把热送回室外换热器来融霜，暂停正常的室内供热；有的会同时开辅助电加热。那一刻如果看到室外机冒出白汽，单凭这一眼还判断不了是故障还是在除霜。[能源部的除霜说明](https://www.energy.gov/cmei/buildings/articles/radiation-defrosting-technique)；[低温空气源热泵实地报告](https://www1.eere.energy.gov/buildings/publications/pdfs/building_america/low_temp_air_source_heat_pump.pdf)

我喜欢一份 [2023 年的寒冷气候现场研究](https://research-hub.nlr.gov/en/publications/field-validation-of-air-source-heat-pumps-for-cold-climates/)的做法：研究人员每 5 秒采一次空气侧和电功率数据，分辨热泵实际送出的热、辅助电加热和除霜，还去检查房子和风管，看设备选得合不合适。把整天用电抄在一张表里，能知道花了多少电；把这些时段分开看，才有机会说清电花在了哪里。下面这张住宅设备图来自能源部 2017 年的介绍，跟上述研究不是同一份数据。

![美国能源部2017年寒冷气候热泵文章的完整正文配图，展示住宅、室外机与室内末端。](assets/doe-field-example.jpg)

## 到了交电费的时候，再算一遍

回到那个每小时漏掉 6 度热的房子。如果先补好漏风的门窗，每小时用不着补那么多，机器也许就带得动了。这是房子的热量账。电量账则要把稳定运行、启停、除霜、待机和辅助电热都记上，不能把一个温和天气测得的 COP 直接当成整冬的平均。[低温设备说明](https://www.energy.gov/cmei/buildings/articles/cold-climate-air-source-heat-pumps-innovative-technology-stay-warm-winter)和[现场测量报告](https://research-hub.nlr.gov/en/publications/field-validation-of-air-source-heat-pumps-for-cold-climates/)看的是不同层面的事。

如果原来用电阻取暖，在供热量和电价相同的情况下，少用电就能少付电费。原来烧燃气或燃油，就得按各自的价格和旧设备能把多少热送进屋来算；要不要为新设备掏钱，还得把安装、可能的配电改造和维护加进去。[美国能源部的采购指南](https://www.energy.gov/cmei/femp/purchasing-energy-efficient-residential-air-source-heat-pumps)也强调要看整个使用周期。至于排放，电从哪儿来、冷媒有没有泄漏或得到回收，都在电表之外。不能拿一个 COP 直接换算成全家的费用或减排百分比。

所以下一次听到「一度电顶三度」，我会先问：这是多冷的天测的？那天它一小时到底能送多少热，我家要多少？除霜和辅助电热有没有加进账里？热泵真正值得高兴的地方不需要一个夸张的百分数：只要条件合适，花一度电，就能把原本留在窗外的热也一起请进屋。冬天站在室外机边上，吹出来的那股冷风就是另一头。

图片来源：[DOE住宅设备图](https://www.energy.gov/cmei/buildings/articles/cold-climate-air-source-heat-pumps-innovative-technology-stay-warm-winter)；[室外机](https://commons.wikimedia.org/wiki/File:Heat_Pump.jpg)，Kristoferb，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)；[雪中室外机](https://commons.wikimedia.org/wiki/File:Ecodan_outdoor_unit_in_the_snow.jpg)，PeterEastern，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，两照均未修改；中文示意为本文原创。
