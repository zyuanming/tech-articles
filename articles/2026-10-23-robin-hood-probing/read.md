# 还没遇到空位，Robin Hood 哈希为什么能确认没有这个键？

八个槽里放了四个键。找不存在的 E，从槽 1 往后看，查到槽 3 就停。槽 3 没空，前面也没找到 E，凭什么停？另一种线性探测会老实走到空槽才能下结论。要看这里凭什么多知道一点，得先还原四个键搬家的过程。本文用的是线性探测、Robin Hood 交换和回移删除，缺一条规则不能照搬这篇的快速判断。

![图1](images/01-share-distance.png)

图1：自造八槽例子，同序插入 A、B、C、D。上方普通线性探测把三步都留给 D；下方 Robin Hood 把位移分给 D、B、C。这里的 h 是起点，d 是向前走的格数。

## 一个槽要看一次，在起点也一样

八个槽从 0 数到 7，过了尾巴接回 0。键散列成的数字映射到一个起点；本例直接指定 A、B、C、D 的起点 1、2、3、1，不是在推荐一个哈希函数。起点有人，就沿相邻槽向前。所有键放在同一个数组，不接额外链表，这是开放寻址中的线性探测。d（DIB）是键沿路从起点走到当前槽的步数，不等于看过几个槽：找到键时，连出发那一格也算，共 d+1 个。

![图2](images/02-distance-wrap.png)

图2：位移沿探测方向计算，跨数组边界也要算。起点 `7` 到位置 `0` 的位移为 `1`，不能直接得到负七。 此图仅示意模距离，其他空格不表示一张有效完整表的状态；在这里维护的合法表里，从键的起点到当前位置的探测路径不得有空洞。

越过尾巴后用 (当前位置−起点) mod 8；从 7 到 0，就是往前一步。两个键的起点可能相同，但查找时还得辨别真正的键。

## 不让走得更远的那个继续承担所有路程

A、B、C 各在起点，槽 1、2、3 的 d 都是零。D 从槽 1 开始。规则是：待安置的键若比当前住户已经走得远，就占掉这个位置，把住户带到下一格；同样远时不换。NIST 算法词典把这种让较长探测者留位的选择放在更一般的框架里；下面所有步骤只按相邻槽走。

![图3](images/03-starting-table.png)

图3：A、B、C 的起点依次为 `1、2、3`；D 的起点也是 `1`。后续每一幅都沿用这些起点，不暗中更换哈希结果。Robin Hood 的规则只有一句核心话：当来客已经走得比住户更远时，让来客留下，原住户继续向前走；距离相等时不交换。

D 在槽 1 刚到，和 A 都是 0，于是 D 接着走。

![图4](images/04-tie.png)

图4：D 在槽 `1` 与 A 的位移同为 `0`。这里选用严格大于才交换的规则，平局保持原住户，D 走向槽 `2`。

到槽 2，D 已走 1 格，B 仍是 0。D 留下，此刻在手里没安置的是 B。

![图5](images/05-swap.png)

图5：槽 `2` 原住户 B 的位移为 `0`，来客 D 的位移为 `1`，所以 D 留下。后续继续搬的是 B，要沿用 B 的起点与位移，不能把 D 的计数硬套给 B。

现在千万别替 D 继续数：B 起点为 2，走到槽 3 才第一次离开家门。它以 d=1 换出 d=0 的 C。C 再走一步落到空槽 4。顺序成了 A、D、B、C，距离是 0、1、1、1。没有添槽，也没有少键；只是让原本留在起点的两个键各多搬了一步。

![图6](images/06-chain-result.png)

图6：B 与 C 再交换后，C 落入槽 `4`，插入完成。四把键都还在，原先的第一个空槽 `4` 被填上。

如果 D 本来就从槽 2 起步，它在 B 面前也会平局，不会一上来换走 B。决定权不在姓谁、进表早晚，而在到达眼前这格前走了多远。

## 四个人加起来，路程并没有少

用普通线性探测，头三个键都不用搬，D 独走三格，距离 0、0、0、3。两种摆法总步数是 3，均值 0.75，成功查询平均检查 1.75 个槽。在 Robin Hood 摆法里 D 少看两格，B、C 各多看一格，A 一样。公平说的是少一个极倒霉的，不是人人提速。

