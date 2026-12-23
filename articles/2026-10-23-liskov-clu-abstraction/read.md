# 把栈从数组换成链表，使用它的代码为什么可以不改？

## 1｜撤销功能里的那一行，真的只改自己吗？

社团工具用列表记撤销操作。准备换个存法才发现，十几个地方自己找列表末尾，还有一个会直接清空。新容器不难写，难的是没人知道这几处各自依赖了什么。我们拿两个整数栈做一次替换实验，再对照 CLU 为什么把边界交给语言处理。这是 Python 教具，不是历史运行时。

![图1](images/01-boundary.png)

图1：接口外的调用者只依赖公开契约；箭头表示调用关系，不是内存指针。

## 2｜先告诉调用者，盘子怎样放怎样取

从底到顶写成序列，(3,7,9) 的顶是 9。新栈为空；push 放一个整数到末尾并返回 None；peek 看顶不拿，pop 拿走并交回顶，size 数有几个，snapshot 抄成底到顶不可变元组。

空栈不能凭空给出一个数：peek 和 pop 都抛 EmptyStack，状态不变。只收 Python 的 exact int，布尔、浮点、字符串和容器都要在修改前拒绝。这样不会把可变元素如何复制的另一个问题混进来。调用者先拿到这份规矩，并不知道后面会选哪种结构。

![图2](images/02-contract.png)

图2：这份自定的顺序整数栈契约；只接受exact int，不含布尔值，空栈错误不改变状态。

## 3｜用列表做时，顶就在末尾

内部存 [3,7,9]，末尾一格是顶；append 添一个，pop 拿走最后一个。把列表抄成元组就得到了我们承诺的序列：AF_A(a)=tuple(a)。这里 AF 叫抽象函数，是一条翻译规则；比较两份代码时要比译出来的栈，不是比它们手里的容器长得像不像。

![图3](images/03-array.png)

图3：数组式表示的逻辑顺序是底到顶；示意不显示容量、地址或Python实际内存布局。

## 4｜换作链头，顶跑到了另一头

链式的 9 指着 7，7 指着 3。压入新值就把新节点接在最前，弹出只要换掉 head。沿 tail 读出来是 9、7、3，翻成抽象序列时反过来，仍然是 (3,7,9)。这个翻译是 AF_B。实现另记长度 n，回答 size 不必数完整条链。到这里，一份从末尾改，另一份从开头改，却能先对上同一张底到顶的清单。

![图4](images/04-linked.png)

图4：链头为栈顶，箭头为tail引用；抽象函数反转沿链值序列，与数组表示得到同一状态。

## 5｜两条路线每走一步，都得在同一点碰头

从满足不变量的内部状态 r 出发，先翻成 q，再按契约操作；或者先让程序改 r，最后翻译。两路最后必须得到同一个 q′，而且返回值或错误也得一致。还要确认新 r′ 没破坏内部条件，否则下次无法继续翻译。

试压 x：新链的头变成 x，后面还是旧链。翻过来正好让 x 落在旧序列的末尾。弹出时拿走头，也就是删去翻译后的末位。空栈报错而不动。新栈在两边都是空，往后每步维持同样关系，由此能覆盖任何有限的顺序调用，甚至下一步依赖刚刚读到的结果。时间、反射、地址、并行、资源耗尽不在这份观察里。

![图5](images/05-commute.png)

图5：表示独立的教学交换图：在不变量成立时，具体操作映射到契约操作；状态相同还不够，观测也须匹配。

## 6｜实际做五步，别只对最后一行

push(3)、push(7) 先后给 None。peek 交出 7 时盘子还在；下一次 pop 还会拿到 7，才剩 size=1。五步结束，快照为 (3,)。

这种过程记录比终点有用。要是 peek 偷偷把值拿掉，后面某次 push 又恰好补回来，只查最后会漏掉错。即使两个实现每步都一样，还可能像两个人抄错同一份答案。契约的那张独立清单不能丢。

![图6](images/06-trace.png)

图6：真实模型示例的五步观测；peek不删除元素，pop之后size为1。

