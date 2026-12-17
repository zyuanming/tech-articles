# 抽十万次签，每次还要重找边界吗？用一张表看懂 Alias 抽样

模拟器反复从 A、B、C、D 四种结果里抽一个。它们的权重是 1、2、3、4：总共 10 份，A 要占一份，D 要占四份。每次抽完把票放回去，下一次的概率不变。

四种结果好办：做 10 张票，A 写一张，D 写四张，均匀抽就行。要是权重加起来有几百万，你当然不必真存几百万张票。给票编号，记下每种结果在哪个位置结束，就能用很少的内存。

![图1：1、2、3、4 份权重换算成概率](images/01-weights.png)

图 1｜权重是份数。相加得到 10，再把各份数除以 10，才是 10%、20%、30%、40%。

## 一条长尺已经能抽，为什么还要换一张表？

把票号写成 0 到 9：0 是 A，1、2 是 B，3 到 5 是 C，6 到 9 是 D。你只需要存下区间边界 `0、1、3、6、10`。抽到 7，从边界就能确认它在 D 的区间里。

![图2：累计权重区间及其边界](images/02-cdf.png)

图 2｜每段的长度决定结果的概率。D 那一段长 4，所以 10 张票里有 4 张会落在这里。

如果有 n 种结果，可以挨个看边界，也可以用二分查找，在 `O(log n)` 次比较内缩小范围。分布经常变，或者每次改完就只抽一两次，这个办法已经很好。Alias method（别名法）适合另一种情况：权重固定，要反复抽很多次，值得先把数据换个形状，省掉查询时找边界的工夫。

试着把一条长尺改成几列等大的小格。列等大，就可以均匀抽列；列里如果只有一个分界点，抽中后比较一次就够了。现在的问题是：怎么排出这样的表，又让四种结果原来各占的份额一格不少？

## 拿 D 的余量，先补上 B

有 4 种结果，就把每种权重乘以 4，变成 `A:4、B:8、C:12、D:16` 格。分子分母都乘以 4，所以 A 仍然占 `4/40 = 1/10`，D 仍然占 `16/40 = 2/5`。现在拿出四列，分别叫 A、B、C、D，每列能装 10 格。四列加起来是 40 格，正好装下。

![图3：40格权重分成四列，每列容量10](images/03-scaled.png)

图 3｜A、B 自己没有 10 格，C、D 分别有 12 和 16 格。图中的一格都是相同的份额。

别急着把每一列都灌满。先让一种结果填自己那一列，缺的部分只找一种结果来补。这样先装好的列最多分成两段。手算时先排两列名单：凑不够 10 格的是 `small=[A,B]`，至少有 10 格的是 `large=[C,D]`。每次从两张名单的右端各取一个，所以先取到 B 和 D。代码里，这种只从一端放进、取出的名单叫栈。

1. 先取 B 和 D。B 有 8 格，缺 2 格。D 借出 2 格，B 列封好；D 剩 14 格，仍回到 `large`。

![图4：B列的8格和D补入的2格](images/04-step1.png)

图 4｜这是建表，不是在抽签。B 列以后只有两个去向：票号 0 到 7 给 B，8 或 9 给 D。

2. 接着取 A 和 D。A 有 4 格，缺 6 格。这次借完，D 从 14 格降到 8 格，得换到 `small`。

![图5：A列封好，D余量降到8格](images/05-step2.png)

图 5｜只扣供给者补进去的量。这里扣的是 A 缺的 6 格，而不是 A 自己有的 4 格。现在 A 与 B 的列都不再动。

3. 最后取 D 和 C。D 剩 8 格，C 从手里的 12 格分出 2 格给它。D 列封好，C 手里正好还有 10 格，刚好把自己的列装满。

![图6：C补D最后2格，自己也刚好装满](images/06-step3.png)

图 6｜同一个结果可以先给别人补一段，后来再请别人补自己的列。这就是 D 的经历。

