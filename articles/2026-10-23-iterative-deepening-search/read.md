# 迭代加深搜索：反复从起点搜索，为什么仍然划算？

地图左边有条路，走三步才尽头；右边的出口两步就够。沿左边先找，省了记路，却要等它走完才轮到右边。按距离排队就不会错过近路，但分岔多时，光是待查的地方就能占满内存。

还有一种做法：第一轮连门都不出，第二轮只走一步，第三轮放宽到两步。前面看过的地方也从头再看。听起来挺浪费；不妨先数这张图里它到底重走了多少，再决定这样的浪费值不值。

## 1. 先把“深度”说清楚

用纸画一张图：S 是起点，G 是出口，箭头表示能走的路。一旦能往两个方向走，约好先试左边。这样后面谁比谁先到，不必靠猜。

![图1](images/01-map.png)

图1：贯穿全文的自造有向树，绿色是两步到目标 G 的路线。E 比 G 更深，但左侧的深搜会先去 E。

人在 S，还没跨过一条边，深度就是 0。走 S→A 深度才变成 1。去出口的 S→B→G 写出了三个字母，却只走了两步。先约定一步是一份代价；后面会看到，台阶一旦有不同价格，最短就不是最便宜。

## 2. 广度优先为什么容易占内存？

广度优先搜索，简称 BFS，使用一个先进先出的队列。取出 S，把 A、B 加入队尾。取出 A，把 C、D 加入队尾。取出 B，再把 G 加进去。

![图2](images/02-queue.png)

图2：BFS 的四个真实队列快照。G 入队后还排在 C、D 后面；不是所有快照都恰好是一整层。

这张等候名单不能只存正在走的路：在 A 门口往里看时，B 和两边还没处理的后继都不能忘。好处是先来的浅层总先出队，两步候选还没看完，轮不到三步。一步价格相同时，在这张无权图上第一次到达目标，得到的是步数最少的路径。

代价得看分岔。每处若有十个不汇合的孩子，第六层就是一百万个。还没把状态对象、队列容器和路径恢复算进去。真实地图可能几条路通到同一点，BFS 才能借去重减账；别把这棵展开的十叉树当成所有地图。

## 3. 深度优先省了什么，又丢了什么？

深度优先搜索，简称 DFS，会先沿一条路向下走。在我们的例子里，它先走 S→A→C→E，走到尽头后退回 C，再退回 A，试另一边的 D，之后才轮到 B 和 G。

![图3](images/03-dfs.png)

图3：无深度限制的左优先 DFS 会先走 S、A、C、E；此例最后仍能找到 G，但并不按距离逐层寻找。

它用当前路径加上各层试到第几个孩子的记录，就能退回来接着找，不用记整片叶子。但左边要是一直有下一步，右边近路就一直排不到。

给这次搜索设 L 步，到边了就回头，解决了无限下钻。麻烦变成填多少步：太小找不到，太大又可能把大半工夫花在深处。迭代加深干脆不猜，从零开始一个个试。

## 4. 三轮就能手算完整个算法

零步的票只许在 S 看一眼；它不是 G，但还有路，所以记个「没看完」。一步票走了 S、A、B，也还差一点。两步票再从头发：S、A、C，到 C 步数已用完，E 不能去，退回查 D；再回 S，转向 B，终于看见 G。返回的是 S→B→G。

![图4](images/04-rounds.png)

图4：代码中目标检查发生在每次进入节点时。此例三轮分别访问 1、3、6 次；箭头表示访问顺序，不表示相邻节点间一定有边。

刚从 A 下到 C 时，明明还没查同层的 B：一轮里仍然是深搜。步数优先靠的是轮次。如果有一条 k 步路线，那张 k 步票已把它包含进去，不可能拖到更大的票才第一次成功。这个推理要求每轮能查完：后继要有限，生成和检查得终止，地图不能临时改写，剪枝也不能剪掉可行路。

