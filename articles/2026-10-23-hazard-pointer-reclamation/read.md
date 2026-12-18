# 节点已经删掉，为什么还不能 free？把 Hazard Pointers 拆成五步

把共享入口清空是很干脆的一行代码。可另一个线程可能刚刚抄走了旧的地址，马上就要用。你这边看着队列已经清空，它那里却还握着一张指路条。到底谁能确定那个对象已经没人用了？

下面的图来自一个只有单次删除的 Python 状态模型，以及几组集合算例，不是 C++ 或操作系统的运行截图。好处是可以按一个动作一个动作看：哪一行读早了，哪一行又放手太快。

## 1. 先问一个看似多余的问题

共享入口 root 原先写着对象 A 的地址。读者把地址抄到局部变量 p，暂时还没打开 A 的字段。更新者把 root 设为空，然后释放 A；但这两件事都不会擦掉读者的 p。此刻问题已经不是「读到的内容新不新」，而是那个存储能不能再读。

因此把删对象这件事记成三笔。先从共享结构移除；再退休，登记它只是待回收；最后等到满足条件才回收，真正销毁对象。最容易写错的正是把第一笔和最后一笔当成同一笔。

![图1](images/01-lifetime.png)

## 2. 不要先背术语，先把错误排出来

先让读者只干两件事：L 从 root 读取候选，U 访问它。删除者分成五步：R 移除、T 登记退休、B 固定本轮批次、S 扫描保护槽、F 按结果处理回收。此时没人会写保护槽，所以扫描总看到空。

每个动作一旦开始就在全局顺序里的同一位置做完。这叫顺序一致；模型只有一个 A，不重新插入它，也不复用地址。在七个位置里选两个安放 L、U，其余五个留给删除者，共 C(7,2)=21 种。最糟的一条是 L 在最前，删除者做完五步，U 才迟迟赶来。

![图2](images/02-timeline-naive.png)

模型报告一次 UAF，即 use-after-free。它只将访问已标为回收的 A 记成错误，并不真的在 Python 里制造野指针。

## 3. 读者能不能挂一块“我还会用”的牌子？

能不能让读者自己留下字条，提醒回收者先别动 A？给每位读者一个保护槽 HP，只有本人可以写，扫描者可以读。填上 A 代表「按协议，我正在保护 A 的生命周期」。这就是 hazard pointer 的角色：给回收者看的危险标记。

两位读者都能写 A；入口的所有者照样可以摘掉 A。槽不替人管引用计数，不锁入口，也不允许两个线程随意并发写 A 的普通字段。我们只借它解决一件事：读者访问 A 的期间，不该把 A 销毁。

![图3](images/03-slots.png)

## 4. 只写一个地址，居然还不够

最省事的做法看起来是 L 读入口、P 填保护槽、U 访问、C 清槽。读前立了牌子、读后也收走了，还怕什么？就怕立牌子前停了一会儿。

让读者读完 L 先暂停。删除者移除 A、将其退休，扫描时槽为空。读者接着写 A，但删除者已经拿到空槽的结果，照样可以完成回收。最后 U 碰到的仍是已回收对象。这次共有 C(9,4)=126 种完整交错，有 2 种坏掉。把 P 强调成「原子写」没有用，这里的每步本来就是原子的。

![图4](images/04-timeline-no_validate.png)

## 5. 关键在发布之后再验证，不只在“曾经发布”

在 P 和 U 中间加 V：发布过后，重新读取 root。完整顺序是 L 取候选、P 发布、V 重验、U 访问、C 清槽。只有重验还相等，U 才去看对象的字段。

回到迟到的那条路上。删除者已经把 root 从 A 改成了空，读者即使补写了 A，V 仍看得见入口已变。相反，若 V 先核到 A，P 又已经在它之前完成，读者就不是毫无声明地拿着一个旧地址。这里没有地址复用，A 不会在入口走掉后又冒回来。对实际 C++ 来说，这个事件顺序还不等于一套具体的原子内存序：排序、可见性和库保护期另有约束。

![图5](images/05-protocol.png)

## 6. 验证失败，不是异常，是算法的日常

验证失败的正常做法不是硬读一次试试看，而是清掉保护槽并重新取候选。若 root 已经是空，则看上层接口是返回空还是等待状态改变；不管怎样旧 A 都不是本次可读的对象。

为了数清发生过什么，附录只安排一次尝试，不建模重试。V 把 valid 标成假之后，U 仍占着原来的位置，但不访问任何东西；C 还是照常清槽。所以我们会数到一些实际效果相同的空操作穿插。这些条数用来找反例，不拿来估计重试率或线上概率。