为什么不会排着排着没格可借？回头数这轮剩下的两列：A、B 各封了 10 格，还剩 20 格给 C、D。一般来说，手上还有 m 列没封，就一定还剩 `m × 10` 格。有一列不够 10，另一列就得超过 10，否则总数凑不齐。封掉一列正好拿走 10 格，剩余关系不变。等没有缺口的时候，所有未封列都至少有 10 格，而平均又恰好是 10，便只能各有 10 格。每轮封一列，这种配对最多做 n−1 次。

## 每列一样容易抽中，每种结果却不一定

建完后，先均匀抽一个列号，再独立均匀抽一个 0 到 9 的票号。两者合起来就指向表里的一个格子，40 格每格的概率都是 `1/40`。数 D 要数三处：A 列里 6 格，B 列里 2 格，D 列里 8 格，合计还是 `16/40`。抽到 A 列，并不保证结果就是 A。

![图7：建表结果的四列四十格](images/07-grid.png)

图 7｜顺着颜色数：A 有 4 格，B 有 8 格，C 有 12 格，D 有 16 格。列宽相同，颜色总量不同。

不用真的把这 40 格存进程序。一列只记两个数：本色占多少格（`cut`），后半段该去哪种结果（`alias`）。这次的两个数组是 `cut=[4,8,10,8]` 和 `alias=[D,D,C,C]`。C 列从头到尾都是 C，票号最大为 9，因此 `alias[C]` 根本用不到；初始化为 C 就可以。

![图8：最终只存两个短数组](images/08-table.png)

图 8｜先按列号查这两个数组，再拿同一次抽到的票号和 `cut` 比较。

拿 A 列试一遍：下标从 0 数，要把头 4 张留给 A，应当是 0、1、2、3。票号 3 仍然走 A，4 得走 D。写成 `ticket <= cut` 就会让 A 偷多一格，所以代码用的是 `ticket < cut`。

![图9：票号3与4恰好落在界线两侧](images/09-lookup.png)

图 9｜从 `cut=4` 的 A 列看，4 是别名那一段的第一个合法票号。

如果不看图，只给你两个数组，怎么查整张表？以 C 为例，先拿到 C 自己那列的 10 格，再找哪些列的别名是 C。D 列另给 2 格，C 自己的别名也指 C，但它的别名段是 0 格，不能多算一次。于是 C 一共 12 格，概率 `12/40`。代码里的 `mass()` 就照这样数，用 `Fraction` 返回精确分数，不用造出 40 格。一般写就是：

```text
结果 j 的格数 = cut[j] + 所有 alias[i] 指向 j 的 (W − cut[i]) 之和
结果 j 的概率 = 结果 j 的格数 / (n × W)
```

这里 W 是原始权重之和，也是每列容量，n 是结果数。整张表的每种颜色始终保有 `n × 权重` 格，所以除以 `n × W`，自然回到原来的概率。即使换一种栈的取法，造出两张长得不一样的表，只要颜色总量没变，抽样分布就相同。

![图10：每种结果从本列和其他列收回的格数](images/10-mass.png)

图 10｜C 从自己的列拿 10 格、从 D 列拿 2 格；D 则要把 A、B、D 三处加起来。

## 用的时候，有三件事值得多看一眼

**随机源也得对。** 如果抽到列就直接返回列名，四种结果就都变成 25% 了。两个索引也不能随手从随机整数取余得到：均匀的 0 到 7 对 3 取余，余数 0、1 各出现 3 次，2 只出现 2 次。示例把范围抽样交给 Python 的 `randrange`；接口能检查返回值是否越界，却不能证明外部随机源真的均匀，或这两次选择的联合分布正确。实验里的 `Random` 是固定种子的伪随机演示，不是物理独立随机，也不用于安全场景。调用两次 `randrange` 不代表只用了两个随机机器字；无偏范围生成可能要拒掉一些结果再抽。

![图11：8个均匀值对3取余时的偏差](images/11-bias.png)

图 11｜左边每个列号一样容易抽中，却不能直接当结果；右边 8 个等概率值并不能均分成 3 组。

