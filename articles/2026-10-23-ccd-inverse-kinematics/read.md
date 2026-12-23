# CCD 逆向运动学：为什么迭代调整关节有时会卡住？

拖着屏幕上的星星走，三节小手臂应该跟过去。最难的倒不是让它动，而是知道它停着的时候在说什么：手真的够不到，还是每个关节都在想「我单独转一下，只会更糟」？

先借一个办法把问题拆小：一次只准一个关节动，其他关节保持自己的弯曲角。这叫循环坐标下降（CCD），这里的坐标是待求的关节角，不是屏幕的 x 和 y。我们只讨论纸片动画里固定根部的二维定长链，只求一只手的位置；手朝哪儿、碰不碰墙、运动要多自然，都没有交给这段程序，更没有做实物控制。

## 先从三个角找一遍手

每根小杆的方向要继承前一根的转动。图里的角从 x 轴向上按逆时针算正，使用弧度。第一根摆 +0.2，第二个关节再折 −0.5，第二根朝的其实是 −0.3；第三个关节又加 +0.7，第三根就朝 +0.4。以根点 P₀=(0,0) 起步，将局部角一直相加得到方向 θᵢ，再把长度 Lᵢ 投到两个轴上，Pᵢ₊₁=Pᵢ+Lᵢ(cos θᵢ, sin θᵢ)。这就是程序里的正向运动学 `fk`。要倒着求角，也得靠它报出每一次试完之后手到底到了哪儿。

![图1](images/01-forward.png)
橙色星星 (1.2,1.6) 还离着末端。三根杆长 1.4、1.1、0.8，动作只改变方向，不改变任何一根的长度。

## 只准一个关节动，手走的是圆

钉住其他局部角，选中的关节 P 就像图钉：从它到手的那段形状整个绕着图钉转。令 u=E−P 指向手，v=T−P 指向星星。转 δ 后距离平方是 |R(δ)u−v|²。展开，|u|² 和 |v|² 都不变；能动的只有 −2v·R(δ)u。没有限位时，只要两个向量都非零，让它们朝同一个方向就能把这一项压到最小。这么做只改变朝向；若目标离图钉更远，仍会在同一条射线上留下差距。

![图2](images/02-one-coordinate.png)
图里的单杆长 1，目标 (0.6,0.8) 也离枢轴正好 1，才会在约 0.927 弧度处把误差清零。这是恰好够得着，不是把方向对准就自动到达。

## 向上转还是向下转？

把 (1,0) 分别转向 (0.6,0.8) 和 (0.6,−0.8)，点积都是 0.6。只做 acos，就会把两种情况报成同一个正角。把叉积的有符号结果放进 atan2 的第一个参数，点积放第二个，才读得出方向：δ=atan2(ux·vy−uy·vx, ux·vx+uy·vy)。二者都有同一个正长度因子，求角时不用预先归一化。两条射线方向完全相反时 ±π 在无约束旋转里等价；有角度区间时，稍后得把等价角和边界一起算。

![图3](images/03-signed.png)
同一个夹角，一个是约 +0.927，一个是约 −0.927。不要交换 atan2 两个参数。

## 下一个关节必须看见上一个的改动

第一轮从离手最近的关节开始，依次找索引 2、1、0。转完 2，把链重新算一遍；轮到 1 时，计算 u 已经要从刚移动的末端出发。若把三个角都按旧姿态算好再一起加，相当于三个人同时修同一个没更新的数字，不是这里的算法。

![图4](images/04-first-sweep.png)
图上的线叠起来，是三个时刻留下的影子，不是链上多了几根杆。轮过所有关节才叫一轮；没到阈值，就让最后得到的姿态接着参加下一轮。

![图5](images/05-endpoint-path.png)
末端的折线连接各次尝试后的坐标，不是逐帧的平滑轨迹，更不代表恒速。用距离平方记分，在精确算术下每次取当前坐标最优、旧角又可用，分数必不增加，于是这个非负分数列有极限。程序用浮点运算，所以它真的重新测量每个候选，只接受严格更小的距离平方。这个规则保住的是分数，不是「角度一定会停在唯一姿势」。

![图6](images/06-error.png)
本次三杆跟到星星用了 13 次关节尝试，距离约 9.41×10⁻⁷，低于 10⁻⁶。隔一轮移一下目标，或者把初始手臂折起来，都可能不是这个数字。

## 一种够不着，可以用尺证明

只看绕根点量出来的半径：最长的一杆再怎么折，也只能让其他杆用总长度尽量抵消它。所以没有角度限制、障碍和朝向要求时，最远是 Lsum，最近是 max(0, 2Lmax−Lsum)，中间构成可达圆环。长度 2 和 1 的两杆能伸到 3，却折不进半径 1。别误把外圈涂满。

