# 明明又是 A，为什么这次比较不算数？把 ABA 问题放慢到六步

栈顶是 A。你打算把 A 拿走，让后面的 B 接上。就在动手前，别的线程趁你停顿拿走了 B。偏偏它又把 A 放回栈顶，你扫一眼还是 A，就照原计划动了手。

最糟的还不是认错 A：这次确实是同一个 A。错的是你让一个早就不在栈里的 B 回来了。我们把这几步放慢一点，就能看清为什么加版本号有用，也能看清它救不了什么。

## 1｜CAS 很守规矩，它没有答应替你记历史

CAS（compare-and-swap，比较并交换）可以把「先验再改」做成一件不可拆开的事。譬如 `CAS(head, A, C)`：只要共享位置 `head` 现在等于 A，就换成 C 并报告成功；不是 A 就不动。这个模型用强 CAS，不模拟弱 CAS 有时会报告失败的行为。

听上去像是验证过了。可你让 CAS 检查的是「现在是不是 A」，不是「刚才到现在，有没有离开过 A」。中间绕过多远，不在这次比较的条件里。

![图1](images/01.png)
图1｜CAS 的当前值比较：A 离开又回来，单独比较指针仍会通过。

[Boost 官方原理说明](https://www.boost.org/latest/doc/html/lockfree/rationale.html)给出的思路是把版本与指针放进同一个原子更新，也提醒这种做法受支持的原子位宽限制。我们先不急着加版本，得看看裸指针漏验的是哪一条链接。

## 2｜先把“值相同”和“是同一个节点”拆开

把 A、B、C 当作三张有编号的卡片。A 的 next 写着 B，B 的 next 写着 C，C 底下没有了；栈顶指针指着 A。这些名字是节点身份，不是卡片里的数据。两张卡片都可以存 7，同一块存储也可能先后装过不同的卡片；值相同、地址相同和生命周期相同，不能混着用。

这次反而刻意不回收任何存储。节点始终在字典里，可以从栈移走后又插回来。这样没有悬空指针，也看得见纯粹由改链造成的错误。

![图2](images/02.png)
图2｜初始 A→B→C；字母标识节点，存储始终保留，不模拟地址回收。

线程 R 取栈顶，要先读 `head`，得到 `expected=A`；再读 A 的 next，得到 `following=B`。它随后执行 `CAS(head, expected, following)`，预备让第二张卡片接任栈顶。把 R 停在第二步之后。此刻它手里的 B 只是抄下来的值，不会随着别人改链自动刷新。

![图3](images/03.png)
图3｜R 保存 expected=A、following=B 后暂停；局部快照不会自动刷新。

## 3｜别人做的每一步都正常，旧计划却已经坏了

现在让 W 做三次毫无异常的操作：弹 A，再弹 B，最后只把 A 推回去。第一次弹出后栈是 B→C，第二次只剩 C，第三次变成 A→C。B 在 W 手里，不在栈里。留意 A 没换人，但它下面的人换了。

![图4](images/04.png)
图4｜W 的三步实际改变了链接：A→B→C，最终变为 A→C，B 留在栈外。

R 回来执行的还是 `CAS(head, A, B)`。当前栈顶恰好就是 A，于是 B 被写成新栈顶，原来要做的「弹出 A 后留下 C」变成了「弹出 A 后把 B 又接上 C」。如果只看 CAS 返回的成功标志，这事特别容易漏过去。

![图5](images/05.png)
图5｜错误发生在成功 CAS：本该从 A→C 弹出 A，却把旧的 B→C 接回。

栈顶经历了 A→B→C→A。术语叫 ABA，中间的 B 泛指不同状态，并不要求只有一步，也不等于恰好是我们叫 B 的那个节点。

![图6](images/06.png)
图6｜RRWWWR 的完整六步轨迹：R 先读两次，W 做三次操作，R 最后比较交换。

能不能说 R 虽然晚提交，其实可以当作早一点弹出了 A？这里不行。W 的第一个返回值是 A，第二个是 B，随后只推回 A。要同时满足这些返回值、R 也拿到 A，正常栈的结果应当只剩 C。挪动解释顺序，不能把一个没人推回的 B 凭空放回栈。

## 4｜见到 A→别的值→A，先别急着报错

把栈换成单个整数，规格只要求「现在是 10 就写 11」。别人曾把 10 换成 9，又换回 10，这时比较成功正符合约定。错不在值曾经变了，而在有没有把必须保持的东西验全。

回到栈里，写回 B 的决定是拿旧的 A.next 算出来的。可是 CAS 只核对了 A。这两条条件之间缺了一环：A 还在头上，并不保证它后面还跟着 B。

![图7](images/07.png)
图7｜同值返回是否危险取决于规格：只检查当前值，与要求期间从未变化，是不同前提。

## 5｜不靠“刚好倒霉”：把二十种交错都跑一遍

R 的三步不能调换，W 的三步也不能调换；其他顺序随便穿插。六个位置里挑三个给 R，只需检查 C(6,3)=20 种。RRRWWW 是 R 先做完，RRWWWR 则是刚才 R 取完快照、W 改完链、R 再提交的那种。

程序把 W 的每次 push 或 pop 当作一次原子动作，但绝不预填它一定弹到了 A：每条轨迹都读取那时真正的栈顶，把第一次真实弹出的节点放回。R 的读头、读链接、比较交换仍是三个分开的动作。判坏的标准也很具体：R 提交成功时，缓存的 following 与当时栈顶的 next 不同。

![图8](images/08.png)
图8｜穷举二十种交错，三种把过期 next 成功写入；红色不是概率估计。

20 种里有 8 次 CAS 成功，其中 3 次写入过期链接：RRWWWR、RWRWWR、RWWRWR。后两条尤其值得看，暂停并不非得刚好发生在读取 next 之后。这里没有系统线程，更没有硬件重排，只有允许各步共享一条全局顺序的顺序一致模型。如此简单的反例已经足够否定裸算法；倒过来，一组测试通过却不能证明生产实现正确。

## 6｜版本票：让“回来过的 A”和“原来的 A”不再相等

让栈顶从 A 变成 `(A, 0)`，后面那个数是修改次数。每次换栈顶就把标签加一。W 三步之后虽然又指着 A，版本已变为 3；R 保存的仍是 `(A, 0)`。拿整个二元组去比，旧那对就不再匹配。合适的下一步是放下 B，重新取值和计算。

![图9](images/09.png)
图9｜不回绕版本把旧 (A,0) 与回来后的 (A,3) 区分开，旧 CAS 被拒绝。

把同样的二十种交错再跑一遍，一位、两位、三位和不回绕的整数标签，都让过期成功次数变成零。尤其是一位也过了，很容易误以为加个位就行。

![图10](images/10.png)
图10｜三步干扰范围内，四种标签模式都没有过期成功；这是有边界的枚举结果。

可一位只有 0 和 1，两次更新就会回到原样。刚才的调度集合没让「计数回来、指针回来、链接却不回来」这三件事凑齐而已。换稍长一点的剧本，就能看见它们同时发生。

## 7｜标签也会 ABA：四次变化，把两位计数绕回零

现在给 W 多一个节点 D。它依次弹 A、弹 B、推 D、把 A 放回来。用两位标签，head 依次是 `(A,0) → (B,1) → (C,2) → (D,3) → (A,0)`。四次更新刚好把标签走完一圈。A 后面已经是 D；然而 R 拿着旧 `(A,0)` 和 B 再试，整对依然能比较成功。

![图11](images/11.png)
图11｜两位标签经过四次 head 改变回到零，旧 next=B 与当前 next=D 已经不一致。

程序还在后面添一次弹出、一次放回，让 W 有六步，从而能考察更多暂停位置。R 的三步仍旧不变，C(9,3)=84 条交错。无标签和一位各有 8 次过期成功，两位还有 4 次。三位和不回绕没有过期成功。

![图12](images/12.png)
图12｜六步干扰的八十四种交错暴露了短标签回绕；三位在这个有限窗口内尚未出错。

这并没有给三位提供豁免。实验用 2 到 16 位构造同一件事：先让栈顶完成 A→B→C→D→A 的四次改变，再反复弹出并推回 A，每轮再添两次。当次数达到 2^b，b 位标签重回零，A.next 却还是 D。加宽标签可以推迟问题；要保证旧计划永远等不到版本回绕，得知道一个快照最长能活多久、这段时间最多能发生多少次更新，或采取不重用身份的办法。

## 8｜票和人必须一起验，不能分两次盖章

版本方案有一个不容省事的前提：要一次取得整对值，也要一次比较并写回整对。分开读，可能把一个时刻的指针和另一个时刻的标签拼成一张从没存在过的快照；分开验，别人也可以在两次检查之间换掉状态。

![图13](images/13.png)
图13｜原子性覆盖整对值，而不是给两个普通字段分别做检查；位宽和 lock-free 支持须另核。

所以写成结构体并不算完成。机器能否原子更新这个宽度、存储对齐满足没有、库会不会退回到内部锁，都要查实际目标。也别把一台机器看似闲着的指针位直接当所有机器的标签空间。Python 模型只是规定这次二元比较不允许插进其他模拟事件；元组和字典不因此成了生产用的无锁结构。

## 9｜能识别旧票，不代表旧节点还活着

再把实验开头删掉的 free 放回来。R 得到 A 的地址，W 回收 A，R 随后想读 A.next。坏事已经发生在读 next 的那一步，根本等不到最后那次 CAS；版本再宽也来不及救它。

![图14](images/14.png)
图14｜悬空读取可以发生在 CAS 之前；版本验证和对象生命周期保护是不同责任。

标签核的是「这个旧计划和眼下的比较对象还对得上吗」；回收协议保的是「我解引用时对象还活着吗」。仅仅不回收也不能反向解决所有问题，我们这整篇就靠一个从没释放过的 A 改链重插制造了 ABA。某些回收协议配合具体容器能阻止由存储重用引发的一类 ABA，不等于允许任意取出、改链和重插时仍安全。下一篇才接着走发布保护、重验和退休扫描的完整链条。

## 10｜三个看上去相近，其实不在同一层的词

还有三件事值得分开。先问结果能否解释：有没有一种合法的抽象执行顺序，让每个操作像在自己调用到返回之间瞬间发生，并且不颠倒本来就不重叠的操作？这叫线性化。凭这个问题，我们才敢说 B 复活的轨迹不可能是一个正常栈。

再问有没有人能继续前进：一个线程停住，不该拖得系统中别的操作都无法完成。这是 lock-free 所问的整体进展，不保证某一个指定线程很快结束。如果还要求每次操作在自身有限步数内完成，那是更强的 wait-free。把 CAS 放进循环，并不能替重试、分配和回收证明进展。

![图15](images/15.png)
图15｜结果正确、整体有进展、每个操作有界，是不同层次的要求，有限实验不证明无限执行。

[Michael 与 Scott 的原论文，§3–4 与相关脚注](https://www.cs.rochester.edu/u/scott/papers/1998_JPDC_nonblocking.pdf)也区分结果与进展，并保留有限修改计数的限制。这里借的是术语和条件，不借该论文的机器性能数据。

## 11｜实验能帮你找错，但要把边界贴在结果旁边

用 `python aba_lab.py` 跑附录，可以重得两组枚举。模式 0 仍在模型内部记数供观察，但比较只看节点；None 比较不回绕的整数；指定 1 至 16，就用相应的有限标签。别把打印的 `stale` 当成完整栈的自动裁判：它只在 CAS 成功的那一刻对照两条 next。

本例只有四个节点、一次 R 尝试，W 的操作按原子步给定。没有分配器、真实地址、硬件时钟、数据竞争语义或弱内存。每条轨迹都保存步骤和字典快照，调度数按 C(n+m,n) 增长；b 位回绕轨迹还会打印 2^b+1 个状态，时间与空间都不会因为例子短就变成常数。

![图16](images/16.png)
图16｜两组调度、五种比较模式、4484项结构检查与2–16位回绕构造；全是本地模型结果。

下回看见一个 compare-and-swap，我最想在它旁边留下的不是「一定要加标签」，而是两句话：要写回的新值是怎么来的？这次比较有没有核对那个计算所依赖的状态？就算都答对了，下一次读字段之前，还要请对象的生命周期单独过一遍关。

## 附录｜可运行的完整模型 aba_lab.py

保存为 aba_lab.py 后，以 Python 3 运行；无需第三方库。

```python
"""Sequentially consistent toy scheduler, NOT concurrent production code."""
from itertools import combinations

def schedules(n, m):
    if type(n) is not int or type(m) is not int or min(n, m) < 0:
        raise ValueError('nonnegative integer lengths required')
    for selected in combinations(range(n + m), n):
        positions = set(selected)
        yield ''.join('R' if i in positions else 'W' for i in range(n + m))

def run(schedule, bits=0, extended=False):
    # bits=0: compare pointer only; None: unbounded tag; 1..16: modular tag.
    if bits is not None and (type(bits) is not int or not 0 <= bits <= 16):
        raise ValueError('bits must be None or integer 0..16')
    if type(extended) is not bool:
        raise ValueError('extended must be bool')
    program = ['pop_first', 'pop_second', 'push_first']
    if extended:
        program = ['pop_first', 'pop_second', 'push_D', 'push_first',
                   'pop_last', 'push_last']
    if (type(schedule) is not str or set(schedule) - {'R', 'W'}
            or schedule.count('R') != 3 or schedule.count('W') != len(program)):
        raise ValueError('schedule must preserve both complete programs')
    links = {'A': 'B', 'B': 'C', 'C': None, 'D': None}
    head, tag = 'A', 0
    saved, rstep, wstep = {}, 0, 0
    expected, following = None, None
    success, stale, trace = False, False, []
    def chain():
        result, p = [], head
        while p is not None:
            if p in result:
                return result + ['CYCLE']
            result.append(p)
            p = links[p]
        return result
    def change(new):
        nonlocal head, tag
        head = new
        tag += 1
        if bits not in (0, None):
            tag %= 1 << bits
    for actor in schedule:
        if actor == 'R':
            if rstep == 0:
                expected = (head, tag)
                action = 'load head'
            elif rstep == 1:
                following = links[expected[0]] if expected[0] else None
                action = 'load next'
            else:
                match = head == expected[0] and (bits == 0 or tag == expected[1])
                success = bool(expected[0] is not None and match)
                if success:
                    stale = following != links[head]
                    change(following)
                action = 'CAS success' if success else 'CAS rejected/empty'
            rstep += 1
        else:
            action = program[wstep]
            if action.startswith('pop_'):
                key = action[4:]
                saved[key] = head
                if head is not None:
                    change(links[head])
            else:
                key = action[5:]
                node = 'D' if key == 'D' else saved[key]
                if node is not None:
                    if node in chain():
                        raise AssertionError('writer cannot push a live node')
                    links[node] = head
                    change(node)
            wstep += 1
        trace.append(dict(actor=actor, action=action, head=head, tag=tag,
                          chain=chain(), links=dict(links), expected=expected,
                          following=following))
    return dict(schedule=schedule, bits=bits, extended=extended,
                success=success, stale=stale, final=chain(), trace=trace)

def census(bits=0, extended=False):
    rows = [run(s, bits, extended) for s in schedules(3, 6 if extended else 3)]
    return dict(total=len(rows), success=sum(r['success'] for r in rows),
                stale=sum(r['stale'] for r in rows),
                witnesses=[r['schedule'] for r in rows if r['stale']])

def wrap(bits):
    """An old (A,0)->B plan, after exactly 2**bits head changes (bits>=2)."""
    if type(bits) is not int or not 2 <= bits <= 16:
        raise ValueError('wrap demo needs integer bits 2..16')
    # A->B->C->D->A is four changes. Each further A->D->A adds two.
    heads = ['A', 'B', 'C', 'D', 'A']
    for _ in range(((1 << bits) - 4) // 2):
        heads.extend(['D', 'A'])
    tags = [i % (1 << bits) for i in range(len(heads))]
    return dict(bits=bits, heads=heads, tags=tags, changes=len(heads)-1,
                old_next='B', current_next='D', accepts=(heads[-1], tags[-1])==('A',0))

def test():
    assert run('RRWWWR')['stale']
    for b in (1, 2, 3, None):
        assert not any(run(s, b)['stale'] for s in schedules(3,3))
    assert run('RRWWWWRWW', 2, True)['stale']
    for s in schedules(3,6):
        assert not run(s, None, True)['stale']
    for b in range(2, 17):
        r=wrap(b); assert r['accepts'] and r['changes']==1<<b
    for args in [('RRR',0,False),('RRWWWR',True,False),('RRWWWR',17,False)]:
        try: run(*args)
        except ValueError: pass
        else: raise AssertionError('invalid input accepted')
    print('bounded schedule and wrap tests PASS')

if __name__ == '__main__':
    test()
    for extended in (False, True):
        for bits in (0,1,2,3,None):
            print(extended, bits, census(bits,extended))
```

## 短读版｜A 还是那个 A，旧计划却不一定还能用

栈从 A→B→C 开始。线程 R 读到栈顶 A，又记住 A.next=B，然后暂停。线程 W 弹出 A、弹出 B，再把 A 放回，栈已变成 A→C。

R 回来执行 CAS(head,A,B)。栈顶确实又是 A，比较成功，于是 B 被错误接回栈里。CAS 没违反契约；它只比较现在的值，不保证中间没有发生过变化。旧计划依赖的 next，才是漏验的事实。

自写调度模型穷举了 R 三步与 W 三步的20种交错，3种出现过期链接成功。让指针与版本一起原子比较，可以拒绝旧快照；但两位版本经过4次更新就会绕回零。把 W 扩成6步后，84种交错里，两位标签仍有4种过期成功。

另一个容易混淆的地方：版本票不能让已释放的节点继续安全可读；不释放节点，也不自动禁止同一节点被改链重插。内存生命周期、旧计划验证、结果线性化、整体进展，是不同责任。

长文给出16图和完整标准库代码。所有计数来自顺序一致的单线程模拟，不是生产C++内存模型证明、真实并发性能测试或无限执行的进展证明。



## 来源与素材权利

参见[来源、素材权利与 AI 辅助说明](sources.md)。