![图7](images/07-variance.png)

图7：图1同一例子的精确算数。两种方法位移总和都是 `3`，四个键的平均位移都是 0.75，但本例最大值与方差减小。一次成功查询探测数为位移加 `1`；这不是通用性能基准。

从每个距离扣掉 0.75，平方再平均，原先是 1.6875，交换后 0.1875。这是手上四把键的方差，不是 CPU 实测。名称借用劫富济贫的直觉，实现只比较整数。Pedro Celis 的 1986 年滑铁卢大学论文和他与 Larson、Munro 在 1985 年的论文研究这类探测代价；它们涉及各自模型和查法，不把摘要结果当这段程序的速度保证。

## 回到开头：E 到槽 3 可以收工

E 的起点也定为 1，还没插进来。槽 1，E 距离 0，A 也是 0；槽 2，E 距离 1，D 也是 1。两次只知道键不一样，不能停。到槽 3，查询距起点已有 2 步，住在这里的 B 却只走了 1 步。现在才能断定 E 不在，槽 4 和下一格空位不用看。

![图8](images/08-early-stop.png)

图8：查询 E 的当前位置离起点已有两步，却遇到仅离家一步的 B。满足住户位移小于查询距离的停止条件，不必继续读槽 `4` 或空槽 `5`。

假如 E 后面真有一份，早先也必须经过槽 3。两步赶上一位只走了一步的住户，按插入规则本该留下。光说“早先会交换”还不够：搬过别的键、删过东西以后，也要能保住这条关系。

![图9](images/09-stop-invariant.png)

图9：提前停止依赖整个表一直维护 Robin Hood 顺序。直观反证是，若同起点的 E 真在后方，它早先经过低位移住户时就会夺取位置。混入普通插入、错误删除或另一套探测序列后，不能照搬这条判断。

从空槽之后把圆环剪开。同一槽位，走得更远意味着起点更靠前；插入发生的交换阻止较早起点被较晚起点挡在后面。删除接着沿原路补洞，也不能破坏这层顺序。故查询遇到一个起点已经比目标更晚的住户，就越过了目标可以藏的位置。这里不是说 d 从小到大排成一列。普通线性表没守这条交换关系，直接套早停会错。要停须严格小于；相等不算。

## 真把 E 放进来，再删 D

E 在槽 1 与 A、槽 2 与 D 都平局；到槽 3 换出 B。B 再换出 C，C 落槽 5。现在 1 到 5 是 A、D、E、B、C，d 为 0、1、2、2、2。要找另一个同起点但缺失的 F，走到槽 4，自己的 3 已经比 B 的 2 大，在那里收工。

![图10](images/10-add-e.png)

图10：在 A、D、B、C 的表中再插入起点为 `1` 的 E，得到 A、D、E、B、C，位移 `0、1、2、2、2`。这张表用于后面的删除演示。如果继续查一个同起点但不存在的 F，查询距离会依次是 `0、1、2、3`；到槽 `4` 时，住户 B 的位移是 `2`，`3` 大于 `2`，因此在这里停。注意：尚未遇到空位也能提前停，是因为额外维护了结构信息，不是因为哈希函数能够预言不存在。

试删槽 2 的 D。如果一擦了事，E 还在槽 3，却会被提前遇见的空格挡住。查找返回“不存在”，错的是删法，不是 E 偷偷消失。

![图11](images/11-delete-wrong.png)

图11：错误地把 D 所在槽 `2` 清空。查询 E 从槽 `1` 开始，在槽 `2` 遇空就会结束，漏掉槽 `3` 的 E。图中故意展示的是坏状态，不能用于实际查找。

一种做法是留墓碑，告诉查询不能在此停；这里选择真的补洞。洞在 2，后面的 E 离起点两步，确实走过这个洞，把它退一步填上，d 减为 1。洞到了 3，再请 B 退；同样请 C 退到槽 4。看到槽 6 原本空着，停止，最后的洞留在槽 5。

![图12](images/12-backshift.png)

