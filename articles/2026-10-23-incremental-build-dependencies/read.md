# 只改一行，为什么又构建一遍？把增量构建拆成可检查的计算


## 01｜到底该重算哪里？

保存一行改动，再去看构建窗口。若那串命令一条不少，值得问它究竟在忙什么；可要是瞬间就结束，你打开程序看到的却是旧词，那还不如多等一会儿。

我们只拿三个动作来追踪这个问题。a.src 写着“2 # first”，b.src 是“3”，shared.h 是“7”。两个 clean 各读一份源和这份共享输入，分别抹去每份输入从第一个 # 起的注释，再去掉首尾空白，用竖线连接，并加上工具标识 cc1。最后 join 按环境给出的分隔符接两份结果。所谓 .o 只是个名字。整个实验只操作内存字节，不启动编译器，也不是 Make 或 Bazel 的仿制品。

![图1](images/01-dag.png)


图1｜箭头从输入指向读取它的产物；shared.h 同时影响两个中间结果。

## 02｜先画出谁真正需要谁

想求 app，就得问两份 .o 要字节；问 a.o，它又指向 a.src 和 shared.h。一条箭头能在读输入时核实，不是作者觉得两个名字长得像。问到源字节就有了现成答案；只要图里没有环，总能先准备依赖再做它的使用者，这就是拓扑次序。

shared.h 供两边用，一轮里同一名字的值取到后可以记住，不必复制出两份。先做左边还是右边无所谓，app 得等齐。至于轮到某动作时要不要真执行，那不是次序能告诉你的。

![图2](images/02-order.png)


图2｜a.o 与 b.o 的先后可以交换，app 必须等待两者；这是依赖次序，不是缓存策略。

## 03｜把“很快”换成可数的动作

把六次保存按顺序摆开：第一次构建、不改重跑、只改 a 的注释、把 a 的值改成 8、把共享输入改到 9、再把它退回 7。我们只数动作真正求值几次，得到 3、0、1、2、3、0。

这个账本不记查图、做摘要、访问缓存的时间，一次 evaluate 也没有统一的秒数。看见 3 变 1，别忙着写“快三倍”。磁盘、网络、进程启动和调度都还没上桌。

![图3](images/03-runs.png)


图3｜六轮实际模型执行次数依次为3、0、1、2、3、0；横轴是连续实验情境，不是时间。

## 04｜时间戳：便宜，但它只是一种证据

如果产物时间是 10，输入被 touch 到 11 但字节没动，只比时间就可能白干；若字节换了，时间却仍是 10，又可能白等一个本该有的更新。时间戳比较便宜，但文件恢复、精度和时钟都可以让它不再忠实表达内容变化。GNU Make 的基本判断是产物不存在或有更新的输入便重建；真实规则还有这里省去的细节。我们试试改查输入的内容，看看能把哪种空转省下来。

![图4](images/04-timestamps.png)


图4｜touch 可引发多做，保留旧时间戳可导致漏做；普通时间戳判断本身不比较内容。

## 05｜一个缓存键，究竟应该记住什么？

写一张足够详细的订单：哪种操作、哪个产物、按什么顺序读哪些名字和字节、什么工具和分隔符。两份这样的订单完全等价，且动作确定，才值得复用同一个答案。

本例把模型版本和这些字段放进规范 JSON 数组，将 UTF-8 字节做 SHA-256。用拼字符串代替结构不行：“ab”加“c”和“a”加“bc”会写成同一行。路径可能进输出，输入次序可能改拼接结果，所以两者都记。统一包含有些操作用不上的配置，有时会多做；漏掉真正读取的东西才会少做。摘要不是无碰撞证明，cc1 也不是工具指纹的魔法：换二进制却沿用标识，键不会替你察觉。

![图5](images/05-key.png)


图5｜本模型的动作键包含操作、产物、有序输入名称及摘要、工具与环境；JSON负责边界，SHA-256负责紧凑身份。

## 06｜热构建：命中的是计算，不是文件名

什么也不改再按一次构建，三份订单在历史里都找得到。真正让你放心的是订单内容一样，而不是看见桌上偏巧有一个叫 app 的文件。

像 Bazel 文档区分的那样，我们也分两本账：动作键查出结果摘要，再凭摘要取字节。本例只有单输出，不管目录、权限或网络协议；两个字典只是便于观察，不构成隔离。

