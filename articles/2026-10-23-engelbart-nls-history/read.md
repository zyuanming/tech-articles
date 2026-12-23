# 1968 年的 NLS 如何让人用链接组织文档、协作修改内容？

两个人一起改展览路线，最费事的可能不是敲字，而是先确认「我们说的是同一段吗？」你报第八行，我昨天把它挪走了。如果我才改完，你又按旧稿交上来，该听谁的？把这几个问题带去看 NLS，比只盯着那只木壳鼠标更有意思。

## 一、先看看是谁在台上工作

1968 年 12 月 9 日，Engelbart 和 SRI 团队在旧金山的 FJCC 演示 NLS。这是机构索引的日期；演示屏幕的提纲写的是 12 月 8 日，两份材料并不一致。仅凭这个差别不能推断另有一场演示。

配套论文由 Douglas Engelbart 和 William English 署名。索引也列出演示和制作的参与者，除了 English，还有 Jeff Rulifson 和 Bill Paxton 等。论文的方向是增强知识工作的能力，所谈的不只是设备，还是人怎样组织材料、找到材料、同别人讨论。下面拿新写的校园展览模型推演这些问题，不把它当成原机器。

![图1](images/01-question.png)
图1｜三条阅读问题是一条解释框架，不是演示原始画面或逐字台词。

![图2](images/02-roles.png)
图2｜角色依据原论文署名及官方交互索引的贡献段，未把团队成果归给单一发明者。

## 二、给八条资料摆个位子

把“路线”和“值班”归到“校园展览”下面；北门入口和雨天方案放在路线里面。“待讨论”自成一项。一共八条。现在念 1.1.2，就相当于说：第一个顶层条目，进它第一个子项，再往下取第二项。

程序用一个有序的孩子列表来记每条的下一级。顶层可以有好几棵树，非根条目只有一个父项；另外的引用不参与这棵树。雨天方案另有名字 rain。1968 年论文的分层条目也区分会变的位置与随条目保留的名称；这里的字典、编号样式和中文内容都只是自造教具。

![图3](images/03-full.png)
图3｜模型视图实际输出：全文八条。

## 三、开会先看两条，散会还能找回八条

把深度限制为 1，桌上只有“校园展览”和“待讨论”；再展开一层才出现四条。不是资料缩水了，而是阅读到此为止，下次照样能打开。

再搜一个“雨”字。假如看到“参观路线”不含“雨”就直接跳过，那它底下的方案也一起失踪。程序照样走到孩子那里，只是不显示没命中的父项。因此结果只有 rain，而且仍叫 1.1.2。历史论文谈过截断、裁切和过滤；本程序按层、子串及 Unicode 码点处理，不量屏幕宽度，甚至可能拆开组合字符。

![图4](images/04-level1.png)
图4｜模型视图实际输出：深度=1，关键词=''，字符截取=None；被过滤掉的是视图，条目本身还在。

![图5](images/05-level2.png)
图5｜模型视图实际输出：深度=2，关键词=''，字符截取=None；切得再深，条目也没有减少。

![图6](images/06-filter.png)
图6｜模型视图实际输出：深度=None，关键词='雨'，字符截取=None；过滤只改变显示范围。

## 四、换了房间，备忘录要不要改？

把雨天方案挪到值班安排最末尾，雨天方案还是那一条，地址却从 1.1.2 换成了 1.2.3。上周发给同学的便条若只写旧地址，这会儿就过期了。模型的备忘录记的是键 rain，所以 follow("memo") 仍交给你那一项。

本例 rain 恰是叶子；选中有下级的项时，要搬走整棵支树。链接由字典按键查找，不根据正文里的相似字眼猜测。每个来源只保存一条链接，follow 也只走一步；链接即使成环也不会自动追下去。至于删除后怎样提醒、复制后指向谁，这个例子没有替我们作决定。

![图7](images/07-address.png)
图7｜移动前 rain 的位置是1.1.2；命名引用指向对象，而位置编号依赖结构。

![图8](images/08-move.png)
图8｜模型视图实际输出：全文八条。

![图9](images/09-stable.png)
图9｜模型将rain从route移到work末尾，位置改变为1.2.3，链接仍返回rain。

## 五、搬不了的时候，先别动旧稿

先回到移动前的快照，再试一件不该做成的事：让 plan 搬到自己的后代 rain 底下。按原来的 plan→route→rain 再添一段回到 plan，往下展开就永远在转圈。

