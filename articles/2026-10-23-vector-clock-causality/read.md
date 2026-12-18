# B 转发过消息，C 就一定见过 A 的那次修改吗？
A 改了配置，B 才是负责给 C 派活的机器。事后翻日志，A 的编号较早，C 的编号较晚。只看编号，能不能断定修改有路传到 C？这篇不再问怎么给日志排顺序，而是问这个顺序究竟能证明什么。

## 三台机器，各自记自己的先后
把三台机器写成 A、B、C。每台机里的计算、发信、收信分别算事件。图里 e1 到 e10 是模拟器挑的一种合法执行顺序，不是大家共用的表。在同一台机上，可以从前一件走到后一件；隔着机器，只能从发送走到对应的接收。能沿这两种边走通的，就记作 a→b（happens-before）。

![图1](images/01-trace.png)

图1｜三条本地顺序与三条消息边构成主实验；横向位置只服务排版，不是秒数。

## 一封没直接收到的信
A 在 e1 改了配置，又在 e3 发 x 给 B，B 在 e5 收到，e6 又发 y 给 C，C 在 e8 收到。沿箭头就能走出 e1→e3→e5→e6→e8。要说配置一定被用上，还缺一份证据：B 完全可能收到 x，却没读它。我们追踪的是信息可以走哪条路，不查业务字节究竟有没有参与计算。若共享文件或另一个通道根本没画进来，就更不能把这张图当系统全貌。

![图2](images/02-path.png)

图2｜A的发送事件e3沿B再到C，存在经 B 到 C 的传递因果路径。

## 编号较小，也可能根本没有路
每台机先记一个 L，从零起步。遇事件加一；收信则先取自己和信中编号的较大值，再加一。沿着箭头走时，编号一定越来越大。但 C 的第一件事 e4 得到 1，A 的第二件事 e3 得到 2，两个事件却互相走不到。在这层意义上它们并发，哪怕模拟器实际上一次只做一件事。编号大小没有给图补出一条箭头。

![图3](images/03-scalar.png)

图3｜主实验中e4与e3无因果路径，标量大小不是充分证据。

## 不只报总数，要说是谁走到第几步
用三格代替一格，顺序固定为 A、B、C。起步全是零；A 遇事件只动自己的第一格，其他机器同理。B 若记下 (2,3,0)，意思是从它的事件往回追，能找到 A 的前两件和 B 的前三件（包括当前事件自身），但找不到 C 的任何事件。A 现在也许早做完第五件；这份账并不声称知道远处的最新进度。为什么可以不列出事件清单？同机有顺序，能追到 A 的第二件，第一件也一定找得到。

![图4](images/04-prefix.png)

图4｜e6的向量(2,3,0)不是全局最新状态，而是它的因果过去加自身。

## B 收信以后，两份账并排抄
发信时先将自己的格加一，再把这份向量复制进消息。B 原有 (0,1,0)，信上写着 (2,0,0)，逐格取大得到 (2,1,0)；收信本身又是 B 的一件事，所以最终写 (2,2,0)。整份替换会抹掉 B 已有的一步，每格都加一则会让 A、C 凭空多做事。这里定的是先合并再加一。在标准模型里，来信不可能知道接收者还没完成的事件，所以先给自己加一再合并也会得同一个结果；随手塞进外部数组就不享有这个前提。

![图5](images/05-merge.png)

图5｜e5接收先合并得到(2,1,0)，再把B分量加一得到(2,2,0)。

## 查查 A 新做的一件事有没有赶上
到 e6，B 发出的不是“我发了一封信”的孤立编号，而是 (2,3,0)。C 已有 (0,0,1)，把信记入 e8 就是 (2,3,2)。此时回头看 A 的 e7：(3,0,0)。C 的第一格还停在 2，A 的后两格却还都是 0，两件事并发。等 C 在 e9 发 z，快照已是 (2,3,3)。A 将它和 (3,0,0) 合并，再加自己的收信，e10 才写成 (4,3,3)。

![图6](images/06-ledger.png)

图6｜主实验完整输出：每个事件向量均唯一，接收包含消息知识并记录自身。

