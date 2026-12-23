# 删掉半份输入，软件故障也消失了：Delta Debugging 怎样继续缩小范围？

假设一个大文件交给算数程序，结果算错了。现在把文件剪掉半截，新版本连语法都读不懂。你确实让它报错了，却没让原错误露面。要继续剪，第一件事不是挑可疑行，而是把「怎么知道原来的错还在」写下来。

这套删减法叫 Delta 调试。目标是留下一个便于研究的小见证，不是猜作者哪行写错。这里让一个自己写的有限判定器充当程序。我们能翻开结果核对，也不会调用外部软件，更不会碰你的文件。

## 1．先缩小问题的单位，而不是直接猜错误的行

先给输入里的每一项贴号，号代表它出现在哪里。就算两个 a 长得一样，也得分贴两个号码。后来剪掉的是其中一个位置；留下的各项仍照原来的排列。若一开始拿集合去重，这份输入就被偷偷改过了。

桌上摆 0 到 11 号共 12 张条。判定器故意写得很透明：2 和 9 同时在场，返回 FAIL；否则 PASS。真碰到故障时未必知道这两张的身份，纸条只是让我们核对缩减器的每一次判断。

![图1](images/01-occurrences.png)
图1｜12个唯一出现位置缩为[2,9]，红色只标教学判定器要求的两个位置，不代表源代码缺陷行。

## 2．三个结果，别混在一起

把结果分成三个抽屉。FAIL 是「目标故障出现」；PASS 是「测试做完，没出现」；UNRESOLVED 是「这回无法判断」。删掉括号造成语法坏了，和计算结果变错，不该塞进同一个抽屉。

因此先订下检查标准，例如要比对的错误类型或性质。只收到一声「又报错了」就接受候选，最后多半会留下一份很短却答非所问的样例。

![图2](images/02-outcomes.png)
图2｜三值结果的责任分工；只有目标FAIL允许替换当前输入，无法判断不能偷偷变成通过。

## 3．为什么不是普通二分查找

现在从 6 的位置剪一刀。左手留着 2，没有 9；右手留着 9，没有 2。两手单独试都通过，摊在一起却重现目标。

这就是拿二分查找作比喻容易害人的地方：不能保证问题一定落在一边。试过两个半份后，反而应该给剪刀换把更细的尺，而不是告诉自己这份输入天下太平。

![图3](images/03-halves.png)
图3｜同一判定器的两半均PASS而整体FAIL，展示跨块依赖，不使用二分查找的单边假设。

## 4．把粗剪刀换成细剪刀

若眼前有 m 项，暂分 n 个连续块，边界取 floor(i·m/n)。拿 6 项分 4 块，界线在 0、1、3、4、6，因此大小是 1、2、1、2。比如眼前有 [0,1,2,9,10,11]，按这把尺切开就是 [0]、[1,2]、[9]、[10,11]。界线数的是眼前队伍里的位置，不在乎贴的号码是不是跳着排。

对每块问两个不同的问题：只留这块，还会错吗？只去这块，余下的还会错吗？前者是 subset，后者是 complement；拿补集时从手里的当前序列剪，没权把早已剪去的东西捡回来。

![图4](images/04-partition.png)
图4｜当前序列[0,1,2,9,10,11]分成四个非空块；区间指当前序列的位置，不是编号取值范围。

![图5](images/05-complement.png)
图5｜只留[3,4,5]会PASS，而只删这块仍FAIL；两种问题得到不同答案。

只有目标 FAIL 能换掉手里的序列。靠只留一块成功，下一轮从两块开始；靠删去一块成功，下轮改为 max(2,n−1) 块。如果两边的尝试都没有结果，就把块数加倍，至多分到一项一块。这里顺序写死方便复跑，不宣称剪得最快。

## 5．真正的运行记录长什么样

看看第一次真剪掉了什么：不是一半，而是 [3,4,5]。只保留这三个没有用；去掉它们，2 和 9 都还在。程序实际接纳的长度是 12→9→6→5→2，最后手里只有 [2,9]；别把试过而被拒的候选也算成成功。

![图6](images/06-accepted.png)
图6｜程序真实接受的五个版本；图中只显示FAIL并被保留的版本，中间未成功候选没有被伪装成删减。