![图6](images/06-warm.png)


图6｜热构建全部命中，但图检查和内容摘要计算仍在发生；命中不等于零成本。

## 07｜重算过，不代表下游一定要重算

把“2 # first”改为“2 # changed”，a.o 的订单确实换了，得执行。可它剥完注释，交上来的仍是 cc1:2|7。app 手里没有一张写着“上游刚工作过”的申请单，它只收两份输出字节。所以 app 的旧键仍能用。

有人把这种现象叫提前截断。停止的是向下游继续执行，不是观察上游的变化。这里敢说注释不影响输出，是因为我们亲自定义了 clean；调试信息和路径等细节足以让真编译器有不同答案。

![图7](images/07-cutoff.png)


图7｜注释变化使a.o重算，输出却不变，因此app命中；这是输出内容带来的提前截断。

## 08｜修改共享输入，为什么范围突然扩大？

等 a 的值已经改到 8，再把公共的 7 改成 9。这次两边都看得见那一行，a.o、b.o 一起换字节，app 也没法沿用旧单。动了一处不等于影响只有一处。如果真想少算，应问那些读取能不能拆开；光删掉声明，只会让账与实际脱节。

![图8](images/08-header.png)


图8｜共享头输入从7变9，两个中间结果及app都改变，本轮执行三次。

## 09｜历史缓存，让“退回去”也不必重算

把 9 擦回 7，a 还保持 8：这次不是回到最初，而是回到此前改过 a 数值的那一轮。三个键都还能从历史捞回来，只记最近一次就没有这个好运。真缓存会淘汰旧项；到时乖乖重算即可，正确性不应随历史长度变化。实验只换传入的 bytes，不替你撤销任何文件。

![图9](images/09-rollback.png)


图9｜恢复旧头输入后，历史键仍存在，三个动作都命中；没有删除或回滚真实文件。

## 10｜反例一：漏掉的边，不会被哈希补回来

现在只拿掉 a.o 订单里 shared.h 的那一项，不动实际执行的读取，也不动图。先用 7 喂它，再改成 9。a.o 说自己认识这张单，交出 cc1:2|7；b.o 已经交 cc1:3|9。接在一起，一个新一个旧。另起干净构建，两边本应都是 9。

这正是隐藏头文件、漏报配置和工具容易留下的错。扫描、追踪实际读取与限制动作能看见的环境，都能帮助核对声明。omit 是故意放错一笔的试验开关，不是省时选项。

![图10](images/10-dependency.png)


图10｜故意漏掉a.o对shared.h的键依赖，得到一半旧、一半新的混合产物；与干净重建不一致。

## 11｜反例二：环境变量不是空气

只换 join 的分隔符：分号改为斜杠。如果故意不把这笔环境记进键，热构建会交出分号版本，另起炉灶才看见斜杠。文件一字未变也可能算出不同结果。区域设置、时区或系统时钟都可能扮演同样角色。玩具只传一个显式字符串；为了看清错误，让这串字不进键，不等于密闭构建已经实现了。

![图11](images/11-environment.png)


图11｜分隔符改变却不进入键，旧缓存结果仍使用分号；干净重建使用斜杠。

## 12｜反例三：换了工具，旧缓存还说“认识你”

这次换工具名字，从 cc1 换到 cc2。漏记它，缓存照样拿来带 cc1 的结果；干净跑一遍便会看到 cc2。这不是编译器兼容性跑分，只是让变化写在脸上。

真工具的身份可能包括二进制、参数、库及目标平台。不知道哪项有关就把整台机器都填上，也会隐去本该共享的命中。检查有效输入是一件事，控制谁能写缓存、拿到的结果是否可靠，是另一件事。

![图12](images/12-tool.png)


图12｜工具标识改变却不进入键，旧cc1结果被错误复用；干净重建产生cc2结果。

## 13｜摘要对得上，也要知道它证明了什么

拿着摘要去读 CAS，还要把取出的字节再算一次。缺对象或对不上，这份教学实现直接报错；有的系统会选择当未命中重算。摘要能把读到的这份字节和所报身份核对起来，但不能替你验证动作与产物的关系。模型信任缓存元数据，不做认证和隔离。别把“相同的键”“相符的字节”和“和干净重建相同”写成一项检查。