## 不能要求每格都小
比较向量时，u≤v 是每格都不比 v 大，u<v 则还须至少有一格更小。所以 (2,0,0)<(2,2,0)，第一格打平也没关系。至于 e7 和 e8，拿第一格说话，e7 大；拿其他格说话，e8 大，谁也没包住谁。合法模型里的不同事件知道的前缀不会完全一样；若函数输入恰好两个相同数组，只能说相等，不应硬判某个严格先后或当作不同并发事件。程序的 before 吃的是同维的合法整数向量。

![图7](images/07-compare.png)

图7｜相等不是严格先于；跨分量一大一小才给出不可比较反例。

## 为什么能从账本走回箭头
关键是每格都记着本进程在该事件的因果过去加自身中达到的最大本地序号，没有就是零。本地新增事件就延长自己的前缀，收信则并入来信已有的前缀；逐格取大恰好完成这个合并，于是这条解释能逐事件保持。若 a→b，b 既包含 a 的知识，又为路径末尾至少新增一件事，因此 V(a)<V(b)。反过来，把 a 当作进程 i 的第 k 件事。V(a)<V(b) 让 b 的第 i 格至少为 k，于是按刚才的解释，b 的因果过去加自身一定包含 a；严格小于排除了自身。附录另用本地边和消息边做 Floyd 式传递闭包，用它来验这份账，而不是拿向量自己给自己判分。

![图8](images/08-closure.png)

图8｜由本地边和消息边计算传递闭包；100个有序对与向量严格偏序完全一致。

## 没有箭头，不能顺着传下去
e1=(1,0,0)，e2=(0,1,0)，e3=(2,0,0)。e2 和另外两个各自并发，e1 却确实先于 e3。“能走到”可以把两段路接起来，“走不到”却不行。也别看到并发就判错：读操作并发，或两项写入压根不碰同一对象，可能一点问题没有。

![图9](images/09-nontransitive.png)

图9｜两个并发判断不能拼成第三个；并发不是等价关系。

## 先寄的信晚到，不必倒改历史
换两台机。A 先寄 m1=(1,0)，再寄 m2=(2,0)。B 反过来收到，账从 (2,1) 变成 (2,2)：老信不能抹去已经知道的两次 A 事件，但拆开老信确是 B 的新一步。模型允许乱序，不允许收不存在或寄给别人的信，也不让同一标识接收两次。没收到的信可以留在途中；向量并不负责让它最终抵达。真要把重传算作新接收，须另说清身份和去重规则。

![图10](images/10-reorder.png)

图10｜先收到m2已获A前两个事件，迟来的m1仍是一个新的B接收事件。

## 两条线画得更远，不代表等得更久
把绘图间隔拉长，谁发给谁、同机顺序均不变，一格向量都不用改。查任务有没有在 200 毫秒内响应，还得用有测量误差的物理时钟；查接收能否追到某次发送，要画的是事件关系。这套图不是服务压测记录。

![图11](images/11-layout.png)

图11｜主实验只改变横坐标，消息端点和本地顺序未变；不据此推断耗时。

## B 收了信，但埋点没说
A 写 (1,0) 发出消息。B 确实收到了，埋点却用本地事件写成 (0,1)；于是程序会判并发。若把接收如实记下，B 会写 (1,1)。这不是比较函数能补救的。测系统前先说清你记的是到网卡、应用接手还是处理完成，线程移交与共享存储算不算边。漏画的边不会被时钟算出来。

![图12](images/12-missing.png)

图12｜若A发送(1,0)，B只记录一个本地事件而漏记接收，就丢掉因果；模型需要完整捕获相关通信。

## 三格很好抄，几百格呢？
每个进程拿 n 个整数，n 个进程合计 O(n²)；一条消息带 n 个计数，合并或比较也逐格做 O(n) 次操作。最多 M 个事件时，每个计数还可能长到 O(log(M+1)) 位。教学程序把 m 件事的向量都复制进日志，加上途中消息，开销可达 O(mn)；初始化计入后时空都是 O(n²+mn)，另算字典查找。独立验算的闭包占 O(m²)、做 O(m³) 步，全事件对的向量比较另花 O(m²n)。这些不是上生产时向量本身必做的活，也没有拆算大整数与标识符成本。稀疏表示有时能省，不代表任意通信格局都能压成常数。

