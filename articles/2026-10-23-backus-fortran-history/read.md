# 写得像公式，还要跑得像手写：Backus 团队面对的那道难题

公式只改了一项，机器上的程序却得重新算地址、排临时量，还得检查跳转是不是跨过了新加的指令。要是改的是一页公式，这些零碎工作就足以让人不愿再试第二个方案。有人提议：以后公式照常写，地址和跳转让程序替你安排。

愿不愿意用，不能光看示范稿有多短。机器每次算得慢一点，一次可以忍，算上千次就是另一回事。真要把手写的程序换掉，至少得回答两句：我的公式你能读对吗？生成的程序，值不值得我交给占用时间昂贵的机器？

这就是早期 Fortran 团队最值得细看的地方。与其列一串语言大事记，不如把他们碰上的麻烦缩成几道能验证的小题：同一个数为什么算了三次，表格下一个格子的地址是否真的要重新乘，哪个值留在最快的位置更划算。

## 1. 先把人和日期放回画面

IBM 的历史介绍把1957年作为 Fortran 的商用推出年份，并指出这是一支团队的工作。[IBM：Fortran](https://www.ibm.com/history/fortran)

Backus 后来回忆：1953年末提出项目，确切日期并不确定；1957年4月开始分发系统。不能把提议、开发和交付压成一个“发明日”。下面时间线是事实的原创整理，不是当年海报。[Backus，1981正式收录版，pp.27、36、40](https://softwarepreservation.computerhistory.org/FORTRAN/paper/p25-backus.pdf)


![图1](images/01-timeline.png)

图1｜四个时间锚点，不把1953年的提议、1954年的开发和1957年的分发混作同一件事。

不必先判它是不是“第一种高级语言”。“高级”怎样定义，和当时的人肯不肯拿它做工程，并不是一个问题。能把公式写出来只是第一步，决定人们会不会继续用的，是翻译出来的那长串指令。

## 2. 编译快，与编译出来的程序快，是两回事

桌上摆两块钟：一块从送进公式开始计，等机器把指令排完就停；另一块等指令开始跑才动。前一块慢，后一块未必慢。想知道合不合算，得先弄清楚该让第二块钟走几遍。

1957年团队论文给出一项个案：47条源语句，经6分钟编译生成约1000条指令；原稿有错误，使用者定位后修改并重编译。作者自己提醒，挑选的单个案例并不能很好代表整体价值。这不是“47条=1000条”的普遍换算率，也不是“自动编程消灭了错误”的证据。[团队论文，1957，p.188](https://archive.computerhistory.org/resources/text/Fortran/102663113.05.01.acc.pdf)


![图2](images/02-clocks.png)

图2｜假设B翻译贵30单位、每次运行便宜3单位；比较总成本前必须先问会运行几次。

试拿图 2 的假数字拨一拨钟：A 排指令用 5，跑一遍用 10；B 排指令用 35，跑一遍用 7。若只坐在编译按钮前等结果，谁都觉得 A 好。但那多花的 30，可能是为了往后每一遍少等 3。这里的单位不是秒，我们没在 IBM 704 上测这个例子。

实际上还有一块不在图里的表：人核对公式、排错、改需求花的时间。公式写得顺手和机器指令少做无用功，分别在给不同的人省麻烦。第一次试运行往往先感到前一种好处，反复跑同一组工作才容易看清后一种。

## 3. 团队不是“主角加几名助手”

Backus 的一手回忆把职责写得很具体：Sheridan处理表达式；Nelson与Ziller负责循环及下标；Haibt处理第4段的流程和频率分析；Best负责第5段的索引寄存器分配。后续调试还有Goldberg、Sayre等人的参与。图3仅选几条技术线，不是完整名单。[Backus，pp.34–36](https://softwarepreservation.computerhistory.org/FORTRAN/paper/p25-backus.pdf)


![图3](images/03-team.png)

图3｜图只摘四类职责，不声称穷尽全部成员；这些阶段是协作接口，不是英雄排行榜。

这些名字连起来是一条交接线。负责表达式的人排完了计算，后面的人还得知道临时值什么时候用；负责循环的人看出了访问次序，又得让安排寄存器的人看得懂。读源程序一遍，不意味着后续都只扫一眼；它们还会在前一阶段交下来的表示上反复分析。

下面借这张分工表，把难处一件件拿到桌上。四个演示都是现代自写的小模型：它们能让我们数清楚省了什么、证明何时能省，并不是把原来的 Fortran 编译器重新跑了一遍。

## 4. 第一个实验：别把同一件事算三次

如果 a=2、b=3，式子 `(a+b)*(a+b)+(a+b)` 读一遍就知道结果是 30。照原式搬成动作却不那么省：先算左边的 5，再算右边的 5，乘完以后为了尾项还得算出第三个 5。不算临时读写，机器做了四次加法和一次乘法。

干脆第一遍算出 5 就记在 t 上，下面只做 `t*t+t`。相同的值还在同一个位置，不必问三次。现在只剩算 t 和最后相加这两次加法，乘法还是一下。


![图4](images/04-expression.png)

图4｜独立教学表达式：给重复的 a+b 起临时名字t。箭头表示值依赖，不是1957机器指令。

不过给相同的字取同一个临时名以前，要先问几处算出来的值是否仍然相同。比如第二处之前有人改了 a，或者括号里不是加法而是一次会改变外部状态的函数调用，看起来再像也不能合并。这个办法省的是重复工作，不是重复出现的字符。

我们的 `expression` 只拿两个整数做这串运算，中间不赋值、不调用有副作用的操作，也不从外界读新数据。Python 整数在这里没有固定字宽溢出，所以可以直接用代数保证结果；有固定字宽时，还得核对溢出、异常和运算规则。


![图5](images/05-ops.png)

图5｜真实模型计数：加法4→2，乘法都为1；未计临时存取，因此不是总耗时结论。

图上的 4→2 只少数了两次加法。值交给 t 以后的存、取还没计价，不管刻度多整齐，都不能从这张图上读出运行快了多少。能看出的只是一件事：这个地方值得试着优化。

这与1957论文展示的想法有历史联系：其算式例子明确讨论避免重复求值以及用乘法处理平方。但本文用的是另一个自写表达式，不复制原页公式图，也不声称实现了 Sheridan 的完整翻译器。[团队论文，p.189](https://archive.computerhistory.org/resources/text/Fortran/102663113.05.01.acc.pdf)

## 5. 第二个实验：数组不是凭名字就能找到

换到下一个工作台。人读 `A[i,j]` 认的是表格的第几行、第几列，机器要的是从哪一个字开始取。这次自行定一张三行四列的表，列挨着列排，每元素一字，从地址 100 起，行列下标都从零数。

摆的时候先把第 0 列三项放好，再轮到第 1 列。去第 j 列先跨 j 组，每组三个字，到了列首再跨 i 格，所以是 `100 + j*3 + i`。图里 12 个地址都已经填好，所依据的是这张表的摆法，不是哪一种现代语言默认如此。


![图6](images/06-layout.png)

图6｜3行4列、列优先、每元素1字，首地址100：地址=100+3j+i；不是IBM原机内存截图。

按 j 外、i 内的顺序走，第一列走完就落到第二列开头，地址连续是 100、101、102，一直到 111。一开始算好 100，此后把地址往前拨一格就到了。指令原来每次都得算一次的乘法，这才找到可以省的理由。

这类思路把“每次重新组合公式”变成“沿着已有结果前进一步”。在二维场景里，编译器仍要知道循环边界、下标怎样改变以及有没有别的语句破坏这种规律。历史回忆提到的下标优化问题，正是这种从规则变化中省去地址计算的方向，而非简单删除乘号。[Backus，p.34](https://softwarepreservation.computerhistory.org/FORTRAN/paper/p25-backus.pdf)


![图7](images/07-recurrence.png)

图7｜实际生成的12个地址完全重合。每次p+=1成立，是因为这里严格按列内逐行的顺序访问。

用 `addresses` 把公式直算与指针递增分别跑一遍，再逐格核对。到最后一次取值以后，教学代码仍然执行了 `p += 1`，虽然递出来的地址再没用。本例要展示的是取过的地址逐个一致，没说我们连最后一条空动作都已经裁掉。

试着故意走错队：顺序换成 0、2、1、3，对应地址应该是 100、102、101、103。如果还以为往前拨一格就够，刚到第二步就从 101 取了别人家的数据。


![图8](images/08-wrong-stride.png)

图8｜真实反例：第二次应访问102，却被天真的递增改成101；优化首先需要证明访问规律。

这下性能账已经不值得算了，得先把地址算对。能证明访问按这个规律走才换用递增；证明不了，留着通用算式或先检查条件。前面那个例子的加一不是窍门，规律成立才是窍门。

## 6. 第三个实验：同一行源代码，不一定同样“热”

假如只能挤出时间省一条指令，它放在初始化还是循环里，差别可能是一次和一万次。图 9 只安排十轮：进来一次，真正干活十次，最后从出口出去一次。判断框呢？试着从第一轮往后数，它经过的是十一次。


![图9](images/09-blocks.png)

图9｜本文自设10轮循环的精确计数，用来解释频率信息；并非Haibt历史Monte Carlo实现的复刻。

第十次干完，又得回到判断框，确认已无活可做才出去。只在代码上看一眼只能知道这四种动作各写了一处，沿流程数过才知道把成本花在什么地方。

历史Haibt阶段使用流程与频率信息；本图是我们自己选择确定10轮得到的精确计数，既不是历史输入，也没有假装复原其统计模拟器。更不意味着“从图上知道执行频率，就能改变程序要算的结果”。频率用来选择安排方式，语义仍必须保留。

## 7. 第四个实验：桌上只有三个空位

接下来在桌上画三个空位，能随手拿的只读数据最多三份。起初一份都没有，读回来每次都同价，已经在手边的就直接用；不讨论写回、别名、调用以及别的机器限制。这就足以看清楚“让谁先走”的问题。

照 `A B C A B D A B C D` 拿数据。A、B、C 在前三步依次占满了空位，第 4、5 步又用到 A、B，倒不用再搬。第 6 步要 D，桌上却没有位置了。

把后半截摊开看，下两步是 A、B，再下一步才到 C。先送走 C，可以先把最急的两次请求接住。这就是 MIN 用的筹码：它提前知道完整的未来序列，淘汰要等最久才再用的一份；以后永远不用就是最远。碰上并列时按名字定，只为让轨迹能复现。


![图10](images/10-registers.png)

图10｜只读等价缓存模型，3槽，MIN看完整未来序列；驻留值按名字排序展示，并非真实寄存器编号。

现实不会总给分配器一条已知而固定的未来，也不只有等价的只读槽位。值会被写，有些指令只能用特定位置，分支还会改变后面的经历。这是把那些因素先从桌上扫开之后，留下的一道可以穷举的小题，不是复现 Best 的分配器。

另外写一个不懂 MIN 的裁判 `minimum_loads`：每到必须驱逐的时候，把能挪走的几份都试一遍，向后算到末尾，最终挑装入次数最少那条。再拿 `cache_trace` 的逐步记录来比，短输入上就能查到错一格的下标和忘记清空初始状态这类问题。


![图11](images/11-loads.png)

图11｜对固定序列ABCABDABCD实际模拟。只比较读取次数；没有写回、别名、控制流或调用约束。

图11另放LRU作对照：它记过去谁最久没用，并不认识未来。它不是本文建议用来替代历史寄存器分配的算法。即使某条输入上两条线重合，也只说明这条输入的读入次数相同；本图不推出所有输入上的等价或硬件速度。

## 8. 回到第一本账：多花时间分析值得吗？

把两块钟拿回来。编译一次花 C，之后跑 R 次，每次花 E，就先记 `C + R*E`。这本账没记启动、读写和人的工时，只想算清楚前面多等一会儿，以后要跑几回才能挣回来。

图 2 中想让 B 获胜，必须有 `35+7R < 5+10R`。前期多付的 30，小于每次省 3 攒到的总数才行：`30 < 3R`。第十次才刚回本，第十一次开始才占优。何况如果改公式后总要重编，前面那笔不能只付一次就忘了。


![图12](images/12-amortize.png)

图12｜第10次两方案同为105单位；R>10时B才严格更省。参数全为教学假设。

如果有人说编译等得久、跑起来倒快，不必急着问他哪一句说错了。要比较两种工作方式，应把这段程序会跑多少遍、占多少内存、错了好不好找放到同一张单上。摘一个“快”字下来，反而最可能看不见人到底省了什么。

## 9. “结果相同”比想象中挑剔

还有一道关卡比计时更早：原来怎么算，换了以后还一样吗？前面整数例子可以靠代数。在现代 Python 常见的 binary64 下，试 a=10¹⁶、b=−10¹⁶、c=1。先把一正一负抵消，再加 c，得 1.0；若先把 1 加给 b，在 10¹⁶ 这个量级，相邻的可表示数相隔 2，那个 1 正好落在两个数之间；按舍入规则仍得到 −10¹⁶，和 a 抵消后只剩 0.0。


![图13](images/13-rounding.png)

图13｜代码实际执行的binary64反例；它说明重关联要看语义，不是IBM 704数值格式实验。

这不是说所有浮点优化都非法，而是具体变换要看语言允许的行为、编译选项和数值需求。本文不宣称1957年的机器使用IEEE binary64，也不用这个现代反例去倒推早期团队“做错了”。它只是提醒今天读代码的我们：括号可能携带数值意义。

下一处反例甚至不用浮点精度。循环里每轮都求 `1 / denominator`，分母在循环体里一动不动。有人看见这个，就想提前算好，把商带进循环。

先挑 n=0、denominator=0 看看。原版连循环门都没进去，根本没有执行除法；改版站在门外已经除以了零。此时要保留的不是一个数，而是这条路径原本不会抛异常。


![图14](images/14-zero-trip.png)

图14｜真实反例比较执行是否触发异常；本例Python range(0)语义，不是1957 DO零次规则。

本文明确使用Python `range(0)`的零次语义，不把它当成早期Fortran DO循环的规范说明。对现代编译器而言，安全外提可能依靠证明表达式不抛异常，或把适用条件保留下来。仅仅发现“不变量”不够。

## 10. 能复跑的实验，以及诚实的边界

附后的脚本不需要第三方包。整数表达式比较覆盖a、b各从−50到50；地址比较覆盖0到12行列和三个基址，含空数组；缓存比较覆盖三种名字组成、长度0到7的全部序列及容量1、2、3。


![图15](images/15-tests.png)

图15｜实际自测：10201个整数输入对、507组地址形状/基址、9840组短序列/容量；有限测试不是无限输入证明。

这些是作者已经运行过的自测，不冒称独立评审结论。10201是101×101；507是13×13×3；9840是3×(1+3+…+3⁷)。空序列与容量比名字数多的情况，也在范围里。缓存穷举状态法只适合小输入，不能因为这里跑得快就拿去处理真实大程序。

代码可以作为练习：把输入字母扩为4种；找一条MIN与LRU不同的最短序列；加入写回成本后，原本“只看下一次使用”的答案是否仍最佳？最后一问改变了模型，不应沿用旧结论当证明。

回头再看那页公式：它终于不用作者自己把每个地址和跳转写出来，却没有把那些工作凭空消掉。团队得让公式、下标、循环、频率和有限的存放位置彼此交接，还要确信少做一步没把答案改掉。相较于争“第一”究竟该颁给谁，这才解释了早期 Fortran 为什么值得人们试用。


![图16](images/16-boundaries.png)

图16｜把历史事实、本文实验和不能推出的结论分开；读者可沿完整代码继续试错。

## 完整实验代码

保存下面内容为 `optimizer_lab.py`，用 Python 3 运行 `python optimizer_lab.py`。打印三组比较计数与两个反例验证。没有下载数据、网络访问或执行外来代码。

```python
"""Original teaching models; NOT a FORTRAN compiler or IBM 704 emulator."""
from functools import lru_cache
from itertools import product

def expression(a, b, reuse=False):
    # Exact integer semantics. Count only additions and multiplications below.
    if type(a) is not int or type(b) is not int or type(reuse) is not bool:
        raise ValueError("integer a/b and boolean reuse required")
    if reuse:
        t = a + b
        return t * t + t, {'add': 2, 'mul': 1}
    return (a + b) * (a + b) + (a + b), {'add': 4, 'mul': 1}

def addresses(rows, cols, base=100):
    if any(type(v) is not int for v in (rows, cols, base)) or rows < 0 or cols < 0:
        raise ValueError('integer dimensions >= 0 and integer base required')
    # Zero-based, column-major, one word per element. No arithmetic overflow.
    direct = [base + j * rows + i for j in range(cols) for i in range(rows)]
    recurrent = []
    p = base
    for _j in range(cols):
        for _i in range(rows):
            recurrent.append(p)
            p += 1
    return direct, recurrent

def cache_trace(sequence, capacity, policy='min'):
    """Read-only values, equal load cost, initially empty; not full reg allocation."""
    if type(capacity) is not int or capacity < 1 or policy not in ('min', 'lru'):
        raise ValueError('positive integer capacity and min/lru required')
    seq = tuple(sequence)
    if any(type(x) is not str for x in seq):
        raise ValueError('values are string names')
    resident = []
    last = {}
    trace = []
    for i, x in enumerate(seq):
        miss = x not in resident
        evicted = None
        if miss:
            if len(resident) == capacity:
                if policy == 'min':
                    def next_use(y):
                        return next((j for j in range(i + 1, len(seq)) if seq[j] == y), len(seq))
                    evicted = max(resident, key=lambda y: (next_use(y), y))
                else:
                    evicted = min(resident, key=lambda y: (last[y], y))
                resident.remove(evicted)
            resident.append(x)
        last[x] = i
        trace.append(dict(step=i + 1, value=x, miss=miss, evicted=evicted,
                          resident=sorted(resident)))
    return trace

def minimum_loads(sequence, capacity):
    """Exhaustive future-state oracle, small sequences only."""
    seq = tuple(sequence)
    if type(capacity) is not int or capacity < 1:
        raise ValueError('positive integer capacity required')
    if any(type(x) is not str for x in seq):
        raise ValueError("values are string names")
    @lru_cache(None)
    def solve(i, state):
        if i == len(seq):
            return 0
        x = seq[i]
        if x in state:
            return solve(i + 1, state)
        if len(state) < capacity:
            return 1 + solve(i + 1, tuple(sorted(state + (x,))))
        return 1 + min(solve(i + 1, tuple(sorted(tuple(y for y in state if y != old) + (x,))))
                       for old in state)
    return solve(0, ())

def safe_loop(n, denominator):
    # The division is conditional on there actually being an iteration.
    total = 0
    for _ in range(n):
        total += 1 / denominator
    return total

def unsafe_hoist(n, denominator):
    t = 1 / denominator
    return sum(t for _ in range(n))

def tests():
    expression_cases = 0
    for a in range(-50, 51):
        for b in range(-50, 51):
            x, _ = expression(a, b)
            y, _ = expression(a, b, True)
            assert x == y == (a+b)**2 + a+b
            expression_cases += 1
    address_cases = 0
    for r, c in product(range(13), repeat=2):
        for base in (-100, 0, 100):
            a, b = addresses(r, c, base)
            assert a == b == list(range(base, base+r*c))
            address_cases += 1
    cache_cases = 0
    for n in range(8):
        for seq in product('ABC', repeat=n):
            for cap in (1, 2, 3):
                trace = cache_trace(seq, cap)
                assert sum(t['miss'] for t in trace) == minimum_loads(seq, cap)
                assert all(len(t['resident']) <= cap and t['value'] in t['resident'] for t in trace)
                cache_cases += 1
    assert safe_loop(0, 0) == 0
    try:
        unsafe_hoist(0, 0)
    except ZeroDivisionError:
        pass
    else:
        raise AssertionError('unsafe hoist did not trap')
    assert (1e16 + -1e16) + 1.0 != 1e16 + (-1e16 + 1.0)
    return dict(expression_cases=expression_cases, address_cases=address_cases,
                cache_cases=cache_cases, zero_trip_counterexample=True,
                float_reassociation_counterexample=True)

if __name__ == '__main__':
    import json
    print(json.dumps(tests(), indent=2))
```


---

## 短导读｜让公式变成代码，还得让代码值得跑

Backus与Fortran团队面对的不只是“机器能读懂公式吗”，还有“自动生成的程序会不会浪费昂贵的运行时间”。编译时多做分析、运行时少做重复工作，是两本不同的账。

本文用16张图和完整Python实验，拆开四件事：重复子表达式为什么能复用，二维数组地址什么时候可以递增，执行频率为何重要，以及有限槽位怎样选择暂存值。随后故意破坏条件：改变访问顺序、重排浮点加法、把除法提到零次循环之外。三个反例都真的运行或按明确地址序列计算，不是口头说“优化有风险”。

历史上是团队协作，不是单人魔法；本文代码是简化教学模型，不是原编译器复原，也不是IBM 704性能测试。长文附一手来源和完整代码，适合愿意自己改一个输入、看结论怎样失效的读者。

---

[来源、材料权利与编写说明](sources.md)
