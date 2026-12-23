# 两片三角形相互遮挡，深度缓冲怎样判断每个像素位置的可见表面？

## 先画谁？题目可能没有答案

一张紫色三角形斜着穿过橙色三角形，屏幕左侧是紫色盖住橙色；到屏幕右侧，位置反过来。要是坚持整张画完再画下一张，无论先选哪张，总有一边画错。

换到屏幕上一个点看，事情就简单了：这里有好几片三角形经过，究竟该让谁露出来？每个采样位置只记一笔当前胜出的深度，后来者更近就接替它。图里蓝、橙两片轴深度各自固定，紫片一边近一边远；浅灰没被画到。这个结果来自文末小程序，不是游戏截图。我们把顶点投影和采样位置当已知，集中看遮挡怎么判、精度不够时怎么判错。

![图1](images/01-visible.png)
图1｜自写单采样光栅器输出：橙、蓝、紫三片三角形相互遮挡，浅灰是背景。

## 新来的更近，才有资格换颜色

把相机朝向定为正 z。这里的 z 是顺着相机轴量的，不是拿尺子从相机斜着量到点。近裁面 n>0，远裁面 f>n；投影后的 d 从近端 0 到远端 1。

开画前把深度填成 1。新片元的 d 严格小于已有值就通过，模型同时写下颜色和深度；不通过，两项都不动。读深度和写深度其实是两件事，若让新片元只读不写，下一个片元面对的仍是旧值。

严格 LESS 还带来一个容易漏掉的边界：远裁面上的 d 恰好是 1，它未必被裁剪掉，但跟清除值比就过不了。改用 LESS_EQUAL，恰好相等时的结果也随之变了。

![图2](images/02-test.png)
图2｜比较的是映射后的深度；C 虽然后画，却比已经留下的 B 更远。

## 后来者看见的是目前的冠军

假定同一位置只需要一个不透明结果，且没有着色器改深度或其他测试改变候选。处理过 k 个片元，缓冲里就是这些值和清除值中的最小者；再来一个，只比较一次就知道要不要改。先输给当前表面的那个片元，不会因为后面来的人变了就又赢回来，删掉它的记录没关系。

所以没有影响结果的平局时，三个三角形的六种提交顺序最后都一样，程序确实逐一跑过，并比较正向、反向两套映射下的整张所有者表。有平局就另说：LESS 保住先来的颜色，LESS_EQUAL 允许后到的覆盖。

![图3](images/03-orders.png)
图3｜三片三角形的六种提交顺序，在这组无决定性深度平局的样本上得到同一结果。

## 一个像素未必只有一个比较位置

走到三角形轮廓，一个像素的一半可能在里面，一半在外面。决定采样位置在不在三角形里是覆盖测试，决定那个位置谁更近才是深度测试。后者单独不会把轮廓修平。

这里每个像素只试中心，然后才比较深度。多重采样在同一像素里试几个位置，有些位置能看见不同表面，就可能各需一份深度。本程序没有实现 MSAA，也不照真正图形 API 的 top-left 规则分配共享边；模型把边界包含在内，同一共边处碰到两个候选，就照前面的深度和平局约定处理。

![图4](images/04-samples.png)
图4｜同一像素内的多个采样点可能被不同表面覆盖；右图只是采样布局示意。

## 为什么远处的深度都挤到 1 附近？

相机轴上的 z 变进裁剪空间以后，常见透视矩阵给出 z_clip=A z+B 和 w_clip=z；一除，得到 d=A+B/z。给 d(n)=0、d(f)=1 两个端点作为约束，就有 A=f/(f−n)，B=−fn/(f−n)，也就是 d(z)=f(z−n)/(z(f−n))。

它仍然能排同一条视线上的前后，因为导数 fn/((f−n)z²) 始终是正的。只是 z 越大，导数越小：走同样长的一步，远处的 d 比近处动得少。至于两条不同视线，即使轴深度相等，到相机的直线距离也未必相等。

![图5](images/05-map.png)
图5｜near=1、far=9 时的独立公式计算：远处很长一段空间挤在深度值 1 附近。

## 屏幕上走到一半，不等于在空间里走到一半