![图13](images/13-cost.png)

图13｜稠密向量的传输与合并工作随n线性增长；128只是结构示意，不是本程序允许的n上限。

## A 重启了，还能用老 A 的第一格吗？
程序从头到尾固定身份 0…n−1。若重启清零却复用旧身份，两次“A 的第一件”就写在同一个位置。真实协议须安排世代、持久化和旧消息收尾；动态改成员也不只是添一格。Python 整数不自动回绕，资源仍有限；固定宽度则得防溢出。这个模型的消息只由自己的发送产生，不测试伪造的外部时钟。版本向量长得近似，可能只数各副本更新，而不数这里每次收发和本地事件；别拿这份计数直接当数据库合并规约。

![图14](images/14-restart.png)

图14｜固定身份和不回绕计数是前提；新世代标识、映射迁移与回收需要另外设计。

## 让账本跟另一份判卷对答案
把附录存为 vector_lab.py，标准库即可运行。除了十事件账本，还穷举六事件模板的 6! 排列并留下 15 种合法调度，另用固定种子生成 400 条 30 事件轨迹（含 1 至 6 个进程、在途和乱序）。与传递闭包对照，360640 个有序事件对一致。另试了 11 类非法输入，包括无信可收、收错人和重复标识。simulate 收四字段元组或列表，重新建一份局部状态，模型中的格式和协议错误抛 ValueError；调用者迭代器异常、自定义对象和资源耗尽不在承诺里。n 限 1 至 32 是实验接口，before 和 closure 不是外部数据解析器。有限程序测试和上面的归纳是两种证据，别互相冒领。

![图15](images/15-tests.png)

图15｜400个随机轨迹、15个穷尽调度和主例共360640有序对通过，另11种非法输入被拒绝。

## 回到那份配置
先确认两份向量按相同成员和规则记录。逐格比较后，若一方完全包含另一方且至少多一格，才有严格先后；互有大小就是两件不可比较的事件。就算有路，也不代表后来那份更对。现在可以回去问 C：你收到的那封派活消息，有没有把 A 那一步带进自己的过去？这比挑个较大的编号靠谱，也仍给业务判断留下了位置。

![图16](images/16-limits.png)

图16｜事件时钟不提供冲突解决、可靠传输或成员管理；版本向量通常计更新而非本文所有事件。

## 短读版
先用箭头描述单机顺序和真实收发，再给每台机账本留一格。发信把自己的新事件记进去并复制账本，收信逐格取大后再记一次自己。若身份固定、相关路径都记录、计数不回绕，逐格包含且不相同就等于存在因果路径。附录 16 图由教学模拟产生，另走闭包路线核了 360640 个有序对；它不决定冲突谁赢，也不保证消息抵达。

## 完整代码