**零权重有定义，全零没有。** 把权重改成 `[0,0,5]`，A、B 两列的 `cut` 都是 0，每张票都应该转给 C；只有一种正权重结果时，输出也必然是它。全零的分母是 0，不能归一化，程序必须拒绝。随文代码的建表只接收长度 1 到 10,000 的列表或元组，权重必须是非负的普通 Python 整数；`bool`、小数、无穷和 NaN 都不接收。单格查询同样只接收合法的整数列号和票号。实际项目若要支持小数权重，得先规定精度：乘 100 再截断，有可能让很小的正权重直接消失；精确通分也可能让整数变得很大。

![图12：权重为零的列没有本色区间](images/12-zeros.png)

图 12｜A、B 的分界是 0，合法票号不可能小于 0，所以它们都不会成为输出。

**别把旧表当新分布。** 抽到 A 就把它拿走，下一轮的概率已经变了；原表对应的是有放回抽样。把 A 的权重从 1 改成 7，新概率是 `[7,2,3,4]/16`，原表仍给 `[1,2,3,4]/10`。示例会复制输入为不可变元组，不会盯着原列表的改动同步更新。它也没有实现局部更新、并发发布或版本切换。如果权重常改，支持更新的累计权重树可能更省，得合着建表和查询一起算。

![图13：改权重后，旧表的概率不会跟着改](images/13-update.png)

图 13｜新分布的 A 要占 7/16；旧表里的 A 仍只占 1/10。

## 抽一次很省，不表示整段程序都免费

把整数运算和无偏范围抽样各算一个基本操作，不留教学轨迹时，建表是 `O(n)` 次操作、额外存 `O(n)` 个整数。查一次是两个范围随机数，外加固定数量的比较和索引；要把 m 次输出全部收起来，结果列表本身还有 `O(m)` 空间。

Python 的整数位数不固定。如果单项权重占 b 位，总和和阈值可能需要约 `b + log₂ n` 位。大整数实现里，算术、比较和取随机位都得付出成本，`10^1000` 级的权重能精确算，不代表与小整数一样快。示例的 `trace=True` 还会每轮复制未封列表，最坏时累计复制 `O(n²)` 个元素；默认不开。这些是操作数和空间的分析，配图没有量墙钟时间。

![图14：线性建表与教学轨迹开销的比较](images/14-cost.png)

图 14｜看建表和查表两部分，也看清哪些成本不在那句「常数时间」里。

## 怎么检查程序没有在边界多送一张票？

这篇的实现验证枚举了长度 1 到 6、每项权重 0 到 3 的所有非全零向量，共 5,454 种。每张生成的表都逐格数，合计查了 266,694 格，检查结果 j 是否恰好出现 `n × 权重[j]` 次；建表时还核对了每轮剩余质量以及不超过 n−1 次配对。另有 14 项非法输入检查，以及 `10^1000` 量级权重的精确分数检查。它们能发现代码的边界错误，不能替代前面对一般情形的计数证明。

![图15：小权重输入的逐格枚举](images/15-tests.png)

图 15｜先枚举权重向量，再枚举每张表的列和票号；这项检查问的是每一格该输出谁。

再把最初的 A、B、C、D 抽 100,000 次，用种子 20261023，得到 `9930、20200、29983、39887`。与期望 `10000、20000、30000、40000` 有些差距：理论概率是固定的，有限次运行的计数会波动。

![图16：四种结果的实际抽样频数与期望](images/16-frequency.png)

图 16｜看实际频数和期望的差别，并不要把一次波动当成表的概率算错了。

如果只做一个练习，建议把代码里那个 `<` 改成 `<=`，先试 A 列的票号 4，再把 `cell()` 对 40 格跑一遍。你会看到具体哪张票走错，不必抽十万次碰运气。注意 `mass()` 按表项的原定义计数；只改了 `cell()` 时，要用实际的逐格结果抓这个错误。

## 完整示例：用 Python 标准库运行