画一条投影过的边，两个顶点的轴深度是 2 和 8。到了屏幕中点，直觉可能填 5，但应该插的是倒数：两端 1/2 和 1/8 平均成 5/16，反过来 z 是 3.2。用 n=1、f=9 算，两个顶点的 d 分别是 9/16 和 63/64，平均 99/128，反解也是 3.2。

到三角形内部，把两份各半的权重换成三份屏幕重心权重就行：λ0+λ1+λ2=1，d=Σλi di。因为 1/z 在这个屏幕三角形上是仿射的，d 又只是给它乘常数再加常数。纹理等常规顶点属性通常需要透视正确插值；已经除过 w 的投影深度不该再当成纹理坐标除一次。

![图6](images/06-interpolate.png)
图6｜先对顶点投影深度做屏幕线性插值，屏幕中点深度为 99/128，对应轴向 z=3.2。

## 把这张深度表当灰度图

回头看第一张遮挡图。同一个程序不输出颜色，而把存下来的 d 写成亮暗：平放在固定 z 的表面是一块纯色，斜过去的紫面是一段渐变，没画到的背景还是 1。

要把亮暗对应的 d 换回轴深度，用 z=nf/[f−d(f−n)]，前提是 n、f 和映射都与那次渲染一致。至于它究竟是背景还是几何留下来的值，代码另用 owner=-1 标记；只看到 1，换一套比较规则就可能猜错。

![图7](images/07-depth.png)
图7｜图1同一次运行的深度缓冲；背景为清除值 1，颜色梯度不是世界空间距离的线性刻度。

## 有十六个刻度，不等于能分清十六段等长空间

拿 4 位无符号归一化深度来试，0 到 1 只有十六个位置；一般 b 位下是 k/(2^b−1)。程序把 d 舍到最近的刻度，半格取偶数码，这是实验自己的约定。把码一个个反解为 z，最后几格之间的实际空间明显更长。

如果只估算很小的一段，把上一节的导数倒过来，有 Δz≈(f−n)z²Δd/(fn)，远处误差大致随 z² 放大。图8、9则直接反解实际相邻编码，并没有拿微分近似代替端点。

![图8](images/08-unorm.png)
图8｜把4位整数的16个可表示深度逐一反解为空间位置，可以直接看到远端格距变大。

## 要救远处的地面，先看看 near 是不是贴得太近

图9把 f 固定在 1000，深度格式固定为 16 位，只把 n 从 0.1 调为 1、10。看最后两个编码能分开多远，n 往外一点，远端能分辨的距离就细一点。当然，离镜头太近的模型也会被裁，所以问题是贴到这么近是否真的需要，而非越远越好。

调 far 也会变，但如果 f 早就远大于 n，f/(f−n) 已经接近 1。先按实际场景和格式算一遍，别把画质全押在缩短远裁面上。

![图9](images/09-near.png)
图9｜固定 far=1000 的16位整数模型：最后两个深度编码对应的空间间隔随 near 增大而缩小。

## 两张片子本来一前一后，写进缓冲却打平了

用 n=1、f=100，把两张重叠三角形放到 z=80 和 81。它们不在同一空间位置，可映射再量化到 8 位，写下的码一模一样。严格 LESS 没有东西可比了，谁先画谁留下。互换提交顺序，两张图颜色就变了。

这并不是一次运动中的闪烁演示，证明的是光是量化就可能让前后两层打平。真实画面还会受几乎共面的几何、投影计算误差、变换或偏移影响。去重、把几何拉开、调裁剪面或换格式都可以试；深度偏移加太多反而会把本来该遮住的地方顶出来，而且方向得跟着深度约定走。

![图10](images/10-tie.png)
图10｜自写实验中的量化平局：两张完全重叠的三角形交换提交顺序，最终颜色随之改变。

## 把尺子翻个头，少的刻度并不会回来

反过来用 d_rev=1−d=n(f−z)/(z(f−n))，近端是 1、远端是 0，GREATER 才挑到较近者。如果存的是均匀整数，同样那些可表示值只是倒过来排，空间刻度没有因此变多。半格舍入得看规则，别假定任何输入都能得到互补编码。

真正有趣的是浮点：越靠近零能排进越密的正数。远处本来是透视映射最挤的地方，现在把它送到浮点的密刻度区，两个特点刚好能互相补偿一些。

