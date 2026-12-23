# 算术编码：一整串消息为什么可以用区间里的一个数表示？
## 从三次切分到真正发得出去的比特

你给朋友三个字母：BAC。朋友倒不觉得奇怪，直到你说，你准备发给他的只有 0.625。那他怎么知道这个数说的是 BAC，不是 BAA，也不是一串更长的字母？

让这件事成立的不是 0.625，而是两个人先约定好怎样分地盘：从 0 到 1，每读到一个字母，就在眼下这块地盘里再切三份。B 决定第一刀留哪块，A 决定第二刀，C 决定第三刀。最后你给出的位置，朋友沿着同样的刀口，依次辨认自己在哪一边。

真正费劲的是把这个位置发出去：它得写几位，走完几刀才算结束，机器用整数还能不能分清边界？数字从 BAC 这个虚构例子里长出来，不代表任何真实文件的字母分布。

![图1](images/01-message-path.png)

图1｜BAC 在这里是一条逐步选择子区间的路径，并非三个独立码字。末尾只要定位到属于这条路径的区域，就能反向识别消息。

## 约好的第一刀，刚好压在线上

先抄一遍双方要用的表：A 占一半，B 占三成，C 占两成，依这个顺序排。每一轮都照这张表办，不因为已经看到某个字母就改概率。

- A：1/2，分到 `[0, 0.5)`。
- B：3/10，分到 `[0.5, 0.8)`。
- C：1/5，分到 `[0.8, 1)`。

如果你把位置正好发成 0.5，第一个字母必须判成 B。因此区间左端算进去，右端不算，这就是左闭右开：0.5 给 B，0.8 给 C，1 谁也不给。顺序同样是协议的一部分。份额完全一样、摆放顺序不同，两张表依旧读不出同一段内容。

![图2](images/02-model-boundaries.png)

图2｜概率决定每段的宽度，累计概率决定边界。A 的右边界是 0.5，A 加 B 的右边界是 0.8；边界点只交给右侧那一段。

## 切下一刀时，别回到起点

第一刀选 B，手上留下 `[0.5,0.8)`。它的宽度只剩 0.3。第二刀若回到整条数轴去找 A，刚才选中的 B 就白选了。要改用尺子量这 0.3，在现有地盘里切 50%、30%、20%：

- BA 宽 `0.3×0.5=0.15`，从 0.5 排到 0.65。
- BB 宽 `0.3×0.3=0.09`，从 0.65 排到 0.74。
- BC 宽 `0.3×0.2=0.06`，从 0.74 排到 0.8。

于是第二刀留下 BA 的 `[0.5,0.65)`。第三刀找 C，要在这宽 0.15 的地盘里留最后两成。跨过前面的八成，左端是 `0.5+0.15×0.8=0.62`；走完整段，右端是 `0.5+0.15×1=0.65`。至此，BAC 的地址范围就是 `[0.62,0.65)`。

![图3](images/03-nested-subdivision.png)

图3｜三轮切分使用同一份比例，但尺子每轮换成当前区间。放大后的各行并非共用一个全局长度尺度；端点数值保留了它们的真实位置。

0.625、0.63、0.64 都能作为地址，偏偏 0.65 不行。它越过的是一条归属线，按三步解码会读成 BBA。

## 朋友拿到 0.625 以后

站到朋友那一边。他知道要读三个字母，也知道 A、B、C 怎么排，但只拿到 0.625。查第一张表，位置属于 B。接着没必要把 BA、BB、BC 的所有端点再写一遍。把 B 那段平移到从 0 开始，再除以宽度，就又可以拿第一张表来查。做两遍：

1. 在 B 里面的位置是 `(0.625−0.5)÷0.3=5/12≈0.4167`。查表，这次选 A。
2. 在 A 里面的位置是 `(5/12−0)÷(1/2)=5/6≈0.8333`。查表，这次选 C。

