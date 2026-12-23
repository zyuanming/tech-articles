# 进出发生在同一时刻：扫描线算法如何确定事件处理顺序？

## 1. 一万条记录，未必要看一万次钟

开放日的讨论室有 A、B、C、D、E 五份进出记录。我们不问谁坐哪儿，只想知道房间最挤的时候要留几把椅子。

| 同学 | 进入 | 离开 |
| --- | --- | --- |
| A | 1 | 5 |
| B | 2 | 6 |
| C | 4 | 7 |
| D | 5 | 8 |
| E | 6 | 8 |

每分钟瞄一眼不难。但要是有人在两次抬头之间进来又离开，你连那一刻最挤都不知道。与其把时钟越拨越细，不如去看门什么时候开过。
约好 `[l,r)`：l 到点人就进门，r 到点已出去。A 在第 5 分钟离开、D 在第 5 分钟进入，可以直接交接。不允许无缝交接的房间，要把清场时间先写进记录。

![图1](images/01-timeline.png)

图1：自造五段半开停留记录；实心点计入，空心点不计入，横轴单位为分钟。

## 2. 不发生变化的地方，可以直接跳过

拿笔圈出门开过的每个时刻。两圈之间没进没出，哪怕中间隔一千秒，也没有再数一次的理由。
这就是扫过去的办法：指针只在端点落脚，每次更新名单的是那个时刻的一组记录，不去逐秒问空白的地方。

程序里没有画在屏幕上的移动线，只有排过序的事件，和一份尚未结账的状态。

![图2](images/02-slab.png)

图2：两相邻端点之间，成员关系恒定；图中橙框只是没有事件的一个内部片段。

## 3. 只记变化，不抄整份名单

人数账特别短：一段非空的半开停留，在进门处记 +1，离开处记 −1。从空屋的 0 开始沿时间加。
写成这样就把姓名忘了。要知道 D 和谁碰过面，数字 3 可不管用；得在进时记活跃 ID、出时删掉。

等把人换成任务，可以把状态另设成资源用量。这次只问椅子，先让人数计数器只管这一件事。

![图3](images/03-events.png)

图3：A、B、C 的端点事件。D、E 用同样规则生成，两端事件不表示真的有人在端点间移动。

## 4. 同一个时刻，别观察不存在的中间态

把每次开门都记下来，第三列算进门人数减去出门人数：

| 时刻 | 事件 | 净变化 |
| --- | --- | --- |
| 1 | A 进入 | +1 |
| 2 | B 进入 | +1 |
| 4 | C 进入 | +1 |
| 5 | A 离开，D 进入 | 0 |
| 6 | B 离开，E 进入 | 0 |
| 7 | C 离开 | −1 |
| 8 | D、E 离开 | −2 |

看五分钟这笔。A 把椅子空出来，D 接手，结完账仍是 3。六分钟 B 让给 E，也一样。从第 4 分钟起到第 7 分钟来临之前，椅子一直坐满三个。
若程序逐条更新，半开记录要先略过空区间、再让同刻的结束先于开始。但我更愿意把这一刻的变化合在一起：更新一半时的值，不应该拿来宣布人变多了。

![图4](images/04-ledger.png)

图4：完整事件表；5、6分钟净变化为零，但在场者身份已更换，计数器不会保存身份。

## 5. 三个看起来相似、实际不同的问题

最少备几把椅子？三把，`[4,7)` 全段都能碰上这个数。
若问屋子用了多久，从 1 到 8 一直有人，答案是七分钟。两人一起坐的一分钟，在这个账上仍只算一分钟。

若问五个人合计坐了多久，重叠就得分别算。阶梯下面是 `1×1 + 2×2 + 3×1 + 3×1 + 3×1 + 2×1 = 16` 人·分钟，等于 `4+4+3+3+2`。设备日志要换成设备·分钟。尽管三个数都抄自一张表，“最多”“开过多久”“占用累计”不能互相冒充。