![图7](images/07-granularity.png)
图7｜主例32条候选记录的块数n变化，初始输入与空输入预查记0；记录包括缓存命中，不等于32次外部执行。

## 6．算法为什么敢停：一个很小、很准确的保证

一项一块时，删块就是单删。如果无论抽掉哪一张，都没能再出现已确认的 FAIL，就到了 1-minimal。这句英文很容易让人听重了：只保证当前那个样例的每次单删，没保证抽两张、三张也失效。

这句保证还得给「无法判断」留座位。删一项得到 UNRESOLVED，不能说删完的输入正确运行了；只能说这次没有确认同一个失败。手中的返回值却一直有目击证明，因为程序从来没拿 PASS 或 UNRESOLVED 当成新状态。

只有一项时，抽走它就什么都不剩。因此程序把空输入放在最前面试：空也 FAIL，就当场交空序列；空不 FAIL，后来剩一项也已试过唯一的单删。

![图8](images/08-certificate.png)
图8｜主例的单删证书：删2或删9均PASS；证书不是对所有更小子序列的穷举。

只要每次试验能返回、同一份输入的结果稳定，走法就不会原地绕圈。真正接纳时队伍严格变短，没接纳时块数严格变多，直到最细。若回调卡住，这是另一种问题，不会被分块的公式救出来。

## 7．最容易讲错的一句话：“已经最小了”

翻一张反例表，位置依序写 A、B、C、D。16 个子序列里，只给 AC 和 ABCD 盖 FAIL 章。于是「多留点东西也该继续错」立刻破产：AC 错，加 B 成 ABC 却通过，补 D 又错。

![图9](images/09-nonmonotone-table.png)
图9｜四位置例子的全部16个子序列真值表，允许直接核验，不隐藏任何失败子集。

从 ABCD 出发，先看 AB/CD，都不失败；再看单项，还是不失败；删任一单项得到的四份三项序列也全部通过。程序就停在 ABCD。要走到也会失败的 AC，得同时拿走 B 和 D，这不是它问过的问题。眼前这个解满足单删判据，却不是包含意义下极小，更别说全局最短。

![图10](images/10-local-not-global.png)
图10｜算法实际没有查询非连续组合AC；单删局部保证不能跨过一次需要同时删除两个位置的障碍。

再让 ABCDEF、ABC、F 三个才失败。这次一试左半 ABC 就接纳，F 从此出了搜索范围；最后留下三项。另一份失败见证 F 只占一项。试的先后不仅影响费多少功夫，还可能影响最后拿到谁。

![图11](images/11-order.png)
图11｜真实运行先接受ABC，再也无法找回已移除的F；全局另一个更小解仍然存在。

## 8．为什么保留语法结构有用，但不能偷偷改保证

有些条子得留下，是为了让输入有效。如果格式开头要求 0、结尾要求 5，少一张都只能贴 UNRESOLVED；格式齐了才查 2 和 3 是否同时存在。实际最后留下 [0,2,3,5]，做过 24 次真实判定。留下 0 和 5 不等于它们都是缺陷的原因。

![图12](images/12-unresolved.png)
图12｜格式边界0和5也留在失败样例中；单删可能得到UNRESOLVED，而不是PASS。

实际代码缩减可以把语句、语法树节点或请求步骤作为单位，以减少无效候选。但单位变了，“删一个”的含义也变了。按整行得到1-minimal，不保证按字符还是1-minimal；只允许删除，也不保证在常量替换、表达式简化等别的变换下不可再缩。本文没有实现语法树变换，只用显式编号说明保证依赖哪套操作。

## 9．缓存能省多少，省的是哪笔钱

记工时先分清两种数：32 条候选记录里，真的跑判定有 19 次，其余 13 次是找到旧答案。分两块时，左块的补集就是右块，难怪这两个问题有时问到同一份。

![图13](images/13-cache.png)
图13｜主例候选记录32、真实调用19、缓存命中13；程序记录并区分了这三项。

缓存键应当代表完整实验条件。本文输入是不可变整数元组，环境假定固定，因此只用元组作键；真实工程还可能需要程序版本、配置、随机种子和依赖状态。缓存不是让不稳定的程序变稳定，它只是记住第一次看见的答案。