读满三个符号就收手。这里三个坐标是在缩放同一个位置，不是另外收到了两个数。如果两人的表误配成 A=0.2、B=0.5、C=0.3，同一个 5/8 反而会读出 BCB。

![图4](images/04-inverse-coordinates.png)

图4｜解码每次先判断所在分区，再换成该分区内的局部坐标。`5/8→5/12→5/6`，依次落在 B、A、C；这不是三个不同的传输数。

## 用第一次分叉认出消息

把 BA 和 BB 写在一起看：第一刀没有分出输赢，但第二刀落在 B 区域的不同部分。以后无论再切多少次，它们都不会翻回隔壁。一般地，两条等长消息在第一个不同字母处就会分开，正是因此，一个地址不可能同时解成两条不同的等长消息。

如果把 BA 和 B 相比，情况就翻过来了：BA 本来就在 B 里面。问题不是切得不够细，而是接收者得有理由知道，自己究竟应该走几步。

![图5](images/05-disjoint-paths.png)

图5｜两符号消息形成九块互不重叠的区域。BA 与 BB 的第一步相同，在第二步分开；BA 与 CA 则第一步已经分开。箭头表示选择，不表示时间或概率流动。

## 发一个点，还是发一整格？

0.625 确实能写成二进制 0.101：`1/2+0/4+1/8=5/8`。可是发三个字符 `101`，究竟是说「后面全是零」，还是说「接下来还可能接一串别的位」？前者指一点，只有在双方明确这三位到哪结束、下一位起如何处理的情况下才有意义。

我们让例子用更严格的规则：发一个前缀，后面允许接任意位，只要**整段对应的小格**都留在 BAC 的 `[0.62,0.65)`。发 `101`，左端是 5/8，右端是 6/8，跑得太远；换成 `10100`，区间是 `[20/32,21/32)=[0.625,0.65625)`，仍越过右线。加一位得到 `101000`，小格是 `[40/64,41/64)=[0.625,0.640625)`，这才完全放进去。

![图6](images/06-point-versus-prefix.png)

图6｜一个点落在目标里，不等于它的短前缀覆盖范围也全在目标里。五位区域从右侧越界，六位区域才完整放进去；图中各行共用同一局部数轴。

m 位前缀对应宽为 2⁻ᵐ 的半开格。像 0.1 和 0.01111…… 这种二进制边界，用右格包含左端的约定消除歧义，不再把无限尾随 1 算进左格。完整小格只是本文使用的教学终止方案。

## 为什么 0 可以读很久？

上面的规则解决「发什么位置」，还没解决「读多久」。地址 0 可以读成 A，也可以读成 AA 或 AAA，这三个区间分别是 `[0,1/2)`、`[0,1/4)`、`[0,1/8)`。想停在第一格，最直白的办法是在开头报数量。数量字段当然也算载荷之外的费用。

如果发送时不方便报数量，可以在表里添个特殊结束符 EOF，让接收者遇到它再停，且不输出 EOF 本身。别把 EOF 当作文件里一个普通字节；它是算法约定的新符号，得在分区里有自己的位置。

![图7](images/07-termination.png)

图7｜左边的嵌套区间说明，数本身不携带“停在第几轮”的意思。右边给出两种补充约定：独立长度字段，或进入模型并消耗概率份额的 EOF。

例如把频数改成 A、B、C、EOF 对应 `5、3、1、1`。总数仍是 10，但 C 的份额变了，BAC 原来的区间不能照搬。EOF 并不免费，自己占一段，也参与切分。

## 五位和六位，这次谁省？

最容易看错压缩率的例子恰好是 BAC。三刀之后的宽度是 `0.3×0.5×0.2=0.03`。这在当前独立固定模型里也是消息概率；通常要用约 `−log₂(0.03)≈5.059` 位定位。实际小格用了六位。可用 Huffman 单符号码 `A=0,B=10,C=11` 来发 BAC，只要 `10011` 五位。选这一个例子，反而会觉得算术编码多此一举。

