# 相机抬头到垂直位置，欧拉角的两个轴为什么会重合？

三维相机的镜头朝天，还想让它轻轻侧转。这时两个旋钮似乎干起了同一份活：动一个，转出来的效果可以让另一个抵消。我们不妨先别换公式，先找出究竟是哪儿少了一个自由度。是相机真的不能那样转，还是我们用来描述相机的三个数字撞在了一起？

## 一支朝向箭头，不够描述一台相机

镜头都朝北，一台相机端平，另一台相机倒着拿，画面显然不是一回事。给它绑上红 x、绿 y、蓝 z 三根小棍，姿态就是这三根棍在房间里分别指向哪儿。把转后的三轴当作列，就得到矩阵 R；初始列向量 v 转完是 Rv。它只转，不拉伸或镜像，所以 RᵀR=I，行列式为 +1。

![图1](images/01-frame.png)
我们转的是物体，房间不转。本文始终用右手系、主动旋转、列向量、Hamilton 乘法，以及四元数分量顺序 (w,x,y,z)，代码用弧度。

![图2](images/02-conventions.png)
如果另一套接口说的是“物体不动，换一副坐标轴看”，角的符号不能照搬。NASA/JPL 的[旋转文档](https://naif.jpl.nasa.gov/pub/naif/toolkit_docs/C/req/rotation.html)就专门把两种操作分开。即便接口同叫 Quaternion，先查它把 w 放哪儿。

## 两次都转 90°，先后对调还真不是一回事

拿红轴 eₓ=(1,0,0) 做标记。先绕世界 x 转 90°，它根本没挪；再绕 z 转 90°，它指向 eᵧ。反过来，绕 z 将它先推到 eᵧ，绕 x 则接着推它到 e_z。

![图3](images/03-order.png)
这里先 A 后 B 写成 R_B R_A，右边先碰到列向量。先后换掉，结果也换掉；不妨碍把任意一种结果压成一个等效轴和一个角，只是等效轴通常不再是最初那两根。

![图4](images/04-euler.png)
三个旋钮可以各代表一次转动。这里 R(φ,θ,ψ)=Rz(ψ) Ry(θ) Rx(φ)，执行时按固定的世界轴 x、y、z 顺序。绕 z 的矩阵第一行是 (cosψ,−sinψ,0)，第二行是 (sinψ,cosψ,0)，最后一行不改变 z 分量。同样叫 XYZ 的软件若绕的是跟着物体走的局部轴，就不能只看字母照抄。欧拉角并没有因此不好用；它有几个位置不适合当导航图，我们现在就走到其中一个。

## 相机没少一根棍，是两个旋钮用上了同一条轴

让 ψ=0，想象每个旋钮都只拧一小点。ψ 增加时绕 e_z；θ 增加时绕 eᵧ；最先起作用的 φ 则不同，随后还要被 Ry(θ) 带一遍，等效瞬时轴成为 (cosθ,0,−sinθ)。中间角一到 90°，它就只指向 −e_z。一个旋钮朝上转，另一枚朝下转，能抵消，不可能凭抵消多出一个方向。

![图5](images/05-gimbal.png)
图画的不是相机三根局部轴挤到一起，而是三个**参数的微小变化**各自让相机绕哪根世界轴。相机红绿蓝三根棍仍然互相垂直。

把 θ=90° 代回完整矩阵，取 δ=ψ−φ，三行变成 (0,−sinδ,cosδ)、(0,cosδ,sinδ)、(−1,0,0)。也就是说，(10°,90°,40°) 和 (30°,90°,60°) 都只剩下同一个差 30°，看不出两个外侧角各是多少。把两组中间角改成 45°，这回就不再相同。

![图6](images/06-counterexample.png)
也不是到了 90° 才突然坏。把三个旋钮各自的瞬时轴排成矩阵，最小奇异值是 √(1−|sinθ|)。这个数越接近零，从给定角速度反推出各旋钮要转多少的过程就越敏感。留意是这张参数变化的矩阵退化，不是正交的 R 退化。

![图7](images/07-conditioning.png)
这就是本文说的万向节锁。把姿态存成另一种格式，不会重新设计真的机械云台，也不会替一个坚持每帧反解三个欧拉角的界面解除奇异。

## 先找整次旋转的轴，再问四个数怎么工作

任取单位轴 n。向量 v 沿轴的分量 n(n·v) 保持原样，余下那部分在垂直平面里转一圈上的一小段。把平面转角写开就得到 Rodrigues 公式：
v′=cosα·v+(1−cosα)n(n·v)+sinα(n×v)。

![图8](images/08-axis.png)
举个不会被坐标弄晕的例子：(1,0,0.5) 绕 z 轴转 60°，结果 (0.5,√3/2,0.5)，原来的高度一点没掉。轴角本身也非处处唯一：零度可以选择任何轴，180° 两种反向轴写法代表同一个结果。

现在让 q=(w,u)，标量 w 加上三维向量 u，并规定 w²+u·u=1。绕 n 转 α 时，取 q=(cos(α/2),n sin(α/2))；例如绕 z 转 90° 得 (√2/2,0,0,√2/2)。半角暂且记在这里，一会儿用乘法把它验出来。

![图9](images/09-halfangle.png)
绕固定 z 的例子里，四个分量中只用到 w 和 z。物理上转一整圈，图上只从 +1 走到 −1，两端表示同一个姿态。图是四维单位球上的一个二维截面，不是整个旋转空间被画平了。四个分量有一个单位长度约束，仍是三个连续自由度；两个符号代表同一姿态，是离散的重复，不会再少一个连续自由度。

## 两个看起来相反的数，怎么会转出同一个结果？

把向量放进纯四元数 p=(0,v)，以 q p q* 得到旋转后的向量，q*=(w,−u) 是单位 q 的逆。换成 −q 时左右两个负号一起抵消。也正因为如此，若直接把两个代表同一姿态的 q、−q 取平均，得到的是零，连归一化都办不到。

![图10](images/10-doublecover.png)
总把 w 选成非负也不能让所有分量一直平滑。想像相机顺着同一轴越过 180°，为了跟着这条规定，四个分量要一口气翻符号；相机其实没跳。动画里常比较相邻关键帧，选和上一帧更近的符号，不必追求整个空间里一种永不跳变的写法。

![图11](images/11-product.png)
这里的乘法并非四个格子各乘一次。Hamilton 约定给出 (w,u)(s,v)=(ws−u·v,wv+su+u×v)。反过来乘时，叉积改符号；乘法不交换，但能按结合律串起来。展开 q p q*，向量部分是 (w²−u·u)v+2u(u·v)+2w(u×v)。把 w=cosβ、u=n sinβ 代进去：三个系数变成 cos(2β)、1−cos(2β)、sin(2β)，恰好跟前面 Rodrigues 的三项对上。物体真的转了 2β，所以四元数分量才写半角。也是靠这个括号规则，先 A 再 B 得 q_B q_A，而不是把两组分量加起来。

## 关键帧之间，能不能别一会儿慢一会儿快？

从恒等姿态 (1,0,0,0) 到绕 z 转 120° 的 (0.5,0,0,√3/2)，可以先用直线混合，再把结果归一化。路径能落到同一段圆弧，但进出两头慢，中间快。SLERP 直接沿单位圆均匀扫角，匀速增加 t 时，物理转角就是 120°×t。

![图12](images/12-speed.png)
在两个符号已调整好的端点张成的平面上，写点积为 cosΩ。有独立方向时，取与 q₀ 垂直的单位向量 e，终点可写成 cosΩ q₀+sinΩ e。沿圆走到第 t 份，是 cos(tΩ)q₀+sin(tΩ)e。消去 e，起点权重是 sin((1−t)Ω)/sinΩ，终点权重是 sin(tΩ)/sinΩ。Ω 是四元数球面角，物理角是其两倍；如果 t 用缓入曲线来驱动，速度就不会再恒定。[SciPy 的说明](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Slerp.html)也把最短路径、固定轴和恒角速度放在同一个前提下讲。

![图13](images/13-shortarc.png)
170° 到 −170° 是个好检查：两个端点按轴角直接生成，点积约 −0.984808。把终点的四个分量都翻过来，表示的姿态不变，却选中了更短的弧：转 20°，中点是 180°。点积近 1 时，Ω 小到不适合硬除 sinΩ；程序用 sinc 重写权重，例如 (1−t)sinc((1−t)Ω)/sincΩ，小参数按 1−x²/6+x⁴/120 处理，再归一化，仍是有限精度。若物理角恰差 180°，反向半圈也一样短，符号与舍入可能左右选边。想规定转向，就加一个中间关键帧。仅给首尾相同的姿态，更不会自动留住 360° 的一圈。

## 翻回 Shoemake 原论文，连作用方向都要一起核对

Ken Shoemake 1985 年的[《Animating Rotation with Quaternion Curves》](https://www.cs.cmu.edu/~kiranb/animation/p245-shoemake.pdf)还讨论了高阶球面曲线。具体看[图14｜在原站查看 Shoemake（1985）第249页左上原图](https://www.cs.cmu.edu/~kiranb/animation/p245-shoemake.pdf#page=5)：它借球面到平面的投影讲局部几何，不是物体在三维里的运动轨迹，也不说明整个旋转空间可以用一张二维平面替代。本文只有两端点 SLERP，拼接过关键帧时仍可能突然换角速度方向。

论文用的向量作用形式是 q⁻¹vq；本文用 qvq*。两套约定的矩阵符号不能混抄。原图 ©1985 ACM，刊于 Computer Graphics 19(3) / SIGGRAPH ’85 第249页，首页提示再出版可能需费用和/或特别许可。这里只链接原图，不复制或归档；原图不适用本文原创正文的许可。

## 回到相机，更新到底乘哪边？

若 q 把相机局部方向变到世界方向，想绕房间里的一根轴加转动 Δ，就左乘 Δq，作用在已变成世界坐标的向量上；要绕相机局部的一根轴增量转，则右乘 qΔ，先在局部坐标里作用。

![图15](images/15-update.png)
接连相乘会把浮点长度推离 1，适时归一化有用。但万一每帧都把四元数换回欧拉角再控制三个旋钮，最初的奇异仍然会追回来。镜头的俯仰限制、碰撞，乃至实际器材是否转得动，都是另一道题。

![图16](images/16-tests.png)
标准库教学程序用独立的 Rodrigues 表达式对照四元数结果，累计 15000 条随机断言、12 条特殊断言、8 个非法输入。公开接口要求普通 list/tuple 和有限 int/float，分量绝对值最多 10¹⁰⁰；轴角限制在 ±10⁶ 弧度。零轴不拿来表达恒等旋转，用 (1,0,0,0) 即可。先按最大绝对分量缩放，再求范数，可保住最小次正规数这类边界；程序另有四条闭式回归覆盖它们。 `compose(after,before)` 明确指定顺序，`distance` 返回 [0,π] 内的物理旋转角，不是四维分量距离；atan2 减少近重合的精度麻烦，不是全域证明。

我更愿意记住两组能当场核验的数：中间角到 90°，那两个旋钮只剩一个差值，还没到时只是反解变敏感；170° 到 −170° 时，正确的中点反倒是 180°。如果相机在关键帧之间突然绕远，先拿这个短弧试一次，比换一套角度命名更有用。

## 完整教学代码

```python
"""Teaching rotations: RH active, column vectors, Hamilton wxyz; Python 3."""
import math
import random


def number(x):
    if type(x) not in (int, float):
        raise ValueError('ordinary real number required')
    try:
        y = float(x)
    except (OverflowError, ValueError):
        raise ValueError('finite bounded number required') from None
    if not math.isfinite(y) or abs(y) > 1e100:
        raise ValueError('finite bounded number required')
    return y


def vector(v, n):
    if type(v) not in (tuple, list) or len(v) != n:
        raise ValueError('tuple/list of specified length required')
    return tuple(number(x) for x in v)


def unit(q):
    q = vector(q, 4)
    scale = max(abs(x) for x in q)
    if scale == 0:
        raise ValueError('zero quaternion')
    scaled = tuple(x / scale for x in q)
    length = math.hypot(*scaled)
    return tuple(x / length for x in scaled)


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2],
            a[0]*b[1]-a[1]*b[0])


def _product(a, b):
    w, x, y, z = a
    W, X, Y, Z = b
    return (w*W-x*X-y*Y-z*Z, w*X+x*W+y*Z-z*Y,
            w*Y-x*Z+y*W+z*X, w*Z+x*Y-y*X+z*W)


def compose(after, before):
    """Apply before, then after; normalize both and the result."""
    return unit(_product(unit(after), unit(before)))


def axis_angle(axis, radians):
    a = vector(axis, 3)
    scale = max(abs(x) for x in a)
    angle = number(radians)
    if scale == 0 or abs(angle) > 1e6:
        raise ValueError('nonzero axis and |angle| <= 1e6 required')
    a = tuple(x / scale for x in a)
    length = math.hypot(*a)
    s = math.sin(angle / 2)
    return unit((math.cos(angle / 2), *(s*(x/length) for x in a)))


def rotate(q, v):
    w, *u = unit(q)
    v = vector(v, 3)
    uv = cross(u, v)
    uuv = cross(u, uv)
    return tuple(v[i] + 2*w*uv[i] + 2*uuv[i] for i in range(3))


def matrix(q):
    columns = [rotate(q, e) for e in ((1,0,0), (0,1,0), (0,0,1))]
    return tuple(tuple(columns[j][i] for j in range(3)) for i in range(3))


def euler(phi, theta, psi):
    """Rz(psi) Ry(theta) Rx(phi), all about fixed world axes in time order x,y,z."""
    x = axis_angle((1,0,0), phi)
    y = axis_angle((0,1,0), theta)
    z = axis_angle((0,0,1), psi)
    return compose(z, compose(y, x))


def distance(a, b):
    a, b = unit(a), unit(b)
    rel = _product((a[0], -a[1], -a[2], -a[3]), b)
    return 2*math.atan2(math.hypot(*rel[1:]), abs(rel[0]))


def sinc(x):
    if abs(x) < 1e-4:
        x2 = x*x
        return 1-x2/6+x2*x2/120
    return math.sin(x)/x


def slerp(a, b, t):
    a, b = unit(a), unit(b)
    t = number(t)
    if not 0 <= t <= 1:
        raise ValueError('0 <= t <= 1 required')
    d = sum(x*y for x,y in zip(a,b))
    if d < 0:
        b = tuple(-x for x in b)
        d = -d
    omega = math.acos(min(1.0, max(0.0, d)))
    den = sinc(omega)
    A = (1-t)*sinc((1-t)*omega)/den
    B = t*sinc(t*omega)/den
    return unit(tuple(A*x+B*y for x,y in zip(a,b)))


def rodrigues(axis, angle, v):
    """Test oracle only: ordinary random axes, not subnormal inputs."""
    n = math.hypot(*axis)
    a = tuple(x/n for x in axis)
    c, s = math.cos(angle), math.sin(angle)
    dot = sum(x*y for x,y in zip(a,v))
    axv = cross(a, v)
    return tuple(c*v[i] + s*axv[i] + (1-c)*a[i]*dot for i in range(3))


def self_test():
    rng = random.Random(12)
    checks = 0
    for _ in range(1000):
        axis = [rng.uniform(-1,1) for _ in range(3)]
        angle = rng.uniform(-6,6)
        v = [rng.uniform(-3,3) for _ in range(3)]
        q = axis_angle(axis, angle)
        expected = rodrigues(axis, angle, v)
        assert max(abs(x-y) for x,y in zip(rotate(q,v),expected)) < 2e-12
        assert max(abs(x-y) for x,y in zip(rotate(q,v),rotate(tuple(-x for x in q),v))) < 2e-12
        other = axis_angle((1,2,3), rng.uniform(-3,3))
        assert max(abs(x-y) for x,y in zip(rotate(compose(other,q),v),rotate(other,rotate(q,v)))) < 4e-12
        D = distance(q,other)
        for t in (0,.1,.25,.5,.9,1):
            r = slerp(q,other,t)
            assert abs(distance(q,r)-t*D) < 3e-12
            assert abs(distance(r,other)-(1-t)*D) < 3e-12
        checks += 15
    rad = math.radians
    a = euler(rad(10),rad(90),rad(40))
    b = euler(rad(30),rad(90),rad(60))
    assert distance(a,b) < 1e-12
    assert distance(euler(rad(10),rad(45),rad(40)),euler(rad(30),rad(45),rad(60))) > .1
    q = axis_angle((0,0,1),rad(170))
    r = axis_angle((0,0,1),rad(-170))
    assert abs(math.degrees(distance(q,r))-20) < 1e-10
    assert distance(slerp(q,r,.5),axis_angle((0,0,1),math.pi)) < 1e-12
    for q in ((1,0,0,0), (0,1,0,0), (1,1e-14,0,0), (1e-300,0,0,0)):
        assert distance(slerp(q,tuple(-x for x in q),.4),q) < 1e-12
    # Closed-form subnormal regressions; do not use the Rodrigues oracle.
    tiny = math.nextafter(0.0, 1.0)
    u = unit((tiny,tiny,0,0))
    assert abs(math.hypot(*u)-1) < 3e-16
    assert max(abs(x-y) for x,y in zip(u,(math.sqrt(.5),math.sqrt(.5),0,0))) < 3e-16
    assert max(abs(x-y) for x,y in zip(rotate((tiny,tiny,0,0),(0,1,0)),(0,0,1))) < 1e-15
    a = axis_angle((tiny,tiny,0),math.pi)
    assert max(abs(x-y) for x,y in zip(rotate(a,(1,0,0)),(0,1,0))) < 1e-15
    bad = [lambda: unit((0,0,0,0)), lambda: unit((True,0,0,0)),
           lambda: unit((float('inf'),0,0,0)), lambda: axis_angle((0,0,0),0),
           lambda: axis_angle((1,0,0),1e7), lambda: rotate((1,0,0,0),(1,2)),
           lambda: slerp((1,0,0,0),(1,0,0,0),1.1),
           lambda: slerp((1,0,0,0),(1,0,0,0),float('nan'))]
    for f in bad:
        try: f()
        except ValueError: pass
        else: raise AssertionError('invalid input accepted')
    return {'random_assertions':checks, 'special_assertions':12,
            'invalid_cases':len(bad), 'seed':12}


if __name__ == '__main__':
    import json
    print(json.dumps(self_test()))
```

[来源、材料权利与编写说明](sources.md)
