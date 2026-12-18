# 随机种 49 棵树，为什么有一边总挤成一团？

## 抽签公平，可没人替上一棵树留位置

把每棵树的横纵位置各抽一遍，单看某棵树，草地处处机会一样；等 49 棵全点出来，你却可能看见几个紧贴的树冠，隔壁是一片空地。这不是随机数出了毛病，而是抽到下一棵时，上一棵在哪跟这次抽签无关。若目标是树冠别挤成一团，这个独立性反倒不合用。

图里左右各 49 个点，左边照旧独立抽样，右边用文末代码生成。用同一个 seed 是为了各自好复现，不表示两套流程里的第 i 个随机数承担同一件事。

![图1](images/01-compare.png)

图1：本程序实际生成的49点与49个独立均匀点对照；两者seed都为7，但消耗随机数的方式不同，不是一一对应配对。

## 给下一棵树留多少地？

先约好只在 [0,1)×[0,1) 种树。取 r=0.12，检查的是两个树心的欧氏距离，至少要到 r。如果给每个树心画一个 r/2 的小圆，两个圆的内部便不会撞上；圆只是把约束画给人看的，不是程序搬动的实体。

只有两棵树也能符合间距，说明“没撞上”与“种满了”相差很远。先讨论怎样拒掉挤在一起的点，再回来看空地。下文的不等式按精确几何讲，示例代码的计算实际是双精度。

![图2](images/02-disks.png)

图2：前12个实际样本周围画半径r/2的圆。理想精确几何中内部不重叠；圆越出边界不表示生成了域外样本。

## 划方格只为找得快，不为种得方正

对每个候选，把已收下的点全部翻出来量一遍没有错，但随着点数上涨，越到后面越不划算。给地划方格，先算候选落在哪一格，再找真正可能太靠近的点，候选坐标丝毫不用移动。

取 h=r/2，同格两点最多隔 h√2=r/√2，不够 r，所以格里最多存一个已接受样本的索引。地址是 (floor(x/h),floor(y/h))，在非负坐标上可用 int。常见做法用 r/√2；这里拿稍小的格子换一个容易讲清的保守查询范围，并非追求最省。

![图3](images/03-cell.png)

图3：本文实现取h=r/2，而非最大允许边长r/√2；同格任意两点距离小于r，所以不能同时接受。

## 为什么查九宫格还不够稳妥？

先沿横轴数。如果两个格子的横向编号相差至少 4，即使点都贴着最近的一侧，横向间距也至少 3h=1.5r，已经不可能冲突。纵轴也一样，于是两个方向各往外看三格，得到 7×7 的保守范围。

49 是查桶的上限，不是每个候选都量 49 次；空桶看一眼即可。碰到非空桶，就比较 dx²+dy² 和 r²，省掉开方，不会省掉浮点误差。

![图4](images/04-neighbors.png)

图4：局部7×7查询示意，不是整个单位域网格。本实现保守检查横纵各±3格，桶中存样本索引。

## 在圆环里抽位置，抽的是面积

有了一个活跃父点，从离它 r 到 2r 的环带找下一个位置。角度可以直接在 [0,2π) 均匀抽，半径不能照搬：把 r 到 2r 切成两个等宽环，外环占地更大，若两个环仍各分一半概率，靠内的一圈单位面积得到的机会就太多了。

从半径 r 到 ρ，已经扫过面积 π(ρ²−r²)，整个环带是 3πr²。抽均匀 U 后把面积比例设为 U，得 ρ=r√(1+3U)；角度用另外一次独立抽样。这个结论只说候选怎么出现，经过边界和近邻两轮拒绝以后，接受样本当然不是独立均匀点。

![图5](images/05-annulus.png)

图5：独立推导的二维环带逆CDF；角度另取均匀值。直取均匀半径会把单位面积密度偏向内圈。

## 通过父点这一关还不算过

两个已有点隔 0.30，令 r=0.25。图里候选 (0.65,0.65) 离左边父点约 0.335，看上去够了；换右边那个旧点量，只有 0.15。再往上换 (0.5,0.82)，这次离两边才都够远。判断时先查域内，再查附近已接受点，桶是空的、离父点也够远，仍可能像第一个候选那样出局。

代码用平方距离严格小于 r² 才拒绝，所以数学上刚好 r 可以通过。若任务需要可证明的贴边准确性，须另选严格数值方案；这个实现没靠随意取一个 epsilon 来遮住舍入问题。

![图6](images/06-reject.png)