## 7｜没有东西可撤销，不能随便返回一个 0

界面已经用 EmptyStack 走“没有记录”的分支。如果另一个实现返回 0，程序反而以为读到了一个合法值。异常类别和故障是否改状态，都是能被用户看到的区别。这个例子没把行号、回溯栈或诊断文字也签进契约；真要保证这些，替换前也得拿来比较。

![图7](images/07-error.png)

图7：空栈错误的种类与不改状态的行为都受契约约束；本模型不承诺异常堆栈文本相同。

## 8｜下次 size 说得准，靠这次 pop 别漏掉一笔

链必须有限、无环，值都属 exact int；n 要和实际节点数一致。空链 head=None、n=0。push 在头上接一格，同时把数加一；pop 拿掉头，同时减一；其他观察不改东西。

若头取对了却漏减 n，pop 看来没错，size 却多报了一项。封装的好处不是编译器替你猜出了所有逻辑，而是把这笔账交给少数几处操作维护，查错不用从每个调用者开始。

![图8](images/08-invariant.png)

图8：链式表示的三个教学不变量；漏减计数会造成操作间不一致，类型边界本身无法排除这种逻辑错误。

## 9｜只看内部，也可能把替换这件事做死

为了省事向外提供内部列表，调用者就会以为自己能直接清空。即使没人清空，只要有人认定最后一格就是顶，换成链头也会碰壁。Python 下划线靠约定而不是强制隔离；本文故意让越界的例子失败，说明守约前提，不把它冒充成 CLU 类型规则或安全沙箱。

![图9](images/09-leak.png)

图9：故意越界的Python反例；下划线前缀只是约定，不是CLU静态封装机制或安全沙箱。

## 10｜两个变量，还是同一叠盘子

把 s 另叫 alias，没有新建第二叠。s 压 4，alias 弹掉，s 查 size 当然是 0。问题不在有没有两个名字，而在两个名字能通过什么操作改同一个对象。扩展到多栈证明时，不能给每个变量只贴一个序列，还要保存身份对应和共享关系。本文检查了单栈和个别共享情形，不声称验证任意对象图。

![图10](images/10-alias.png)

图10：本模型允许栈对象别名；公开操作造成共享状态变化不等于向外暴露list或链节点。

## 11｜要给人看什么，可以专门定一扇窗

先从 snapshot 拿走 (3,)，再压入 7。手上那份仍只有 3，新快照才是 (3,7)。不论下面的容器是什么，都可以交出同样的整数元组。若允许可变 list 当元素，元组内的引用也许还指着原对象，冻结外壳不够。要共享、要复制还是要禁止修改，需要另写约定。

![图11](images/11-snapshot.png)

图11：snapshot是额外公开的抽象观测，返回底到顶序列；整数不可变，旧快照不随后续push变化。

## 12｜观察一样，花的时间未必一样

链式的压、弹、看顶、读长度只动少数字段；要抄快照就得走 n 项。动态数组在末尾添加通常摊还 O(1)；末尾弹出也要把可能的收缩算进去。读顶和大小为 O(1)，抄快照 O(n)。这用的是数据结构的常用成本模型，不是对 Python 回收、分配和大整数的实时保证。

若调用端明写了硬时限、文件格式或并发约定，这些就是它有权观察的东西。不能凭一组整数返回相同就签字说它都一样。

![图12](images/12-cost.png)

图12：抽象动态数组与链式结构的常见成本模型；Python运行时分配、回收和整数大小不视为严格常数时间保证。

## 13｜把 CLU 论文的那一小段放到桌上

按 Liskov 的 1992 年回顾，早期探索在 1972—1973 年，她也记下 Zilles 和团队同事的贡献；CLU 从 cluster 得名。[1] 图 13 的原例不是栈，是整数集合。cluster 的头部列可用操作，rep 才交代内部数组。读者可以顺着排法看出哪里是公共承诺，哪里只给实现者看。

1976 年说明把这种分工放到类型规则里：外部使用抽象类型，内部借 cvt 在参数或返回的边界上切换到 rep。[2] 这与靠大家不碰下划线不同。两个 Python 栈同放一份脚本只是为比较；历史 CLU 在一个程序里同一类型只采用一种实现。[1]

