# 牛顿法为什么有时会在两个数之间来回振荡？

从 0 出发，算出下一个猜测是 1。把 1 放回同一条公式，新的猜测却是 0。再算一百次也一样。这不是电脑把小数舍入坏了：用纸笔也会走出同一个圈。

奇怪的是，同一条公式拿来算 √2，几步就准到小数点后好多位。如果平方结果在 1 时偏小，在 1.5 时偏大，二分法会取中间。牛顿法却敢先看曲线在脚边有多陡，据此猜下一站。

区别就在这个「脚边」。切线知道眼前怎么走，不知道远处有什么。先用 √2 看清它为什么快，再回头拆开 0 和 1 的循环。最后给它加两道各管一件事的保护：一步太长就退回来；手里有异号区间就别把根弄丢。

所有曲线、轨迹、表格来自文末自写程序或文中可核算的公式，不是某个科学计算库的性能测试，也不是历史软件运行截图。

## 1｜我们找的是横轴交点

求 √2 就是在正半轴找 f(x)=x²−2 的零点。这里要的是曲线穿过横轴的位置。别把它和最低点弄混：这条抛物线最低处是 x=0，可在那里 f(x)=−2。

![图1](images/01.png)
图1｜正半轴上，曲线 x²−2 与横轴交于 √2；这与找曲线的最低点不同。

第一脚踩在 x₀=1：离横轴还差 1 个单位，而 f′(1)=2。假装脚下那小截曲线是一条直线，每向右走 1 个单位便升高 2 个单位。那么先走半步看看？

在这个局部，曲线可以用直线替代：

ℓ(x)=f(x₀)+f′(x₀)(x−x₀)=−1+2(x−1)。

令 ℓ(x)=0，算出来果然是 1.5。真正的曲线没按切线走：f(1.5)=0.25，已经跑到横轴上方。换个地方，重新画切线。

![图2](images/02.png)
图2｜蓝线是真曲线，另一条线是 x₀=1 处的切线；切线给出下一次猜测1.5。

把刚才的代数换成任意一步，便得到：

xₖ₊₁ = xₖ − f(xₖ)/f′(xₖ)。

每轮只做同一件事：在当前位置用斜率换算还差多远，然后重猜一次。得能算出函数和导数，且导数不能为零。至于这个猜测会不会更好，公式没有答应。

## 2｜一次成功，究竟快在哪里？

对 x²−2，这个式子也可写成 (x+2/x)/2。文末程序从1开始，实际得到：

1 → 1.5 → 1.4166666667 → 1.4142156863 → 1.4142135624。

![图3](images/03.png)
图3｜完整浮点轨迹同时列出 x 和残差 |f(x)|，不是只看屏幕上相邻两次数字像不像。

从 1 到 1.5 跨得不算准；越过这段之后，数字却很快不再改动前几位。令 r=√2、e=x−r，直接把这一轮误差写出来：

新误差 = (x+2/x)/2 − r = (x−r)²/(2x)=e²/(2x)。

靠近 r 后，分母 2x 不再明显变化，而分子会把误差平方；误差变成 0.01 时，平方这一项只剩万分之一。这里的「二次」说的就是这种尺度变化，不是指只要迭代两次。

NIST DLMF §3.8(ii) 讨论的是局部收敛。常用的一组充分条件是：初值够近、附近二次连续可微，并且 f(r)=0、f′(r)≠0。去掉 f′(r)≠0 会怎样？重根一节再答。先看，在这些条件下误差是怎么平方下去的。

![图4](images/04.png)
图4｜以100位十进制计算 √2 误差，纵轴采用对数尺度；它展示进入局部区域后的快速缩小。

一般函数也有相似解释。对根r附近的x，泰勒展开可写为：0=f(x)+f′(x)(r−x)+½f″(ξ)(r−x)²。整理得新误差是 f″(ξ)e²/[2f′(x)]。若二阶导数有界、分母离0有余量，就得到一个常数乘 e² 的上界。这是局部论证，不是允许跨越任意远距离的通行证。