```python
"""Fixed-membership event clocks; sequential simulation, not a network runtime."""
from itertools import permutations
import random


def before(a, b):
    if len(a) != len(b):
        raise ValueError('same vector dimension required')
    return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))


def simulate(n, operations):
    if type(n) is not int or not 1 <= n <= 32:
        raise ValueError('n must be an integer in 1..32')
    clocks = [[0] * n for _ in range(n)]
    scalar = [0] * n
    pending, used, events = {}, set(), []
    for op in operations:
        if not isinstance(op, (tuple, list)) or len(op) != 4:
            raise ValueError('operation = (process, kind, message, peer)')
        p, kind, message, peer = op
        if type(p) is not int or not 0 <= p < n:
            raise ValueError('invalid process')
        if kind == 'local':
            if message is not None or peer is not None:
                raise ValueError('local has no message or peer')
        elif kind == 'send':
            if type(message) is not str or not message or message in used:
                raise ValueError('unique nonempty message id required')
            if type(peer) is not int or not 0 <= peer < n or peer == p:
                raise ValueError('send to a distinct valid process')
        elif kind == 'recv':
            if type(message) is not str or message not in pending or peer is not None:
                raise ValueError('receive an outstanding message without peer')
            if pending[message]['receiver'] != p:
                raise ValueError('wrong receiver')
        else:
            raise ValueError('unknown event kind')
        if kind == 'recv':
            packet = pending.pop(message)
            clocks[p] = [max(x, y) for x, y in zip(clocks[p], packet['vector'])]
            scalar[p] = max(scalar[p], packet['scalar'])
        clocks[p][p] += 1
        scalar[p] += 1
        event = dict(index=len(events), process=p, kind=kind, message=message,
                     peer=peer, vector=tuple(clocks[p]), scalar=scalar[p])
        events.append(event)
        if kind == 'send':
            used.add(message)
            pending[message] = dict(receiver=peer, vector=event['vector'],
                                    scalar=event['scalar'])
    return events


def closure(events):
    """Independent graph definition: local sequence plus send->receive edges."""
    m = len(events)
    reach = [[False] * m for _ in range(m)]
    last, sends = {}, {}
    for i, e in enumerate(events):
        p = e['process']
        if p in last:
            reach[last[p]][i] = True
        last[p] = i
        if e['kind'] == 'send':
            sends[e['message']] = i
        elif e['kind'] == 'recv':
            reach[sends[e['message']]][i] = True
    for k in range(m):
        for i in range(m):
            for j in range(m):
                reach[i][j] = reach[i][j] or (reach[i][k] and reach[k][j])
    return reach


EXAMPLE = [(0,'local',None,None), (1,'local',None,None),
           (0,'send','x',1), (2,'local',None,None),
           (1,'recv','x',None), (1,'send','y',2),
           (0,'local',None,None), (2,'recv','y',None),
           (2,'send','z',0), (0,'recv','z',None)]


def check(events):
    reach = closure(events)
    for i, a in enumerate(events):
        for j, b in enumerate(events):
            assert before(a['vector'], b['vector']) == reach[i][j]
            if reach[i][j]:
                assert a['scalar'] < b['scalar']
    assert len({e['vector'] for e in events}) == len(events)
    return len(events)**2


def tests():
    comparisons = check(simulate(3, EXAMPLE))
    # All linear extensions of two local chains with crossing messages.
    ops = [(0,'send','a',1),(0,'local',None,None),(0,'recv','b',None),
           (1,'local',None,None),(1,'send','b',0),(1,'recv','a',None)]
    schedules = 0
    for order in permutations(range(6)):
        pos = {v:i for i,v in enumerate(order)}
        if not(pos[0]<pos[1]<pos[2] and pos[3]<pos[4]<pos[5]
               and pos[0]<pos[5] and pos[4]<pos[2]):
            continue
        comparisons += check(simulate(2,[ops[i] for i in order]))
        schedules += 1
    rng = random.Random(25025)
    for case in range(400):
        n = rng.randrange(1,7); ops=[]; pending=[]
        for t in range(30):
            p=rng.randrange(n)
            if pending and rng.random()<.4:
                k=rng.randrange(len(pending)); msg,receiver=pending.pop(k)
                ops.append((receiver,'recv',msg,None))
            elif n>1 and rng.random()<.5:
                receiver=(p+rng.randrange(1,n))%n; msg=f'{case}:{t}'
                pending.append((msg,receiver)); ops.append((p,'send',msg,receiver))
            else:
                ops.append((p,'local',None,None))
        comparisons += check(simulate(n,ops))
    invalid = [(True,[]),(0,[]),(33,[]),(2,[(False,'local',None,None)]),
               (2,[(0,'send','x',0)]),(2,[(0,'recv','x',None)]),
               (2,[(0,'send','x',1),(0,'recv','x',None)]),
               (2,[(0,'send','x',1),(1,'recv','x',None),(1,'recv','x',None)]),
               (2,[(0,'send','x',1),(0,'send','x',1)]),
               (2,[(0,'local','x',None)]),(2,[(0,'oops',None,None)])]
    for n,ops in invalid:
        try: simulate(n,ops)
        except ValueError: pass
        else: raise AssertionError('invalid case accepted')
    return dict(random_traces=400, exhaustive_schedules=schedules,
                ordered_pair_comparisons=comparisons, invalid_cases=len(invalid))


if __name__ == '__main__':
    import json
    print(json.dumps(dict(events=simulate(3,EXAMPLE), tests=tests()),indent=2))
```



## 来源与素材权利

参见[来源、素材权利与 AI 辅助说明](sources.md)。