![图7](images/07-reachability.png)
(0.4,0) 在内洞，(3.6,0) 在外圈之外，(1.5,0) 在可达环里。这是自由关节几何，不是程序的成功率热图。

![图8](images/08-outside.png)
还是那条三杆链，总长 3.3。把星星放到 (4.2,0)，拿尺就知道它至少差 0.9；原运行在 255 次尝试后停在约 0.900000。这次是几何告诉我们无解，停机只是恰好给出相符的数。

## 明明够得着，为什么两节都不动？

两杆长 2 和 1，首杆向右、第二杆折返，角度 (0,π)，手在 (1,0)。星星在 (1.5,0)，就在刚才那个可达的圆环里。单独转第二关节时，以 (2,0) 为枢轴，手和目标本就同向；单独转根关节时，以原点为中心，手和目标也本就同向。按每人只准转一次的规则，两关节都只能说「现在这角最好」。但它们一起转，反而做得到：用 cos q₁=(1.5²−2²−1²)/(2·2·1)=−0.6875 找折角，再取 q₀=−atan2(sin q₁, 2+cos q₁) 把末端方向挪回水平。代入以后就是 (1.5,0)。

![图9](images/09-stuck.png)
蓝线是 CCD 真正卡住的姿势，误差距离 0.5；绿线是独立构造出的解，不是 CCD 最后一下突然开窍。这里能说每个坐标单独都没有更好的角，不能据此把它说成对任意联合转动都严格局部最优。

![图10](images/10-restart.png)
把初始角改成 (0.1,π−0.1)，同一目标 14 次尝试后落到阈值内，距离约 3.55×10⁻⁷。动画里可以沿用上一帧，也可以测试几个重启姿势；换起点要付额外计算，并可能突然换一种弯肘方式。这里仅演示一次确定起点的改变，不保证总能脱困。

## 限位最好早一点告诉它

一只纸片手如果只准在一段角度里活动，直接在有限的角度集合里找，而不是先假装能伸过去再夹回来。每个局部角使用 [−π,π] 内的闭区间，初始角也必须合法。目标函数是一段余弦，区间内的对齐角是最低点，反向是最高；若最低点不在区间内，只需比较两端。程序保留旧角，试区间端点与落在区间中的 desired+2kπ；本模型的角度范围里 k 从 −2 到 2 足够。

![图11](images/11-limits.png)
两根单位杆要够 (0,1.8)，根角限在 [−0.2,0.2]，第二角限在 [−0.3,0.3]。算例最后到 (0.2,0.3) **这对角度**，距离约 2.170。自由圆盘里的点，受限以后不一定还有解。

![图12](images/12-wrap-limits.png)
当前 170°，向 −170° 转的最短方向是 +20°。新角写成 190° 没错，但若直接夹到许可上限 175°，就把真正合法的等价角 −170° 丢了。光说「先 wrap 再夹」也不能跳过比较两个端点；角度在圆上，不是在无限长的直尺上。无约束角整理到 [−π,π)；有约束就按指定闭区间比较。此实现不接受跨分支切口的短弧写法，输入的度数只用于说明，代码仍用弧度。

## 没有方向，不要强行替它选方向

若手恰好压在枢轴上，转动不挪手。若目标就在枢轴上，转一圈和目标的距离都一样。两种情况都没有接下来该朝哪儿的有用信息，不把决定交给 atan2(0,0)。

![图13](images/13-zero.png)
程序在 |u| 或 |v|≤10⁻¹² 时跳过，这是场景长度里的绝对阈值；极小比例的动画模型不能照搬。输入限制为 1–32 根杆、杆长 10⁻⁶ 至 1000、目标分量绝对值最多 10⁴。到容差内叫 `reached`；一整轮的距离平方改进不超过 10⁻¹² 叫 `stalled`；用完轮数叫 `budget`。后两项都不是无解证明。零轮也可以用来只看初始状态，正常运行每次尝试后都检查是否到达。

![图14](images/14-order.png)
换成从根往手访问，图中同起点同目标变成 19 次，和原顺序的 13 次找到了不同姿态。不要据此宣布某种顺序永远快。一只手到位也没替你选好手掌朝向；两只手若共用关节，甚至会出现一边进步另一边后退。

## 代码为什么宁可多算几遍？

每个关节只试有限个候选，但每个候选都从头执行一次 O(n) 的正向计算。一轮让 n 个关节试一遍，就是 O(n²)，K 轮的上限 O(Kn²)。这么写容易复算图上的每一个点，不能拿它代表所有实现的最佳速度。