![图5](images/05-three-answers.png)

图5：五段记录的峰值为3，联合覆盖长度为7，人数积分为16；三者单位不同，不能互换。

## 6. 只改一个排序细节，就能错出一个峰值

把人减到两位，只留 `[1,3)` 和 `[3,5)`。一个出去下一个才算在，最多只能坐一个。
如果第 3 分钟先给后一个加票就立刻记峰值，等看见前一个离开才减回来，程序会说房间挤过两人。那一幕只存在于两条代码之间。
我会拿这两条作为第一个测试。有时随便跑十万条，反而不一定撞上同一个端点。

![图6](images/06-tie.png)

图6：半开端点交接时不存在两人同时在场；错误来自观测了无现实含义的中间态。

## 7. 把括号改成方括号，答案真的会变

把右括号都关起来：`[1,3]`、`[3,5]`。这回 3 真归两个人，峰值上到 2。可撞在同一个时刻，并没有添出一截时间，联合长度还等于 4。
闭区间在同一点先把开始加进来，拍照，再移除结束；这不能倒背成半开的规则。端点两边都可能开或闭时，干脆每次拍三次：前一小会儿、正好到点、后一小会儿。
三张照片分别负责三个不同的位置。

![图7](images/07-closed.png)

图7：两个闭区间在3这个单点相交。单点可以改变最大并发，却不贡献连续长度。

## 8. 一套同时处理四种括号的办法

把紧靠 x 左侧开区间的人数记作 L。那些人先都当基数，不要急着把他们挪过分界。
真正拍 x 这一张，先划掉在 x 结束但不包含它的人，再写进在 x 开始且包含它的人。单点 `[x,x]` 也在这一张上。这个数叫 P。
跨到右侧，得重算 R：以 L 为底，所有在 x 结束的非零段都出门，所有在 x 开始的非零段都进门。圆括号还是方括号已经无关紧要。

程序会看 P 也会看 R，但不保证找到“最早的一秒”。如果峰值只在 `(1,3)` 内，到 1 时还不算，任挑里面一点又总能往前移。用相邻端点的精确分数中点，至少能给一个可核对、不会舍入到门槛的见证。

![图8](images/08-three-states.png)

图8：混合开闭端点的通用计数式；零长度单点单列，非零区间才计入开始和结束。

## 9. 零长度、重复记录和反向输入

两端都关的 `[3,3]` 可以挤高瞬时人数；一旦有一端开，`[3,3)`、`(3,3]`、`(3,3)` 都没有任何点，连事件也不该记。
相同入场和离场的两台设备应该算两份；同一日志上传两次却只算一个。这要在上游看业务 ID，光逐个扫描猜不出来。
如果写成 `[8,2)`，直接退回，不偷偷交换。时区、夏令时、计量单位和清场余量也先统一；这个实验只收精确整数，不收 float、bool 或任意比较对象。

![图9](images/09-zero.png)

图9：仅左右都闭的零长度区间是单点，其余三种零长度区间为空；反向端点是非法输入。

## 10. 为什么坐标压缩之后，长度还要看原坐标

给 0、1、100 编号 0、1、2，数组只用三格。对先后关系来说，什么都没丢。
可 0 到 1 只差 1，1 到 100 却隔 99。若拿编号的差去算占用长度，两个间隔就都被错当成 1。编号负责索引，真实坐标负责尺子。

端点写到 10³⁰ 也无需排一张每秒表。Python 整数装得下，只是比较和算术的代价也会随位数长；平常说 O(n log n) 是把坐标操作当作单位成本。

![图10](images/10-compression.png)

图10：压缩排序位置只保存顺序；要计算长度或面积，仍需原坐标差，不能用秩差代替。

## 11. 从人数到带宽，进来一个要加多少？