实际浮点数只有有限精度。误差小到一定程度后，舍入开始主导，不能指望精度无限翻倍。图4因此另用100位十进制记录前几轮；代码中的一般求解器仍是普通Python浮点。

## 3｜重根：连“平方加速”也有条件

把题改成 f(x)=(x−1)²。根的位置甚至不用算，明摆着在 1。麻烦是曲线在 1 处贴住横轴，导数也变成零；这样的根叫重根。

还没踩到根时，分数可以约掉一个 x−1：新猜测等于 x−(x−1)/2。上一题误差越小、缩得越狠；这一题就算已经很接近，每轮也只走完剩下一半。

![图5](images/05.png)
图5｜从2出发求 (x−1)² 的根，误差1、1/2、1/4……按固定比例缩小。

如果事先知道重数m，可以研究修正公式 x−m f/f′；这个平方例子取m=2会一步到根。但不知道重数时不能随便猜，更不能把“用更大步长总会更快”当规则。本文程序保持普通牛顿公式，让这个慢下来的例子真实出现。

## 4｜失败不是一种：先看两点循环

现在回来看开头的两点循环。出题的函数是 f(x)=x³−2x+2，斜率算式是 3x²−2。

从0出发：f(0)=2，f′(0)=−2，下一步是1。

到了1：f(1)=1，f′(1)=1，下一步又是0。

两笔一算，0 和 1 正好互相指认对方为下一站，机器没算错。要找的实根在哪里？f(−2)=−2，f(0)=2，连续曲线穿过横轴的位置至少有一个在 [−2,0] 里。切线的旅程根本没去那边。

![图6](images/06.png)
图6｜同一公式反复给出0和1；程序在预算耗尽时退出，不能把退出包装为成功。

另一个坏法是根本迈不出第一脚。对 f(x)=x³−1，从零出发，切线 y=−1 是水平的，根本没有横轴交点。遇到这种情况，程序该报告导数异常，不能拿「猜测没动」当收敛。

![图7](images/07.png)
图7｜在0处，水平切线无法提供下一个横轴交点；f(0)仍明显不为0。

从零挪到 0.1 也未必好。此时 f=−0.999，f′ 只有 0.03。用竖直距离除以这么小的斜率，第一步得往右走 33.3，从 0.1 一下子猜到 33.4。

![图8](images/08.png)
图8｜x³−1 从0.1出发先跳到33.4；一次变坏不等于永远失败，本例完整步后来仍收敛。

这解释了为什么单纯检查“导数不为0”还不够。导数相对于函数值过小，也可能带来巨大步长。函数本身还可能在候选点无定义，或者像 exp(1000) 一样超出浮点表达范围。程序要分别记录这些情况，而不是把所有错误都折成一个“没算出”。

## 5｜阻尼不是改方向，而是先缩短这一脚

想回到这一步按住脚刹，可以先算方向 p=−f/f′，再决定走几成：x新=x+αp，0<α≤1。先试 α=1；新位置若没改善到预期，再把 α 减半。

何必不一律慢走？因为快到根时，完整一步原本很准，固定的小步反倒舍弃了切线的好处。

「有改善」用什么判？这里给候选打分 φ(x)=½f(x)²。分数低就表示离横轴近。沿 p 走时，只要当前位置的 f、f′ 都非零且有效，分数起初朝哪个方向变化可以直接算：

φ′(x)p = f(x)f′(x) · [−f(x)/f′(x)] = −f(x)² < 0。

因此刹一刹一般有希望：在精确的光滑模型里，把步子缩到足够短，分数就会开始降。可回溯次数有限，缩了 40 次也未必获准；更别把一个位置的下降方向看成整条路的路线图。

给这脚刹车一个刻度。试出来的新分数若没到下面这个门槛，即使比旧分数低，也得退回去试更小的 α。这里充分下降常数取 c=1/4：

φ(x+αp) ≤ φ(x)+cαφ′(x)p = (1−α/2)φ(x)。

为了避免 f² 本身溢出，代码采用等价的绝对值比较：

|f(x+αp)| ≤ √(1−α/2) |f(x)|。