现在把表换成 A 九成、B 一成，发送十个 A。逐字母的二元码至少得给 A 和 B 各一位，于是十个 A 要十位。算术编码留出的区间是 `[0,0.9¹⁰)`，约到 0.348678 为止；`00` 的小格 `[0,0.25)` 已经够了。此时两个比特描述的是十个选择合在一起的地址，不能拿剪刀从中剪出第三个 A 的码字。这两笔账都暂不计模型、长度和外层格式。十个少见的 B 会把区间切得比十个 A 窄得多，不可能保证条条省。Huffman 也可以按符号块建树；算术编码的便利在于不用先列出所有长块。

![图8](images/08-bit-cost-comparison.png)

图8｜压缩率比较必须带上条件。BAC 的教学小格用 6 位，示例单符号 Huffman 码用 5 位；换成偏置二元模型下连续十个 A，小格可用 2 位，而逐符号二元码仍要 10 位。两组都未计外部已知的模型、长度和封装。

## 为了对齐格点，要加几位？

想知道为了找格点，最多多花几位？把目标区间宽度叫 w，选一条二进制网格，格宽 δ 满足 `w/4 < δ ≤ w/2`。相邻可用格宽相差一倍，所以总能找到。我们从区间左端出发，走不到 δ 就会碰上第一个格点，再走 δ 就能圈完一格。总距离不超过 w，格子放得下。反方向，任何比 w 更宽的格子显然摆不进去。因此最短整格的位数 m 满足：

`−log₂w ≤ m < −log₂w+2`。

这是**精确区间中对齐格点**的费用上限，不包含模型、结束标志、字节补齐，也不是有限整数程序的文件大小承诺。

## 再写一个 C，怎么没有地方放了？

用 Fraction 处理前面那几刀不难，麻烦是消息一长，分数的分子和分母也跟着长。直接用常见的二进制浮点更省事，但会出另一桩怪事。仍然按原表连续写 C，每次都取最右两成，精确范围是 `[1−0.2ⁿ,1)`。数学上多写多少个 C 都还有一条缝，演示里的普通浮点却在第 24 个 C 把缝的两头都记成 1.0。

![图9](images/09-float-collapse.png)

图9｜精确区间不断逼近 1，但不会在有限步里消失。普通浮点演示在第 24 步把两个端点舍入成同一个值；右侧是这一运行结果，不是所有浮点平台的统一阈值。

