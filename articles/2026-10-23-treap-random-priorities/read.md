# 按顺序插入编号时，Treap 为什么不容易退化成链表？

手上有七个编号：10、20、30、40、50、60、70。先看一棵能用的树：要找 50，从 40 往右到 60，再往左就找到了。只查三个节点，是因为每次比较，整个另一侧都可以跳过去。一棵二叉搜索树（BST）只有这条左右约定：整个左子树的键比父节点小，整个右子树都比它大。图里 p 先别管。

![图1](images/01-two-orders.png)
图1：贯穿全文的七键例子。圆内上方是键，下方 p 是稍后要用的优先级；灰线表示父子连接。键负责左右次序，较小的 p 负责占据较高的位置。这是原创教学示意，不是历史截图或性能实测。

可如果从空树开始，按编号从小到大插到 70 呢？10 先做根，20 放它右边，30 又比前面两个大。直到最后也没向左走过。一棵完全合法的搜索树，就这样变成了一根杆。

![图2](images/02-bst-chain.png)
图2：普通 BST 按递增顺序插入七个键，形成一条右链。找 `70` 要经过六条边、检查七个节点。每个左子树都为空，因此这棵难用的树仍完全符合搜索规则。

n 个键便可能查 n 次，O(n)。AVL 或红黑树有专门的平衡约束；Treap 不去量左右子树的高度，给键再发一张号牌，决定谁有资格待在上面。

## 编号不管谁当根

回图 1，把键和号牌都抄下来：10:p70，20:p40，30:p80，40:p10，50:p60，60:p30，70:p90。数字是专为手算挑的，不是随机实验。约定 p 小者位置高，父节点的 p 要小于孩子。40 的 p10 可以压住 p40 和 p30，但两名孩子之间无需按 p 排列。这叫最小堆次序；不借用二叉堆的填满形状或数组布局。Aragon 与 Seidel 的 1989 年论文取大者在上，反过来比较完全等价，前提是插入、合并等所有地方都一致。搜索仍只比较原来的键。

![图3](images/03-search-path.png)
图3：蓝色路径是查找 `50` 实际检查的三个节点：`40`、`60`、`50`。优先级影响树怎样组织，却不参与“往左还是往右”的查找判断。

现在不写插入，拿这组牌倒着设计树：最小的 p10 只能当根，所以根是 40；它的键把牌分成两摞，左摞最小 p 在 20，右摞最小 p 在 60。各摞重复这件事。键和 p 都互异时，每一个根都这样被定死，树只有一个模样。任你改变到达顺序，只要不重抽号牌，最终就应当是同一棵树。可要是每次添键都重新发一桌牌，就没省多少事了。

## 旋转时，最容易忘了夹在中间的子树

1989 年论文第一幅图画了一个只动局部的办法。

![图4](images/04-original-rotation.png)
图4：Aragon 与 Seidel《Randomized Search Trees》（FOCS 1989）印刷页 540 的 Figure 1 局部原图。右旋把 x 提到 y 上方，子树 B 从 x 的右边转接到 y 的左边；反向是左旋。仅裁取原图并等比例放大，保留原始 Figure 1 标记，未重绘。© 1989 IEEE；为介绍、评论该原始图示所作的必要局部引用，未获得开放许可证或另行再授权。

左图中，A 整团的键 < x < B 整团 < y < C 整团。让 x 到 y 上方，y 成为 x 的右孩子，那原来的 B 放哪儿？它比 x 大，仍归到 x 右边；同时比 y 小，便接在 y 左边。A、C 没有搬家的理由。下面换五个实际键，只演示同一动作，暂不考虑图 1 的 p。

![图5](images/05-rotation-order.png)
图5：右旋前后，`20` 与 `30` 改变父子关系，夹在两者之间的 `25` 从 `20` 的右边移到 `30` 的左边。按“左子树、自己、右子树”访问，两次都会得到 `10、20、25、30、40`。原创局部示意。

按左、自己、右访问，走出来还是 10、20、25、30、40。这是中序遍历。旋转保住这条排序，因此保住搜索逻辑；它换的是边，不是互换两个节点存的数据。若上面还有父亲，记得把那根外接线也改指新的局部根。

## 25 要爬几层？

往图 1 插入 25:p20。先不管 p，照 BST 的顺序找空位：40 向左，20 向右，30 向左。空位找到了，p20 却在 p80 下面。