![图11](images/11-integer.png)
图11｜正反向4位整数的可表示集合相同；反向 Z 的主要精度收益不能归功于“整数倒序”。

## 实测误差的是存储，不是整块显卡

图12拿五个指定位置，用精确有理数算出理论 d，转为 binary32 再用精确公式反解，问仅仅保存这个值就能错出多少 z。正向在靠近 1 的地方没有越来越窄的刻度，这组对照因而明显偏向反向。换 f 或样本，具体数字也会变。

Python 示例实际先转 binary64 再打包到 binary32，其他推算保留 Fraction。图上既没有真实顶点矩阵乘法的误差，也没有 GPU 的插值、写入和驱动路径，不应用来承诺硬件误差。

![图12](images/12-float.png)
图12｜五个测试位置的 binary32 存储误差实验：本例反向映射更精确，但不是完整渲染管线的保证。

## 反向也要让读深度的人知道

映射翻了，清除值也要填 0，比较换严格 GREATER。远裁面恰好等于清除值，仍然不通过。读缓冲还原位置的后处理改用 z=nf/[n+d_rev(f−n)]；阴影等其他通道也要与产出它的深度约定合得上。

当 far 趋向无穷，正向会趋于 1−n/z，反向趋于 n/z；这不是有限 far 的示例可切换功能，程序拒绝无穷输入。落地还得核对 API 的裁剪空间、窗口深度和缓冲格式，不把这套 [0,1] 推导原样拿去套不同范围。

![图13](images/13-reverse.png)
图13｜本篇 [0,1] 深度约定下的配置对照；只换比较符号会让结果错误。

## 一面半透明玻璃不能只留最前面

较近的不透明片能把远片从结果里完全删掉，较近的半透明片不能。给远蓝、近红都设 α=0.5，背景是黑色，按 C_out=α C_src+(1−α) C_dst 合成。蓝后红得 (0.5,0,0.25)，红后蓝是 (0.25,0,0.5)，只留红则是 (0.5,0,0)。图里的色块只表示线性数值。

常见画法是先写不透明深度，半透明表面只拿它测试不再改写，并尽量从后往前合成。玻璃彼此穿插仍可能没法按整个物体排序，这时要拆得更细或用顺序无关透明；最近深度看不见第二层，不会代劳。

![图14](images/14-alpha.png)
图14｜普通 alpha 合成必须保留后方贡献；单个最近深度不能独自表达这层颜色关系。

## 实验接受哪些三角形？

顶点输入已经投影成屏幕 x、y，再配相机轴深度 z；屏幕取 [-1,1]²。三角形不能跨越近、远裁面，也不做背面剔除或光照。屏幕外的位置只是采不到，覆盖以重心判定。render 输出二维 owner 与 depth，测试先插值，按需量化再比较更新。

输入只收内建 int 和 Fraction，n 至少 1/1000，f 最多 1000000，尺寸 1 到 128，编号必须唯一、非负。T 个三角形遍历 W×H 个采样是 O(TWH)，输入复制和列表验重还占 O(T) 空间、最坏 O(T²) 比较。合起来时间 O(T²+TWH)、含输出的额外空间 O(T+WH)，把有理数算术视作单位操作，未计真实位复杂度。

![图15](images/15-boundary.png)
图15｜模型边界：用精确有理数隔离深度机制，不能把这些输出当作显卡精度或速度评测。

## 把最顺手的猜想写进程序，看看哪里会失败

将完整代码存为 depth_lab.py，用 Python 3 运行即可，无第三方库。先把 sample_depth 改成插完 z 再映射，看中点为什么验不过；再试不写深度、提高 8 位例子的格式位数并打印实际码，以及提交一张恰在 far 的三角形。屏幕上的颜色只是结果，知道写入的是哪个数，才知道这次是比较分出胜负，还是压根没分出来。

![图16](images/16-tests.png)
图16｜本次自写代码实际运行的检查计数；测试覆盖模型契约，不声称覆盖所有 GPU 行为。

## 完整可运行实验

保存为 `depth_lab.py`，运行 `python depth_lab.py`。仅依赖 Python 标准库。

