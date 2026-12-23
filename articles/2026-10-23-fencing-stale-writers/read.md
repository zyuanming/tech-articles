# 旧消息来晚了，覆盖了新数据：分布式租约还需要 Fencing Token

一台机器在有资格的时候发出了「保存 10」。那条消息在路上耽搁了。接班的机器已经把 20 存好了，旧消息才到；资源没问写入属于哪一任，照单全收。最后它保存的是 10。

最让人不舒服的是，发号器也许丝毫没有失职：它从没同时颁过两张有效的工作证。这篇把实验缩到一个保存整数的位置，不搭集群、不谈选举。只问一件事：实际落笔的那个地方，怎样认出迟到的是旧结果？

## 工作证会过期，消息不会

设发号器只有一台，按顺序接请求，用自己的整数时钟。租期发五个时间单位，到期点不再属于上一份租约。拿到新证，任期号 epoch 加一。于是在 0、4、5、9、10 去领，分别得到 1、拒绝、2、拒绝、3。时刻 4 和 9 不给发，是因为当时还有一份有效证；时刻 5 刚到期，轮到下一任。

![图1](images/01.png)

这解决的是「旧机器不回来，也不能一直等」。不确定旧机器是停了、卡住了还是网断了，并不妨碍发号器让别人接手。但发号器能更新名单，不能让世界里有关旧工作的变量和消息凭空消失。epoch 在这里是单调的任期编号，不由各客户端的墙钟拼出来，也不是证明持有者身份的密码。

## 把发送时间和到达时间各写一列

A 拿到任期 1 后，于时刻 4 发出「保存 10」，还是有效期内。时刻 5，B 领取任期 2；写 20 先到了资源。时刻 9，A 那条才被送到。两张证没有在同一时刻有效，两个写入却都可能出现在眼前。

![图2](images/02.png)

如果资源的规则只有「收到新消息就覆盖上一个值」，它会先写 20，再写 10。图里 plain 模式就是这个故意不检查任期的教学对照。

![图3](images/03.png)

让 A 发包前再看一次时钟，也改变不了发包之后的事。[Martin Kleppmann 的原文](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html)用进程暂停和请求延迟解释了这个问题；这里的小数值和调度不是原文的集群数据。真正有机会拒绝这条请求的，是马上要把 10 存进去的资源。

## 在写入处放一个只升不降的记号

给资源一个初始为 0 的记录 high，记已经接受过的最大任期号。请求附上 epoch，资源把以下动作当作一个不能被别的写入插队的操作：小于 high，原样拒绝；否则写值，同时把 high 提到两者的最大值。这里拒绝的是**更小**而不是**小于等于**，因为一任本来就可能有不止一次写入。

![图4](images/04.png)

沿着上面的线跑一下。B 先到时，2 不小于 0，所以留住 20，也留下 high=2。A 接着过来，带的 1 过不了这一关，资源仍是 20。我们称它为栅栏令牌，因为资源据此挡住较早任期；它不是用来验人的。模型假定任期由可信发号器授予并可靠绑定请求与资源，生产环境另须认证和授权。

## 租约刚过期，资源可能还不知道

只换一处：B 领了新证，但还没发来任何被资源接受的操作。此时 A 的写先到了。资源仍记着 high=0，拿 1 来比照样过关。于是栅栏的承诺并非「一到期旧请求自动失败」，而是「这个资源接受过更高任期以后，较低任期再也不能改它」。

![图5](images/05.png)

如果 B 一接手就要先封住旧任期，可以考虑同一资源上的原子屏障：先抬高 high，不动业务值，再读状态和办事。文末代码未实现这个动作，也不声称对多个资源逐一执行等于事务。B 如果先读了旧快照，再拿合格的 epoch 写回，仍可能抹掉更新；保护读写依据要另外考虑版本条件或事务。

## 那个「原子」为什么真不能省？

先把规则本身摆在一张表里看：行是目前的 high，列是请求编号；从等于行号的那一格起，向右都允许，向左不许。

![图6](images/06.png)

每次拒绝，high 不变；每次接受，high 取最大值，也不会降。于是某一任 e 一旦被接受，往后 high 至少是 e。试着把 1、3、2、3、1、4 依次喂进去，高水位是 1、3、3、3、3、4。两个低编号没有把它拉下来。

![图7](images/07.png)