![图6](images/06-insert-leaf.png)
图`6：25` 先落到 `30` 的左边。红边指出当前违反堆次序的连接：父节点 `p80` 大于孩子 `p20`；其余原有边仍然合法。蓝色节点是新插入的 `25`。

25 是左孩子，在 30 处右旋。25 上来，30 转到它右侧。翻开上一层，看见父亲 20 的 p40 仍然太大。

![图7](images/07-insert-first-turn.png)
图7：第一次右旋修复了 `25` 与 `30` 的上下关系，但新父亲 `20` 的 `p40` 仍大于 `25` 的 `p20`。红边已经向上移动，说明局部修复还要继续。

25 在 20 的右边，这次改左旋。换过来后，20 成了 25 左孩子，40 的 p10 则压得住 p20，到此打住。

![图8](images/08-insert-second-turn.png)
图8：第二次左旋后，`25` 成为 `40` 的左孩子；`20` 和 `30` 分居 `25` 两侧。整棵树重新同时满足搜索次序与最小堆次序，节点携带的键和优先级都没有改值。

老边原来就合法；把中间子树交还旧父亲时，它的节点也早就是旧父亲的后代，不会在 p 上反客为主。需要继续看的是新来的 25 和它的新父节点，不必每转一次量一次整树高度。

## 40 拔掉以后，两边谁接班？

撤回 25，再删图 1 的 40。左边所有键都小于右边所有键，这是合并（merge，原论文也称 join）能干活的前提。它不是把任意两棵树摞起来求并集。两边的最小 p 都在各自根上，比较 20:p40 与 60:p30，就知道 60 接班。

![图9](images/09-delete-root.png)
图9：删除 `40` 后，待合并的两棵树分别以 `20:p40`、`60:p30` 为根。`p30` 更小，因此新根只能是 `60`，而不是较小的键 `20`。划线仅表示删除目标，不表示连同子树一起丢弃。

60 右边不用动。它左侧原有 50，现在得接纳整棵左树，于是继续合并 20 那棵树和 50 这棵。在这轮 20 的 p40 小于 p60，20 做小根，自己的左孩子 10 照旧，右边则把 30 那棵与 50 合并。50 赢下这一轮，左侧遇空，接回 30。

![图`10`](images/10-merge-boundary.png)
图`10`：删除 `40` 所需的合并依次选择 `60、20、50`，最后遇到空树而接上 `30`。下方是最终结果。只修改两棵树交界处的指针，`10` 与 `70` 等不在交界路径上的子树无需重建。

所以 L 赢，只交出 L 的右侧再和 R 合；R 赢，则只交出 R 的左侧再和 L 合。若一边空，另一棵直接接上。删普通节点也是找到它，用同样的合并替换；找不到就原样返回。论文也可从旋转到叶子再把它摘掉来解释，这里不必造一个无穷大的 p。

## 用 50 切一刀，会碰到哪几根线？

仍从图 1 来。split(T,a) 把小于 a 的送左边，大于等于 a 的送右边。切在 50：40 和它整个左边都该进 L，只有右边还没判定；到 60，它和整个右边归 R，只需钻左；到 50，等号也归 R，左边已经空。

![图11](images/11-split-path.png)
图11：按边界 `50` 分裂，递归只经过 `40、60、50`。路径外的整片子树已经能确定归属。蓝线是需要继续判断的路径，不是按图上几何位置画的一条切割线。

沿原路接线，50 左边仍空，60 左边仍是 50，40 的右线则要断开。留给一个节点的，只可能是原本就在它下面的那一部分，不会让更大的键跑左边，也不会让一个原后代突然有资格跑到父节点上面。

![图12](images/12-split-results.png)
图12：分裂结果 L 有 `10、20、30、40`，R 有 `50、60、70`。两边各自仍是合法 Treap。保持所有键和优先级不变，再执行 merge(L, R) 会恢复图1的树形。

要取左闭右开的一段键，先按下界切，再在右侧按上界切；恢复时把前、中、后依次合回。按“第几个”切则得有子树大小，不能直接改参数名。附录修改原指针；分完不能拿旧的 T 继续当完整树，保留版本需另外复制或做持久化。

## 一张牌为什么真能改变走几步？

理想模型给每键独立地从同一连续分布抽 p，和键无关，不会撞号。按 p 从小到大把键插入普通 BST，得到的恰好是同一棵 Treap。因为谁先谁后等可能，原本输入按 10、20、30 排得再整齐，也不再控制树形。