```python
"""Exact rational, one-sample opaque depth teaching model; not GPU emulation."""
from fractions import Fraction as F
from itertools import permutations
import struct


def rat(x):
    if type(x) not in (int, F):
        raise ValueError('built-in int or Fraction required')
    return F(x)


def planes(n, f):
    n, f = rat(n), rat(f)
    if not F(1, 1000) <= n < f <= 10**6:
        raise ValueError('1/1000 <= near < far <= 1000000 required')
    return n, f


def depth(z, n=1, f=9, reverse=False):
    n, f = planes(n, f)
    z = rat(z)
    if type(reverse) is not bool or not n <= z <= f:
        raise ValueError('boolean reverse and in-frustum positive z required')
    return n*(f-z)/(z*(f-n)) if reverse else f*(z-n)/(z*(f-n))


def decode(d, n=1, f=9, reverse=False):
    n, f = planes(n, f)
    d = rat(d)
    if type(reverse) is not bool or not 0 <= d <= 1:
        raise ValueError('boolean reverse and unit depth required')
    return n*f/(n+d*(f-n)) if reverse else n*f/(f-d*(f-n))


def store(d, mode='exact'):
    d = rat(d)
    if not 0 <= d <= 1:
        raise ValueError('unit depth required')
    if mode == 'exact':
        return d
    if type(mode) is int and 1 <= mode <= 24:
        q = 2**mode-1
        return F(round(d*q), q)  # exact round-to-nearest, ties-to-even
    if mode == 'float32':
        # float64 conversion followed by binary32; a storage-only model.
        return F(struct.unpack('!f', struct.pack('!f', float(d)))[0])
    raise ValueError('exact, float32, or integer bits 1..24 required')


def barycentric(p, vertices):
    if type(p) not in (list, tuple) or len(p) != 2:
        raise ValueError('2D sample required')
    if type(vertices) not in (list, tuple) or len(vertices) != 3:
        raise ValueError('three screen vertices required')
    pts = []
    for v in vertices:
        if type(v) not in (list, tuple) or len(v) != 2:
            raise ValueError('2D vertices required')
        pts.append(tuple(rat(t) for t in v))
    x,y = map(rat,p)
    (a,b),(c,d),(e,f) = pts
    den = (d-f)*(a-e)+(e-c)*(b-f)
    if den == 0:
        raise ValueError('degenerate triangle')
    l0 = ((d-f)*(x-e)+(e-c)*(y-f))/den
    l1 = ((f-b)*(x-e)+(a-e)*(y-f))/den
    return l0,l1,1-l0-l1


def sample_depth(p, tri, n=1, f=9, reverse=False):
    if type(tri) not in (list, tuple) or len(tri) != 3:
        raise ValueError('three (screen x, screen y, positive z) vertices')
    verts = []
    for v in tri:
        if type(v) not in (list, tuple) or len(v) != 3:
            raise ValueError('three coordinates per vertex')
        verts.append(tuple(rat(t) for t in v))
    ds = [depth(v[2], n, f, reverse) for v in verts]
    w = barycentric(p, [v[:2] for v in verts])
    if min(w) < 0:
        return None
    return sum((a*b for a,b in zip(w,ds)), F(0))


def render(triangles, size=24, n=1, f=9, reverse=False, mode='exact'):
    if type(size) is not int or not 1 <= size <= 128:
        raise ValueError('integer size 1..128 required')
    planes(n,f)
    if type(reverse) is not bool:
        raise ValueError('boolean reverse required')
    clear = store(F(0 if reverse else 1),mode)
    owners = [[-1]*size for _ in range(size)]
    values = [[clear]*size for _ in range(size)]
    # Caller supplies finite sequence of unique integer IDs and valid triangles.
    entries = list(triangles)
    ids = []
    for ident,tri in entries:
        if type(ident) is not int or ident < 0 or ident in ids:
            raise ValueError('distinct nonnegative integer IDs required')
        ids.append(ident)
        sample_depth((0,0),tri,n,f,reverse)  # validate before mutating output
    for ident,tri in entries:
        for j in range(size):
            for i in range(size):
                p = (F(2*i+1,size)-1, F(2*j+1,size)-1)
                d = sample_depth(p,tri,n,f,reverse)
                if d is None:
                    continue
                v = store(d,mode)
                passed = v > values[j][i] if reverse else v < values[j][i]
                if passed:
                    values[j][i],owners[j][i] = v,ident
    return owners,values


def demo_triangles():
    return [(0, ((F(-4,5),F(-3,4),6),(F(4,5),F(-3,4),6),(0,F(4,5),6))),
            (1, ((F(-9,10),F(1,2),3),(F(3,4),F(1,2),3),(F(1,5),F(-9,10),3))),
            (2, ((F(-3,5),F(-1,5),2),(F(9,10),F(-1,5),8),(F(1,5),F(9,10),4)))]


def self_test():
    checks = 0
    for n,f in [(F(1,10),1000),(1,9),(3,20)]:
        for k in range(101):
            z=n+(f-n)*F(k,100)
            for rev in (False,True):
                d=depth(z,n,f,rev)
                assert decode(d,n,f,rev)==z
                assert d+depth(z,n,f,not rev)==1
                checks+=2
    tris=demo_triangles()
    baseline=render(tris,size=12)[0]
    for order in permutations(tris):
        assert render(order,size=12)[0]==baseline
        assert render(order,size=12,reverse=True)[0]==baseline
        checks+=2
    for bits in range(1,9):
        q=2**bits-1
        for k in range(2*q+1):
            d=F(k,2*q)
            assert abs(store(d,bits)-d)<=F(1,2*q)
            checks+=1
    a=((0,0,2),(1,0,8),(0,1,4));p=(F(1,2),0)
    assert sample_depth(p,a)==depth(F(16,5))
    assert sample_depth(p,a)!=depth(5)
    assert sample_depth((2,2),a) is None
    # Far-plane equality fails strict comparison with the clear value.
    far=[(0,tuple((x,y,9) for x,y,_ in tris[0][1]))]
    assert all(i==-1 for row in render(far,6)[0] for i in row)
    assert all(i==-1 for row in render(far,6,reverse=True)[0] for i in row)
    # Equal quantized depths: first submitted primitive wins.
    full=((-1,-1,80),(1,-1,80),(0,1,80))
    close=tuple((x,y,81) for x,y,z in full)
    assert store(depth(80,1,100),8)==store(depth(81,1,100),8)
    assert render([(0,full),(1,close)],8,1,100,mode=8)[0]!=render([(1,close),(0,full)],8,1,100,mode=8)[0]
    bad=[lambda:depth(True),lambda:depth(0),lambda:depth(2,2,2),
         lambda:depth(2.0),lambda:decode(2),lambda:store(F(1,2),True),
         lambda:barycentric((0,0),((0,0),(1,1),(2,2))),
         lambda:render(tris,0),lambda:render(tris,reverse=1)]
    for fn in bad:
        try:fn()
        except ValueError:pass
        else:raise AssertionError('invalid accepted')
    return {'exact_checks':checks,'special_checks':7,'invalid_cases':len(bad)}


if __name__=='__main__':
    import json
    print(json.dumps(self_test()))
```