这个不变式需要每笔受保护的写都经过检查，检查和生效不能拆开，还要求 high 在恢复时记得住。想想一个很容易糊过去的写法：A 先查 high=0，记下「我能写」，然后睡着；B 把 20 连同 high=2 一起写好；A 恢复，照着早先的检查结果把 10 存进去。现在 high 没倒退，数据倒退了。问题不在比较符号，是比较结果和写入没在同一个动作里。

![图8](images/08.png)

示例用 `Store.apply` 代表一个原子、持久的状态迁移，普通 Python 方法当然不能白送这两样保证。真正上线要靠资源自身能提供条件检查、业务更新与持久提交等价的机制；要一并依赖回执防重，回执也得落在相同的生效边界内。

## 接班之后，接着还会有乱序

B 在任期 2 算出完整快照 21，接着算出 22，先后给它们 seq 1 和 seq 2。如果 22 先到，21 晚到，单用任期号会放行两次：都是任期 2。要让晚来的 21 留在门外，ordered 模式比较 (epoch,seq)：新任期可以从 seq 1 再数，同任期则必须严格大于已提交的序号。

![图9](images/09.png)

生产里不能人人各写一套从 1 起跑的序列，再希望碰不到；示例只假定存在可信的任期内顺序来源。另一个判断是，序号能不能跳过。先来的是 seq 3=30，晚来的 1、2 都丢掉，适用于这类完整替换快照：写 30 就是设成 30，早一版不用补执行。

![图10](images/10.png)

把这三条改成逐笔「加 10」，问题就不一样了。只接受一次只会加 10，不是加了三次后得到 30。要保留每一笔动作，就要设计补缺或有序日志之类的做法；这篇不把快照规则推到转账、发信或其他外部效果上。

## 回信没收到，怎样区分重播和重做？

客户端发一条请求，资源可能已经提交了，但回答送丢了。再试一次，光看最后的值仍是原来的数，分不清写了几次；示例另外看 applied。fence 让同号执行两次；ordered 第二次判序号旧，不会给出第一次的答复；dedup 则认出重试，只交回第一次的结果，提交次数不再增加。

![图11](images/11.png)

回执用 (epoch,op_id) 找，里面还记得 seq 和值。编号相同但内容换了，这是冲突，不是重复提交。拿着完全相同的请求来问，即使资源已经见过新任期，也可以得到历史回执；它只复述当时的值和提交计数，并没有把历史值重新写回去。

![图12](images/12.png)

这里真正依赖的是回执与效果一同提交并在崩溃后能恢复。内存里多放一个集合做不到这一点。无限保存也有存储成本；要定保留多久，就得定义重试和遗忘的口径。单资源回执也不会让事务之外的 API、邮件服务得到端到端「恰好一次」。

## 重启最好别让两份工作证长得一样

发号器若清零重启，旧持有者用的是 1，新人也领到 1，刚才的栅栏分不出来。按单任期规则，让新人先写 20，旧人后写 10，仍然会覆盖。

![图13](images/13.png)

实验让 `Issuer(durable_counter)` 接收已恢复的计数，没有实现磁盘持久化或发号服务的切换。真正确立接班协议时，还要确定旧租约状态和服务身份，留意固定宽度计数回绕、备份恢复或命名空间复用。换个随机的唯一 ID 增加了区别，却不会自然出现「这个更大」的顺序。

不只发号器有记忆负担：如果资源恢复了值 20，却忘了 high=2，把它当从 0 开始，旧任期 1 又能进。重启能重置进程，不能顺带清掉所有在路上的消息。

![图14](images/14.png)

还有两个资源的情形。X 见过任期 2，Y 没见过，同一任期 1 的写分别送到两处，X 拒绝、Y 接受。规则在两处都照章执行，业务却只写成了一半。

![图15](images/15.png)