![图13](images/13-cas.png)


图13｜动作缓存存key到输出摘要，CAS存摘要到字节；模型读回时校验字节摘要，不接受损坏对象。

## 14｜循环与失败：先把契约说清楚

如果沿着依赖问下去，又问到一个正在问的名字，说明有环。程序先用三色 DFS 检查全图，离开一个节点才标为完成，之后不用再走。即便环离目标很远，这次也先拒绝，且那时还没写缓存。

严格拒绝循环是模型约定，不涉及不动点计算或动态发现依赖。也别把它理解成整轮事务：图已通过而后续动作失败时，前面成功的缓存项可能已经留下。

![图14](images/14-cycle.png)


图14｜静态循环在任何缓存写入前被拒绝；这是一条模型契约，不是所有真实构建系统的统一规定。

## 15｜少算与并行，别混成一张成绩单

假定左右两份 .o 分别要 4、6，最后拼接要 2。串行要 12，同时开工的理想情况要等较慢的 6，再加 2，一共 8。我们没有测过这些时间；玩具本身是串行的。这个算式只想把顺序安排和少干几个动作分开。

图搜索通常是 O(V+E)，这份实现为稳定检查次序还排序名字，定长名字另加 O(V log V) 次比较。目标阶段只走可达部分，同个动作最多处理一次。大输入却可能被求多次摘要，JSON、输出字节都要花时间；历史和跟踪也会随内容长大。别从节点数直接猜整轮速度。

![图15](images/15-schedule.png)


图15｜假设两个独立任务耗时4和6、后续链接2，串行12、理想并行8；这些是说明数字，不是实测。

## 16｜怎样检查“跳过以后仍然对”？

用带缓存的模型和独立无缓存解释器对同一轮的每个已求值节点逐字节对账，不只盯最后那一个数。一共 250 张随机小图，每张改 16 轮，共 4000 次；还把三种值组成五轮输入，穷举共 1215 次。另查环、四类坏图、损坏缓存能否拒绝。

测试有边界：只有 clean/join、小 UTF-8 字节、至多 150 个名字、每动作 1–8 个输入、每份新输出至多一百万字节。没有模拟摘要碰撞、并发编辑、真实文件和编译器、动态依赖、远程缓存或外来 Python 对象。想自己验一眼，就重放注释变化、取消错配选项、再只求 a.o。哪几层真的执行，到最后都能说明理由。

![图16](images/16-tests.png)


图16｜作者自测包含4000次随机变更构建与1215次穷尽序列构建，并覆盖循环和损坏缓存拒绝；不等于生产正确性证明。

## 短读版｜“没重新执行”不等于“没检查”

只记三个数字也行：注释改动那一轮执行一次，共享输入真变时执行三次，回到曾经算过的组合一次也不执行。每轮仍做检查。时间戳与摘要告诉你的事情不同，摘要替不了缺的输入，依赖次序也替不了重建判断。与其问构建跑得有多快，先问它为什么可以不做。

## 完整可运行核心代码

保存为build_lab.py，使用Python 3.10+标准库运行。末尾会打印冷/热/注释/数值四轮；图中另外两轮与错误选项可按正文在同一Builder上复现。