![图6](images/06-validation.png)

## 7. 两个字母换一下位置，会怎样？

有人或许会把检查往前提：先确认 root 没动，再发布。那就是 L-V-P-U-C。画一条时间线：V 读到 A，接着读者停住；删除者移除 A 并读空槽；读者再 P。这张声明又迟到了，V 却已经被记成成功。

![图7](images/07-timeline-late_publish.png)

五个读者动作配五个删除动作，仍然是 252 种交错。把 V 提早这一格，就有 2 种模型 UAF。这里不是检查少了，而是检查得不对时。

## 8. 保护要持续到最后一次使用之后

也别向另一个方向省事。L-P-V-C-U 前三步做得都对，可读者在最后一次使用前把槽清了。删除者按空槽结果回收，读者接下来照样会读到已经回收的 A；252 条里这样的轨迹有 4 条。

![图8](images/08-timeline-early_clear.png)

写接口时尤其要问：返回的是一个需要立刻用完的值，还是把裸指针交给调用者继续用？若保护句柄在返回处已撤销，调用者握着指针也不再受到这段保护。V 核的是一段保护之中的某个时点，不是一张永久通行证。

## 9. 把所有穿插都算出来

附录不会用 sleep 赌两个线程赶巧撞上；它从当前状态出发，试每个还没结束的线程各自下一步，枚举所有保持线程内部顺序的路径。状态包括入口、存活、退休标志、局部地址、槽和验证情况，还记录已经扫到的值和是否犯错。不同前缀有可能走到同一状态，于是让它们共用后缀计算，但累加时仍各算一条路径。这是调度计数，不是把状态数当交错数。

一个正确读者的五步与删除者五步配成 252 种；两个读者各五步，这时删除者逐槽读，多出一步，是六步。总量为 16!/(5!·5!·6!)=2,018,016。两组都没找到 UAF。十种配置总计 6,266,421 条路径，计算用了 6,241 个按配置分别计数的缓存状态。另有不依赖缓存计数的逐条重放，核了五个单读者变体共 903 条，并用组合数核查路径总数。

![图9](images/09-exhaustive.png)

## 10. 扫描所有槽，难道必须在同一瞬间？

两个槽不是在某个神奇的一瞬间一起拍下来的。删除者先固定本批退休对象，随后执行 S0、S1；两次读取之间，读者仍能自由推进。扫描记的是两次看到的非空值的并集，可能并不对应任意一个实际时刻的一整排槽。

![图10](images/10-non-atomic-scan.png)

关键是旧入口一旦摘除，成功重验过 A、而且还要访问 A 的读者，保护声明就没有间断。扫描经过它的槽时，不是看见它保着 A，就是这位读者已经完成访问才清槽。可别把这个论证拿去给「先扫槽，再把后来退休的对象塞进旧批次」辩护：B 必须在 S0、S1 前定下本轮对象。动态记录、线程退出、保护域等也不由这两次读覆盖。

## 11. 退休列表的集合运算

现在把 A 的时间线搁在一旁，单独看扫描结束后如何分流。比如已退休的对象是 0、1、2、3、4，三个槽分别读到 1、3、空。把非空值放进集合，凡是命中的 1、3 继续等；另三个 0、2、4 进入可回收一侧。

![图11](images/11-partition.png)

这是 `scan_batch` 的实际结果。函数拒绝重复退休身份，免得同一对象被记成两份处理；但它只懂整数和 None，不校验真实指针。穷举覆盖 5 个身份的 32 个退休子集，乘三个槽各 6 种值，共 6,912 例；检查两组输出的成员、顺序及不相交，而不是拿集合测试给整个回收库颁合格证。

## 12. 零反例之外，还要能说清为什么

能把零反例解释出来，比报零更有用。模型规定 R 做完以后 root 永远是空。V 若排在 R 后，验证不通过，U 不访问；V 若排在 R 前，P 就更早。删除方在 R 后才扫描。此时只要 U 尚未完成，C 就还没执行，保护槽必然仍保着 A；若槽已经清空，这个读者也已经用完 A。这样，两条路都没有「放任一次晚到的真实访问」。

![图12](images/12-proof.png)

这个推理用到了顺序一致、只删一次、不复用地址。复杂结构有多处入口和节点交接，真实库还涉及内存序；只把本段字母照搬过去，前提已经换了。

## 13. 为什么通常攒一批再扫？