## 短版｜深度缓冲不是一张线性的距离表

两个三角形抢同一个屏幕采样点时，深度缓冲先比较，再决定谁能写入颜色。对不透明表面，只要留下最近者；这等价于不断维护最小值，不用存下所有候选。

本文统一相机朝正 z、near=n、far=f，深度范围 [0,1]。正向映射 d=f(z−n)/(z(f−n))，清除为1，用严格 LESS。相等不通过，因此量化成相同深度时会留下先提交者；恰在 far 的候选也过不了这个严格比较。

透视让 d 与1/z成线性关系，而不是与 z 成线性关系。屏幕三角形内可以线性插值投影后的 d，却不能直接线性插值轴深度 z。固定整数深度步长反解到远处，会对应更大的空间间隔：这就是两个近乎重合表面可能无法区分的原因之一。

别把 near 无谓地放得太小；反向 Z 通常要配合合适浮点格式、[0,1]约定、反向投影、清0、GREATER和正确的后续解码。它不是所有闪烁问题的万能药。透明表面还要保留后方颜色贡献，单个最近深度不够。

长版用16张原创教学图和一份完整可运行的有理数光栅模型，把这些条件逐项拆开；实际自检包含2236项精确检查、7项特殊情形与9项非法输入。这里只模拟单采样覆盖、深度插值、可选存储量化与比较，不是GPU评测。

---

[来源、材料权利与编写说明](sources.md)