只数一个目标的祖先，远比数可能的整棵树容易。排序后两个键相隔 d 格，区间外的根只能让它们留在同一侧。第一个扎进这段区间的根就是区间最小 p：若它恰好是另一个键，那就是目标的祖先；若是中间键，两端就分开；若是目标自己，更不可能倒过来认祖先。

![图13](images/13-ancestor-interval.png)
图13：比较 `20` 与 `50`，只看 {`20、30、40、50`}。固定例子中 `p10` 属于 `40`，所以 `20` 不是 `50` 的祖先；在独立、同分布的连续随机优先级模型中，四个键各有四分之一的机会取得区间最小值，因此 `20` 成为 `50` 祖先的概率是 1/4。

这段含 d+1 个键，给某键最小 p 的机会就是 1/(d+1)。每有一个祖先给深度加一，这些账相加无需祖先事件独立。目标换成七键的 40，左右各贡献 1/2、1/3、1/4，合计 13/6；它在我们选的固定例却是根，走零条边。

![图14](images/14-expected-depth.png)
图14：在七键的随机优先级模型下，目标 `40` 的期望深度为 2×(1/2+1/3+1/4)=13/6，约 2.17。柱高表示成为祖先的概率，不是程序运行时间；它也不是图1那一棵固定树的深度。图1中 `40` 恰好是根，实际深度为 0。

对排序中第 k 键，把两侧这些分数加起来就是 Hk+H(n−k+1)−2，Hm=1+1/2+…+1/m。照 1、2～3、4～7 这样分，组内和不超过 1，只要对数个组。期望路径 O(log n)，命中时查节点数还要在边数上加一。插入、删除、拆合靠相应路径；模型和操作顺序条件成立才有期望界，合并可写 O(log(n+1)+log(m+1))。论文还说每次插入或删除的期望旋转少于两次；查位置还在，不承诺更新总时间为常数，也没有限制每次至多两旋。

## 再长成杆，算法算错了吗？

让 p 随着键递增，根永远挑最小键，于是图 2 那种右链回来。

![图15](images/15-valid-but-tall.png)
图15：键 `10～70` 分别配优先级 `1～7`，形成一棵完全合法但高度为六条边的 Treap。搜索次序和堆次序都正确；随机化的期望保证并不排除某次 O(n) 的坏形状。这是构造的边界例，不是随机实验统计。

七张不同的牌，指定这一种顺序的概率是 1/5040，不是所有链形的总概率。分布保证的只是期望。实际用有限位随机整数会碰撞，先比随机数、平局再比唯一编号，可以恢复全序；两个以后会合并的集合不能各自用同一个编号而不加区分。所有随机数一样时，编号仍能带歪树，能处理平局不等于恢复理想概率。重复键另算：这里是集合，重插不换 p，删除缺失键不改内容；多重集合要另定计数或复合键及边界。

论文也提醒优先级要对使用者隐藏。若操作选择可以跟内部抽样相关，不可照用独立抽签的推导；测试用伪随机不等于安全机制。若每次运行都必须守严格时间界，换有最坏情况保证的方案，而不是把期望改成时限。

## 接错一根线，比选错一个骰子更常见

验树要同时看祖先规定的键区间、每条边的堆次序，以及中序列表是否与参考集合完全一样。还可以做往返：按 35 切，左边 20 带 10、30，右边 40 带右子树 60（其孩子 50、70），合回应是原图。不要求 35 存在。插个新键再删掉也应回原样；若删旧键后抽了新 p，则形状可能合理地变掉。

自带程序试了固定配对的 5040 个插入顺序、12 个分合边界和对照 Python 集合的 10000 步操作，以及空树、重复键、缺失键和随机分量全撞等情形。枚举另外 5040 种 p 排列，第四个键平均深度正是 13/6。这些是验证代码是否写对，不是产品基准。路径最坏仍可占 n 层栈，若添子树大小等信息还得在旋转之后按依赖更新。

附录存作 treap_lab.py，用 Python 3.10 或更新版本运行，无额外库。先找 Node、insert、split、merge、erase，再用 validate 逐项检查；测试每次遍历全树的耗时不是 Treap 查询本身。传入 p 是为了复现图里的动作，测试随机数只用于可复现验证，也不会保留旧快照。