![图15](images/15-cost.png)
图画的是 n 和 n² 的增长，不是毫秒。调试轨迹还保存每次尝试的 n 个角与 n+1 个点，总空间 O(Kn²)；不保存履历，当前状态和候选只用 O(n) 额外空间。

![图16](images/16-tests.png)
用复数逐段旋转做了独立位置参照，300 个单关节题各扫描 501 个角，150,300 次比较中程序候选的误差没有超过网格参考（允许 10⁻¹⁰ 余量）。另外 200 个随机整链测试逐步检查误差不增及杆长不变；八类边界包括反向、零向量、零预算、初始命中、卡住、重启和外圈下界。这些都是教学程序的有限检查。

我会留图 9 当回归测试。越是看上去动作顺滑，越容易忘记把「没到」和「够不着」分开。先钉住一个具体反例，再放心去调顺一帧动画。

## 完整教学代码：ccd_lab.py

将第一段存为 ccd_lab.py；使用 Python 3，依赖只有标准库。入口是 solve，其他几何函数供已验证参数的示例调用。

```python
"""Original educational 2-D CCD; positions only, not a robot controller."""
import math
PI = math.pi
TAU = 2 * PI

def wrap(a):
    return (a + PI) % TAU - PI

def fk(lengths, angles):
    x = y = heading = 0.0
    points = [(x, y)]
    for length, angle in zip(lengths, angles):
        heading += angle
        x += length * math.cos(heading)
        y += length * math.sin(heading)
        points.append((x, y))
    return points

def error2(point, target):
    return sum((a-b)**2 for a, b in zip(point, target))

def joint_step(lengths, angles, target, joint, interval=None):
    """Internal routine: assumes validated, feasible state from solve()."""
    points = fk(lengths, angles)
    p, e = points[joint], points[-1]
    u = (e[0]-p[0], e[1]-p[1])
    v = (target[0]-p[0], target[1]-p[1])
    old = error2(e, target)
    # Below this model's absolute resolution, keep the current coordinate.
    if math.hypot(*u) <= 1e-12 or math.hypot(*v) <= 1e-12:
        return angles[:], old
    delta = math.atan2(u[0]*v[1]-u[1]*v[0], u[0]*v[0]+u[1]*v[1])
    desired = angles[joint] + delta
    if interval is None:
        candidates = [wrap(desired)]
    else:
        lo, hi = interval
        candidates = [lo, hi]
        candidates += [desired+k*TAU for k in range(-2, 3)
                       if lo <= desired+k*TAU <= hi]
    # Keeping the old value protects against floating-point increases.
    best, best_error = angles[:], old
    for value in candidates:
        trial = angles[:]
        trial[joint] = value
        cost = error2(fk(lengths, trial)[-1], target)
        if cost < best_error:
            best, best_error = trial, cost
    return best, best_error

def solve(lengths, initial, target, limits=None, sweeps=80,
          tolerance=1e-6, reverse=True):
    """Public entry. Angles in radians; y up; relative joint angles.
    Limits are None or one closed interval per joint inside [-pi, pi].
    Returned trace includes initial state and every attempted joint update.
    """
    lengths, angles, target = list(lengths), list(initial), tuple(target)
    n = len(lengths)
    def finite(x):
        return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
    if not 1 <= n <= 32 or len(angles) != n or len(target) != 2:
        raise ValueError('shape')
    if not all(finite(x) and 1e-6 <= x <= 1000 for x in lengths):
        raise ValueError('lengths')
    if not all(finite(x) and -PI <= x <= PI for x in angles):
        raise ValueError('angles')
    if not all(finite(x) and abs(x) <= 1e4 for x in target):
        raise ValueError('target')
    if type(sweeps) is not int or not 0 <= sweeps <= 10000:
        raise ValueError('sweeps')
    if not finite(tolerance) or not 1e-10 <= tolerance <= 1:
        raise ValueError('tolerance')
    if type(reverse) is not bool:
        raise ValueError('order')
    limits = [None]*n if limits is None else list(limits)
    if len(limits) != n:
        raise ValueError('limits shape')
    for q, lim in zip(angles, limits):
        if lim is not None:
            if len(lim) != 2 or not all(finite(x) for x in lim):
                raise ValueError('limit pair')
            lo, hi = lim
            if not -PI <= lo <= q <= hi <= PI:
                raise ValueError('infeasible limits/initial state')
    def record(sweep, joint):
        points = fk(lengths, angles)
        return dict(sweep=sweep, joint=joint, angles=angles[:],
                    points=points, error2=error2(points[-1], target))
    trace = [record(0, None)]
    if trace[-1]['error2'] <= tolerance**2:
        return dict(status='reached', trace=trace)
    order = range(n-1, -1, -1) if reverse else range(n)
    for sweep in range(1, sweeps+1):
        before = trace[-1]['error2']
        for joint in order:
            angles, cost = joint_step(lengths, angles, target, joint, limits[joint])
            trace.append(record(sweep, joint))
            if cost <= tolerance**2:
                return dict(status='reached', trace=trace)
        if before - trace[-1]['error2'] <= 1e-12:
            return dict(status='stalled', trace=trace)
    return dict(status='budget', trace=trace)

if __name__ == '__main__':
    result = solve([1.4, 1.1, .8], [.2, -.5, .7], (1.2, 1.6))
    print(result['status'], len(result['trace'])-1,
          math.sqrt(result['trace'][-1]['error2']))
```