图6：自造反例：两个旧点相距0.30；右上候选距左侧父点约0.335，却距右点仅0.15而被拒绝；更上方候选距两点都超过r=0.25。

## 退休的父点还站在原地

起手均匀抽一点，把它放到已接受点，也放到活跃表。每一轮随便抽一个仍活跃的父点，给它最多 k 次机会。找到一个合法候选就立刻收下，把孩子也列成活跃点，本轮停止。父点还留在活跃表，将来可能再被抽中。

连 k 次都失败，才把父点移出活跃表。程序拿表尾补这个位置再 pop，不必给后面整段挪位。这个点依然在已接受表里，要继续挡住离它太近的候选。默认 k=30 是尝试次数，不是让算法开始正确的门槛。

![图7](images/07-active.png)

图7：本实现每轮最多接受一个点。退休只停止从该父点发起候选，不撤销它对后续候选的距离约束。

## 跟着前十二个点看它怎么扩张

用 seed=7、r=0.12、k=30 跑，图连出前十二点的提议关系。连线只是告诉你它从哪位父点长出来，不产生禁区，也不是最终树阵要保留的路。抽父点时不按加入顺序，所以分支有快有慢，不像一次从左向右扫过场地。

想重演，可以打开 trace，记录父索引、候选坐标和域外、太近、接受三种结局；默认不存，因为算法下次只需要点和活跃表。图来自实跑记录。

![图8](images/08-trace.png)

图8：真实接受顺序与父子连线；线不是禁入边界，也不是最终网格边。生成顺序不等于空间扫描顺序。

## 试一次就放弃，草地会空成什么样？

k 改成 1，仍用 seed=7，只种了两点就停。我们另外放一个 81×81 的探针网格，左下探针 (0.5/81,0.5/81) 离已有样本都至少 r，正好是可以继续放一点的反例。

活跃表空了表示没在预算内找到新点，不能当作连续域所有位置都试过。“极大”是再也放不进一点，“最大”是放的点数在所有合法配置中最多。有限轮随机尝试不保证这两件事；即使网格所有探针都失败，格子之间还没查呢。

![图9](images/09-hole.png)

图9：真实反例seed=7、r=0.12、k=1已终止，但红色探针(0.5/81,0.5/81)仍可插入。有限候选失败不是连续域已饱和的证明。

## 靠围栏的父点，抽到外面就算失败

方形是半开的，有一维小于 0 或达到 1 就拒绝。不绕回另一头，也不把域外点硬推到围栏上，因为那样会把许多不同候选挤到同一条线。边缘父点可尝试的有效面积比里面少，所以起点均匀不代表最终每处统计都相同。

做无缝平铺，需用周期距离并同步改桶索引。地块若是两个相隔超过 2r 的岛，从一边发芽也肯定跳不到另一边；要换初始化或候选规则，不能把这个方形上的演示直接搬过去。

![图10](images/10-boundary.png)

图10：非周期单位方形示意。边缘父点的部分环带在域外，本实现拒绝它们；不取模，也不承诺边缘统计与内部完全相同。

## 97 轮，怎么查了将近四千次距离？

每轮要么添一个点，要么退休一个父点。最后有 N 点，除了开局自己种下的一点，成功轮是 N−1；最后人人退休，失败轮是 N。所以正好跑 2N−1 轮，候选数最多 k(2N−1)。

这次 49 点对应 97 轮，从里头却实际抽了 1748 次候选、算了 3990 次点对距离。外循环、候选、桶里距离是三笔账。如果改掉成功一次就停的控制流，让同一轮收进好几个点，第一笔的等式就不成立了。

![图11](images/11-count.png)

图11：对本文控制流的独立记账；97是外层轮数，不是1748次候选尝试，也不是3990次距离计算。

## 线性的说法，得连着账单一起看

固定二维，平均常数时间字典，每桶最多一个点，每个候选查 49 桶，故期望时间 O(kN)；k 固定才简写成期望 O(N)。已接受点、桶、活跃表共 O(N) 辅助空间；留全量 trace 则额外至多 O(kN)。

改稠密网格就得把所有格的初始化和内存算进去，不能仅数有人的桶。维度升高后适合间距的格子更小，邻域组合迅速增多；原研究讨论一般维度，本实验只做二维。即使 r 符合输入范围，很小的 r 也可能让实际点数大得超出内存。

![图12](images/12-complexity.png)

图12：本文期望O(kN)时间、O(N)辅助空间的限定模型；固定k时才简写O(N)。不声称任意精度、任意哈希最坏情况或任意维度都同样便宜。