椅子只问几个人，带宽问要多少。任务进来加需求 w，走时扣同样多；2 和 5 同时跑，资源总数是 7，正在跑的任务却只有 2。
附录只数单位权重，没实现资源版。真做资源版时，有任务在跑就另立一项计数：零权任务不会让负载变正，带正负号时更不能拿净负载当存在性。

核数、字节和请求数各用各的账，不能扫到一块就相加。

![图11](images/11-weights.png)

图11：资源权重 2 与 5 的任务重叠，负载 7 而任务数 2；这不是单位计数代码的既有功能。

## 12. 扫矩形：现在每一步要维护一段长度

把时间轴换成 x 轴，扫过矩形的左边就挂上一段 y 区间，过右边就摘下来。两条竖边之间挂着什么，不会变。
想算这条竖带的面积，要把 y 上被盖住的长度合并，再乘宽度。重叠的那截只算一次，不是多个高度简单相加。

两个 2×2 方块压在一起一小格，减法算是 `4+4−1=7`，竖带账上就是 `2+3+2=7`。

重新给整份 y 名单排序可能用 O(n² log n)。要做常见的 O(n log n) 版本，需能动态维持覆盖次数和长度的结构，例如线段树；光给人数计数器换个名不行。

![图12](images/12-rectangles.png)

图12：`[0,2]×[0,2]` 与 `[1,3]×[1,3]` 两个矩形，联合面积为 7；重叠区域不能计两次。

## 13. 为什么一般线段求交更难

换成斜线段，麻烦是两条线可能在途中调换上下位置。交点未必在纸上预先列出的端点里，光按那些点停靠就会错过。
一般实现还得发现交点、维护次序、消除重复，并单独管共线、多线交在一点与数值稳健性。不要把这里靠整数端点加减的代码端去做这个活。
可以借走的只有这个问题：哪件事一发生，状态就和前面不同？

![图13](images/13-crossing.png)

图13：原创两斜线示意；交点改变扫描线上的相对次序，不能把一维加减计数直接当成完整几何求交算法。

## 14. 原始讲义图里，扫描线把什么分开了

David M. Mount的2012年CMSC 754讲义Figure19，用一条竖直虚线区分已扫过区域与未来事件。左侧标出已发现交点，右侧还留着待处理位置。这张原图有用，不是因为它比时间线更复杂，而是它把“过去的结果、当前的状态、未来的事件”放在同一幅图里。

对应章节讨论一般位置下的线段求交：端点与交点都可能成为事件。它的假设包括相关x坐标互异、没有共线重叠、没有三线共点等；原文把退化情况另作讨论。不能借这张图暗示本文程序已处理这些二维问题。
原图仅选Figure19区域，周围正文未搬运；原作者与出处保留。其余十五幅图及示例都是为本篇自制，不是讲义原图的改色复刻。

![图14](images/14-source-figure.png)

图14：Mount讲义第23页Figure19原图区域，仅裁去周围正文；虚线两侧分别提示已处理部分和未来事件。

## 15. 把正确性说成一句能检查的话

想查有没有遗漏，把数轴剪成一片片开区间和单独的点。每条记录在开间隔里包含一个人，就包含那段的每个时刻；人数在里面没有机会变化。
左边从空屋开始。每到一个端点，分别结 x 点和右侧间隔的账，再把后者交给下一轮；最后屋里也应剩 0。这就是算法没有跳过答案的理由。

对n条区间，最多2n个不同端点。创建事件期望O(n)（使用哈希字典）、排序O(n log n)、扫描O(n)，总额外空间O(n)。代码还返回O(n)个点/间隔单元，便于检查；不需要这些单元时可以不保存。哈希碰撞最坏情况和大整数算术成本不在这个简化的单位成本估计内。

![图15](images/15-proof.png)

图15：正确性来自对数轴的完整划分；端点逐点检查，间隔取任意内部一点即代表整段。

## 16. 先写一个慢而明显正确的对照

可以写一个笨办法做裁判：在每个端点和夹在中间的点上，直接问每条记录认不认这个位置，再比较最大人数和原坐标下的长度。