程序先试 α=1，最多连续减半 40 次。要是试到尽头仍不够下降，或求值失败，或落点由于舍入和原点重合，就报告 line_search。这是为了把失败看清楚的教学规则，不是把成熟求解器照搬过来。

![图9](images/09.png)
图9｜对 x³−1 的同一初值0.1，回溯阻尼避免了第一步残差的大幅上升；横轴只数接受步，不计运行耗时。

画图时只标出了真的走过的步，但每一轮停在原地试过的候选照样得算 f。拿第一轮记录翻一遍，可以看到被拒的试探都去了哪里：

![图10](images/10.png)
图10｜第一轮完整试探表从α=1开始逐次减半；这是真实执行记录，不是事后挑出的几次成功点。

图上第一步不再冲到 33.4，阻尼确实救了这个例子。可评价成本要问的是算了多少次 f，而不是走了几步：若 f 很贵，原地试几次的账一样要付。还有一种更难认的失败：就算每次都付得起，分数也真的下降，还是可能没找到根。

## 6｜下降到一个低谷，不一定下降到零

现在故意出一道没有实根的题：f(x)=x²+1。它最贴近横轴的地方是 x=0，可就算走到那里，曲线离横轴还有 1。

从 1 出发，完整步就正好走到 0。残差从 2 降到 1，足够通过刚才的检验。可下一轮连斜率都没有，程序只能停下来报 derivative；这一脚走对了，不等于题目解出来了。

![图11](images/11.png)
图11｜评分最低点的残差仍是1；实际程序返回 derivative，而不是 residual。

分数也会在原函数有根的题里把你留在半路。因为 φ′=ff′，分数在 f=0 或 f′=0 时都可能不再下降。刹车只管一步能否过关，若想保证自己守着一个实根，还得另找证据。

## 7｜另一种保护：始终留住异号区间

回到循环的三次式。我们手里其实已有一条比「分数变好」更硬的消息：f 连续，又在 [−2,0] 的两端异号，至少有一个根没跑出这个区间。

![图12](images/12.png)
图12｜对发生两点循环的多项式，区间[−2,0]的函数值为−2和2，可用连续性把根包住。

「已知连续」不能当废话略过。比如输入 1/x，两端一负一正，可中间等着你的是断点。代码看得到两端的符号和有限性，却看不到你提供的函数在整段是不是连续。

不用牛顿法也能往下找：试中点，留下异号的一半。如果希望切线帮个忙，不能只检查它给的点在不在区间；总在端点旁边走一丁点，区间还是缩不动。

实作时先从残差较小的端点拉一条切线。新点要能落进中央半区 [a+(b−a)/4, b−(b−a)/4] 才用。若切线叫你走到区间外，或者只在边上蹭了一下，就退回中点。

![图13](images/13.png)
图13｜前几轮同时列出旧区间、候选和采用的方法；Newton与bisect来自程序实际选择。

算出候选的函数值后，若计算结果不是零，就让它和异号端点成为新的一对。中央半区保证它离两边至少各有 1/4 的旧宽度，不管留下哪边，新宽度都不会超过原来的 3/4。

![图14](images/14.png)
图14｜真实区间宽度与 2×(3/4)ᵏ 上界对照；这里初始宽度是2。

这是异号区间给我们的底气：只要函数连续、符号可靠，按精确算术即使本轮切线指错方向，区间也会缩小。为了这点底气，规则会拒掉一些靠近端点却很好的猜测，不能保证末段也像裸牛顿那样二次收敛。

假设旧账都成立，当区间宽度不超过 2xtol 时，交出中点，它离区间里的某个根至多 xtol。但电脑算出的符号、甚至显示为零，也可能带舍入误差；真要认证须用区间算术等额外工具。遇上两个相邻浮点数没法再分，程序宁肯标 roundoff。

## 8｜停止条件也有尺度

最后还得决定何时交卷。「|f(x)| 小」听来很像找到了答案；但现在把整条曲线往横轴压薄 10²⁰ 倍，根根本没动，原来的同一个猜测却马上能拿到更小的残差。