## 点图已经挺好看，为什么还得画频谱？

Bridson 在 2007 年的一页短文里把点图和多次运行平均的 periodogram 并排放。只看点图可以问是否扎堆；频谱则把不同尺度的起伏分开，能看见低频区域和外围的环状结构。这一幅来自原文 Figure 1，我们没有拿自己的 49 点例子冒充复现，也不从截图反读精确频率。

方格阵列同样可以有硬间距，却存在明显的方向规律。最小距离能逐对核对，蓝噪声还得靠频域或相关统计判断。这里只引用图中两块作评论，原图权利归权利人。作者主页把示例代码标作 public domain，不等于这张论文图也换了许可。

![图13](images/13-original.png)

图13：Bridson（2007）Figure 1的两幅原图像区，来自作者公开PDF，第1页；右图在原文明确为多次运行平均的periodogram，不是左侧单次图的直接证书。

## 想铺草和想估积分，不该用同一张验收单

摆草、石头，先让点心离开一点通常有用；碰撞体太大、地面太陡，仍要分别处理。做积分时则要问估计器对相关样本有什么假设，不能说点看起来匀就保证无偏或渲染没噪声。

另外，代码只输入 r 与 k，点数自己长出来。如果需求是恰好 1000 点、连续域不能再加任何点或规定频谱，就得另写保证，不是找到一张顺眼的结果就算达标。

![图14](images/14-distinctions.png)

图14：四类不同问题。“极大”不是“最大”；本程序的有限k输出不附带连续域极大性证书，更不承诺最大点数。

## 换二十个种子，比把最好看那张放大更管用

固定 r=0.12、k=30，把 seed 0 到 19 的实际点数画出来，能看见同样参数下点数也浮动。二十组不是总体分布证明。想比两个 k，可以事先定好同一批种子、点数、候选数、耗时和最小距离这些指标，再一并报告。k 增大后会改变随机数消费顺序，不能保证同一 seed 的点数一定变大。

而若要比较网格查询有没有漏，用同一个候选过程，只把查询换成全表扫描，再对比整段接受顺序和结局。最后点数一样，过程也可能早就不同。

![图15](images/15-seeds.png)

图15：本实现20个固定seed的实际点数，展示运行间变化；不是总体置信区间，也不证明k与点数在每个seed上单调。

## 跑三次故意不舒服的版本

用 Python 标准库运行文末程序。r 限内置有限数字 [10⁻⁴,1]，k 是 [1,100] 的整数，seed 也是整数，bool 不算。自测把网格和全表扫描在 240 组条件下逐候选核对，并检查区域边界、两点距离、轮数、拒绝计数与 9 种错参。测试容差 1e−14 没进采样比较，也不是浮点正确性的证明。

先试 k=1，找出尚能安下一棵的空地；再错用半径 r(1+U)，只统计候选的环带分布；最后去掉成功后的 break，再数轮次。三个改动各打破一项条件，别只盯着最终哪张点图更像草地。

![图16](images/16-experiments.png)

图16：作者本地可复现实验记录，非性能基准或正式证明。最短距离来自全部点对复核，距离测试次数依遍历顺序而变。

## 可以直接运行的完整教学代码