move 会先找到整支的后代，看新父项是否已经在其中。若是，就抛 ValueError；此时旧父项里连一格都不能动。测试先存快照，再比拒绝后的结构，专门防“拒绝了，却已经拆掉半份”的结果。同父项下的合法移动则把整支排到末尾。这里要求调用者通过公开操作来维护结构，不把 Python 的 nodes、children、roots 当隔离边界。

![图10](images/10-cycle.png)
图10｜循环检查先于移除旧父项，拒绝动作必须保持原文档状态不变。

## 六、指到一条，不等于说清楚该做什么

论文工作站图里，显示器旁还有键盘、鼠标、五键手柄。原图只作核读，不随文复制。看着光标落在文字上，接下来的指令仍然没定：是改一字、挪一条，还是连子项一并搬走？指向、命令和反馈各有工作，鼠标只负责其中一部分。

让熟手做出精彩演示，不能就此推断新人上手不用时间。论文的训练和速度数据这里不转抄，也没有复测这些设备。

![图11](images/11-devices.png)
图11｜这是对设备分工的文字解释，不是描摹原照片，也不声称鼠标单独构成整个系统。

## 七、一张脸和一块文字区，能证明什么？

官方索引的第 3 卷从 4:46 起介绍协作支持。核过的静态预览同屏出现人脸和文字区，可以据此谈同屏呈现；单帧却没办法说明谁先动指针、后来怎样交接。论文还谈到将摄像画面混进显示并配合语音。本文没看完整运动片段，不拿索引当连续录像。

换回我们的桌子：甲只打开第一层，乙正在看第二层，两人的列表不一样，却都读同一个 Document。这里仅有进程内共享对象。看同一份材料、怎样控制显示、同时提交修改，原本就是三件可以分开设计的事。它不说明当年的通信协议，更没模拟断线或延迟。

![图12](images/12-channels.png)
图12｜将视频交流、共享材料和编辑规则分开分析；历史链路延迟与协议都没有测量。

![图13](images/13-views.png)
图13｜两个读者的视图不同并不意味着两份底层副本；这只是本地模型，不是复制一致性协议。

## 八、两个人都拿着昨天的稿

甲乙各自读到 rain 版本 0。甲交“东侧连廊”，乙交“西侧连廊”。如果第二条写入直接盖过第一条，第一个人的工作就悄悄没了。这里给每次提交带上读到的版本；“核编号、写文字、加版本”在模型中作为一次串行操作。甲先到，写成版本 1；乙还是报 0，被拒。所以程序输出 True、False，留的是东侧。

拒绝不是说西侧建议不好：乙应先读到甲的改动，再决定合并意见还是撤回。四人都持版本 0 的 24 种先后次序，都是首位成功。这个场景由本文新写，不能拿来声称 NLS 实施了相同控制。多线程若把检查与更新拆开、跨机崩溃或消息迟到，这个模型都没处理。

![图14](images/14-conflict.png)
图14｜原程序真实输出为 True、False；该版本检查是自写的，不声称是 NLS 所用机制。

![图15](images/15-versions.png)
图15｜模型只串行处理一个条目的版本条件更新，既不自动合并两人的意图，也不是无锁或分布式算法。

## 九、程序只为它做过的检查作证

测试生成 200 棵随机树、尝试 6,000 次移动：拒绝 1,038 个会造环的请求，其余流程逐节点验证深度与地址长度共 99,240 次。深度取自另算的父指针链，而不是调用待测输出再比一次。零层、空截取、仅孩子匹配及 24 种提交次序也进了测试。这是 Python 模型的证据，不是 1968 年的测试记录。

walk 的成本要把所有输出地址的长度加到一起；一条极深的链可达 O(n²)。move 收集后代还要在旧父列表里找位置，最坏 O(n) 时间和辅助空间；view 先走 walk，再付文本搜索与输出代价。读写按常见哈希表假设找键，但字符串和越来越大的版本数也要花成本；此处没有性能实测。

回到那场展览：工具不替人决定哪条连廊通行；它可以让我们即使看着不同层级，也能找到同一条提议，并知道手里的稿子是否已经过时。这比打字快了几倍更值得我留意。

![图16](images/16-boundary.png)
图16｜这些计数来自 Python 模型的真实测试，不是 1968 系统性能或历史实验数据。

## 完整可运行核心代码

保存为nls_lab.py，运行python nls_lab.py。本文只附核心代码；上述示例只依赖标准库。