需要整笔业务一致，得确认事务、补偿或协调策略，任期号的作用域也应明确。[ZooKeeper 3.9.3 Recipes](https://zookeeper.apache.org/doc/r3.9.3/recipes.html)有用顺序临时节点组织锁、找回「创建已成功但回信丢失」的做法。那是协调层的事，不能推出外部资源已经替你检查旧证；这里也没有把其序号当作永不回绕、可跨命名空间比较的令牌。

## 我们实际试过多少条路？

实验穷举长度 0 到 6、只取任期号 1、2、3 的流，共 1093 条、6015 次状态检查。另把六个到达事件全排列，分别进四种模式，共 2880 组；相同载荷的两次到达也是两个事件。ordered 与 dedup 的已提交组合按字典序严格递增，被拒或重放不动状态，dedup 同一个操作键只提交一次。另外九条非法输入也检查了拒绝前后的状态。

![图16](images/16.png)

这种全排列成本是阶乘级，所以只用在六个事件的教学实验，不能拿来证明生产集群的可靠性。逐条模型处理 m 条请求，fence/ordered 用 O(m) 次比较和赋值，业务状态只需常数个整数；dedup 多保留 u 个回执，按普通哈希表平均 O(1) 查询，空间 O(u)。保存全轨迹仍要 O(m) 的记录。没有把大整数位数、字符串比较、数据库 I/O、真实认证与恢复算在这个理想模型里。

读完再看 20 和 10：租约是给接班人一个开始的机会，栅栏是让资源见过新任期后不再倒回去。排序、防重和一起提交各救一个不同的问题。它们没有哪个能用「我以前拿到过锁」这句话代替。

## 附录一：单资源模型 fencing_lab.py

保存为 `fencing_lab.py`，直接用 Python 3 跑，只需标准库。代码里的原子性是模型约定，并非 Python 并发保证。

```python
"""Atomic, authenticated, single-resource teaching model. Python 3 standard library."""
from dataclasses import dataclass


def natural(x, name, minimum=0):
    if type(x) is not int or x < minimum:
        raise ValueError(name)


@dataclass(frozen=True)
class Request:
    token: int
    seq: int
    op_id: str
    value: int

    def validate(self):
        natural(self.token, 'token', 1)
        natural(self.seq, 'seq', 1)
        if type(self.op_id) is not str or not self.op_id:
            raise ValueError('op_id')
        if type(self.value) is not int:
            raise ValueError('value')


class Issuer:
    """One serialized authority; now is its integer clock, not client time."""
    def __init__(self, durable_counter=0):
        natural(durable_counter, 'counter')
        self.counter = durable_counter
        self.deadline = 0
        self.last_now = 0

    def acquire(self, now, ttl):
        natural(now, 'now')
        natural(ttl, 'ttl', 1)
        if now < self.last_now:
            raise ValueError('clock went backwards')
        self.last_now = now
        if now < self.deadline:
            return None
        self.counter += 1
        self.deadline = now + ttl
        return self.counter


class Store:
    """apply is ONE atomic durable transition, not real concurrent Python code.

    plain: deliberately unsafe; fence: reject smaller epochs;
    ordered: also reject non-increasing seq within an epoch;
    dedup: ordered + retained operation receipts.
    Values are complete replacement snapshots, never increments.
    """
    def __init__(self, mode='fence'):
        if mode not in ('plain', 'fence', 'ordered', 'dedup'):
            raise ValueError('mode')
        self.mode = mode
        self.high = 0
        self.last_seq = 0
        self.value = 0
        self.applied = 0
        self.receipts = {}

    def state(self):
        return (self.high, self.last_seq, self.value, self.applied)

    def apply(self, req):
        if type(req) is not Request:
            raise ValueError('request')
        req.validate()
        key = (req.token, req.op_id)
        payload = (req.seq, req.value)
        # A reply replay never performs another state-changing operation.
        if self.mode == 'dedup' and key in self.receipts:
            previous_payload, reply = self.receipts[key]
            if payload != previous_payload:
                return ('id_conflict', None)
            return ('replay', reply)
        if self.mode != 'plain' and req.token < self.high:
            return ('stale_epoch', None)
        if (self.mode in ('ordered', 'dedup') and
                req.token == self.high and req.seq <= self.last_seq):
            return ('old_sequence', None)
        # Conceptual transaction: token, sequence, value and receipt commit together.
        self.high = max(self.high, req.token)
        self.last_seq = req.seq
        self.value = req.value
        self.applied += 1
        reply = (self.value, self.applied)
        if self.mode == 'dedup':
            self.receipts[key] = (payload, reply)
        return ('applied', reply)


def trace(mode, requests):
    store = Store(mode)
    rows = []
    for req in requests:
        result = store.apply(req)
        rows.append(dict(token=req.token, seq=req.seq, op_id=req.op_id,
                         requested=req.value, result=result[0],
                         state=list(store.state()), reply=result[1]))
    return rows


if __name__ == '__main__':
    old = Request(1, 1, 'old', 10)
    new = Request(2, 1, 'new', 20)
    assert trace('plain', [new, old])[-1]['state'][2] == 10
    assert trace('fence', [new, old])[-1]['state'][2] == 20
    a = Request(2, 2, 'b', 22)
    b = Request(2, 1, 'a', 21)
    assert trace('fence', [a, b])[-1]['state'][2] == 21
    assert trace('ordered', [a, b])[-1]['state'][2] == 22
    assert trace('dedup', [new, new])[-1]['result'] == 'replay'
    print('five core examples passed')
```

## 附录二：穷举脚本 checks/experiments.py

在同级建 `checks` 目录，将下段存为 `checks/experiments.py`。运行 `python3 checks/experiments.py` 会生成 `checks/results.json`；核心实验不需要另外渲染图片。

```python
from pathlib import Path
import sys,json,itertools,random
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from fencing_lab import Request,Store,Issuer,trace

def run():
 old=Request(1,1,'old',10);new=Request(2,1,'new',20)
 out={m:trace(m,[new,old]) for m in ['plain','fence']}
 out['same_epoch']={m:trace(m,[Request(2,2,'b',22),Request(2,1,'a',21)]) for m in ['fence','ordered']}
 out['duplicate']={m:trace(m,[new,new]) for m in ['fence','ordered','dedup']}
 out['conflict']=trace('dedup',[new,Request(2,1,'new',99)])
 out['gap']=trace('ordered',[Request(1,3,'c',30),Request(1,1,'a',10),Request(1,2,'b',20)])
 issuer=Issuer(); grants=[issuer.acquire(t,5) for t in [0,4,5,9,10]]
 assert grants==[1,None,2,None,3];out['grants']={'times':[0,4,5,9,10],'tokens':grants}
 # Expiry is not an input to Store. A previously unseen old token still passes.
 out['expiry_boundary']=trace('fence',[old,new]);assert out['expiry_boundary'][0]['result']=='applied'
 # Issuer forgot epoch: the restarted client reuses token 1, and both pass.
 first=Issuer().acquire(0,5);reset=Issuer().acquire(10,5)
 out['issuer_reset']=trace('fence',[Request(reset,1,'new',20),Request(first,1,'old',10)])
 # Resetting store metadata loses fencing, even if the value survives.
 s=Store();s.apply(new);lost=Store();lost.value=s.value
 out['store_reset']={'before':list(s.state()),'result':lost.apply(old)[0],'after':list(lost.state())}
 x=Store();y=Store();x.apply(new);rx=x.apply(old);ry=y.apply(old)
 out['two_resources']={'X':{'result':rx[0],'state':list(x.state())},'Y':{'result':ry[0],'state':list(y.state())}}
 # Every prefix high-water mark must equal maximum accepted epoch.
 streams=0;transitions=0
 for n in range(7):
  for ts in itertools.product(range(1,4),repeat=n):
   s=Store();h=0
   for i,t in enumerate(ts):
    r=s.apply(Request(t,i+1,str(i),i));expect=t>=h
    assert (r[0]=='applied')==expect
    if expect:h=t
    assert s.high==h;transitions+=1
   streams+=1
 requests=[Request(1,1,'a',10),Request(1,2,'b',11),Request(2,1,'c',20),Request(2,2,'d',21),Request(2,2,'d',21),Request(3,1,'e',30)]
 permutations=0
 for perm in itertools.permutations(range(6)):
  for mode in ['plain','fence','ordered','dedup']:
   s=Store(mode);prev=(0,0);seen={}
   for i in perm:
    r=requests[i];before=s.state();ans=s.apply(r)
    if ans[0]=='applied' and mode in ['ordered','dedup']:
     assert (r.token,r.seq)>prev;prev=(r.token,r.seq)
    if ans[0]!='applied':assert s.state()==before
    if mode=='dedup' and ans[0]=='applied':assert (r.token,r.op_id) not in seen;seen[(r.token,r.op_id)]=1
   permutations+=1
 invalid=0
 for req in [Request(True,1,'a',1),Request(0,1,'a',1),Request(1,0,'a',1),Request(1,True,'a',1),Request(1,1,'',1),Request(1,1,3,1),Request(1,1,'a',True),Request(1,1,'a',1.2),None]:
  s=Store('dedup');before=s.state()
  try:s.apply(req)
  except ValueError:invalid+=1
  else:raise AssertionError('invalid accepted')
  assert s.state()==before
 out['tests']={'token_streams':streams,'stream_transitions':transitions,'permutation_modes':permutations,'invalid_requests':invalid}
 return out
if __name__=='__main__':
 r=run();(ROOT/'checks/results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(r['tests'])
```

## 来源与素材权利

参见[来源、素材权利与 AI 辅助说明](sources.md)。