```python

"""Original 2-D teaching model. Unit square, finite built-in inputs, no periodic wrap."""
import math
import random


def poisson(r=0.12, k=30, seed=7, *, scan=False, keep_trace=False):
    if type(r) not in (int, float) or not 1e-4 <= r <= 1 or not math.isfinite(r):
        raise ValueError('r must be a finite built-in number in [1e-4, 1]')
    if type(k) is not int or not 1 <= k <= 100:
        raise ValueError('k must be a built-in int in [1, 100]')
    if type(seed) is not int or type(scan) is not bool or type(keep_trace) is not bool:
        raise ValueError('seed must be int; flags must be bool')
    rng = random.Random(seed)
    r = float(r)
    h = r / 2  # deliberately smaller than r/sqrt(2)
    r2 = r * r
    points = [(rng.random(), rng.random())]
    active = [0]
    grid = {(int(points[0][0] / h), int(points[0][1] / h)): 0}
    stats = dict(iterations=0, attempts=0, outside=0, close=0,
                 accepted=0, retired=0, distance_tests=0)
    trace = []
    while active:
        stats['iterations'] += 1
        slot = rng.randrange(len(active))
        parent = active[slot]
        x, y = points[parent]
        added = False
        for _ in range(k):
            stats['attempts'] += 1
            theta = math.tau * rng.random()
            rho = r * math.sqrt(1 + 3 * rng.random())
            q = (x + rho * math.cos(theta), y + rho * math.sin(theta))
            if not (0 <= q[0] < 1 and 0 <= q[1] < 1):
                stats['outside'] += 1
                if keep_trace: trace.append((parent, q, 'outside'))
                continue
            cell = (int(q[0] / h), int(q[1] / h))
            if scan:
                neighbors = range(len(points))
            else:
                # +/-3 is conservative: >=4-cell separation has gap >=3h > r.
                neighbors = [grid[(a, b)]
                             for a in range(cell[0]-3, cell[0]+4)
                             for b in range(cell[1]-3, cell[1]+4)
                             if (a, b) in grid]
            valid = True
            for j in neighbors:
                stats['distance_tests'] += 1
                dx, dy = q[0]-points[j][0], q[1]-points[j][1]
                if dx*dx + dy*dy < r2:
                    valid = False
                    break
            if not valid:
                stats['close'] += 1
                if keep_trace: trace.append((parent, q, 'close'))
                continue
            # Grid occupancy should never collide under the separation rule.
            assert cell not in grid
            grid[cell] = len(points)
            points.append(q)
            active.append(len(points)-1)
            stats['accepted'] += 1
            if keep_trace: trace.append((parent, q, 'accepted'))
            added = True
            break
        if not added:
            active[slot] = active[-1]
            active.pop()
            stats['retired'] += 1
    return points, stats, trace


def min_distance(points):
    return min((math.dist(a, b) for i, a in enumerate(points)
                for b in points[:i]), default=math.inf)


def hole_witness(points, r, side=81):
    """Finite probe search, not a certificate that no continuous hole exists."""
    for iy in range(side):
        for ix in range(side):
            q = ((ix + .5)/side, (iy + .5)/side)
            if all(math.dist(q, p) >= r for p in points):
                return q
    return None


def test():
    cases = 0
    for r in (.08, .12, .25, .7, 1.):
        for k in (1, 3, 10, 30):
            for seed in range(12):
                p, s, t = poisson(r, k, seed, keep_trace=True)
                slow, slow_stats, slow_trace = poisson(r, k, seed, scan=True, keep_trace=True)
                assert p == slow and t == slow_trace
                assert all(0 <= x < 1 and 0 <= y < 1 for x, y in p)
                assert min_distance(p) >= r - 1e-14
                assert s['iterations'] == 2*len(p)-1
                assert s['retired'] == len(p) and s['accepted'] == len(p)-1
                assert s['attempts'] <= k*s['iterations']
                assert s['outside'] + s['close'] + s['accepted'] == s['attempts']
                cases += 1
    for args in [dict(r=True), dict(r=float('nan')), dict(r=0), dict(r=1.01),
                 dict(k=True), dict(k=0), dict(k=101), dict(seed=False), dict(scan=1)]:
        try: poisson(**args)
        except ValueError: pass
        else: raise AssertionError(args)
    print('PASS', cases, 'grid-vs-full-scan cases; 9 invalid-input cases')


if __name__ == '__main__':
    test()
    p, s, _ = poisson()
    print('demo', len(p), 'min_distance', min_distance(p), s)
    p, _, _ = poisson(.12, 1, 7)
    print('k1', len(p), 'hole', hole_witness(p, .12))

```

## 短篇导读｜“随机”为什么还要留距离？

独立均匀随机只保证每次落点的位置机会相同，不负责给上一点留空位。泊松圆盘采样换了一条规则：点与点至少相距r。

本文的二维教学实现先放一个点，再从活跃点附近的环带提出候选。候选先过域边界关，再用背景网格找近邻；合格才加入。父点连试k次失败便退休，但仍然占据空间。环带按面积均匀的半径是r√(1+3U)，不是简单的r(1+U)。

seed=7、r=0.12、k=30的实际运行得到49点、97个外层轮次、1748次候选尝试。97来自(N−1)次成功添加加N次退休，不是距离比较次数。

最值得记住的反例是k=1：同seed只生成2点就结束，却仍有可合法插入的红色探针。算法停止不等于连续域铺满，最小间距不等于蓝噪声证明，更不等于最多能放多少点。

长文用16张图、完整标准库代码和逐候选网格/全扫描对照，把这些边界逐项拆开。原论文Figure 1仅作必要评论引用，权利与再用边界见全文。

---

[来源、材料权利与编写说明](sources.md)
