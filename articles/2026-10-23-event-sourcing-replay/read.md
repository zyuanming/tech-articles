# 不只记住仓库还剩五件货，也记住它们怎么减少：事件溯源

屏幕上只有一个 5。是刚入库 5 件，还是先入库 10 件、卖掉一部分，中间又补了货？只看那个数字，谁都说不准。如果刚发现上周有笔库存算错了，手里只有这个 5，连从哪一笔查起都不知道。

这里试着反过来记账：先按顺序收好被接纳的事实，再算今天还剩多少。保存的是「发生了什么」，库存数字是算出来的，这就是事件溯源。

我更愿意把它看成一本可以按原顺序再算一次的账。账本值不值钱，要看我们能不能把算错、收到两次消息、重建时误发通知这些事挨个讲清楚。

下面只有虚构的整数库存和顺序执行的程序。先看一张作者原图，再让四条记账走过这些不太理想的情况。



![图1](images/01-fowler.gif)
图1｜Martin Fowler《Event Sourcing》Figure 4：左侧保存航运事件，右侧保存目前位置。原GIF内容未修改；作者署名与原文链接见相邻说明。



Martin Fowler在2005年12月12日的《Event Sourcing》草稿中，用船舶到港/离港说明事件与当前状态的区别。图左边有三条事件，右边只有两艘船的目前位置；“King Roy现在在香港”不能单独告诉我们它曾从哪里离开。原图保留了两类时间字段，但本篇不实现双时间语义。