附录枚举端点 `{0,1,2}` 上24种区间（含四种开闭与零长度），再枚举长度0到3的有序列表，共14425组，包括重复记录。它对照峰值、联合长度、累计占用量，并核见证点确实达到峰值。另测试反向端点、bool/float坐标、错误闭合标志和超大整数。

这是小集合穷举，不是形式证明。值得做，是因为同刻交接、空段、单点和重复只需要几条记录就能把错误逼出来。下一步可以搬一搬坐标、打乱记录顺序，看哪些答案仍该不变。
小练习：①把五段示例全部改成闭区间，峰值是多少？②只保留 `(1,3)`，为什么不能返回“最早峰值时间1”？③把所有端点加1000，哪三个输出应保持不变？答案：①4，在5和6这两个点出现；②1不在区间内，且内部没有最小点；③峰值、联合长度和累计占用量不变，见证点随之平移。

![图16](images/16-experiments.png)

图16：作者穷举14425组区间列表，对照端点及中点直接成员判断；另测5个输入边界，不声称覆盖任意类型或任意规模。

## 来源、原图与使用边界

一手参考：[David M. Mount，《CMSC 754 Computational Geometry》，Spring 2012](https://www.cs.cmu.edu/afs/cs/academic/class/15456-f15/Handouts/cmsc754-lects.pdf)，实际读取首版权页及印刷页22–25。

亲眼检查第23页Figure19；仅引用扫描线一般框架与二维边界，不声称完整阅读161页讲义。全文的一维例子、三状态公式、程序和十五幅教学图为独立组织与推导。

Figure19按原文件说明用于本篇免费教育性讲解，保留完整版权与许可说明如下；这不是无条件商业授权，也不是CC0或公共领域声明。若后续付费或商业再利用超出许可条件，需要另核授权。

Copyright, David M. Mount, 2012, Dept. of Computer Science, University of Maryland, College Park, MD, 20742. These lecture notes were prepared by David Mount for the course CMSC 754, Computational Geometry, at the University of Maryland. Permission to use, copy, modify, and distribute these notes for educational purposes and without fee is hereby granted, provided that this copyright notice appear in all copies.

AI辅助起草与程序制图；原始讲义图非AI生成。例子为自造，不是实际学校、人流或平台性能数据。

## 完整可运行实验

保存为 sweep_lab.py，运行 python sweep_lab.py。只依赖Python标准库，输入契约见函数说明。此代码是教学实现，不包含权重、二维矩形面积、一般线段求交或生产日志清洗。

```python
"""Original exact-integer endpoint teaching model; no third-party code."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product

@dataclass(frozen=True)
class Interval:
    left: int
    right: int
    left_closed: bool = True
    right_closed: bool = False

def sweep(intervals):
    """Return peak + one witness, union length, person-time, event cells.

    Inputs: finite iterable of Interval objects, exact built-in integer endpoints,
    boolean closure flags. Empty intervals are ignored; reversed ones rejected.
    Cells: (kind, left, right, count). Point cells have left == right.
    Witness is not claimed to be an earliest time for arbitrary open intervals.
    """
    events = {}  # x -> [starts, ends, closed_starts, open_ends, singletons]
    for it in intervals:
        if not isinstance(it, Interval):
            raise TypeError('Interval required')
        l, r = it.left, it.right
        if type(l) is not int or type(r) is not int:
            raise TypeError('integer endpoints required (not bool/float)')
        if type(it.left_closed) is not bool or type(it.right_closed) is not bool:
            raise TypeError('boolean closure flags required')
        if l > r:
            raise ValueError('reversed interval')
        if l == r:
            if it.left_closed and it.right_closed:
                events.setdefault(l, [0]*5)[4] += 1
            continue
        a = events.setdefault(l, [0]*5)
        b = events.setdefault(r, [0]*5)
        a[0] += 1
        a[2] += int(it.left_closed)
        b[1] += 1
        b[3] += int(not it.right_closed)
    xs = sorted(events)
    active = peak = union = person_time = 0
    witness = None
    cells = []
    for j, x in enumerate(xs):
        starts, ends, closed_starts, open_ends, points = events[x]
        # active describes the open gap immediately LEFT of x.
        at = active - open_ends + closed_starts + points
        cells.append(('point', x, x, at))
        if at > peak:
            peak, witness = at, Fraction(x)
        active += starts - ends
        if j + 1 < len(xs):
            y = xs[j+1]
            cells.append(('gap', x, y, active))
            if active > peak:
                peak, witness = active, Fraction(x+y, 2)
            if active > 0:
                union += y-x
            person_time += active*(y-x)
    assert active == 0
    return {'peak': peak, 'witness': witness, 'union_length': union,
            'person_time': person_time, 'cells': cells}

def contains(it, x):
    return (it.left < x or (it.left == x and it.left_closed)) and \
           (x < it.right or (x == it.right and it.right_closed))

def brute(intervals):
    """Independent direct-membership baseline for finite endpoint cells."""
    xs = sorted({v for it in intervals for v in (it.left, it.right)})
    samples = [Fraction(x) for x in xs]
    samples += [Fraction(a+b,2) for a,b in zip(xs,xs[1:])]
    counts = [sum(contains(it,x) for it in intervals) for x in samples]
    union = sum(b-a for a,b in zip(xs,xs[1:])
                if any(contains(it,Fraction(a+b,2)) for it in intervals))
    person = sum(it.right-it.left for it in intervals)
    return max(counts, default=0), union, person

DEMO = [Interval(1,5), Interval(2,6), Interval(4,7), Interval(5,8), Interval(6,8)]

def self_test():
    opts = [Interval(l,r,lc,rc) for l in range(3) for r in range(l,3)
            for lc,rc in product([False,True], repeat=2)]
    checks=0
    for n in range(4):
        for case in product(opts, repeat=n):
            got=sweep(case); expected=brute(case)
            assert (got['peak'],got['union_length'],got['person_time'])==expected
            if got['witness'] is not None:
                assert sum(contains(it,got['witness']) for it in case)==got['peak']
            checks += 1
    assert (sweep(DEMO)['peak'],sweep(DEMO)['union_length'],sweep(DEMO)['person_time'])==(3,7,16)
    for bad in [Interval(2,1), Interval(True,2), Interval(0,2.0),Interval(0,2,1,False)]:
        try:sweep([bad])
        except (TypeError,ValueError):pass
        else:raise AssertionError(bad)
    assert sweep([Interval(10**30,10**30+3)])['union_length']==3
    return {'exhaustive_cases':checks,'demo':(3,7,16),'extra_boundaries':5}

if __name__=='__main__':
    print(self_test())
    print(sweep(DEMO))

```

---

## 短篇导读：别盯着每秒，盯着变化

想知道一万个停留时间段何时最拥挤，不一定要每秒数一次。两相邻端点之间没人进入或离开，人数就不会变：把端点排序，只处理变化即可。半开区间[进入,离开)在开始处+1、结束处−1，同一时刻一起结账。最小反例是[1,3)与[3,5)：先加后减并立刻取最大值，会编出不存在的2人峰值。

但[1,3]与[3,5]真的在3相交，峰值2。端点开闭不是排序小技巧，而是题目本身。通用做法分别看坐标左侧、点上和右侧；[3,3]是单点，[3,3)是空集。

本篇五段例子峰值3、联合覆盖7分钟、累计占用16个计数单位·分钟。这三个问题不能混算。再往二维走，扫矩形要维护活跃y区间的联合长度，一般斜线求交还要考虑交点引起的顺序交换。

长文含16幅图、完整整数端点实验与14425组小规模穷举。原讲义Figure19有出处和使用条件，其余为原创图解；不宣称生产性能或任意输入已验证。

---

[来源、AI 辅助与许可范围](sources.md)