扫描一次要读 H 个槽。如果每隔一个对象退休就重扫全部槽，开销多花在反复读同一排记录上。固定本轮 R 个不同的退休身份，把读槽结果装进哈希集合，再逐个查询，本层通常期望 O(H+R) 工作量；把集合和批次都计入，额外空间 O(H+R)。这不计析构，也不是哈希最坏情况的界。

![图13](images/13-amortization.png)

算个能看清摊销方向的数：若 R=2H、H 大于零，槽里最多有 H 个不同身份。即使它们全在本批里，也仍有至少 H 个对象可分到回收一侧。所以 3H 份抽象工作能分摊给至少 H 个这轮可回收的对象。这个数没有纳秒单位，也不替并发批次竞争、记录增长或真实阈值调优下结论。

## 14. 一个读者永久暂停，会把什么挡住？

三个槽一直写着 2、8、15，退休批次却有 20 个不同对象。扫描给出的结果很朴素：留下那三个，其余 17 个并不因它们有人保护就得陪着等。暂停的读者只占着它声明的对象；相邻地址和后来退休的对象不会自动沾光。

![图14](images/14-paused-reader.png)

这不承诺内存总量有界，更不承诺整个数据结构 lock-free。扫描不运行，退休表当然可能积累；线程和槽会变多；从别的入口仍可达的节点根本不应该在这个批次；分配和析构有无阻塞还要另算。模型既不模拟调度公平，也不给生产进展保证。

## 15. 地址活着，不等于遍历已经写对

在链表里从 A.next 得到 B，第一件事是保证读 A.next 合法，第二件事才是为候选 B 建立保护并验证它还是你要的节点。不应该先撤掉 A 的保护，再假定 B 一定还在那里。实际算法往往分别给当前节点和候选分配保护角色，至于检查哪条边，要看是否有删除标记、怎样更新链接和查找成立的条件。

![图15](images/15-traversal.png)

防止正被保护的对象被释放并复用地址，可以处理一类 ABA；它对同一个活对象被逻辑摘掉、改链再插入则不是通用答案。这里没有地址复用，根本没试图证明哪种 ABA 修复。对象能读与读到的路径仍符合算法，是两层不同的判断。

## 16. 什么时候该停下来，不再外推？

最后一个有点反直觉的数字：即使脚本结束时所有槽都空了，扫描也可能曾看到 A，所以本轮留了下来。正确单读者有 86 条这样的轨迹，双读者有 1,005,047 条。这里没有安排下一轮扫描；结尾没 free 不等于泄漏，也不说明释放马上会发生。后续必须按协议再扫一次，才能处理本轮留下的对象。

![图16](images/16-scope.png)

到这儿该收住了。没有涵盖弱内存、地址复用、多入口、重复更新和动态线程，不能把有限状态机改几个变量名就放上生产。以后读相关代码，我最先想找到的是三个位置：什么时候才准许解引用，谁一直护着对象直到用完，回收者手里的扫描又究竟对哪个批次有效。

## 可运行附录｜完整有限状态机
保存为hazard_lab.py，Python 3标准库直接运行。默认输出10种配置的精确调度计数；未调用真实并发线程或真实free。