图像来源与署名：© Martin Fowler，[原文Figure 4](https://martinfowler.com/eaaDev/EventSourcing.html)。使用的是原GIF，内容未修改；手机预览仅等比缩小。作者[FAQ的插图使用说明](https://martinfowler.com/faq.html)允许署名、链接并说明改动的图像使用。这里采用该明确图像许可，不把它说成整篇文章可自由再版或公共领域。

## 1．把状态当成一段计算的结果

库房从空柜子开始。第一笔入库 10，接着出去 4 件，补回 2 件，最后再出去 3 件。现在把留在页面上的「5」擦掉，看看这四笔能不能把它算回来。



![图2](images/02-histories.png)
图2｜三种不同事件序列都能到5，单一状态不能唯一恢复历史。





图2里的不同来路都能落在 5；现在选第一条账，从头逐笔算。

![图3](images/03-fold.png)
图3｜实际replay的前缀库存为0、10、6、8、5；横轴是日志位置，不是时间戳。



把第 i 笔写成 eᵢ，第 i 笔之后的库存写成 sᵢ。手里拿着上一笔算出来的库存，读进新事件，就填一次 sᵢ＝apply(sᵢ₋₁,eᵢ)，从 s₀＝0 起。

把这张纸实际填一遍：0＋10＝10，10−4＝6，6＋2＝8，8−3＝5。每一步要检查库房不会变成负库存。

拿着前一格的结果继续往后一格算，这个动作叫 fold。所谓 replay（重放）就是头一遍算完后，日后用保留下来的同一批事件把这张纸再填一次。

不妨把前两笔调换一下试试。先从零里拿走 4，账立刻不成立；虽说四个整数最后的和没变，我们要检查的可不只最后一行。如果某一笔还会改变名称、权限或状态阶段，乱序甚至会算出不同终点。

账上序号只管这个库存对象，从 1 连号往下。它不负责给不同对象的事件排一条全球时间线，也不会拿某台机器的挂钟替你裁决谁先出库。

## 2．“请给我7件”和“已经给了7件”不是同一句话

「拿 7 件给我」还只是一声请求，等仓库真同意了才配记成「已取走 7 件」。手里只剩 3 件就该拒绝这张请求。别先记走 7 件，再等下一次重放替你抹平。



![图4](images/04-commands.png)
图4｜已记录事实与待决命令不同；拒绝不产生库存变化事件，审计拒绝可另建记录。



Store.append 就站在这道门上。它接受或拒绝，接受才生成改变库存的事件。需要审计拒绝、鉴权失败或操作员输入时得另记，这本账在教学模型里没承诺记下每一次请求。

让 A 和 B 同时拿着位置 1 的抄本，上面写库存 10，都要 7 件。两张申请各看各的都够。这个串行模型让他们把自己读到的位置写在 expected 一栏，然后按顺序接单。



![图5](images/05-concurrency.png)
图5｜串行模型实测A成功后B先遇版本冲突，重新判断又因不足被拒；盲加两次会得到−4。



A 的单子办完，库房还剩 3 件，事件位置已经变成 2。B 拿着位置 1 来了，先被版本检查拦住。柜台递给 B 新抄本，B 填了 expected=2，也不能把原单照批：重新算一遍，3 件还是不够。

检查预期位置与追加事件要在生产存储里做成一个原子、持久的提交。这里顺序运行 Python，只能说明这条规则怎样工作，不能靠相邻两句代码把并发、断电一同摆平。

再来一道不同的麻烦：A 的单真办成了，回执走丢。用此前的 request_id 和同一笔 change 再来，Store 交回旧事件，明说没有新追加，旧 expected 也不会反把这张已成交的单挡住。若改了取货量却仍用旧号，程序拒绝。这个模型只给成功请求存收据，因此请求失败后可以等状态变了再试；并约定一张成功的单只生一条事件，拿同一 ID 标识两者。生产里一张单能生多条事件时要另设计身份。

## 3．错了要留下纠正，不是偷偷改掉过去

如果仓管原本只该拿走 2 件，账上却记走了 4，怎么办？添一笔「补回 2」让当时的 6 回到 8。这样后来核对的人还能找到那笔 −4 是怎么被纠正的。



![图6](images/06-correction.png)
图6｜旧记录−4仍然保留，追加纠正+2后库存由6变8；不是把位置2悄悄改写。



这不意味着所有错误都能靠一个相反数撤销。已经寄出的包裹不会因为库存+2就自动回来，已经发送的通知也不会消失。我们的adjusted事件只说明这个虚构库存的调整，未声称完成现实补偿。

真正的业务事件通常还需要纠正原因、操作者、关联原事件和权限。本程序刻意只保留让计算可检验的最小字段，不是审计字段清单。追加式也不等于防篡改：管理员权限、日志保留、备份恢复、加密与个人信息处理都在本模型之外。

## 4．事件越来越多，难道每次都从第1条读？

手算四笔不费事，四万笔就想夹张书签了。读到位置 2 时记下小计 6，连同 reducer=1、position=2 一起存。那份小计叫快照；恢复时把 6 抄下来，接着记位置 3 的 +2、位置 4 的 −3，就回到 5。



![图7](images/07-snapshot.png)
图7｜受信快照与其后缀重放得到同样5；快照必须标识已覆盖到哪里。





![图8](images/08-bad-snapshot.png)
图8｜restore接受受信快照，不认证内容；错误快照把结果从5带成6，验证不能只看版本标签。



拿起快照看到「6」，别急着继续加减。你还得知道它是到位置 2 的小计，并核对算这个小计用的是哪版解释器，否则下一笔从哪里接都说不明白。

不妨在快照上抄错一格：6 写成 7，位置和版本一字不动。restore 跳着读后两笔，果然得 7＋2−3＝6，没法猜到正确答案 5。这项接口只接受受信快照和合法后缀；没读前缀，就不能查后缀的 ID 是否曾在前缀出现。需要额外的身份范围、前缀承诺或其他可验证信息时，别把这个标签冒充内容认证。本例没做密码学认证。

书签弄湿了、用旧版规则算的小计不能用了，就放下书签，从保留的账页算起。若旧页已经归档或依法删除，得把能恢复到哪里另写清楚。书签可以省读数，却不能替缺失的纸页作证。

## 5．今天的代码，怎样读懂昨天的格式？

打开旧账看到 received(10)、issued(4)，打开新版看到 adjusted(+2)。delta 把它们翻译成 +10、−4、+2 交给同一套累计公式，留在账里的 Event 原封不动。



![图9](images/09-schema.png)
图9｜纯转换delta把旧格式解释为变化量，未修改旧记录；未知版本不猜默认含义。



改名难不倒这道转换；真正棘手的是「出库」从已确认变成待确认，再改字段名也不能让它们变成同一件事。拿到未知 schema，这个小程序宁可停下，也不替旧账编一个默认含义。

可重放还依赖确定性。若历史事件只存“使用今天的折扣规则”，一个月后重放时查询了新规则，可能得到不同结果。要么事件带上当时实际决定的结果，要么保留可追溯的规则版本和外部查询结果。更改投影算法以回答新问题，与修正当时已经发生的事实，是两件事。

本例apply只读Event里的整数，不读当前时间、随机数或外部服务。这里的确定性来自这条明确限制，并非事件溯源这个名称自带的保证。

## 6．投影为什么会算重？

柜台的实时账旁边还可以有一块显示板。它不一定每次去问柜台，而是收到一笔就更新一次。这块板叫投影。快递式的消息交付会重试，如果显示板把同一张 +10 的条子加两回，仓库没变多，数字倒先变了。



![图10](images/10-duplicates.png)
图10｜主序列含两次重复交付，投影最终仍为库存5、位置4；不能只对事件类型去重。





![图11](images/11-gap.png)
图11｜本模型不缓存乱序事件，位置缺口抛错；上游须安排补发，拒绝不是自动恢复。





![图12](images/12-identity.png)
图12｜投影同时校验事件身份、内容与连续位置，避免把冲突载荷吞掉。



程序除了记下 ID，还保留整张事件。下次再看到同 ID 的条子，要逐项核对是不是同一张；内容撞车就报告冲突。要是新条子，还要看它是否紧接着当前序号。两次重复交付过去，板上照样停在位置 4、库存 5。

先收到第 3 条、还没拿到第 2 条，就拒收这一次。程序没有把第 3 条暂存在抽屉，也不会请求补发；调用方得把缺的找齐，再把连续流交进来。已经收过且内容完全相同的旧条子可以忽略。

想象显示板先加了 10，已读 ID 却还没来得及落盘，机器就断了电。恢复后第二次收条子，板上会又多 10；反过来，先落已读号再断电，这笔可能永远没进库存。投影、位置、去重状态必须有相应的事务或其他原子协议。当前的 Python 对象不会模拟这种断电。

板上看见 6 不一定是算错；若它只读到位置 2，账本却已经到位置 4 的 5，只说明板上的消息晚了。把序号写出来能帮人判断这份视图有多新，不能平白给多个库存对象提供线性一致读取。记事实、通过消息送达、把查询和写入职责分开（CQRS），各自能单独做，也可以组合。

## 7．重建库存，可以顺便把邮件再发一次吗？

重建昨天的数字，难道还要让昨天的客户再收一遍邮件？在这个反例里，四笔交付两轮，照单通知会发八回。MemorySink 用一次只收一个事件 ID 的内存表得到四回；replay 只管算库存，从来不叫这张表，外部调用就是零。我们没有真的发邮件。



![图13](images/13-effects.png)
图13｜8次交付的天真副作用有8次，内存接收器只接受4个唯一ID，纯replay的外部调用为0；不代表跨系统恰好一次。





![图14](images/14-dual-write.png)
图14｜崩溃窗口是概念反例；本程序未实现持久事务、outbox或网络发送。



内存表能对实验里的四个 ID 逐个记号；进程一重启，这些记号没了。它也不处理超时和并发，别用这四次替真实邮件服务担保「恰好一次」。

若发送端先记录已发再发送，记录后崩溃可能丢消息；先发送再记录，发送后崩溃可能在重试时重复。事务性outbox把业务日志和待发记录放入同一持久事务，可以处理其中一个本地原子性边界，但仍需要可靠投递、重复处理策略及接收端适当的幂等语义。本文只展示窗口，不实现outbox。这个边界也见Chris Richardson的[Transactional outbox模式说明](https://microservices.io/patterns/data/transactional-outbox.html)：本地事务与后续投递不是同一个动作，转发器仍可能重复发布。

至于哪回是真的新业务、哪回在补账，发通知之前得由系统明确区分。重新算已有库存时不该发，不代表来了新出库单也要假装什么都没发生。

## 8．成本账要把没实现的部分剔出去

长度N的流，replay逐事件检查，常规哈希与单位整数操作模型下时间O(N)，保存已见ID用O(N)额外空间；状态库存本身只需O(1)个整数。restore对长度L的后缀用O(L)时间与O(L)额外去重空间，不读取前缀。



![图15](images/15-cost.png)
图15｜N=1000时后缀应用数为N−k；不是实测毫秒，也不说明总存储变少。



这份教学代码也有一处故意付得起、工程上未必付得起的账：每接一单 Store.append 从头算一遍，再复制 tuple 追加。N 张单合起来花 O(N²) 的工作；生产实现可在自己的并发和持久性约定下缓存状态、批量追加或建索引。图中的后缀操作数不能拿来替整套产品做性能报告。

Projection和MemorySink在常规哈希假设下，每次查询/插入期望O(1)，去重状态随唯一事件数增长到O(N)。长ID的哈希、事件比较、任意大整数位运算、哈希碰撞最坏情况、磁盘和网络成本不包含在这些元素级估计里。代码不承诺任意大输入的资源预算。

主实验只检查单条流。多个库存对象之间的转移、跨服务补偿、权限、加密、隐私删除、快照认证和实际事务都没有实现。不要把这段代码包装成库存管理服务。

## 9．让模型接受一些会失败的问题



![图16](images/16-scope.png)
图16｜这些是作者自写实验计数，不是独立审查结论；本模型只覆盖单流、串行调用、内存数据。



为了不只看那四条顺利走完的主例，实验另造了 500 条前缀始终非负的流。7,815 次前缀重放对照直接累加，8,315 个切点对照快照恢复和全量重放，11,638 次重复交付检查显示板有没有算两回。再故意递过去未知 schema、布尔假扮的整数、跳号、负库存、解释器不合的快照和变了内容的重试；拒绝后还看了一眼板上的状态没被动过。

先让附录在本机算出 stock=5。然后把主序列位置 3 改成 4。数字本身没错，可它不是下一张合适的条子。这个有限模型能帮我们看清这种失配，不能替数据库做崩溃恢复或分布式证明。

若再遇到那个孤零零的 5，我会先问：柜台有没有接下那笔、账本能不能算回它、显示板读到第几页、通知是否已出去？四件事分开，才知道要去哪里找遗漏。

## 可直接运行的完整核心代码

保存为events_lab.py，Python 3.10+，只用标准库。公开入口面向本文Event/Snapshot和普通字符串、Python整数，不是恶意对象反序列化器。下划线字段不应由调用方修改；内存只读元组与frozen事件不能替代持久存储访问控制。


```python
"""One in-memory stream. Integers are toy inventory units, not production storage."""
from dataclasses import dataclass

class Conflict(ValueError):
    pass

def integer(x):
    if type(x) is not int:
        raise ValueError('integer required; bool excluded')
    return x

@dataclass(frozen=True)
class Event:
    seq: int
    eid: str
    schema: int
    kind: str
    value: int

@dataclass(frozen=True)
class Snapshot:
    reducer: int
    position: int
    stock: int

def delta(e):
    if type(e) is not Event or integer(e.seq) < 1:
        raise ValueError('event/sequence')
    if not isinstance(e.eid, str) or not e.eid:
        raise ValueError('event id')
    integer(e.schema); integer(e.value)
    if e.schema == 1 and e.kind in ('received', 'issued') and e.value > 0:
        return e.value if e.kind == 'received' else -e.value
    if e.schema == 2 and e.kind == 'adjusted' and e.value != 0:
        return e.value
    raise ValueError('unknown schema or invalid payload')

def replay(events):
    stock = 0; seen = set()
    for position, e in enumerate(events, 1):
        d = delta(e)
        if e.seq != position or e.eid in seen or stock + d < 0:
            raise ValueError('gap, duplicate, or impossible recorded history')
        stock += d; seen.add(e.eid)
    return stock

def restore(snapshot, suffix):
    """Trusted snapshot + trusted unique-ID suffix; no prefix authentication."""
    if type(snapshot) is not Snapshot or integer(snapshot.reducer) != 1:
        raise ValueError('snapshot reducer')
    position = integer(snapshot.position); stock = integer(snapshot.stock)
    if position < 0 or stock < 0:
        raise ValueError('snapshot range')
    seen = set()
    for e in suffix:
        d = delta(e)
        if e.seq != position + 1 or e.eid in seen or stock + d < 0:
            raise ValueError('bad suffix')
        position += 1; stock += d; seen.add(e.eid)
    return stock

class Store:
    """Serial calls only. Production check-and-append must be atomic/durable."""
    def __init__(self):
        self._events = ()
        self._accepted = {}

    @property
    def events(self):
        return self._events

    def append(self, request_id, expected, change):
        if not isinstance(request_id, str) or not request_id:
            raise ValueError('request id')
        if integer(expected) < 0 or integer(change) == 0:
            raise ValueError('request values')
        if request_id in self._accepted:
            old_change, event = self._accepted[request_id]
            if old_change != change:
                raise ValueError('same request id, different command')
            return event, False
        if expected != len(self._events):
            raise Conflict('reload and reevaluate; do not blindly retry')
        if replay(self._events) + change < 0:
            raise ValueError('insufficient inventory')
        e = Event(expected + 1, request_id, 2, 'adjusted', change)
        self._events += (e,)
        self._accepted[request_id] = (change, e)
        return e, True

class Projection:
    """One ordered stream, duplicate delivery allowed, gaps rejected."""
    def __init__(self):
        self.position = 0
        self.stock = 0
        self._seen = {}

    def apply(self, event):
        d = delta(event)
        if event.eid in self._seen:
            if self._seen[event.eid] != event:
                raise ValueError('conflicting duplicate')
            return False
        if event.seq != self.position + 1 or self.stock + d < 0:
            raise ValueError('gap or invalid stock')
        self.stock += d
        self.position = event.seq
        self._seen[event.eid] = event
        return True

class MemorySink:
    """Local idempotent receiver model; no network or payment operation."""
    def __init__(self):
        self.receipts = {}

    def send(self, event):
        delta(event)
        if event.eid in self.receipts:
            if self.receipts[event.eid] != event:
                raise ValueError('conflicting notification')
            return False
        self.receipts[event.eid] = event
        return True

def example():
    s = Store()
    for key, value in [('load', 10), ('pick', -4), ('correct', 2), ('pick2', -3)]:
        s.append(key, len(s.events), value)
    return s.events

if __name__ == '__main__':
    events = example()
    assert replay(events) == 5
    assert restore(Snapshot(1, 2, 6), events[2:]) == 5
    p = Projection()
    for e in events + events:
        p.apply(e)
    assert (p.position, p.stock) == (4, 5)
    print('example PASS: stock=5, position=4')
```


---

## 短读版｜事件溯源，不是把日志越攒越多

仓库剩 5 件。手里的 +10、−4、+2、−3 能把 10、6、8、5 这一串中间状态算回来，单凭 5 则写不出原账。

请求要拿走 7 件，得等检查通过才成为「拿走了 7 件」。同看旧账的两个人不能各拿 7 件，第二人重读位置还得重算库存。

要省算账时间，拿位置 2 的小计 6 接着读；小计抄成 7，即使版本没写错也会算歪。新解释器遇到旧格式，先翻译再应用。

显示板看 ID、内容和位置，重复的别加，有缺口也别假装读过；真正落盘时，还要让投影、位置和去重状态在同一事务或其他原子协议下更新。重新算库存时不要再通知，教学里的内存接收器给不了跨系统只发一次的保证。

Fowler 原图和同文实验都把这几件事分开看。我们的账本只有一条流、顺序调用、虚构整数。它足以说明那个 5 的来路，不足以当作一间真正可以开张的仓库。


## 来源与素材权利

参见[来源、素材权利与 AI 辅助说明](sources.md)。