```python
"""Original teaching model; not NLS source, protocol, or emulator. Python 3."""
from dataclasses import dataclass, field

@dataclass
class Node:
    text: str
    children: list = field(default_factory=list)
    version: int = 0

class Document:
    def __init__(self):
        self.nodes = {}
        self.roots = []
        self.links = {}

    def add(self, key, text, parent=None):
        if not isinstance(key, str) or not key or key in self.nodes:
            raise ValueError('fresh nonempty string key required')
        if not isinstance(text, str):
            raise ValueError('text must be str')
        if parent is not None and parent not in self.nodes:
            raise ValueError('missing parent')
        self.nodes[key] = Node(text)
        (self.roots if parent is None else self.nodes[parent].children).append(key)

    def walk(self):
        """Preorder tuples: (stable key, positional address tuple, depth)."""
        result = []
        stack = [(k, (i+1,), 1) for i,k in reversed(list(enumerate(self.roots)))]
        while stack:
            key, address, depth = stack.pop()
            result.append((key, address, depth))
            stack.extend((k, address+(i+1,), depth+1)
                         for i,k in reversed(list(enumerate(self.nodes[key].children))))
        return result

    def move(self, key, parent=None):
        """Append entire branch to new parent's end; reject cycles before mutation."""
        if key not in self.nodes or (parent is not None and parent not in self.nodes):
            raise ValueError('missing node')
        descendants = set()
        todo = [key]
        while todo:
            k = todo.pop(); descendants.add(k); todo.extend(self.nodes[k].children)
        if parent in descendants:
            raise ValueError('cycle')
        container = self.roots if key in self.roots else next(
            n.children for n in self.nodes.values() if key in n.children)
        container.remove(key)
        (self.roots if parent is None else self.nodes[parent].children).append(key)

    def view(self, max_depth=None, keyword='', chars=None):
        if max_depth is not None and (type(max_depth) is not int or max_depth < 0):
            raise ValueError('nonnegative depth')
        if not isinstance(keyword, str):
            raise ValueError('keyword must be str')
        if chars is not None and (type(chars) is not int or chars < 0):
            raise ValueError('nonnegative chars')
        return [(k, a, self.nodes[k].text if chars is None else self.nodes[k].text[:chars])
                for k,a,d in self.walk()
                if (max_depth is None or d <= max_depth) and keyword in self.nodes[k].text]

    def link(self, source, target):
        if source not in self.nodes or target not in self.nodes:
            raise ValueError('missing endpoint')
        self.links[source] = target

    def follow(self, source):
        return self.links[source]  # KeyError if no link: deliberately explicit.

    def read(self, key):
        n = self.nodes[key]
        return n.text, n.version

    def edit(self, key, expected, text):
        """Serialized server operation; no real concurrency or automatic merge."""
        if type(expected) is not int or expected < 0 or not isinstance(text, str):
            raise ValueError('bad version or text')
        n = self.nodes[key]
        if expected != n.version:
            return False
        n.text = text; n.version += 1
        return True

def example():
    d=Document()
    for k,t,p in [('plan','校园展览',None),('route','参观路线','plan'),
                  ('north','北门入口','route'),('rain','雨天改走连廊','route'),
                  ('work','值班安排','plan'),('alice','小林周六值班','work'),
                  ('bob','小周周日值班','work'),('memo','待讨论',None)]:
        d.add(k,t,p)
    d.link('memo','rain')
    return d

if __name__ == '__main__':
    d=example(); print(d.view(max_depth=2))
    d.move('rain','work'); print(d.follow('memo'),d.walk())
    old,version=d.read('rain')
    print(d.edit('rain',version,'改走东侧连廊'))
    print(d.edit('rain',version,'改走西侧连廊'))  # stale write rejected
```



## 短读版｜报行号之前，先确认是不是同一条

展览的八条资料，开会不用一次全铺出来。深度设为一层，桌面上留下两条，下次照样能展开。有同学把雨天方案从 1.1.2 挪到 1.2.3，按行号写的提醒要重查，按 rain 这个键保存的引用却仍能找到它。

两个人都拿版本 0 交稿时，本地教具让先到的改成版本 1，后到的必须先读更新。这是为了看清覆盖问题而写的串行规则，不是历史 NLS 的并发机制。原论文是 Engelbart 与 English 合著，团队还有多位成员；这里只核过原论文相关段落与索引静帧，没看完整影片。16 图是原创解释或模型输出，不仿历史屏幕。

代码只有 Python 3 标准库，不处理删除、复制、网络、授权、保存、并行或自动合并。键只在这一份文档有效，内部结构须通过模型的方法维护。

## 来源与素材权利

参见[来源、素材权利与 AI 辅助说明](sources.md)。