```python
"""Finite SC schedule model, NOT a C++ hazard-pointer implementation."""
from dataclasses import dataclass, replace
from functools import lru_cache

PROGRAMS = {
    'naive': ('L', 'U'),
    'no_validate': ('L', 'P', 'U', 'C'),
    'late_publish': ('L', 'V', 'P', 'U', 'C'),
    'early_clear': ('L', 'P', 'V', 'C', 'U'),
    'correct': ('L', 'P', 'V', 'U', 'C'),
}

@dataclass(frozen=True)
class State:
    pc: tuple
    root: bool
    alive: bool
    retired: bool
    hp: tuple
    local: tuple
    valid: tuple
    batch: bool = False
    seen: tuple = ()
    uaf: bool = False

def initial(n):
    if type(n) is not int or not 1 <= n <= 2:
        raise ValueError('finite model supports one or two readers')
    return State((0,) * (n + 1), True, True, False,
                 (False,) * n, (False,) * n, (True,) * n)

def programs(mode, n):
    if mode not in PROGRAMS:
        raise ValueError('unknown mode')
    initial(n)
    return (PROGRAMS[mode],) * n + (('R', 'T', 'B') +
            tuple('S' + str(i) for i in range(n)) + ('F',),)

def step(state, actor, scripts):
    n = len(state.hp)
    if type(actor) is not int or not 0 <= actor <= n:
        raise ValueError('invalid actor')
    if state.pc[actor] >= len(scripts[actor]):
        raise ValueError('actor finished')
    op = scripts[actor][state.pc[actor]]
    pc = list(state.pc); pc[actor] += 1
    s = replace(state, pc=tuple(pc))
    hp, local, valid = list(s.hp), list(s.local), list(s.valid)
    if actor < n:
        if op == 'L': local[actor] = s.root
        elif op == 'P': hp[actor] = local[actor] and valid[actor]
        elif op == 'V': valid[actor] = local[actor] == s.root
        elif op == 'C': hp[actor] = False
        elif op == 'U':
            if local[actor] and valid[actor] and not s.alive:
                s = replace(s, uaf=True)
        else: raise ValueError('unknown reader operation')
        return replace(s, hp=tuple(hp), local=tuple(local), valid=tuple(valid))
    if op == 'R': return replace(s, root=False)
    if op == 'T': return replace(s, retired=True)
    if op == 'B': return replace(s, batch=s.retired)
    if op.startswith('S'):
        return replace(s, seen=s.seen + (s.hp[int(op[1:])],))
    if op == 'F':
        if s.batch and not any(s.seen):
            return replace(s, alive=False, retired=False)
        return s
    raise ValueError('unknown writer operation')

def analyze(mode='correct', n=1):
    scripts = programs(mode, n)
    @lru_cache(None)
    def count(s):
        children = [count(step(s, a, scripts)) for a in range(n + 1)
                    if s.pc[a] < len(scripts[a])]
        if not children:
            return (1, int(s.uaf), int(s.alive))
        return tuple(sum(c[i] for c in children) for i in range(3))
    start = initial(n)
    total, bad, retained = count(start)
    witness = []
    s = start
    if bad:
        while any(s.pc[a] < len(scripts[a]) for a in range(n + 1)):
            for a in range(n + 1):
                if s.pc[a] == len(scripts[a]): continue
                t = step(s, a, scripts)
                if count(t)[1]:
                    witness.append(a); s = t; break
    return dict(mode=mode, readers=n, schedules=total, unsafe=bad,
                retained=retained, states=count.cache_info().currsize,
                witness=witness)

def trace(mode, n, schedule):
    scripts = programs(mode, n); s = initial(n); out = []
    for a in schedule:
        op = scripts[a][s.pc[a]]
        s = step(s, a, scripts)
        out.append(dict(actor=a, op=op, root=s.root, alive=s.alive,
                        hp=s.hp, valid=s.valid, retired=s.retired,
                        seen=s.seen, uaf=s.uaf))
    return out

def scan_batch(retired, slots):
    """Set model only: unique integer object identities, not pointer lifetimes."""
    if any(type(x) is not int for x in retired):
        raise ValueError('retired identities must be integers')
    if len(set(retired)) != len(retired):
        raise ValueError('retire each identity at most once')
    if any(x is not None and type(x) is not int for x in slots):
        raise ValueError('slot identity or None required')
    protected = {x for x in slots if x is not None}
    return ([x for x in retired if x not in protected],
            [x for x in retired if x in protected])

if __name__ == '__main__':
    import json
    results = [analyze(m, n) for n in (1, 2) for m in PROGRAMS]
    assert all(r['unsafe'] == 0 for r in results if r['mode'] == 'correct')
    assert all(r['unsafe'] > 0 for r in results if r['mode'] != 'correct')
    print(json.dumps(results, indent=2))
```

## 短读版｜不是删了就能free
读者已经把A的地址拿到手。另一个线程把共享入口改掉，并不意味着那个局部地址自动失效。
Hazard pointer让读者声明自己正在保护哪个对象，但只发布还不够：先读取候选，发布保护，再重读入口；验证失败就不访问。访问结束之后，才清空保护。

删除者先退休对象，再根据保护槽延后回收。
我们写了一台只有一个对象、一次删除的SC状态机。一个正确读者的252种完整穿插和两个读者的2,018,016种穿插都没有访问已回收对象；少重验、先验后发布、提前清槽，都有实际反例。扫描两个槽也没有被偷合并成一个原子快照。

这些数字不是生产正确性认证，不是发生概率。模型不处理C++弱内存、地址复用或任意线程，也不证明锁自由。它让一个问题变得具体：你那次解引用，究竟被哪段持续保护覆盖了？

## 来源与素材权利

参见[来源、素材权利与 AI 辅助说明](sources.md)。