![图15](images/15.png)
图15｜x−2与10⁻²⁰(x−2)的根都为2；在x=0处位置误差同为2，但绝对残差相差20个数量级。

所以 residual 这个状态只说明通过了当前的绝对残差门槛。它没说 x 离根有多近。单位、函数值的尺度、相对阈值和根附近的斜率，都可能改变你对这个数字的判断。

这就像拿一把有刻度的尺，必须知道刻度与距离之间的关系。若从 x 到根 r 的相关区间始终有 |f′|≥m>0，中值定理给出 |x−r|≤|f(x)|/m。没有 m 这道下限，别擅自把屏幕上的残差当坐标距离。

另一个容易误报的停法是「这步很小」。例如 x+αp 被舍入回 x，位置纹丝不动，f 却仍离零很远。程序会拒掉这次试探或报失败；没移动本身从来不是验收结果。

![图16](images/16.png)
图16｜残差通过、预算耗尽、导数异常、非有限值、区间达标是不同状态；调用者需要分别处理。

## 9｜把实验交给你，而不是只给一张结论图

想看程序凭什么退出，可以直接跑附录的 newton_lab.py，只用标准库。solve 负责裸牛顿和回溯，bracket 留住异号区间，二者都需要确定性的实值函数和对应的导数。数学域错误、溢出与除零会变成非有限求值状态；错误设置抛 ValueError，其他编程错误不吞掉。

如果每轮允许 B+1 次试探、总共 K 轮，solve 最多花 O(K(B+1)) 次函数求值和 O(K) 次导数求值，保留每次接受或拒绝的日志则要 O(K(B+1)) 空间。bracket 每轮只有常数次求值，日志 O(K)。这是按调用次数算账，不意味着耗时昂贵的回调、高精度求值也一样便宜。

拿 70 位十进制平方根作参照，原实验对 x²−n/13 做过 200 组区间求根和逐轮范围核查，合计 7,591 项；也核过循环、无根驻点、零导数、指数溢出和接受条件。这里不要求读者凭这些样本相信所有可微函数，只用它们检验代码在文中这些具体位置会怎么走。

你可以做三个有区分度的实验：

1. 把x³−1的初值从0.1换成0.01，比较完整步跳跃与回溯次数，而不只数接受步。
2. 把残差阈值缩小，再给函数整体乘一个常数，观察“成功”状态为何改变。
3. 把中央半区限制去掉，只要求候选在区间中，寻找区间收缩非常慢的案例。

隔着一条切线，你只能知道往哪里试，不能知道试完做对了什么。要把 0→1→0 的故事讲完，得分别回答三句：这一步值不值得走？根还在不在我手里？我凭什么停下来？

## 附录：完整核心程序 newton_lab.py