```python
"""Self-contained teaching Treap and invariant tests. Python 3.10+, stdlib only.
Keys are distinct integers; smaller (random_priority, unique_id) wins.
This code uses mutable nodes. split/merge consume their input structure.
Not a production or cryptographically secure implementation.
Run: python treap_lab.py
"""
from __future__ import annotations
from dataclasses import dataclass
from itertools import permutations
import json
import random
from fractions import Fraction
from pathlib import Path

@dataclass
class Node:
    key: int
    priority: tuple[int, int]
    left: Node | None = None
    right: Node | None = None

def rotate_right(t):
    q = t.left
    assert q is not None
    t.left, q.right = q.right, t
    return q

def rotate_left(t):
    q = t.right
    assert q is not None
    t.right, q.left = q.left, t
    return q

def insert(t, key, priority):
    if t is None:
        return Node(key, priority)
    if key == t.key:
        return t  # Set semantics: keep the existing node and its priority.
    if key < t.key:
        t.left = insert(t.left, key, priority)
        if t.left.priority < t.priority:
            t = rotate_right(t)
    else:
        t.right = insert(t.right, key, priority)
        if t.right.priority < t.priority:
            t = rotate_left(t)
    return t

def contains(t, key):
    while t is not None:
        if key == t.key:
            return True
        t = t.left if key < t.key else t.right
    return False

def split(t, boundary):
    """Return keys < boundary and keys >= boundary; destructive."""
    if t is None:
        return None, None
    if t.key < boundary:
        t.right, right = split(t.right, boundary)
        return t, right
    left, t.left = split(t.left, boundary)
    return left, t

def merge(left, right):
    """Destructive join. PRECONDITION: every left key < every right key.
    All node priority pairs across both inputs must be distinct.
    """
    if left is None:
        return right
    if right is None:
        return left
    if left.priority < right.priority:
        left.right = merge(left.right, right)
        return left
    right.left = merge(left, right.left)
    return right

def erase(t, key):
    if t is None:
        return None
    if key == t.key:
        return merge(t.left, t.right)
    if key < t.key:
        t.left = erase(t.left, key)
    else:
        t.right = erase(t.right, key)
    return t

def inorder(t):
    return [] if t is None else inorder(t.left) + [t.key] + inorder(t.right)

def signature(t):
    if t is None:
        return None
    return (t.key, t.priority, signature(t.left), signature(t.right))

def validate(t, model, priorities):
    seen_nodes, seen_priorities = set(), set()
    def visit(n, lo, hi):
        if n is None:
            return []
        assert id(n) not in seen_nodes, 'Cycle or shared node'
        seen_nodes.add(id(n))
        assert lo < n.key < hi, ('BST violation', n.key, lo, hi)
        assert n.priority == priorities[n.key], 'Priority changed'
        assert n.priority not in seen_priorities, 'Priority-pair collision'
        seen_priorities.add(n.priority)
        for child in (n.left, n.right):
            if child:
                assert n.priority < child.priority, 'Heap violation'
        return visit(n.left, lo, n.key) + [n.key] + visit(n.right, n.key, hi)
    keys = visit(t, float('-inf'), float('inf'))
    assert keys == sorted(model), ('Content mismatch', keys, model)
    return len(keys)

def build(items):
    t = None
    for key, priority in items:
        t = insert(t, key, priority)
    return t

def depth(t, key):
    d = 0
    while t:
        if key == t.key:
            return d
        t = t.left if key < t.key else t.right
        d += 1
    raise KeyError(key)

def run_tests():
    fixed = {10:(70,0),20:(40,1),30:(80,2),40:(10,3),50:(60,4),60:(30,5),70:(90,6)}
    t = build(fixed.items())
    validate(t, set(fixed), fixed)
    assert t.key == 40 and t.left.key == 20 and t.right.key == 60
    original = signature(t)
    fixed[25] = (20,7)
    t = insert(t,25,fixed[25]); validate(t,set(fixed),fixed)
    assert t.left.key == 25 and t.left.left.key == 20 and t.left.right.key == 30
    t = erase(t,25); del fixed[25]
    validate(t,set(fixed),fixed); assert signature(t)==original
    t = erase(t,40)
    validate(t,set(fixed)-{40},fixed)
    assert t.key==60 and t.left.key==20 and t.left.right.key==50 and t.left.right.left.key==30
    # All insertion orders with fixed priorities give exactly the same shape.
    canonical = signature(build(fixed.items()))
    order_checks = 0
    for order in permutations(fixed):
        t=build((k,fixed[k]) for k in order)
        validate(t,set(fixed),fixed)
        assert signature(t)==canonical
        order_checks += 1
    # split/merge inverse, existing/missing/min/max/outside boundaries.
    split_checks = 0
    for boundary in [-100,10,11,20,25,30,35,40,50,70,71,100]:
        t=build(fixed.items())
        l,r=split(t,boundary)
        validate(l,{k for k in fixed if k<boundary},fixed)
        validate(r,{k for k in fixed if k>=boundary},fixed)
        assert signature(merge(l,r))==canonical
        split_checks+=1
    assert split(None,0)==(None,None) and merge(None,None) is None
    assert erase(None,5) is None and not contains(None,5)
    t=Node(1,(0,0)); assert signature(insert(t,1,(-999,99)))==signature(t)
    assert erase(t,1) is None
    # Deliberately collide every random component, resolved only by unique IDs.
    coll={k:(0,k) for k in range(30)}
    t=build(coll.items()); validate(t,set(coll),coll)
    assert depth(t,29)==29  # Correctness does NOT imply balanced shape.
    # Against a Python set over mixed operations, including duplicates/misses.
    mixed_steps=0
    for seed in range(20):
        rng=random.Random(seed); t=None; model=set(); ps={}; serial=0
        for step in range(500):
            k=rng.randrange(-30,31); op=rng.randrange(4)
            if op==0:
                p=(rng.randrange(0,8),serial); serial+=1
                t=insert(t,k,p)
                if k not in model: ps[k]=p; model.add(k)
            elif op==1:
                t=erase(t,k); model.discard(k); ps.pop(k,None)
            elif op==2:
                assert contains(t,k)==(k in model)
            else:
                before=signature(t); l,r=split(t,k)
                validate(l,{x for x in model if x<k},ps)
                validate(r,{x for x in model if x>=k},ps)
                t=merge(l,r); assert signature(t)==before
            validate(t,model,ps); mixed_steps+=1
    # Exhaust all 7! relative-priority orders: exact expected depth of rank 4.
    total_depth=0; priority_orders=0
    for order in permutations(range(7)):
        ps={k:(order[k],k) for k in range(7)}
        t=build(ps.items()); total_depth+=depth(t,3); priority_orders+=1
    expected=Fraction(total_depth,priority_orders)
    assert expected==Fraction(13,6)
    return {'result':'PASS','fixed_example':'PASS','insertion_orders':order_checks,
      'split_merge_boundary_cases':split_checks,'mixed_operations':mixed_steps,
      'priority_orders_enumerated':priority_orders,'rank4_expected_edge_depth':str(expected),
      'collision_test':'all random parts identical; unique IDs retain correctness; height degenerates',
      'not_a_benchmark':True,'python_random':'deterministic test generator, not security RNG'}

if __name__=='__main__':
    result=run_tests()
    print(json.dumps(result,ensure_ascii=False,indent=2))
```