![图13](images/13-original-cluster.png)

图13：Barbara Liskov《A History of CLU》(MIT/LCS/TR-561, 1992)印刷页9图3-1代码区局部；只摘必要结构，原版权保留，非通用开放或商业授权。

## 14｜这件事不用先谈谁继承谁

回顾明说 CLU 并没有继承机制。[1] 数组栈不用从链栈派生，也能遵守同一约定。封装问能从哪里访问；换表示问有没有改掉调用者看得见的行为；继承另有代码复用和类型关系的问题。把这三件事放在各自的位置，才不会拿一组栈测试给所有子类背书。

![图14](images/14-distinctions.png)

图14：以问题划分概念，不把这个表示独立的例子偷换成现代类继承或完整行为子类型理论。

## 15｜最后请计算机多对几张清单

每次从空栈起步，选择 push(0)、push(1)、pop、peek、size 中一个，枚举长度零到六，共 19,531 条。比每一步的返回或错误，再对最终快照。另验非法元素、别名、快照和空栈，连同同一客户端把 [3,7,9] 逆序取成 [9,7,3]。附带脚本用 Python 标准库；本地有限轨迹通过，不能抵消证明义务，更不是 CLU 编译器的验收。

可以删掉链式 pop 的长度更新，再找一条最短能发现问题的轨迹；或在本地教具里让空栈返回 0，看看错误分支怎么消失。

![图15](images/15-tests.png)

图15：作者可复现实验的穷举范围是19531条有限轨迹，此外有两组实现边界测试；不是全输入证明。

```python
"""Original sequential integer-stack model, not a CLU implementation.
Private attributes are a Python convention, not an access-control boundary.
"""
from dataclasses import dataclass
from itertools import product

class EmptyStack(Exception):
    pass

def integer(x):
    if type(x) is not int:
        raise TypeError('exact int required')

class ArrayStack:
    def __init__(self):
        self._items = []
    def push(self, x):
        integer(x)
        self._items.append(x)
    def pop(self):
        if not self._items:
            raise EmptyStack('empty')
        return self._items.pop()
    def peek(self):
        if not self._items:
            raise EmptyStack('empty')
        return self._items[-1]
    def size(self):
        return len(self._items)
    def snapshot(self):
        return tuple(self._items)

@dataclass(frozen=True)
class _Node:
    value: int
    tail: object

class LinkedStack:
    def __init__(self):
        self._head = None
        self._n = 0
    def push(self, x):
        integer(x)
        self._head = _Node(x, self._head)
        self._n += 1
    def pop(self):
        if self._head is None:
            raise EmptyStack('empty')
        x = self._head.value
        self._head = self._head.tail
        self._n -= 1
        return x
    def peek(self):
        if self._head is None:
            raise EmptyStack('empty')
        return self._head.value
    def size(self):
        return self._n
    def snapshot(self):
        out, node = [], self._head
        while node is not None:
            out.append(node.value)
            node = node.tail
        return tuple(reversed(out))

def apply(stack, op):
    name, arg = op
    try:
        if name == 'push':
            stack.push(arg)
            return ('ok', None)
        if name == 'pop':
            return ('ok', stack.pop())
        if name == 'peek':
            return ('ok', stack.peek())
        if name == 'size':
            return ('ok', stack.size())
        if name == 'snapshot':
            return ('ok', stack.snapshot())
        raise ValueError('unknown operation')
    except EmptyStack:
        return ('empty', None)

def run(factory, ops):
    s = factory()
    return [apply(s, op) for op in ops], s.snapshot()

def client(factory, values):
    s = factory()
    for x in values:
        s.push(x)
    out = []
    while s.size():
        out.append(s.pop())
    return out

def self_test():
    alphabet = [('push',0),('push',1),('pop',None),('peek',None),('size',None)]
    traces = 0
    for length in range(7):
        for ops in product(alphabet, repeat=length):
            assert run(ArrayStack, ops) == run(LinkedStack, ops)
            traces += 1
    for factory in [ArrayStack, LinkedStack]:
        s = factory(); alias = s
        s.push(4); assert alias.pop() == 4 and s.size() == 0
        for value in [True, 1.5, '2', None, []]:
            before = s.snapshot()
            try: s.push(value)
            except TypeError: pass
            else: raise AssertionError('accepted invalid element')
            assert s.snapshot() == before
        s.push(3); old = s.snapshot(); s.push(7)
        assert old == (3,) and s.snapshot() == (3,7)
        assert client(factory, [3,7,9]) == [9,7,3]
        for op in [('pop',None),('peek',None)]:
            empty = factory(); assert apply(empty,op) == ('empty',None)
            assert empty.snapshot() == ()
    return {'trace_pairs':traces, 'boundary_groups':2, 'status':'PASS'}

if __name__ == '__main__':
    print(self_test())
    print(run(ArrayStack,[('push',3),('push',7),('peek',None),('pop',None),('size',None)]))
```