```python
"""In-memory, sequential, static-DAG teaching model; never runs a shell."""
from dataclasses import dataclass
import hashlib
import json


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()


@dataclass(frozen=True)
class Action:
    reads: tuple
    op: str


def evaluate(action, inputs, tool, separator):
    # Only these two fixed, pure operations exist. No callbacks or filesystem.
    if action.op == 'clean':
        pieces = [b.decode().split('#', 1)[0].strip() for b in inputs]
        return (tool + ':' + '|'.join(pieces)).encode()
    return (tool + ':' + separator.join(b.decode() for b in inputs)).encode()


class Builder:
    def __init__(self):
        self.action_cache = {}  # action key -> output content hash
        self.cas = {}           # output content hash -> bytes

    def build(self, sources, rules, target, tool='cc1', separator=';',
              omit=(), track_tool=True, track_env=True):
        """omit/track_* are explicitly UNSOUND experiments, not safe settings."""
        if type(sources) is not dict or type(rules) is not dict:
            raise ValueError('dicts required')
        if any(type(k) is not str or not k for k in sources | rules):
            raise ValueError('nonempty names required')
        if set(sources) & set(rules) or len(sources) + len(rules) > 150:
            raise ValueError('overlap or model size limit')
        if any(type(v) is not bytes or len(v) > 10000 for v in sources.values()):
            raise ValueError('small bytes sources required')
        if type(tool) is not str or type(separator) is not str:
            raise ValueError('string configuration required')
        if type(track_tool) is not bool or type(track_env) is not bool:
            raise ValueError('bool tracking flags required')
        names = set(sources) | set(rules)
        if type(target) is not str or target not in names:
            raise ValueError('unknown target')
        for rule in rules.values():
            if (type(rule) is not Action or type(rule.reads) is not tuple
                or rule.op not in ('clean', 'join') or not 1 <= len(rule.reads) <= 8
                or any(type(d) is not str or d not in names for d in rule.reads)):
                raise ValueError('invalid action/dependency')
        if type(omit) is not tuple or any(type(x) is not tuple or len(x) != 2
            or x[0] not in rules or x[1] not in rules[x[0]].reads for x in omit):
            raise ValueError('invalid omission')
        for data in sources.values():
            data.decode('utf-8')
        # Validate the WHOLE static graph before mutating caches.
        color, order = {}, []
        def visit(name):
            if color.get(name) == 1:
                raise ValueError('cycle')
            if color.get(name) == 2:
                return
            color[name] = 1
            if name in rules:
                for dep in rules[name].reads:
                    visit(dep)
            color[name] = 2
            order.append(name)
        for name in sorted(names):
            visit(name)
        # Immutable snapshot; mutation during a real build is outside this model.
        source_copy = dict(sources)
        values, events = {}, []
        def obtain(name):
            if name in values:
                return values[name]
            if name in source_copy:
                values[name] = source_copy[name]
                return values[name]
            rule = rules[name]
            inputs = [obtain(dep) for dep in rule.reads]
            key = digest(encode(['model-v1', name, rule.op,
                [[dep, digest(b)] for dep, b in zip(rule.reads, inputs)
                 if (name, dep) not in omit],
                tool if track_tool else None,
                separator if track_env else None]))
            hit = key in self.action_cache
            if hit:
                out_hash = self.action_cache[key]
                if out_hash not in self.cas or digest(self.cas[out_hash]) != out_hash:
                    raise ValueError('missing/corrupt CAS object')
                output = self.cas[out_hash]
            else:
                output = evaluate(rule, inputs, tool, separator)
                if len(output) > 1000000:
                    raise ValueError('model output limit')
                out_hash = digest(output)
                self.cas[out_hash] = output
                self.action_cache[key] = out_hash
            values[name] = output
            events.append(dict(name=name, hit=hit, key=key,
                               output_hash=out_hash, output=output.decode()))
            return output
        output = obtain(target)
        return dict(output=output, values=values, events=events)


def needs_timestamp_rebuild(output_time, input_times):
    """Only the ordinary timestamp test, not a complete GNU Make emulator."""
    return output_time is None or any(t > output_time for t in input_times)


def example():
    return ({'a.src': b'2 # first', 'b.src': b'3', 'shared.h': b'7'},
            {'a.o': Action(('a.src', 'shared.h'), 'clean'),
             'b.o': Action(('b.src', 'shared.h'), 'clean'),
             'app': Action(('a.o', 'b.o'), 'join')})


if __name__ == '__main__':
    src, rules = example()
    b = Builder()
    for label, edit in [('cold', None), ('warm', None),
                        ('comment', ('a.src', b'2 # new comment')),
                        ('value', ('a.src', b'8'))]:
        if edit:
            src[edit[0]] = edit[1]
        r = b.build(src, rules, 'app')
        print(label, [(e['name'], 'hit' if e['hit'] else 'run')
                      for e in r['events']], r['output'])
```

## 完整实验与作者自测代码

把下段保存为同目录下checks/experiments.py，运行python checks/experiments.py。它只在这份自建实验包的checks目录写experiments.json，不触碰工程。该测试是作者自校，不冒称独立验收。