图14把目标条件换成「首尾同时保留」。队伍是 4、8、16、32、64、128 项时，真的调用了 11、18、25、32、39、46 次。这个例子挺省，不能据此承诺别的删减也只花对数次。

![图14](images/14-cost.png)
图14｜双端点条件下六个真实运行的调用数，不是用理论公式填入的数据，也不是任何系统的耗时基准。

一般有限确定判定器下，这类策略可能需要二次量级的候选尝试，而不是始终对数次。对本文实现，可以按“每次成功至少删一个位置、两次成功之间的块数按几何增长”给出O(N²)次尝试的保守计数。每次构造元组、哈希和保存完整轨迹又可能花O(N)，所以本教学实现的额外元素操作与存储的保守上界是O(N³)，不能把调用次数当总时间或内存。若一次测试最坏成本T，粗略总时间为O(N²T+N³)，这里采用字典通常期望查找成本，按整数ID操作通常单位成本计，未展开大整数比特成本。最多128个位置是教学防护，不是速度承诺。

## 10．噪声、超时与预算：不要制造假证书

专门让一个判定器对同一输入先说 FAIL、再说 PASS、再说 FAIL。若把头一次记进缓存，程序此后连矛盾都看不见。这个演示只说明不一致足以破坏证明，不估计现实的故障概率。

![图15](images/15-flaky.png)
图15｜三次实际调用受控有状态判定器的输出序列，展示稳定性前提，不估计真实故障概率。

重复测试、多数票、置信界等可以用于噪声处理，但会引入另外的统计假设；本文不把它们包装成严格确定性的证明。超时一般应区分为UNRESOLVED；只有你的目标本来就是明确阈值和环境下的超时，才可能把它设计为FAIL，而且仍需处理抖动。

再把真正调用的预算定成 5 次。主例来不及成功缩短，返回的还是已确认 FAIL 的 12 项；标记 budget，不冒充 one_minimal。缓存命中不扣预算，这个上限也不是对某次回调下的超时。

![图16](images/16-budget-tests.png)
图16｜预算中止与最小性状态分开；作者还实际穷举729份三值表、16384份二值表并测500份随机表，未把有限测试称为一般证明。

作者让程序过了两组小规模的完整考卷。空输入固定 PASS，完整输入固定 FAIL，三项还有六个未定位置，三种结果给出 3⁶＝729 张表；四项用二值，得到 2¹⁴＝16384 张表。另有 500 张随机表，包含空输入就失败的情况。它们瞄准的是返回仍 FAIL、单删不 FAIL，以及缓存和预算的计数；实验量再大也不能代替对终止与单删的证明。

## 11．拿到小样例之后，才开始回答“为什么”

桌上终于只剩两张条。值得高兴的是，现在能把注意力放在它们怎样一起改变程序状态上。至于哪一步违背了计算约定、该在哪个回归测试里复现，还得另外追。这把剪刀帮你少读一些输入，没帮你写好那张缺陷报告。

## 附录一：完整可运行教学程序

保存为 delta_lab.py，运行 python delta_lab.py。输出两个示例的最终状态；trace保存在函数返回值中。