图12：回移删除的三个中间状态。E、B、C 各朝起点方向挪一格、位移减一，洞依次从 `2` 到 `3、4、5`；槽 `6` 已空，因此最终把槽 `5` 留空。“回移”是沿着前进探测的反方向退一格。在线性数组中看起来通常是向左；跨边界时，则可能从 `0` 搬到 `7`。别把它写死成索引减一后不处理边界。

即使下一槽不空，只要它的住户就住在起点（d=0），也得收工。把槽 3 起步的 C 强塞进槽 2 后，查 C 一开始就看见槽 3 空了。它本来就没经过槽 2，补进去反而离开了正常查找路径。

![图13](images/13-home-boundary.png)

图13：回移删除遇到位移为 `0` 的键必须停。这里 C 的起点是 `3`，不能为了填槽 `2` 的洞，把 C 放到查找路径开始之前。

Goossaert 在 2013 年回顾了给自己的实现加入后移补洞、得到 Paul Khuong 修改帮助的过程。观察到的 DIB 分布不是本例的纳秒耗时，也不是最坏界；上图是小表算出来的，不是他的试验结果。

## 数组头尾处，下一步仍然只是一格

令 A、B、C、D 起点为 6、7、6、0，按原顺序插入。沿 6→7→0→1 是 A、C、B、D，距离 0、1、1、1。从画在纸上的数组两头看，好像两个簇；顺着探测方向读，它就是一条。删 A 后，C 从 7 退到 6，B 从 0 退到 7，D 从 1 退到 0，每个 d 减到零，最后清槽 1。

![图14](images/14-wrap-delete.png)

图14：另一组自造起点 A=6、B=7、C=6、D=`0`。上图跨末尾形成簇；删除 A 后 C 从 `7` 到 `6`，B 从 `0` 到 `7`，D 从 `1` 到 `0`，每次位移减一。

代码让所有前进都用 (i+1) mod m；查找最多走 m 次，防止坏状态把程序留在圆环里。

## 专门找一段会让 d 降下去的表

A、B、C 都从 1 来，D 从 4 来。填完连续的槽 1 到 4，d 正是 0、1、2、0。D 行至起点就遇到空位，根本不用拿自己的距离和槽 3 的 C 比。四个键便推翻了“整段 d 有序”的说法；早停靠的是同一槽上住户和查询的起点关系。

![图15](images/15-not-sorted.png)

图15：A、B、C 都从 `1` 出发，D 从 `4` 出发，所得连续非空区域位移是 `0、1、2、0`。它完全合法，说明不能把提前停止理由误说成整段位移单调不减。

把七把不同键都派到起点 0，平局规则会让它们各走 0 至 6 步，找最后一把还是查看七次。

![图16](images/16-limits.png)

图16：七个不同键的起点都为 `0`，Robin Hood 也会形成很长的探测链。此构造说明不存在“每次查询都只查几格”的无条件保证。Robin Hood 不能替你制造一个优质哈希函数。输入分布糟糕，或者攻击者故意让键落在一起，它也会遇到长链。普通平均表现依赖模型和实现，不能许诺每一次操作都是常数成本。

好坏取决于哈希分布和拥挤程度。五键八槽的装载因子是 5/8；空得越少，遇长链、长段回移的机会越大。实际开销还要看键比较、缓存、元数据、搬的是指针还是完整对象。不能让外部把槽地址当永久地址。容量变了可能连起点都要重算，通常要重新插入，不是接上空槽就好。并发读写也得另设计同步，这个例子只有一个线程。

## 拿教学程序对一遍槽位

模型只存键，homes 明确给起点，容量固定。已有 m−1 个不同键时，再加入新键先抛 OverflowError，至少留一个空槽，半张表也不会被改坏。未知键名触发 KeyError，是实验接口的限制。add 预先调用 locate 检查重复，因而可能多走一次；重复插入和删缺失键返回 False，不拿它参加性能竞赛。