到这里，问题才从选哪块换成怎样保存这一块。受限位宽的实现接下来会边发已经确定的高位，边把剩下的窗口放大。[实现参考](https://github.com/nayuki/Reference-arithmetic-coding/blob/master/python/arithmeticcoding.py)

## 把地盘分到 256 个整数格上

保留一扇能放大的窗口，比保留无限长的小数实在。用 8 位整数，我们先画编号 0 到 255 的 256 个格子，两端都算。区间 `[low,high]` 有 `R=high−low+1` 个位置。用整数频数 `5、3、2` 代替原模型的小数份额，总数 T=10。A 的累计界是 0、5，B 的是 5、8，C 的是 8、10。

若某个符号的累计界是 a、b，左端取 `low+⌊R×a/T⌋`，右端取 `low+⌊R×b/T⌋−1`。两式里的 low 都是更新前同一个值。减去 1 是为了让下一段接在右端之后，不是和它共用一格。第一次找 B，得到 `[128,203]` 共 76 格；这已经不是连续计算的 76.8 格。双方必须同样取整。教学代码还把总频数限制在全范围的四分之一内，配合每轮放大，让正频数不会被取整挤没。换到固定宽度的 C/C++ 运算时，连乘法的中间值也要能装下。

![图10](images/10-integer-partition.png)

图10｜256 个整数位置按累计频数划分，A 得到 0…127，B 得到 128…203，C 得到 204…255。整数取整使份额近似于 50%、30%、20%，而不是声称完全相等。

## 最确定的一位先发

看到 B 得到 `[128,203]`，其实就已经能寄出头一位了：128…255 的最高位都是 1。以后再在里头切，这个 1 也改不了。输出 1，把两个端点先减 128，再放大成 `[0,151]`。如果整段落在 0…127，则输出 0，直接放大。这两个动作叫 E2、E1。

放大写成 `low←2×low`，`high←2×high+1`，因为原来一个格子如今对应邻接的两个整数位置，右边的那个不能丢。第二步 A 从 `[0,151]` 选出 `[0,75]`，输出 0，放大后又是 `[0,151]`。两位 `10` 已经寄出，但不能由此说 B 的码固定是 1、A 的码固定是 0；换一个开头，窗口就不一样。

![图11](images/11-emit-known-bit.png)

图11｜下半区输出 0，上半区输出 1，然后放大剩余窗口。这里画的是整数位置范围：上半区先减 128，再令 low×2、high×2+1；下半区直接做这一步放大。

## 这两笔反位先欠着

第三步选 C，`[121,151]` 恰好卡在 128 两侧。发 0 可能错，发 1 也可能错，但整个区间还在中间一半 `[64,191]` 之内。可以先减 64 再放大，给待定计数加一，不吐任何新位。第一次得到 `[114,175]`，第二次得到 `[100,223]`，因此现在欠两笔。这一步叫 E3。

关键在于逆着看。归一化后的连续坐标若是 y，原坐标就是 `1/4+y/2`。y 在下半边，原坐标落在 `[1/4,1/2)`，头两位是 01；y 在上半边，原坐标落在 `[1/2,3/4)`，头两位是 10。等终于能确定最高位，再跟一位相反的值，就把之前那笔决定补上了。重复 E3 就累计反位。这里的 underflow 指暂时不能直接输出的这种局面，不是前面浮点端点都变成 1 的问题。

![图12](images/12-deferred-middle.png)

图12｜跨过中点时不能猜最高位。E3 对中间半区换坐标，区间被放大；两次缩放对应两笔待定输出，而不是删掉两个已经确定的信息位。

## 有限整数版怎样收尾

BAC 读完时还剩 `[100,223]` 和两笔待定，发出去的是 `10`。此时重归一化已经不能再做：区间跨过中点，同时没有完全缩在中间半区。如果 low 小于 64，窗口一定盖住第二个四分区，能选以 01 开头的位置；否则会盖住第三个四分区，能选 10 开头。程序先多记一笔待定，正好负责这两位里的第二位。这里 low=100，选择 1，再补三个相反的 0，输出变成 `101000`。

解码器得维护同一对端点和一个从位流读出的 code。取整和更新要跟发送方一致；E1、E2、E3 都要同步换坐标并补读一位。位流读完时内部补 0 不等于真传了零，读够约定的符号才停止。两种教学方案恰好在 BAC 上输出同样六位，不代表对其他输入一样。下面的代码还支持共享一份含 EOF 的模型，没有生产格式的文件头、校验和资源防护。

![图13](images/13-integer-trace.png)

图13｜8 位整数编码器的完整轨迹。B 输出 1，A 输出 0，C 产生两次待定，收尾输出 1000。它与本例精确小格的六位结果碰巧相同，不表示两种方案对任意消息都产生相同比特串。

## 先把表对上，再问压得好不好

我们已经见过一次错表：同一个 5/8，一张表说 BAC，另一张说 BCB。所以先别问压得好不好，先看双方是否在同一步用同一张表、同一个取整和结束规则。如果这些都对上，两边却把大多数实际常见符号放在窄区间，仍能还原，只是浪费比特。

让模型变化也行。双方先约好初始计数，然后每处理完一个符号才给它加一。一个在编码之后，一个在解码之后；下一轮拿出来的表还是同一张。谁若提前一步更新，中间的分区就不同了，不能等最后比较总数来补救。

![图14](images/14-shared-model.png)

图14｜同一模型让双方同步，不等于模型预测得好。上方是一致模型的编码与解码；下方只改变接收方的概率表，5/8 就被误读成 BCB。

[项目说明](https://www.nayuki.io/page/reference-arithmetic-coding) 展示了固定与自适应频数两类例子。同一轮必须用同一份频数，零频数没有地盘，不能直接编码。也可以用上下文预测下一符号，但那是模型的职责。

## 文件里还有多少没算的账？

现在给朋友发一份真的文件，光有 `101000` 还不够。他得知道它用哪张表，在哪里开始和结束，后面的位是填充还是下一段内容。完整性校验也得是格式的职责。不同格式可以在不同地方约定这些事，不必什么都写成独立字段，但别拿六位载荷冒充文件大小。更不要拿编码当加密；懂格式的人看得懂位流，一位写错还能把后面一整条选择带偏。

![图15](images/15-format-responsibilities.png)

图15｜一份完整格式可能包含模型约定、长度或 EOF 规则、算术编码载荷、对齐及完整性机制。图示是责任清单，不是某个真实标准的字节布局；各框不按占用空间比例绘制。

## 拿 ABC 反过来试一次

换一个顺序就能检验自己有没有看懂。ABC 和 BAC 都乘了 0.5、0.3、0.2，宽度同为 0.03。ABC 的路径从 `[0,0.5)` 到 `[0.25,0.4)`，最终落到 `[0.37,0.4)`。BAC 的地盘却在 `[0.62,0.65)`。压缩的妙处在于三个字母合付一份定位精度，但正是最后**定位在哪儿**，才把顺序保存了下来。

![图16](images/16-order-versus-count.png)

图16｜相同的符号计数可以得到相同宽度，却不代表相同位置。ABC 与 BAC 的路径次序不同，分别落在 `[0.37,0.4)` 与 `[0.62,0.65)`；数轴按真实比例绘制。

### 实现与阅读说明

文中推导、BAC／ABC 算例、边界反例、教学代码和机制图为本篇独立编写，使用 AI 辅助。配图全部是程序绘制的原创解释图，没有历史照片、原论文图版或真实压缩产品测试画面。延伸实现可读 [Project Nayuki 的项目介绍](https://www.nayuki.io/page/reference-arithmetic-coding) 与 [Python 算术编码核心](https://github.com/nayuki/Reference-arithmetic-coding/blob/master/python/arithmeticcoding.py)。前者页面标注最近更新为 2018-06-28；这不是算术编码的发明日期。

本文讲机制，不对算法最早发明者或某篇历史论文作优先权归因。

## 短版正文

## 三个字母，为什么能变成一个小数？

给 A、B、C 约定概率 `0.5、0.3、0.2`，把 `[0,1)` 按这个比例切成三段。要编码 BAC，先选 B 的 `[0.5,0.8)`；在里面按同样比例再切，选 A 得到 `[0.5,0.65)`；再选最后 20% 的 C，得到 `[0.62,0.65)`。0.625 落在这里。

接收者用同一张表，先认出 B，再把 B 区间拉伸回 `[0,1)`，继续认出 A、C。整条消息不再是三个独立码字，而是一条逐步缩小候选区域的路径。

但“一个小数”不是免费容量。区域越窄，定位越精确，通常就要更多比特。六位二进制前缀 101000 对应 `[0.625,0.640625)`，能完整放进 BAC 的区域；只有一个点落进去，还不能保证短前缀覆盖的整块区域也放得下。另外，双方必须共享模型和结束规则。

没有长度或 EOF，0 既可以解成 A，也可以继续解成 AA、AAA……

实际实现也不会无限堆小数位。有限整数编码器会把已经确定的高位输出，把剩下的窗口重新放大；跨在中点、暂时不能决定的位，则延后结算。概率模型决定怎么分，算术编码负责把分区选择写成位流。这不是“所有消息都能变短”，更不是加密。

它只是让一整条消息共用定位精度，避免每个符号都必须单独付出整数位数。长文用 BAC 走完编码、解码、终止与有限整数实现，并配有 16 张原创机制图及可复算的教学代码。

## 完整可运行教学代码

下面是本文所用的完整原创教学模型 arithmetic_demo.py。将代码保存为同名文件，在已有 Python 3 环境中运行 python arithmetic_demo.py；只使用标准库，不需要安装依赖。输出为教学计算和测试结果，不是第三方文件格式兼容性或性能测评。

```python
#!/usr/bin/env python3
"""Original, standard-library-only teaching arithmetic coders.
Not a standardized or production-ready compressed file format.
Exact coder uses half-open Fractions. Integer coder uses inclusive bounds.
"""
from fractions import Fraction as F
from itertools import product
import json, random, math
from pathlib import Path

BASE = [('A',5),('B',3),('C',2)]

def validate(model):
    if not model or len({s for s,c in model}) != len(model):
        raise ValueError('Model must have distinct symbols')
    if any(type(c) is not int or c <= 0 for s,c in model):
        raise ValueError('Every count must be a positive integer')
    return sum(c for s,c in model)

def cumulative(model):
    total=validate(model); acc=0; result={}
    for s,c in model:
        result[s]=(acc,acc+c); acc+=c
    return result,total

def exact_encode(message,model=BASE):
    cum,total=cumulative(model); lo,hi=F(0),F(1); trace=[]
    for s in message:
        if s not in cum: raise ValueError('Symbol absent from model')
        a,b=cum[s]; width=hi-lo; old=(lo,hi)
        lo,hi=lo+width*F(a,total),lo+width*F(b,total)
        trace.append({'symbol':s,'before':[str(x) for x in old],
                      'after':[str(lo),str(hi)],'width':str(hi-lo)})
    return lo,hi,trace

def exact_decode(x,length,model=BASE):
    if not F(0)<=x<F(1) or length<0: raise ValueError('Out of range')
    cum,total=cumulative(model); out=[]; trace=[]
    for _ in range(length):
        for s,(a,b) in cum.items():
            left,right=F(a,total),F(b,total)
            if left<=x<right:
                old=x; x=(x-left)/(right-left); out.append(s)
                trace.append({'symbol':s,'normalized_before':str(old),
                              'normalized_after':str(x)})
                break
        else: raise AssertionError('No partition matched')
    return ''.join(out),trace

def safe_prefix(lo,hi):
    """Shortest dyadic CELL fully inside [lo,hi), not shortest point code."""
    if not F(0)<=lo<hi<=F(1): raise ValueError('Bad interval')
    m=0
    while True:
        scale=1<<m
        k=(lo.numerator*scale+lo.denominator-1)//lo.denominator
        if F(k+1,scale)<=hi:
            return (format(k,f'0{m}b') if m else '',F(k,scale),F(k+1,scale))
        m+=1

def integer_encode(message,model=BASE,bits=12):
    cum,total=cumulative(model); full=1<<bits; half=full//2; q=full//4
    if bits<3 or total>q: raise ValueError('Model too large for state width')
    lo,hi=0,full-1; pending=0; out=[]; trace=[]; stats={'E1':0,'E2':0,'E3':0}
    def emit(b):
        nonlocal pending
        out.append(b); out.extend([1-b]*pending); pending=0
    for s in message:
        if s not in cum: raise ValueError('Symbol absent from model')
        a,b=cum[s]; width=hi-lo+1
        hi=lo+width*b//total-1; lo=lo+width*a//total
        assert 0<=lo<=hi<full
        row={'symbol':s,'subdivision':[lo,hi],'events':[]}
        while True:
            old=(lo,hi)
            if hi<half:
                emit(0); kind='E1'
            elif lo>=half:
                emit(1); lo-=half; hi-=half; kind='E2'
            elif lo>=q and hi<3*q:
                pending+=1; lo-=q; hi-=q; kind='E3'
            else: break
            lo*=2; hi=hi*2+1; stats[kind]+=1
            row['events'].append({'kind':kind,'before':old,'after':[lo,hi],
                                  'emitted_so_far':''.join(map(str,out)),
                                  'pending':pending})
        assert 0<=lo<=hi<full
        row['normalized']=[lo,hi];trace.append(row)
    pending+=1
    emit(0 if lo<q else 1)
    return ''.join(map(str,out)),trace,stats

def integer_decode(stream,length=None,model=BASE,bits=12,eof=None,max_symbols=100000):
    cum,total=cumulative(model);full=1<<bits;half=full//2;q=full//4
    if bits<3 or total>q: raise ValueError('Model too large')
    if any(x not in '01' for x in stream): raise ValueError('Not bits')
    if length is None and eof is None: raise ValueError('Missing termination rule')
    if length is not None and length<0: raise ValueError('Bad length')
    pos=0
    def read():
        nonlocal pos
        b=int(stream[pos]) if pos<len(stream) else 0;pos+=1;return b
    lo,hi,code=0,full-1,0
    for _ in range(bits):code=code*2+read()
    out=[]
    for _ in range(length if length is not None else max_symbols):
        width=hi-lo+1; value=((code-lo+1)*total-1)//width
        assert 0<=value<total
        s=next(s for s,(a,b) in cum.items() if a<=value<b)
        if s==eof:return ''.join(out)
        out.append(s);a,b=cum[s]
        hi=lo+width*b//total-1;lo=lo+width*a//total
        while True:
            if hi<half:pass
            elif lo>=half:lo-=half;hi-=half;code-=half
            elif lo>=q and hi<3*q:lo-=q;hi-=q;code-=q
            else:break
            lo*=2;hi=hi*2+1;code=code*2+read()
        assert lo<=code<=hi
    if length is None:raise ValueError('EOF not found within bound')
    return ''.join(out)

def run():
    results={};lo,hi,trace=exact_encode('BAC');prefix,p,q=safe_prefix(lo,hi)
    decoded,dtrace=exact_decode(F(5,8),3)
    assert (lo,hi,prefix,decoded)==(F(31,50),F(13,20),'101000','BAC')
    al,ah,_=exact_encode('ABC');assert (al,ah)==(F(37,100),F(2,5))
    results['ABC']={'interval':[str(al),str(ah)],'width':str(ah-al)}
    results['main']={'interval':[str(lo),str(hi)],'trace':trace,
        'point':'5/8','decode_trace':dtrace,'safe_prefix':prefix,
        'prefix_cell':[str(p),str(q)],'probability':str(hi-lo),
        'ideal_bits':-math.log2(float(hi-lo)),'huffman_example_bits':'10011'}
    n=0
    for length in range(7):
        for tup in product('ABC',repeat=length):
            msg=''.join(tup);l,h,_=exact_encode(msg);code,a,b=safe_prefix(l,h)
            assert exact_decode(a,length)[0]==msg
            assert l<=a<b<=h
            if code:
                previous=1<<(len(code)-1); k=(l.numerator*previous+l.denominator-1)//l.denominator
                assert F(k+1,previous)>h
            n+=1
    results['exact_exhaustive']={'cases':n,'lengths':'0..6','status':'passed'}
    n=0;aggregate={'E1':0,'E2':0,'E3':0}
    for length in range(8):
        for tup in product('ABC',repeat=length):
            msg=''.join(tup);code,_,stats=integer_encode(msg,bits=8)
            assert integer_decode(code,len(msg),bits=8)==msg
            for k in aggregate:aggregate[k]+=stats[k]
            n+=1
    results['integer_exhaustive']={'cases':n,'lengths':'0..7','state_bits':8,
        'events':aggregate,'status':'passed'}
    rng=random.Random(20261023);n=0
    for model in [BASE,[('A',9),('B',1)],[('A',1),('B',1),('C',1)], [('A',61),('B',2),('C',1)]]:
        for i in range(200):
            msg=''.join(rng.choices([s for s,c in model],weights=[c for s,c in model],k=rng.randrange(1,501)))
            code,_,stats=integer_encode(msg,model,bits=12)
            assert integer_decode(code,len(msg),model,bits=12)==msg;n+=1
    results['integer_random']={'cases':n,'lengths':'1..500','seed':20261023,
        'models':4,'state_bits':12,'status':'passed'}
    eof_model=[('A',5),('B',3),('C',1),('#',1)];n=0
    for length in range(6):
        for tup in product('ABC',repeat=length):
            msg=''.join(tup);code,_,_=integer_encode(msg+'#',eof_model,bits=8)
            assert integer_decode(code,model=eof_model,bits=8,eof='#')==msg;n+=1
    results['eof_exhaustive']={'cases':n,'lengths':'0..5','model':eof_model,'status':'passed'}
    assert exact_decode(F(1,2),1)[0]=='B'
    assert exact_decode(F(4,5),1)[0]=='C'
    assert exact_decode(F(13,20),3)[0]=='BBA'
    assert exact_decode(F(5,8),3,[('A',2),('B',5),('C',3)])[0]=='BCB'
    assert exact_decode(F(0),1)[0]=='A' and exact_decode(F(0),3)[0]=='AAA'
    results['boundaries']={'half':'B','four_fifths':'C','BAC_excluded_right_endpoint':'BBA',
        'wrong_model_point_5_8':'BCB','length_ambiguity':['A','AA','AAA']}
    bad=0
    for action in [lambda:exact_decode(F(1),1),lambda:exact_encode('D'),
                   lambda:exact_encode('A',[('A',0),('B',1)]),
                   lambda:integer_encode('A',[('A',100)],bits=8),
                   lambda:integer_decode('101')]:
        try:action()
        except ValueError:bad+=1
        else:raise AssertionError('Expected rejection')
    results['invalid_inputs_rejected']=bad
    l,h,_=exact_encode('A'*10,[('A',9),('B',1)]);b,a,z=safe_prefix(l,h)
    assert b=='00' and h==F(3486784401,10000000000)
    results['ten_A']={'probability':str(h),'prefix':b,'cell':[str(a),str(z)],
        'ideal_bits':-math.log2(float(h)),'huffman_bits':10}
    results['integer_BAC_8']={}
    code,t,s=integer_encode('BAC',bits=8)
    results['integer_BAC_8']={'code':code,'trace':t,'events':s}
    # IEEE binary64 float demonstration, not used in either correct coder.
    l,h=0.0,1.0;collapse=None
    for i in range(1,200):
        w=h-l;l,h=l+w*.8,h
        if l==h:collapse=i;break
    assert collapse is not None
    results['naive_float_C_repeat']={'collapse_at_symbol':collapse,'low':l,'high':h,
        'meaning':'Both endpoints round to 1.0; exact interval remains nonempty.'}
    results['bit_bound_note']='Shortest contained dyadic cell length m satisfies -log2(width) <= m < -log2(width)+2.'
    results['status']='All assertions completed; tests are bounded examples, not a production proof.'
    path=Path(__file__).with_name('calculation-results.json');path.write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(results,ensure_ascii=False,indent=2))

if __name__=='__main__':run()
```

## 参考实现的许可通知

下列通知属于文中参考的 Nayuki 项目，保留其版权、许可与免责原文；它不额外为本文原创图文授予开放许可。

```text
REFERENCE SOURCE LICENSE ONLY

Reference source: Project Nayuki, Reference arithmetic coding
https://github.com/nayuki/Reference-arithmetic-coding

The article's original teaching code and diagrams do not copy project files.
The following complete notice accompanies the cited reference and is retained
for any future authorized reuse of substantial portions of that software.
It does not assign a license to the article's independently created material.

Copyright © 2026 Project Nayuki. (MIT License)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

The Software is provided "as is", without warranty of any kind, express or
implied, including but not limited to the warranties of merchantability,
fitness for a particular purpose and noninfringement. In no event shall the
authors or copyright holders be liable for any claim, damages or other
liability, whether in an action of contract, tort or otherwise, arising from,
out of or in connection with the Software or the use or other dealings in the
Software.
```

---

[来源、AI 辅助与许可范围](sources.md)