存成 `alias_lab.py` 就能运行。表由 `build()` 创建，未提供将任意外部数据反序列化成可用表的验证器。

```python
"""Exact-integer teaching alias table; standard library only."""
from dataclasses import dataclass
from fractions import Fraction

@dataclass(frozen=True)
class AliasTable:
    weights: tuple
    total: int
    cut: tuple
    alias: tuple

    def cell(self, column, ticket):
        # Table must be produced by build(); no arbitrary table parser.
        n = len(self.weights)
        if type(column) is not int or not 0 <= column < n:
            raise ValueError('invalid column')
        if type(ticket) is not int or not 0 <= ticket < self.total:
            raise ValueError('invalid ticket')
        return column if ticket < self.cut[column] else self.alias[column]

    def draw(self, rng):
        # rng.randrange(b) must supply an unbiased integer in [0,b).
        # Two independent uniform choices give the exact target law.
        return self.cell(rng.randrange(len(self.weights)),
                         rng.randrange(self.total))

    def mass(self):
        # Count cells symbolically, without allocating n*total cells.
        counts = [0] * len(self.weights)
        for i, c in enumerate(self.cut):
            counts[i] += c
            counts[self.alias[i]] += self.total - c
        return tuple(Fraction(c, len(counts)*self.total) for c in counts)


def build(weights, *, trace=False):
    if not isinstance(weights, (list, tuple)) or not 1 <= len(weights) <= 10000:
        raise ValueError('use a list/tuple of 1..10000 integer weights')
    if type(trace) is not bool:
        raise ValueError('trace must be bool')
    w = tuple(weights)
    if any(type(x) is not int or x < 0 for x in w) or sum(w) == 0:
        raise ValueError('nonnegative integer weights, positive sum required')
    n, total = len(w), sum(w)
    q = [n*x for x in w]
    small = [i for i in range(n) if q[i] < total]
    large = [i for i in range(n) if q[i] >= total]
    cut, alias = [total]*n, list(range(n))
    history = []
    while small and large:
        lo, hi = small.pop(), large.pop()
        cut[lo], alias[lo] = q[lo], hi
        before = q[hi]
        q[hi] -= total - q[lo]
        (small if q[hi] < total else large).append(hi)
        if trace:
            history.append(dict(lo=lo, hi=hi, cut=cut[lo],
                                donor_before=before, donor_after=q[hi],
                                small=tuple(small), large=tuple(large),
                                remaining=tuple(q[i] for i in small+large)))
    # Exact integers: all unsealed columns have exactly total mass.
    assert not small
    for i in large:
        assert q[i] == total
    table = AliasTable(w, total, tuple(cut), tuple(alias))
    return (table, history) if trace else table

if __name__ == '__main__':
    from random import Random
    t = build([1, 2, 3, 4])
    assert t.mass() == (Fraction(1,10),Fraction(1,5),Fraction(3,10),Fraction(2,5))
    print(t)
    r = Random(7)
    print([t.draw(r) for _ in range(12)])
    from collections import Counter
    r = Random(20261023)
    counts = Counter(t.draw(r) for _ in range(100000))
    print([counts[i] for i in range(4)])
```

## 图片和参考资料

- [Keith Schwarz，《Darts, Dice, and Coins》](https://www.keithschwarz.com/darts-dice-coins/)：原稿核读范围为别名表的构造、两个工作栈和浮点限制，页面标示的最后一次主要更新是 2011-12-29。这里的数例、整数权重程序和枚举另写。
- [Michael D. Vose 的原论文](https://web.eecs.utk.edu/~vose/Publications/random.pdf)：保留为延伸阅读。原稿未核读论文全文，工作栈构造的归属以 Schwarz 的说明为依据。
- 图片来源：16 张都是本文程序绘制的教学图或实验图，不是历史截图、实际抽奖或平台预览。没有转载 Schwarz 页面中的原始复合图片，未确认其明确的再发布许可。

[来源、AI 辅助与许可范围](sources.md)