可以先算出图 6 再看 build(8, homes, 'ABCD').snapshot()，或者复制一份程序，临时把回移写成清空，抓住那个明明在表中却找不到的 E。原测试穷举五槽三键全部起点与插删次序 4500 例，另有 20000 个固定种子操作和 Python set 对照，并验环绕、重复、缺失、容量拒绝不变和真实 d。它能抓实现错误，不代替一般证明、并发审查或生产压测。

最值得拿走的不是哪个键能少走几步，而是一张表能给“不存在”出示什么证据。插入和删除维护了这份证据，查到 B 时，才可以理直气壮地停下。

## 来源与图像说明

- [NIST 算法词典：Robin Hood hashing](https://xlinux.nist.gov/dads/HTML/robinHoodHashing.html)：交换原则及原始文献线索。
- [Pedro Celis，Robin Hood Hashing，1986](https://cs.uwaterloo.ca/research/tr/1986/CS-86-14.pdf)：实际取得的74页扫描论文；这里只使用核读的标题页、摘要及书目信息，没有将未逐页核验的证明或特定性能界限套给教学模型。
- [Stanford CS106B 原课程作业](https://web.stanford.edu/class/archive/cs/cs106b/cs106b.1214/build/assignments/7-hash-off/)：已核读的简介将 Robin Hood 描述为线性探测的改进。具体交换、早停与回移规则不归因于该页面未核读的章节。例子、图与代码均另写，未复制作业题或实现。
- [Emmanuel Goossaert 的回移删除实现记录](https://codecapsule.com/2013/11/17/robin-hood-hashing-backward-shift-deletion/)：用于核对回移机制和实现背景，没有复用原实验数字充当这里的性能结论。

16张配图均由原创程序绘制，属教学示意，数值来自文中小例子，不是论文原图、产品截图或真实耗时测试。源网页和论文并未被当作开放图像素材库；完整原文及原图不随稿转载。


## 短版正文

把已经存好的键请走，哈希表会不会更乱？看一个八格小例子：A、B、C 各住在自己的起点，后来 D 从 A 那里出发，一路撞车。普通线性探测让 D 独自走三格；Robin Hood 让它在遇到“走得更少”的住户时接过位置，原住户继续往前。

最后，位移从 `0、0、0、3` 变成 `0、1、1、1`。总和和平均数都没变，但本例最倒霉的人少走了两格。这种重新分配，也为查找留下了线索：当查询已走得比眼前住户更远时，可以提前判断目标不存在。

删除同样有讲究。把探测链中间直接挖空，会让后面的键被误判成不存在；回移删除把经过这个洞的后续键挪回来，直到遇见空格或一个已经在自己起点的键。

全文用16张图走过交换、早停、补洞和数组回环，附可运行的小实验。还有一个重要反例：合法表的位移可以是 `0、1、2、0`，所以别背成“整张表按距离递增”。Robin Hood 也救不了所有键都撞在一起的坏哈希。更均衡、探测更少、CPU更快，是三件需要分别验证的事。

图片为原创教学示意，非性能实测；完整来源与实现边界见长文。

## 完整实验代码

保存为 robinhood_lab.py，用 Python 3.10 或更新版本运行，无第三方依赖。

```python
"""Original teaching model: linear Robin Hood set, no tombstones, one empty slot.
Python 3.10+, standard library only. Not a production hash table.
"""
from dataclasses import dataclass
import itertools, random, json

@dataclass
class Entry:
    key: str
    home: int
    dib: int = 0

class RobinHoodSet:
    def __init__(self, capacity, homes):
        if capacity < 2:
            raise ValueError('capacity must be at least 2')
        self.m, self.homes = capacity, dict(homes)
        self.slots = [None] * capacity
        self.size = 0

    def locate(self, key):
        i, d, trace = self.homes[key] % self.m, 0, []
        for _ in range(self.m):
            e = self.slots[i]
            trace.append((i, d, None if e is None else (e.key, e.dib)))
            if e is None:
                return None, trace, 'empty'
            if e.key == key:
                return i, trace, 'found'
            if e.dib < d:
                return None, trace, 'early-stop'
            i, d = (i + 1) % self.m, d + 1
        return None, trace, 'full-cycle'

    def add(self, key):
        # Deliberately do a separate lookup: clarity over minimum work.
        if self.locate(key)[0] is not None:
            return False
        if self.size >= self.m - 1:
            raise OverflowError('teaching table keeps one empty slot')
        x = Entry(key, self.homes[key] % self.m)
        i = x.home
        for _ in range(self.m):
            e = self.slots[i]
            if e is None:
                self.slots[i] = x
                self.size += 1
                return True
            if x.dib > e.dib:
                self.slots[i], x = x, e
            # x may now be the displaced old resident.
            i, x.dib = (i + 1) % self.m, x.dib + 1
        raise AssertionError('an empty slot was promised')

    def discard(self, key):
        hole = self.locate(key)[0]
        if hole is None:
            return False
        nxt = (hole + 1) % self.m
        while self.slots[nxt] is not None and self.slots[nxt].dib > 0:
            e = self.slots[nxt]
            self.slots[hole] = Entry(e.key, e.home, e.dib - 1)
            hole, nxt = nxt, (nxt + 1) % self.m
        self.slots[hole] = None
        self.size -= 1
        return True

    def snapshot(self):
        return [None if e is None else [e.key, e.home, e.dib]
                for e in self.slots]

    def check(self, expected):
        actual = [e.key for e in self.slots if e is not None]
        assert len(actual) == len(set(actual)) == self.size
        assert set(actual) == expected
        for i, e in enumerate(self.slots):
            if e is not None:
                assert e.dib == (i - e.home) % self.m
        for k in self.homes:
            assert (self.locate(k)[0] is not None) == (k in expected)

def build(m, homes, keys):
    t = RobinHoodSet(m, homes)
    for k in keys:
        t.add(k)
    return t

def run_tests():
    homes = dict(A=1, B=2, C=3, D=1, E=1, F=1)
    t = build(8, homes, 'ABCD')
    assert t.snapshot() == [None,['A',1,0],['D',1,1],['B',2,1],['C',3,1],None,None,None]
    assert t.locate('E')[2] == 'early-stop'
    assert [z[0] for z in t.locate('E')[1]] == [1,2,3]
    t.add('E')
    assert t.snapshot() == [None,['A',1,0],['D',1,1],['E',1,2],['B',2,2],['C',3,2],None,None]
    t.discard('D')
    assert t.snapshot() == [None,['A',1,0],['E',1,1],['B',2,1],['C',3,1],None,None,None]
    t.check(set('ABCE'))
    # Exhaust all homes, insert orders, and delete orders for three keys.
    exhaustive = 0
    for hs in itertools.product(range(5), repeat=3):
        h = dict(zip('ABC',hs)); h['X'] = 0
        for ins in itertools.permutations('ABC'):
            for rem in itertools.permutations('ABC'):
                t = build(5,h,ins); present=set(ins);t.check(present)
                for k in rem:
                    assert t.discard(k);present.remove(k);t.check(present)
                    assert not t.discard(k)
                exhaustive += 1
    rng=random.Random(20261023);h={str(k):rng.randrange(17) for k in range(40)}
    t=RobinHoodSet(17,h);present=set()
    for step in range(20000):
        k=str(rng.randrange(40))
        if rng.randrange(2):
            if k not in present and len(present)>=16:
                before=t.snapshot()
                try:t.add(k)
                except OverflowError:pass
                else:raise AssertionError('overflow not detected')
                assert t.snapshot()==before
            else:
                assert t.add(k)==(k not in present);present.add(k)
        else:
            assert t.discard(k)==(k in present);present.discard(k)
        t.check(present)
    wrap=build(8,dict(A=6,B=7,C=6,D=0,X=6),'ABCD')
    assert wrap.snapshot()==[['B',7,1],['D',0,1],None,None,None,None,['A',6,0],['C',6,1]]
    wrap.discard('A');wrap.check(set('BCD'))
    return dict(exhaustive_insert_delete_cases=exhaustive,random_operations=20000,
                wraparound='PASS',checks='membership,uniqueness,DIB,duplicate,no-op deletion,capacity atomicity',result='PASS')

if __name__ == '__main__':
    print(json.dumps(run_tests(),ensure_ascii=False,indent=2))
```

---

[来源、AI 辅助与许可范围](sources.md)