```python
"""Original finite-input ddmin teaching model; no external programs executed."""
PASS, FAIL, UNRESOLVED = 'PASS', 'FAIL', 'UNRESOLVED'


def reduce_input(items, test, max_calls=100000):
    """Deterministic oracle on ordered, distinct integer occurrence IDs.

    Result status 'one_minimal' is relative to this oracle and deletion units.
    'budget' retains a confirmed failing input but has no minimality guarantee.
    Oracle exceptions propagate. Cached outcomes assume stable environments.
    """
    if not isinstance(items, (tuple, list)) or len(items) > 128:
        raise ValueError('need a list/tuple of at most 128 occurrence IDs')
    if any(type(x) is not int for x in items) or len(set(items)) != len(items):
        raise ValueError('IDs must be distinct integers; values may repeat elsewhere')
    if type(max_calls) is not int or max_calls < 1 or not callable(test):
        raise ValueError('positive integer call budget and callable required')
    current = tuple(items)
    cache, trace = {}, []
    calls = 0

    def ask(candidate, phase, granularity):
        nonlocal calls
        hit = candidate in cache
        if not hit:
            if calls == max_calls:
                return None
            outcome = test(candidate)
            calls += 1
            if outcome not in (PASS, FAIL, UNRESOLVED):
                raise ValueError('oracle returned an invalid outcome')
            cache[candidate] = outcome
        outcome = cache[candidate]
        trace.append(dict(phase=phase, n=granularity, current=list(current),
                          candidate=list(candidate), outcome=outcome,
                          cached=hit, accepted=outcome == FAIL))
        return outcome

    def result(status):
        return dict(result=list(current), status=status, calls=calls,
                    trace=trace, cached_inputs=len(cache))

    if ask(current, 'initial', 0) != FAIL:
        raise ValueError('initial input must reproduce the target failure')
    empty = ask((), 'empty', 0)
    if empty is None:
        return result('budget')
    if empty == FAIL:
        current = ()
        return result('one_minimal')
    n = 2
    while len(current) >= 2:
        n = min(n, len(current))
        # Exactly n nonempty, balanced contiguous blocks, in original order.
        m = len(current)
        bounds = [(i*m//n, (i+1)*m//n) for i in range(n)]
        changed = False
        for phase in ('subset', 'complement'):
            for a, b in bounds:
                candidate = (current[a:b] if phase == 'subset'
                             else current[:a] + current[b:])
                outcome = ask(candidate, phase, n)
                if outcome is None:
                    return result('budget')
                if outcome == FAIL:
                    current = candidate
                    n = 2 if phase == 'subset' else max(2, n-1)
                    changed = True
                    break
            if changed:
                break
        if changed:
            continue
        if n == len(current):
            break
        n = min(2*n, len(current))
    return result('one_minimal')


def certificate(items, test):
    """Explicit checks, no claim of all-subset/global minimum."""
    x = tuple(items)
    return dict(outcome=test(x), single_deletions=[
        dict(removed=x[i], outcome=test(x[:i] + x[i+1:]))
        for i in range(len(x))])


def demo():
    # A target signature needs occurrence 2 before occurrence 9.
    pair = lambda x: FAIL if 2 in x and 9 in x else PASS
    a = reduce_input(list(range(12)), pair)
    # A deterministic nonmonotone table: AC and ABCD fail, all else pass.
    table = lambda x: FAIL if tuple(x) in ((0, 2), (0, 1, 2, 3)) else PASS
    b = reduce_input([0, 1, 2, 3], table)
    return a, b


if __name__ == '__main__':
    import json
    for run in demo():
        print(json.dumps({k: v for k, v in run.items() if k != 'trace'}))
```

## 附录二：完整有限实验与作者自测

在同目录建 checks 文件夹，将下列代码保存为 checks/experiments.py，运行 python checks/experiments.py。它仅运行自写有限判定器，将实验记录写到该目录下 experiments.json；不会调用外部程序。这里的有限测试不是完整一般性证明，也不是独立审查结论。