来源、历史与素材说明

1. Cecilia R. Aragon 的 Treaps 资料页：https://faculty.washington.edu/aragon/treaps.html 。用于确认作者给出的定义及 1989 会议版、1996 期刊版的版本区分；未把网页上的应用举例当成实测结果。
2. Cecilia R. Aragon、Raimund G. Seidel，《Randomized Search Trees》，FOCS 1989，作者提供的原论文：https://faculty.washington.edu/aragon/pubs/rst89.pdf 。本次核读到六页扫描，印刷页码 `540～545`；定义、旋转、插入删除及 split/join 见第 2 节，随机模型、期望界与对手条件见第 3 节，分析见第 4 节。
3. 历史归因不要省掉前身。1989 年论文第 2 节的脚注指出，Jean Vuillemin 在 1980 年介绍过同样的结构，称为 Cartesian tree；也提及“treap”一词曾被 Ed McCreight 用于另一种结构。因此这里的表述只把 Aragon 与 Seidel 的贡献限于随机化搜索树方案与分析，而不宣称他们在 1989 年从无到有发明了所有相关树结构。上述前身说明来自该论文脚注，1980 年原文并未独立核读。
4. 图4为原论文中一幅必要局部图示的引用，权利仍属相应权利人，不属于公共领域，也没有以 CC 授权给这份正文。其他图为针对这个小例子新作的程序绘图，均是教学模型，不冒充历史图、产品截图或真实性能结果。原创正文与图片的许可范围见文末说明。
5. 正文中的固定优先级由讲解需要选定，测试中的伪随机序列只服务于可复现校验。

---

[来源、AI 辅助与许可范围](sources.md)