## 16｜先约好外部能看见什么，再开始换

回到社团那个撤销功能，我会先找谁在拿走最后一份记录，谁只是想看一眼，谁在空栈时做提示。先把这三种需求变成能单独核对的操作，再动里头的容器。把本地模块改成远程的话，还会新增超时、重试和并行，不在这一页栈例的承诺里。真正能省下全项目一起改的，是一句双方都能拿来对账的约定。

![图16](images/16-questions.png)

图16：四个可迁移到真实模块设计的问题；若外部依赖未列明，不能只凭同名方法声称安全替换。

## 来源、图像用途与范围

[1] Barbara Liskov, *A History of CLU*, MIT/LCS/TR-561, April 1992：[MIT原PDF](https://publications.csail.mit.edu/lcs/pubs/pdf/MIT-LCS-TR-561.pdf)。核读的是早期历史、模块独立、cluster结构及继承界限相关段落，实际查看印刷页9图3-1；没有声称逐页精读全部31页。图13仅引用该图代码区的小幅局部，用于逐项评论cluster结构，保留作者、题名、年份、页码、图号与链接，不复制整页/整篇。原版权归相应权利人；这是本篇必要的有限教学评论引用，不是开放许可、官方授权或商业素材许可。单独再利用原图仍需评估相应用途与权利。

[2] Barbara H. Liskov, *An Introduction to CLU*, CSG Memo 136, February 1976：[MIT原PDF](https://csg.csail.mit.edu/pubs/memos/Memo-136/Memo-136.pdf)。核读扫描页1—9相关段落，并对照原页确认cvt/类型边界；不把OCR当无误源码，不复制其完整程序，也不声称运行历史CLU。[3] Liskov、Snyder、Atkinson、Schaffert，*Abstraction Mechanisms in CLU*：[MIT所存一页摘要](https://csg.csail.mit.edu/pubs/memos/Memo-144/Memo-144.pdf)。仅用于确认四作者署名与摘要范围；该文件不是全文，未据它声称读过完整论文。

除图13原小图外，15张图、整数栈模型、数值轨迹与解释为原创教学制作。使用AI辅助撰文和程序绘图。整篇没有复刻人物肖像，也没有把官方图用作生成参考。

---



## 短篇导读｜调用者看的，是盘子还是架子？

列表的末尾和链条的头都能当栈顶。push 两次后，peek 应交出第二次放进去的数，却不能偷偷拿走；pop 再交出同一个值，这才算两份实现都把约定做了。两个操作同名，不代表结果就相同；空栈的报错和状态是否会改变，也得记在规则里。

一旦有人开始依赖列表布局，想换成链就得连外头一起改。反过来，一个对象可以有两个名字；只要修改都走公开操作，共享未必是坏事。CLU 的类型规则比 Python 下划线约定严格得多，图中的原论文代码只截取了结构部分，不能拿作开放素材。

例子测了 19,531 条有限调用序列，不等于测尽所有轨迹；性能、并发和资源失败也没被这套实验证明。其他原图和许可边界见正文。本节不增补授权。

---

[来源、AI 辅助与许可范围](sources.md)