## 复现与对照

创建 checks 目录，将第二段存为 checks/experiments.py 后执行。输出同名 JSON 会被覆写，建议在临时目录复跑。

```python
import sys, pathlib, math, random, json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from ccd_lab import *
P=pathlib.Path(__file__).resolve().parents[1]
rng=random.Random(17023)
# Independent dense angular sampling: chosen one-coordinate result must beat grid.
cases=0
for _ in range(300):
 n=rng.randint(1,5); L=[rng.uniform(.2,2) for _ in range(n)];q=[rng.uniform(-PI,PI) for _ in L]; t=(rng.uniform(-4,4),rng.uniform(-4,4)); j=rng.randrange(n)
 lo=rng.uniform(-PI,q[j]);hi=rng.uniform(q[j],PI); lim=(lo,hi) if _%2 else None
 out,cost=joint_step(L,q,t,j,lim)
 a,b=(-PI,PI) if lim is None else lim
 for k in range(501):
  qt=q[:];qt[j]=a+(b-a)*k/500
  # Complex products, rather than fk's accumulated angle sum.
  z=0j;heading=1+0j
  for length,angle in zip(L,qt):heading*=complex(math.cos(angle),math.sin(angle));z+=length*heading
  ref=abs(z-complex(*t))**2
  assert cost<=ref+1e-10,(cost,ref)
  cases+=1
for _ in range(200):
 L=[rng.uniform(.1,2) for i in range(rng.randint(1,6))];q=[rng.uniform(-PI,PI) for l in L]; t=[rng.uniform(-5,5),rng.uniform(-5,5)];r=solve(L,q,t)
 for a,b in zip(r['trace'],r['trace'][1:]):assert b['error2']<=a['error2']
 for a in r['trace']:
  for i,l in enumerate(L):assert abs(math.dist(a['points'][i],a['points'][i+1])-l)<1e-12
main=solve([1.4,1.1,.8],[.2,-.5,.7],(1.2,1.6))
locked=solve([2,1],[0,PI],(1.5,0))
perturb=solve([2,1],[.1,PI-.1],(1.5,0),sweeps=200)
external=solve([1.4,1.1,.8],[.2,-.5,.7],(4.2,0),sweeps=200)
limited=solve([1,1],[0,0],(0,1.8),limits=[(-.2,.2),(-.3,.3)],sweeps=100)
forward=solve([1.4,1.1,.8],[.2,-.5,.7],(1.2,1.6),reverse=False)
zero=solve([1,1],[0,PI],(0,0))
assert locked['status']=='stalled' and abs(locked['trace'][-1]['error2']-.25)<1e-14
assert perturb['status']=='reached'
assert abs(math.sqrt(external['trace'][-1]['error2'])-.9)<1e-8
assert zero['status']=='reached' and len(zero['trace'])==1
# Opposite ray, exact target at joint, budget zero, stationary zero endpoint.
assert abs(joint_step([1],[0],(-1,0),0)[1])<1e-28
assert joint_step([1],[0],(0,0),0)[0]==[0]
assert solve([1],[0],(0,1),sweeps=0)['status']=='budget'
assert joint_step([1,1],[0,PI],(1,1),0)[0]==[0,PI]
results=dict(main=main,locked=locked,perturb=perturb,external=external,limited=limited,forward=forward,zero=zero)
(P/'checks/results.json').write_text(json.dumps(results,indent=2))
(P/'checks/tests.json').write_text(json.dumps(dict(dense_grid_comparisons=cases,random_full_solves=200,explicit_boundary_cases=8,status='AUTHOR_TESTS_PASS'),indent=2))
print({k:(v['status'],len(v['trace'])-1,math.sqrt(v['trace'][-1]['error2'])) for k,v in results.items()});print('grid',cases)
```

[来源、材料权利与编写说明](sources.md)