```python
from pathlib import Path
import sys,json,itertools,random
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from delta_lab import *
p=Path(__file__).resolve().parents[1]
def all_subsets(n):
 return [tuple(i for i in range(n) if mask>>i&1) for mask in range(1<<n)]
def checked(n, values):
 ss=all_subsets(n); tab=dict(zip(ss,values)); run=reduce_input(list(range(n)),tab.__getitem__)
 out=tuple(run['result']);assert tab[out]==FAIL and run['status']=='one_minimal'
 assert all(tab[out[:i]+out[i+1:]]!=FAIL for i in range(len(out)))
 assert run['calls']==len({tuple(t['candidate']) for t in run['trace']})
 assert run['calls']<=len(ss)
 for t in run['trace']:
  assert t['outcome']==tab[tuple(t['candidate'])]
 return run
count=0
for values in itertools.product((PASS,FAIL,UNRESOLVED),repeat=6):
 checked(3,(PASS,)+values+(FAIL,));count+=1
for values in itertools.product((PASS,FAIL),repeat=14):
 checked(4,(PASS,)+values+(FAIL,));count+=1
rng=random.Random(28023)
for i in range(500):
 n=rng.randrange(1,9);vals=[rng.choice([PASS,FAIL,UNRESOLVED]) for _ in range(1<<n)];vals[-1]=FAIL
 checked(n,vals);count+=1
pair=lambda x:FAIL if 2 in x and 9 in x else PASS
main=reduce_input(list(range(12)),pair)
nonmono=lambda x:FAIL if tuple(x) in ((0,2),(0,1,2,3)) else PASS
trap=reduce_input(list(range(4)),nonmono)
syntax=lambda x:UNRESOLVED if not {0,5}.issubset(x) else (FAIL if 2 in x and 3 in x else PASS)
syn=reduce_input(list(range(6)),syntax)
order=lambda x:FAIL if tuple(x) in ((0,1,2,3,4,5),(0,1,2),(5,)) else PASS
order_run=reduce_input(list(range(6)),order)
budget=reduce_input(list(range(12)),pair,5)
assert budget['status']=='budget' and pair(tuple(budget['result']))==FAIL
assert reduce_input([],lambda _:FAIL)['result']==[]
assert reduce_input([0],lambda x:FAIL if x else UNRESOLVED)['result']==[0]
invalid=0
for args in [((),lambda _:PASS,100),([1,1],pair,100),([True],pair,100),('ab',pair,100),([0],pair,True),([0],pair,0),([0],lambda _:None,100),(list(range(129)),pair,100),([0],None,100)]:
 try:reduce_input(*args)
 except ValueError:invalid+=1
 else:raise AssertionError(args)
assert invalid==9
sizes=[]
for n in [4,8,16,32,64,128]:
 req={0,n-1};f=lambda x: FAIL if req.issubset(x) else PASS;r=reduce_input(list(range(n)),f);sizes.append(dict(n=n,calls=r['calls'],attempts=len(r['trace']),result=r['result']))
noisy_calls=[FAIL,PASS,FAIL]
noise_iter=iter(noisy_calls)
noisy=lambda same: next(noise_iter)
noise_observed=[noisy((2,9)) for _ in range(3)]
result=dict(noise_observed=noise_observed,tables=count,ternary3=729,binary4=16384,random=500,invalid=invalid,main=main,trap=trap,syntax=syn,order=order_run,budget=budget,sizes=sizes,trap_table=[dict(ids=list(x),outcome=nonmono(x)) for x in all_subsets(4)],certificate=certificate(main['result'],pair))
(p/'checks/experiments.json').write_text(json.dumps(result,indent=2));print({k:result[k] for k in ['tables','invalid','sizes']});print('main',main['result'],main['calls'],'trap',trap['result'],trap['calls'],'syntax',syn['result'],syn['calls'],'order',order_run['result'])
```

---

## 缩小失败样例，不等于找到了唯一根因

如果从头再来，先订哪种错误算复现，再试只留一块和只删一块。都不够就分细些，别因为输入语法坏了就宣布已经重现原故障。

12 项的例子留下 [2,9]：19 次实际判定，13 次记账免跑。这两个号码是输入位置，不是程序错误行。

回头看只让 AC 和 ABCD 失败的表，马上能分辨「一张抽不掉」和「再也没更小的」：想再短必须同时扔掉 B、D。单删保证覆盖的恰好是前一个问题。

换了输入单位、故障签名、环境或允许的变换，就要重说保证。预算用尽停下、判定无法重复，也别写成已经证明最小。

十六幅图和标准库例子能核对这些结论；它们没运行外部程序，也没有用现实崩溃当实验。


## 可运行范围

文中完整标准库代码是本文重新编写的有限教学实现，不是下载或执行外站程序。输入为最多128个互不重复的整数出现ID；映射回真实内容由调用者负责。回调接收不可变元组，返回三个规定字符串之一，必须可重复且不改变环境。初始输入不是FAIL会拒绝；回调自身异常向上传播，避免把测试脚本写坏误判为目标故障。certificate只是对给定可信输入进行显式单删检查，不负责验证任意恶意对象。


## 来源与素材权利

参见[来源、素材权利与 AI 辅助说明](sources.md)。