Poole 与 Mackworth 的作者教材把这个办法解释为重新计算前沿，并特别区分“深度截断”和“已经穷尽”的失败；那是实现时很有用的提醒。本文接下来用自造例子与代码把两种结果拆开。[作者教材：Iterative Deepening](https://artint.info/html1e/ArtInt_62.html)

![图5](images/05-stack.png)

图5：深度上限为 2 时的一次递归栈示意。每层还要保留迭代位置；“只保存路径”不意味着没有控制信息。

## 5. 重走那么多次，为什么还可能划算？

不计秒数，先数进过多少扇门。根、限深边缘都算；同一扇门下一轮又走到，再记一笔。换一棵完整三叉树，层数从 0 到 4，不提前找中目标：五层分别有 1、3、9、27、81 个节点。一遍查完正好 121 次。

限深五轮分别是 1、4、13、40、121，总共 179 次。五轮没有乘成五倍，只额外多了 58 次。

![图6](images/06-ledger.png)

图6：含根的三叉树深度 4 账本。统计的是进入节点次数，不是耗时、边扫描次数或扩展次数。

换个记账方向：最后一层的 81 个只进一次，第三层各两次；往上到根才真的重进五次。于是 `5×1+4×3+3×9+2×27+1×81=179`。

![图7](images/07-repeat.png)

图7：深度 4 的 81 个叶子各访问一次；只有一个根，却访问五次。绿色条长度是节点数乘重访次数。

这里占大头的恰是只查一次的叶子。浅层重查很多遍，可浅层几乎没几扇门。这笔交换好看，是因为树长成了这个样子。

账单不是秒表。若生成候选要跑昂贵模拟，或到了边缘还得扫一长串边，读节点的次数就不够用。本程序确实查看了边缘的后继，用来区分被截断和查到底；图里没有把这类检查当成进节点。

## 6. 不背大 O，也能推到一般情况

设完整树每个非叶节点有 b 个孩子，最大深度是 d。第 i 层有 b^i 个节点。把“一次完整遍历”的访问量记作 B：

B = Σ(i=0..d) b^i。

第 i 层每轮不是都出现；从限深 i 才第一次看见它，一直到 d，共 d−i+1 次。因此 `I=Σ(i=0..d) (d−i+1)b^i`。用每轮的等比和 `(b^(L+1)−1)/(b−1)` 再加一遍也可以，得到：

`B=(b^(d+1)−1)/(b−1)`，`I=[b^(d+2)−(d+2)b+(d+1)]/(b−1)^2`。

这两个闭式不接收 b=1。固定 b>1 后，d 越大，低次项越不值一提，I/B 走向 b/(b−1)：二叉近 2，三叉近 1.5，十叉约 1.111。

![图8](images/08-ratio.png)

图8：数值由有限求和生成。常数因子比较的是完整遍历到同一深度的访问量，不是承诺所有实际图上的运行时间。

对固定 b>1 的完整树，两份账都随 b^d 增长，写成 O(b^d)。增长同阶不表示重复免费。若提前碰见目标，或者树一层宽一层窄，要数实际访问，不该把三叉树的 1.5 带进任何地图上。

## 7. 只有一条走廊，反而是明显的反例

把三叉树变成一条链。此时 b=1，每层只有一个节点。

走到深度 d，一次遍历访问 d+1 个节点。迭代加深则需要：

1+2+……+(d+1) = (d+1)(d+2)/2。

![图9](images/09-chain.png)

图9：每行是一次从头开始的链式遍历。链上的重复开销随深度增长，不再是与深度无关的常数。

要是只有走廊，最后一层并没有一大群叶子替前面的重走分账。深度 4，一遍访问 5 次，逐轮 15 次。深度 100，一遍 101 次，逐轮 5151 次，足足 51 倍。知道什么时候该停、沿路走就行的题，不值得一轮轮回门口。

## 8. 最少步数和最低费用，是两个问题

回到前面的证明，它保证的是边数最少。若所有边都具有同一个正代价，最少边数自然等价于最低总费用。

可如果边权不同呢？造一个只有三个节点的反例：S 直接到 G，费用为 100；S 到 A 费用为 1，A 到 G 也为 1。

![图10](images/10-weighted.png)

图10：加权反例。深度迭代先找到一条边的路线，不会等到两条边才比较总费用。

一步票就找到了直达路线，花 100；两步路线只要 2，却根本还没轮到。若目标是非负边权下花钱最少，要按累计代价安排搜索。IDA* 则把轮次上限用在 g+h 这样的代价估计上，也得满足代价和启发函数的条件，不是给这里的步数变量改名；本文不实现它。

## 9. 到了有环的图，如何避免绕圈？

游戏地图通常不是树。假设 A 能到 B，B 又能回 A。不做处理，搜索可以不断生成 S→A→B→A→B……即使单轮有上限，也会浪费大量预算。

本文用一个小集合 on_path，记录当前这条路径已经出现的节点。准备进入某个后继时，如果它已经在集合里，就不走这条边。回退时，再把离开的节点从集合移除。

![图11](images/11-cycle.png)

图11：当前路径集合阻止 A、B 间的循环，却不会阻止 B 通向 G。图中两条相反方向的斜边分别表示 A→B 与 B→A。

静态图上若又回到完全相同的状态，整个环可以划去，后面的动作照做。因此最少步数的解里不用兜这样的圈。但只看房间号不一定能认出「完全相同」：拿了钥匙再回来，后面能开的门就不同。模型得把钥匙和开关也纳入状态，不能把它们当没发生。

## 10. 为什么不能直接搬来 BFS 的 visited？

BFS 在无权图上第一次到达某个状态时，已经用了最少步数。限深 DFS 没有这个性质。

看一个汇合图：S 的两个后继按顺序是 A、X；A 能到 X，X 能到 G。限深设为 2。

先走 S→A→X，到 X 时已经用完两步，不能再到 G。回到 S 后，第二条路线是 S→X。现在到 X 只花一步，还剩一步，恰好能到 G。

![图12](images/12-visited.png)

图12：自造汇合图的两条路径。这里指同一次限深搜索中的全局布尔 visited；不能从无权 BFS 生搬过来。

要是第一次的 X 打了永久勾，后来带着一步余量走到 X，反会被那个勾拦住。每轮清空也救不了同一轮里的这次错过。可以另记预算或支配关系，但要证明它适合状态和路径约束。教学实现只记当前路径，容易验，吞下的代价是重查许多汇合路线。

## 11. “没找到”不能只返回一个 False

一次限深搜索有三种结果。

FOUND：找到目标，同时返回路径。

CUTOFF：目前没有找到，但至少有一条还可能延伸的简单路径被深度限制截住了。增加上限可能有帮助。

FAILURE：在当前路径约束下，这个分支所有可走的简单延伸都已经穷尽，仍没有目标。

![图13](images/13-status.png)

图13：边界节点如果已经是叶子或只有回到当前路径的边，可以返回 FAILURE；某个子分支 CUTOFF 会让父层继续保留未知。

走到上限时，若这儿没有后路，或者只有回到当前路径的边，多给十步也没用，该报 FAILURE。往上收结果时，有解就递回路径；没解但至少一路被预算拦住，就把 CUTOFF 一起带回来；诸路都查尽才算 FAILURE。

起点如果只得到 CUTOFF，而且人为设的 max_depth 已用完，能说的只有「在这些步数内没找到」。无限状态空间里的无解，不一定能在有限时间说清。

## 12. 原论文提醒的另一面：路径多，不等于节点多

Richard E. Korf 的 1985 年论文系统讨论了深度优先迭代加深，并明确把主要最优性分析放在树搜索条件下。论文开头还说明这个想法曾被多次独立发现，因此不宜把它写成某一天由一个人突然发明的故事。论文也讨论图上的重复路径风险。[Korf 原论文，尤其印刷页 97–102](https://cse.sc.edu/~mgv/csce580sp15/gradPres/korf_IDAStar_1985.pdf)；[作者出版目录](https://web.cs.ucla.edu/~korf/publications.html)

我们另造一个更容易数的例子：上下两个节点之间放一个菱形，从左或从右都能汇合。把这种结构串联 k 次，每个菱形增加三个节点，却使起终路线数翻倍。于是节点数是 3k+1，路径数却是 2^k。

![图14](images/14-diamonds.png)

图14：由串联菱形自造的有向无环图，共 10 个节点、8 条起终路径；一般 k 个菱形有 3k+1 个节点和 2^k 条路径。

如果目标不可达，需要穷尽这些延伸，只有路径防环的 DFS 会沿很多不同路线重访汇合点。BFS 配合全局去重则能让每个状态只进入队列一次。因此，本文的完整 b 叉树常数开销分析，不是“迭代加深总能接近图上 BFS”的证明。

这里没有复制论文图，也没有把历史机器上的实验当成现代性能测试。图1至图16均为本文自行构造并程序绘制的教学图；三叉树计数、链和菱形例子可独立复算。

## 13. 空间复杂度里的 O(d) 和 O(bd)，谁对？

问空间之前先问每层留了什么。若展开时把 b 个孩子都摊在当前栈帧，d 层就可能压着 O(bd) 份；若下一步才生成一个孩子，控制状态每层常量，辅助空间是 O(d)。

![图15](images/15-memory.png)

图15：前沿与路径的结构规模对照。两个数字不是整个程序的精确内存占用，也不把已经存在的输入图从内存中变没。

附录借用已经存在的邻接字典，不为每一层复制孩子表，只记迭代位置、路径和集合。节点大小视作常数、集合按通常摊还算，连答对时复制路径也仍是 O(d) 辅助空间。输入图自身的一份 O(V+E) 并没有消失；真正的隐式搜索常按需生成状态，这里用显式小图是为了看得见。

还要算 Python 调用栈上限。长路径可以考虑显式栈和取消、超时、资源预算，不能把递归上限反复抬高就当作工程方案。

## 14. 一份能直接运行的小实验

把下方完整代码保存为 iterative_search_lab.py，用 Python 3.10 或更新版本运行。它只用标准库，不需要安装依赖。

程序会打印 S→B→G，以及三轮记录：(0, CUTOFF, 1)、(1, CUTOFF, 3)、(2, FOUND, 6)。最后一个数是进入节点的次数。

测试不仅包括一个成功例子：还检查根就是目标、自环无解、上限不足、轮内全局去重陷阱，并枚举四个节点上所有 4096 张无自环有向图，把 16384 个起终问题与独立的 BFS 参考函数比较。穷举小图不能证明任意程序都正确，但能把很多边界错误变成实际会失败的例子。

![图16](images/16-experiments.png)

图16：可运行练习及预期结果。后继顺序可改变同深度的搜索工作量，但不会让迭代加深跳过更浅的解。

再做一道不用运行的练习：把三叉树改成二叉树，仍遍历到深度 4。单次访问是 1+2+4+8+16=31；逐轮是 1+3+7+15+31=57。57/31 约为 1.839，还没有到深度趋于无穷时的 2。

如果你已经能说明“为什么三叉树重复得起，单链重复不起”，又能区分 CUTOFF 和 FAILURE，就理解了这个算法最重要的部分。它不是拒绝记忆，而是有选择地忘记：宁可再算一次少量浅层节点，也不把指数增长的整片前沿一直留在内存里。

### 阅读入口与范围

- Poole、Mackworth 的作者教材，3.7.3 Iterative Deepening：本次读取完整该节，使用其算法定义与三态实现提醒，不转载原图或教材伪代码。https://artint.info/html1e/ArtInt_62.html
- Korf，Depth-First Iterative-Deepening: An Optimal Admissible Tree Search，Artificial Intelligence 27 (1985), 97–109：本次重点核对引言、BFS/DFS、迭代加深分析的相关文本；不声称逐一复核全文实验表或后续 IDA* 定理。https://cse.sc.edu/~mgv/csce580sp15/gradPres/korf_IDAStar_1985.pdf
- 作者出版目录用于核对书目信息，不将 1985 年摘要中的“当时唯一已知”改写成今天的现状。https://web.cs.ucla.edu/~korf/publications.html

### 完整教学代码

```python
"""Original teaching code, Python 3.10+. Graph is finite, static, directed.
Adjacency values are reusable tuples/lists; nodes are hashable.
No global visited cache; cycle prevention is current-path only.
"""
from enum import Enum
from collections import deque

class Status(Enum):
    FOUND = 'FOUND'
    CUTOFF = 'CUTOFF'
    FAILURE = 'FAILURE'

def dls(graph, start, goal, limit):
    if limit < 0:
        raise ValueError('limit must be nonnegative')
    path, on_path = [start], {start}
    visits = 0
    def visit(node, left):
        nonlocal visits
        visits += 1  # count entry, including root and boundary
        if node == goal:
            return Status.FOUND, tuple(path)
        if left == 0:
            # A boundary leaf, or only back-edges, needs no deeper round.
            more = any(v not in on_path for v in graph.get(node, ()))
            return (Status.CUTOFF if more else Status.FAILURE), None
        cut = False
        for nxt in graph.get(node, ()):
            if nxt in on_path:
                continue
            path.append(nxt)
            on_path.add(nxt)
            status, answer = visit(nxt, left - 1)
            on_path.remove(nxt)
            path.pop()
            if status is Status.FOUND:
                return status, answer
            cut |= status is Status.CUTOFF
        return (Status.CUTOFF if cut else Status.FAILURE), None
    status, answer = visit(start, limit)
    return status, answer, visits

def iddfs(graph, start, goal, max_depth):
    if max_depth < 0:
        raise ValueError('max_depth must be nonnegative')
    rounds = []
    for limit in range(max_depth + 1):
        status, answer, visits = dls(graph, start, goal, limit)
        rounds.append((limit, status.value, visits))
        if status is not Status.CUTOFF:
            return status, answer, rounds
    return Status.CUTOFF, None, rounds

def bfs(graph, start, goal):
    # Reference implementation; parents are also the global visited set.
    queue, parent = deque([start]), {start: start}
    while queue:
        node = queue.popleft()
        if node == goal:
            answer = []
            while True:
                answer.append(node)
                if node == start:
                    break
                node = parent[node]
            return tuple(reversed(answer))
        for nxt in graph.get(node, ()):
            if nxt not in parent:
                parent[nxt] = node
                queue.append(nxt)
    return None

def complete_tree(b, depth):
    graph = {}
    def make(node, level):
        children = tuple(node + (i,) for i in range(b)) if level < depth else ()
        graph[node] = children
        for child in children:
            make(child, level + 1)
    make((), 0)
    return graph

DEMO = {'S': ('A', 'B'), 'A': ('C', 'D'), 'B': ('G',),
        'C': ('E',), 'D': (), 'E': (), 'G': ()}
TRAP = {'S': ('A', 'X'), 'A': ('X',), 'X': ('G',), 'G': ()}

def self_test():
    status, answer, rounds = iddfs(DEMO, 'S', 'G', 8)
    assert status is Status.FOUND and answer == ('S', 'B', 'G')
    assert rounds == [(0, 'CUTOFF', 1), (1, 'CUTOFF', 3), (2, 'FOUND', 6)]
    assert dls(TRAP, 'S', 'G', 2)[:2] == (Status.FOUND, ('S','X','G'))
    assert iddfs({'S': ('S',)}, 'S', 'G', 4)[0] is Status.FAILURE
    assert iddfs({'S': ('A',), 'A': ('G',)}, 'S', 'G', 1)[0] is Status.CUTOFF
    assert iddfs({}, 'S', 'S', 0)[:2] == (Status.FOUND, ('S',))
    tree = complete_tree(3, 4)
    counts = [dls(tree, (), 'absent', k)[2] for k in range(5)]
    assert counts == [1,4,13,40,121] and sum(counts) == 179
    chain = complete_tree(1, 4)
    assert sum(dls(chain, (), 'absent', k)[2] for k in range(5)) == 15
    # Every directed graph on 4 labeled nodes without self-loops.
    edges = [(a,b) for a in range(4) for b in range(4) if a != b]
    comparisons = 0
    for mask in range(1 << len(edges)):
        graph = {a: [] for a in range(4)}
        for i,(a,b) in enumerate(edges):
            if mask >> i & 1:
                graph[a].append(b)
        for goal in range(4):
            expected = bfs(graph, 0, goal)
            status, actual, _ = iddfs(graph, 0, goal, 3)
            assert (actual is None) == (expected is None)
            if expected is not None:
                assert status is Status.FOUND and len(actual) == len(expected)
                assert all(b in graph[a] for a,b in zip(actual, actual[1:]))
            else:
                assert status is Status.FAILURE
            comparisons += 1
    return {'directed_graphs':4096, 'bfs_comparisons':comparisons,
            'ternary_round_visits':counts, 'ternary_total':sum(counts)}

if __name__ == '__main__':
    print('demo:', iddfs(DEMO, 'S', 'G', 8))
    print('tests:', self_test())
```

---

## 短篇导读｜把重算当作一种省内存的办法

记三张票就够了：0 步只到 S，1 步看见 A 和 B，2 步才从 B 走到 G。每轮是 DFS，轮次却按步数推进，所以先找到的是最少边数的路；不等价的边权要另算。

别光数「跑了几轮」。三叉树深度 4 时是 121 对 179，大量深层节点只进一次；细长链同深度却是 5 对 15，路径汇合多的图也会吃亏。

最后分清「被拦住」和「找完了」。限深时只记当前路径来防环：后来走到同一点也许能剩更多步，别让一个旧的全局标记挡掉它。上面 16 张教学图和标准库程序可以逐笔对账。

---

[来源、AI 辅助与许可范围](sources.md)