```python
from pathlib import Path
import sys,json,random,copy,itertools
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build_lab import *

def brief(r):
 return dict(output=r['output'].decode(),events=r['events'],runs=sum(not e['hit'] for e in r['events']))
def run():
 src,rules=example();b=Builder();seq=[]
 for label,edit in [('cold',None),('warm',None),('comment',('a.src',b'2 # changed')),('value',('a.src',b'8')),('header',('shared.h',b'9')),('rollback',('shared.h',b'7'))]:
  if edit:src[edit[0]]=edit[1]
  seq.append(dict(label=label,**brief(b.build(src,rules,'app'))))
 cases={}
 for what,kw in [('dependency',dict(omit=(('a.o','shared.h'),))),('environment',dict(track_env=False)),('tool',dict(track_tool=False))]:
  s,r=example();cache=Builder();cache.build(s,r,'app',**kw)
  args={}
  if what=='dependency':s['shared.h']=b'9'
  if what=='environment':args['separator']='/'
  if what=='tool':args['tool']='cc2'
  old=cache.build(s,r,'app',**args,**kw);fresh=Builder().build(s,r,'app',**args)
  assert old['output']!=fresh['output']
  cases[what]={'cached':brief(old),'fresh':brief(fresh)}
 rng=random.Random(20261023);comparisons=0
 def oracle(s,r,n,tool,sep):
  # Uncached, explicit interpreter independent of evaluate().
  if n in s:return s[n]
  a=r[n];parts=[oracle(s,r,x,tool,sep).decode() for x in a.reads]
  if a.op=='clean':parts=[x.partition('#')[0].strip() for x in parts];sep='|'
  return (tool+':'+sep.join(parts)).encode()
 for trial in range(250):
  sources={f's{i}':str(rng.randrange(20)).encode() for i in range(3)};rs={}
  for j in range(rng.randint(1,7)):
   names=list(sources)+list(rs);rs[f't{j}']=Action(tuple(rng.sample(names,min(len(names),rng.randint(1,3)))),rng.choice(['clean','join']))
  target=list(rs)[-1];cache=Builder()
  for step in range(16):
   k=rng.choice(list(sources));sources[k]=(str(rng.randrange(20))+rng.choice(['',' # note'])).encode();tool=rng.choice(['cc1','cc2']);sep=rng.choice([';','/'])
   r=cache.build(sources,rs,target,tool,sep)
   assert r['output']==oracle(sources,rs,target,tool,sep)
   for name,value in r['values'].items():assert value==oracle(sources,rs,name,tool,sep)
   warm=cache.build(sources,rs,target,tool,sep);assert all(e['hit'] for e in warm['events'])
   comparisons+=1
 # A tiny exhaustive change sequence exercises version return/reuse.
 exhaustive=0
 for change in itertools.product(range(3),repeat=5):
  s,r=example();cache=Builder()
  for v in change:
   s['a.src']=str(v).encode();got=cache.build(s,r,'app');assert got['output']==oracle(s,r,'app','cc1',';');exhaustive+=1
 s,r=example();c=Builder();c.build(s,r,'app');snapshot=copy.deepcopy((c.action_cache,c.cas));r['x']=Action(('x',),'clean')
 try:c.build(s,r,'app');raise AssertionError('cycle accepted')
 except ValueError:pass
 assert snapshot==(c.action_cache,c.cas)
 bad=[({}, {},'x'),({'x':b'1'},{'x':Action(('x',),'clean')},'x'),({'x':b'1'},{'y':Action(('z',),'clean')},'y'),({'x':b'1'},{'y':Action(('x',),'bad')},'y')]
 for a in bad:
  try:Builder().build(*a);raise AssertionError('invalid accepted')
  except ValueError:pass
 s,r=example();c=Builder();c.build(s,r,'app');first=next(iter(c.cas));c.cas[first]=b'corrupted'
 try:c.build(s,r,'app');raise AssertionError('tamper accepted')
 except ValueError:pass
 return dict(sequence=seq,failures=cases,tests={'random_builds':comparisons,'exhaustive_builds':exhaustive,'cycle_reject_before_mutation':True,'invalid_graphs':4,'tamper_reject':True},timestamp={'touch':needs_timestamp_rebuild(10,[11]),'same_mtime_changed_bytes':needs_timestamp_rebuild(10,[10])})
if __name__=='__main__':
 out=run();Path(__file__).with_name('experiments.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(out['tests']);print([(x['label'],x['runs']) for x in out['sequence']])
```



## 来源与素材权利

参见[来源、素材权利与 AI 辅助说明](sources.md)。