```python
"""Scalar real teaching solvers. No claims of certified floating-point roots."""
import math


def value(fun, x):
    try:
        y = float(fun(x))
    except (OverflowError, ValueError, ZeroDivisionError):
        return None
    return y if math.isfinite(y) else None


def settings(x, ftol, steps):
    if not math.isfinite(x) or not math.isfinite(ftol) or ftol < 0:
        raise ValueError('finite x and nonnegative finite ftol required')
    if type(steps) is not int or steps < 0:
        raise ValueError('steps must be a nonnegative integer')


def solve(f, df, x, *, damped=False, ftol=1e-12, steps=60, backtracks=40):
    """Return status, x, accepted trace, trial log; no tiny-step success rule."""
    x = float(x)
    settings(x, ftol, steps)
    if type(backtracks) is not int or backtracks < 0:
        raise ValueError('backtracks must be a nonnegative integer')
    trace, trials = [], []
    for k in range(steps + 1):
        y = value(f, x)
        if y is None:
            return dict(status='nonfinite_f', x=x, trace=trace, trials=trials)
        trace.append(dict(k=k, x=x, f=y))
        if abs(y) <= ftol:
            return dict(status='residual', x=x, trace=trace, trials=trials)
        if k == steps:
            status = 'budget'
            break
        d = value(df, x)
        if d is None or d == 0:
            status = 'derivative'
            break
        p = -y / d
        if not math.isfinite(p):
            status = 'nonfinite_step'
            break
        accepted = False
        for j in range(backtracks + 1 if damped else 1):
            alpha = 2.0 ** (-j)
            z = x + alpha * p
            q = value(f, z) if math.isfinite(z) else None
            # Equivalent to phi(z) <= (1 - 2*c*alpha)*phi(x), c=1/4.
            # Compare |f| instead of squaring, avoiding square overflow.
            ok = q is not None and (not damped or
                 abs(q) <= math.sqrt(1 - 0.5 * alpha) * abs(y))
            trials.append(dict(k=k, j=j, alpha=alpha, x=z,
                               f=q, accepted=ok and z != x))
            if ok and z != x:
                x = z
                accepted = True
                break
        if not accepted:
            status = 'line_search' if damped else 'invalid_or_stagnant'
            break
    return dict(status=status, x=x, trace=trace, trials=trials)


def bracket(f, df, a, b, *, xtol=1e-10, steps=120):
    """Central-half Newton or midpoint. Caller supplies continuous f and bracket."""
    a, b = float(a), float(b)
    settings(a, xtol, steps)
    if not math.isfinite(b) or not a < b or not math.isfinite(b-a):
        raise ValueError('finite ordered endpoints and finite width required')
    fa, fb = value(f, a), value(f, b)
    if fa is None or fb is None:
        raise ValueError('finite endpoint evaluations required')
    if fa == 0 or fb == 0:
        x = a if fa == 0 else b
        return dict(status='computed_zero', x=x, interval=[x,x], trace=[])
    if (fa > 0) == (fb > 0):
        raise ValueError('opposite signs required')
    trace = []
    for k in range(steps):
        width = b-a
        mid = a + width/2
        if width <= 2*xtol:
            return dict(status='interval', x=mid, interval=[a,b], trace=trace)
        if mid == a or mid == b:
            return dict(status='roundoff', x=mid, interval=[a,b], trace=trace)
        x, y = (a,fa) if abs(fa) <= abs(fb) else (b,fb)
        d = value(df,x)
        z = x-y/d if d not in (None,0) else math.nan
        kind = 'Newton'
        if not math.isfinite(z) or not a+width/4 <= z <= b-width/4:
            z, kind = mid, 'bisect'
        fz = value(f,z)
        if fz is None:
            return dict(status='nonfinite_f', x=z, interval=[a,b], trace=trace)
        trace.append(dict(k=k,a=a,b=b,x=z,f=fz,kind=kind))
        if fz == 0:
            return dict(status='computed_zero',x=z,interval=[z,z],trace=trace)
        if (fz > 0) == (fa > 0):
            a,fa = z,fz
        else:
            b,fb = z,fz
    return dict(status='budget',x=a+(b-a)/2,interval=[a,b],trace=trace)


if __name__ == '__main__':
    f, df = lambda x: x*x-2, lambda x: 2*x
    print(solve(f,df,1))
    print(bracket(f,df,0,2))
```

## 短读版｜0 和 1 之间，缺的是哪条消息？

切线会给一个新猜测 x−f/f′。从 1 求 √2，进了简单根附近，条件合适时误差能近似按平方缩小，速度很可观。可在 x³−2x+2 里，0 和 1 两次都照公式算对了，却永远走成一个圈。x³−1 则会在 0 遇到水平切线，从 0.1 又先跳到 33.4。

步子太冒险，先试完整一步，下降不够再减半。这个办法能阻止 33.4 那次冲动，却不能替 x²+1 变出一个零点；走到 x=0 只意味着它无处再降，残差仍是 1。

如果已知函数连续、手里握着两端异号的一段路，证据就不同了。只接受中央半区里的牛顿猜测，不然试中点，区间每次最多保留原来的 3/4。它不承诺纯牛顿后来的速度，只保住区间收缩这件事。

文中 16 幅教学图和标准库程序重现了这些情况。临交卷再问一次：把整个方程乘 10⁻²⁰ 后，如果答案没动、残差却忽然过线，你的计算到底验收了什么？

---

[来源、材料权利与编写说明](sources.md)
