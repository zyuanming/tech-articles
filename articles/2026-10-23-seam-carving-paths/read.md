# Seam Carving：怎样缩小图片宽度，同时尽量保留主体？

把一张合照塞进窄卡片：直接压扁，人脸跟着变窄；裁两边，站边上的人可能没了。要是每行各找一个像素，比如从两人之间的空地穿下去，图就可以少一列，却不用把所有东西一起缩。

这就是缝隙雕刻。它不补画，把那条歪歪扭扭的缝拿走，把每行剩下的像素拼起来。下面先不动真实照片：实验用 32 行、40 列的灰度图，底色是 35，两块矩形是 220。想知道哪块被压窄，不用猜滤镜，直接数程序留下的像素。

![图1](images/01-comparison.png)

图1｜同一个原创灰度阵列：原始、逐次删缝和最近邻缩放的真实输出。显示保持方形像素，未横向拉伸结果。图中的水平最近邻缩放只是一种明确可复现的比较基线，不代表所有高质量缩放方法。这里的关键区别是：缩放按位置取样，缝隙雕刻按代价选像素。后者有时能留下矩形的宽度，却也会改变间距，甚至把主体本身删薄。成功和失败都会摆出来。

## 一条竖缝能拐弯，不能跳

用从零起算的行列号，从顶到底列出要删的列：`[x₀, x₁, …, x(H−1)]`。每行必须有一个落在 [0,W−1] 的数，邻行的列号只许差 0 或 1。这是在 8 邻域中每步必须往下一行的路径，不允许把同一行删几次、横走或倒退。

假如允许第一行删左端、下一行删得很靠右，原来跨两行的直边就可能错开；把删点连成缝能减少这种撕裂，不代表它不会穿过眼睛或者文字。

![图2](images/02-connected.png)

图2｜红线 [1,1,2,2,2] 是一条合法竖缝；删完后每行都少一格。

## 一枚像素的价格，看它两边差多少

先给每格一个只从眼下这张图算出来的整数代价：横邻居差的绝对值加上纵邻居差的绝对值，也就是 `e(y,x) = |I(y,右邻) − I(y,左邻)| + |I(下邻,x) − I(上邻,x)|`。不除以 2，否则实验的代价会不同。贴在图边时，越界邻居夹到最近合法索引，不绕回去，也不另设一圈无穷大。

拿 3×4 灰度输入算，160 那格的左右、上下各差 80，代价 160；顶角 120 的左邻和上邻就是自己，代价 240。不要看灰度数字谁大：决定价格的是邻居的变化，亮而平的地方也可以白送，暗而有纹理的地方反而很贵。

![图3](images/03-stencil.png)

图3｜实际输入左上3×3区域：中心灰度160，左右差80、上下差80，所以按这个约定算出的能量为160。接下来反复使用的3×4灰度输入是：

```
120    0  200   80
  0  160   80    0
200   80  200  160
```

![图4](images/04-energy.png)

图4｜反例输入的完整能量矩阵。边缘用夹紧索引，不首尾相接；能量并不等于灰度值。注意：白的地方不一定贵，黑的地方也不一定便宜。决定代价的是邻域变化，不是颜色深浅。大片平滑区域内部可能全是零；而有纹理的草地、砖墙可能很贵。一个平滑的人脸区域，未必会比背后的纹理得到更高代价。

## 第一步省一块，最后可能多花六块

为了单独看路径，先把图5的 5×4 表当成设定好的价目表，它不是上一张灰度图算出来的。每行最便宜的格子可能不相邻；选第一个最便宜的格子以后只看眼前，仍然可能绕不出去。在下方的三行反例走左侧的两个 1，最后只能接 9，一共 11。先花 2 走中间，接右下的 2 再接 1，反而只要 5。

不必把三条、九条、二十七条后续路线全留住。同一轮里代价表固定，同一个格子往后能走的路不受来路影响。所以两条前缀到达同一格，只保留累计更便宜的那个。这个理由比公式重要；若给缝加上“最多转两次弯”，就必须连方向和已转次数一起记，光知道站在哪一格不够。

![图5](images/05-cost.png)

图5｜教学用5×4代价矩阵直接由代码定义，用来逐格核算DP；它不是图4的延续。一条路径的总价，就是它经过的格子相加。目标是在所有合法竖缝里找到总价最低的一条。

```
1  2  9
1  9  2
9  9  1
```

## 给格子记下从顶上走到这里的最低总价

顶行抄自己的代价，`M(0,x) = e(0,x)`。第二行开始，每格只问左上、正上、右上中哪条前缀最便宜，再加本站费用，即 `M(y,x) = e(y,x) + min(上一行中合法前驱的 M)`。边上少一个方向就少比较一个，不能给图外垫个零让人免费绕路。

图6第三行第三列的 6，是从上面三个值 5、11、13 里选 5，再付本格的 1；不是本格的能量只有 6。一直填到底得到 21、16、11、14，终点该是第三列。但还不知道一路究竟走过哪里。

![图6](images/06-cumulative.png)

图6｜图5的累计表，每格记录从顶行走到该处的最低总价。

## 要沿原路走回去，就在格子里记一支箭头

填表的同时把赢的前驱列记下来。从最后一行的最低点开始，沿它指向的上一行一格格回去，再把得到的序列倒序。这里列号从零算是 [1,1,2,2,2]，走过的价是 3+2+1+3+2=11。它碰巧每行都能挑到最低的格子，上面已经见过不可能这么挑的例子。

遇到并列，代码选择列号小的前驱或终点来确保结果可重现；不据此保证整条路径字典序最小。想要居中或少转弯应专门定义偏好。每格比至多三个前驱，O(HW) 时间；保存累计与父指针占 O(HW) 空间。只问分数而不必找路，可以不保留旧行。

![图7](images/07-backtrack.png)

图7｜箭头是父指针，红线是由末行终点回溯出的路径。

## 删的是原来的数，不是把颜色重新插一遍

回到最初的 3×4 灰度图，第一条最便宜的缝是 [2,1,1]，代价 440。顶行 [120,0,200,80] 拿走 200，得到 [120,0,80]；以下分别删 160、80。其他值仍然照原顺序排好。

找路径与实际删掉像素分两个函数，便于分开检查走法和图宽。这里没有重新插值，缝右侧的颜色只是搬了位置。

![图8](images/08-remove.png)

图8｜上为原始 3×4 阵列，下为沿缝删除后的 3×3 阵列。

## 缝一合上，旧价目表已经不认得邻居了

上面删完 200，原本隔着它的 0 和 80 贴起来。继续用旧图的差分，显然没看到这段新的邻接。做第二轮，不能拿同一条缝从旧能量图里划掉就算完事。

每轮从当前图重算能量，叠保护惩罚，找缝，再从图和掩码一起删。追求局部更新可以，但必须先找到所有变化的邻接；几格能量的变化也可能走着累计路径传得很远。删 k 条的上界 O(kHW)，实际宽逐次减一。单次求缝 O(HW) 空间；交付每轮完整 trace 的实验模式可用到 O(kHW)。

![图9](images/09-recompute.png)

图9｜上表只是从旧能量里划去相同位置，下表用新图重新计算。

![图10](images/10-repeat.png)

图10｜几何场景由 40 列减到 30 列和 20 列的实跑结果。

## 背景纹理太贵，最便宜的反而是主体

图中间铺八列平滑暗带，两侧放更有纹理的条纹。如果希望暗带宽度原样留下，梯度却完全不会替你传达这句话：带子内部差值为零，连续五轮最低缝都从那里下手，八列只剩三列。程序把目标做对了，目标没有把人的意图说清楚。

真实照片里，平滑天空变窄可能没关系，人的脸颊变窄就未必了。这个反例反驳的是“低梯度肯定不重要”，不是说所有平滑纹理都会失败。

![图11](images/11-failure.png)

图11｜自建失败输入：有纹理的两侧包着平滑暗带。五次最低能量缝都穿过暗带内部，使暗带从8列缩到3列。这里算法没有算错。它准确优化了一个没有充分表达意图的目标。

## 给暗带加价，还是不等于把门锁上

12×16 的例子里，我们知道暗带在哪，给那块的每格加 1000：`总代价(y,x) = 基础能量(y,x) + 保护惩罚(y,x)`。试着再删五条，暗带保住八列，程序改从两侧付账。掩码随图像一起删，不然下一轮会保护偏了的像素。

可是如果底价全零，再罚整整一横行 1000，每条从上到下的路都得付这笔账。程序仍给你一条总代价 1000 的路。若明确规定绝不碰，应该用不可到达的状态，并允许没有终点时报告无解。本实现只做软惩罚；惩罚再高，只要有限，就不能当作禁令，更不可能凭空腾出空间。

![图12](images/12-protected.png)

图12｜整张图缩窄，暗带仍有八列；掩码随像素一起删减。

![图13](images/13-soft-mask.png)

图13｜全零基础代价叠加整行1000惩罚：实际最优缝仍穿过保护行。若要求绝不碰，需硬约束并允许报告无解。

## 第一条最便宜的缝，不一定是两轮最便宜的开头

就那张 3×4 灰度图，把第一轮所有可能的缝列出来。每删完一条，重算下一张能量图，再列第二轮所有缝。我们比的是两次实际删除代价相加，不比人眼喜不喜欢。

逐轮选最优会先走 [2,1,1]，再走 [1,0,1]，各 440，合计 880。但先用 480 删 [1,2,1]，下一轮只需 160 删 [1,1,1]，总价 640。后一个列表属于新图的坐标。第一轮明明多付 40，却换来第二轮少付 280。单次 DP 没失手，只是它从来没替还没出现的第二张图作决定。要联合优化，得把当前完整图像作为状态的一部分，规模也不再只是 H×W。

![图14](images/14-global-counter.png)

图14｜两条横条比较实际代价之和。各自的第二条缝使用删过一次的新图坐标。

## 接成新邻居的两个像素，也可以拿来计价

做过的全部实验都是看原图局部变化的后向能量。试想一行 [0,120,240] 删去中间：新拼起来的一对是 0 和 240，相差 240。前向能量的思路，就是事先把这类新的落差算进转移，而不是事后才看拼到一起的地方长什么样。

Rubinstein、Shamir 和 Avidan 在 2008 年的工作就引入这个准则；实际还要按缝从哪个方向进入区分不同新邻接。作者机构材料也区分图像 DP 与视频的时空处理。[来源2] 本文不实现该算法；每次重算旧式梯度并不会让它变成前向，更不会让它认识人物。

![图15](images/15-forward-concept.png)

图15｜本图只画新邻接的局部代价，不是完整前向算法。

## 一列的图能找出缝，但不能继续删了

图像只接收非空矩形列表或元组，像素限定 0 至 255 的整数，不接收布尔、浮点、RGB、空行或参差的数组。直接接受 RGB 会让人以为颜色能量已经设计好，实际上亮度或各通道梯度可能引到不同路径。反过来，`minimum_seam` 处理的是一般非负整数成本，而非 255 封顶；换 NumPy 时不能忘了无符号 8 位减法回绕。

高度只有一行时，挑最低本格价即可；宽度只有一列时，缝存在，却不能删成零列。删零次返回一样的数值，路径连接和次数 `0 ≤ count < W` 都单独检查。

![图16](images/16-boundary.png)

图16｜全零 3×3 固定选择 [0,0,0]；单列图能找这条缝，但拒绝删除。

## 拿小图穷举，做一把不同的尺子

3×3 价目表若只填 0、1、2，一共 3⁹=19,683 张。测试不用同一递推验证，而是逐条列举合法缝、加总各格，再看两边最低值是否一致。另有固定种子 400 张边长 1 到 5 的灰度图查分数与逐轮重算；16 个错参和 4 个边界检查补上单列、并列与零删除等契约。它是作者自测而非真实照片的质量评估。代码存成 `seam_lab.py` 用 Python 3 即可运行。

要自己判断程序有没有懂你的要求，不妨先改图5的一格，猜路径会往哪边绕；再想想图13改成硬保护后，没有路径时要怎样明确地报错。

## 论文可以直接读，图像材料不能照搬

Avidan 与 Shamir 原文发表于 2007 年 ACM Transactions on Graphics 26 卷 3 期。作者机构保存的报告版封面写 August 2008，那是文件的封面日期；第 3 节的缝与 DP、第 6 节的失败例子仍适合对照阅读。[来源1] MERL PDF 有商用复制限制，即便非营利教育研究用途也有条件，照片还可能归第三方，所以这篇只放 16 张自行生成的数值图和示意图，不从原文抽照片。

最后回到第一张横图：缝能绕开人多远，是打分和约束共同决定的。我们能把一条路算得分毫不差，但把谁留在画框里，得先由人告诉它。

## 附录A｜完整核心程序与自测

```python
"""Exact-integer teaching implementation; Python 3 standard library only.
Grayscale only. Not the original authors' software; no forward energy.
"""
from itertools import product
import random

def matrix(a, maximum=None):
    if not isinstance(a, (list, tuple)) or not a:
        raise ValueError('nonempty list/tuple matrix required')
    if not isinstance(a[0], (list, tuple)) or not a[0]:
        raise ValueError('nonempty rows required')
    w = len(a[0])
    for row in a:
        if not isinstance(row, (list, tuple)) or len(row) != w:
            raise ValueError('rectangular rows required')
        if any(type(v) is not int or v < 0 or
               (maximum is not None and v > maximum) for v in row):
            raise ValueError('nonnegative integer cells required; no bool/RGB/float')
    return [list(row) for row in a]

def energy(image):
    a = matrix(image, 255)
    h, w = len(a), len(a[0])
    return [[abs(a[y][min(w-1,x+1)] - a[y][max(0,x-1)]) +
             abs(a[min(h-1,y+1)][x] - a[max(0,y-1)][x])
             for x in range(w)] for y in range(h)]

def minimum_seam(cost):
    e = matrix(cost)
    h, w = len(e), len(e[0])
    m = [row[:] for row in e]
    parent = [[None]*w for _ in range(h)]
    for y in range(1, h):
        for x in range(w):
            p = min(range(max(0,x-1), min(w,x+2)),
                    key=lambda j: (m[y-1][j], j))
            m[y][x] += m[y-1][p]
            parent[y][x] = p
    x = min(range(w), key=lambda j: (m[-1][j], j))
    value = m[-1][x]
    path = [x]
    for y in range(h-1, 0, -1):
        x = parent[y][x]
        path.append(x)
    path.reverse()
    return {'path': path, 'cost': value, 'cumulative': m}

def remove(image, path):
    a = matrix(image)  # also usable for nonnegative penalty masks
    h, w = len(a), len(a[0])
    if w <= 1:
        raise ValueError('cannot delete the last column')
    if not isinstance(path, (list, tuple)) or len(path) != h:
        raise ValueError('one column index per row required')
    if any(type(x) is not int or not 0 <= x < w for x in path):
        raise ValueError('column index out of range')
    if any(abs(path[y]-path[y-1]) > 1 for y in range(1,h)):
        raise ValueError('seam must be connected')
    return [row[:x]+row[x+1:] for row,x in zip(a,path)]

def carve(image, count, penalty=None):
    a = matrix(image,255)
    h,w = len(a),len(a[0])
    if type(count) is not int or not 0 <= count < w:
        raise ValueError('count must be integer in [0,width-1]')
    p = [[0]*w for _ in range(h)] if penalty is None else matrix(penalty)
    if len(p) != h or len(p[0]) != w:
        raise ValueError('penalty shape mismatch')
    trace=[]
    for _ in range(count):
        e=energy(a)
        c=[[v+p[y][x] for x,v in enumerate(row)] for y,row in enumerate(e)]
        s=minimum_seam(c)
        trace.append({'image':[r[:] for r in a], 'energy':e,
                      'penalty':[r[:] for r in p], **s})
        a=remove(a,s['path'])
        p=remove(p,s['path'])
    return a,trace

def all_paths(h,w):
    """Independent exhaustive oracle: no DP recurrence."""
    for path in product(range(w),repeat=h):
        if all(abs(path[y]-path[y-1])<=1 for y in range(1,h)):
            yield path

def brute(cost):
    h,w=len(cost),len(cost[0])
    return min(sum(cost[y][p[y]] for y in range(h)) for p in all_paths(h,w))

def best_two(image):
    """Exhaust all first/second seams under recomputed energy; tiny inputs only."""
    image=matrix(image,255)
    h,w=len(image),len(image[0])
    if w<3:raise ValueError('two deletions require width >= 3')
    e=energy(image);best=None
    for p in all_paths(h,w):
        b=remove(image,p);f=energy(b)
        first=sum(e[y][p[y]] for y in range(h))
        for q in all_paths(h,w-1):
            value=first+sum(f[y][q[y]] for y in range(h))
            item=(value,p,q)
            if best is None or item<best:best=item
    return best

def scene():
    # Original numerical input: constant background, two bright rectangles.
    return [[220 if (4<=x<10 and 5<=y<27) or (22<=x<29 and 9<=y<25)
             else 35 for x in range(40)] for y in range(32)]

def run_tests():
    n=0
    for cells in product(range(3),repeat=9):
        e=[list(cells[i:i+3]) for i in range(0,9,3)]
        s=minimum_seam(e)
        assert s['cost']==brute(e)
        assert sum(e[y][x] for y,x in enumerate(s['path']))==s['cost']
        n+=1
    rng=random.Random(15015)
    for _ in range(400):
        h,w=rng.randint(1,5),rng.randint(1,5)
        a=[[rng.randrange(256) for x in range(w)] for y in range(h)]
        e=energy(a);s=minimum_seam(e)
        assert s['cost']==brute(e)
        if w>1:
            b,t=carve(a,w-1)
            assert len(b)==h and all(len(r)==1 for r in b)
            for step in t:assert step['energy']==energy(step['image'])
    assert minimum_seam([[0]*4 for _ in range(4)])['path']==[0]*4
    assert energy([[7]])==[[0]]
    assert carve([[7]],0)[0]==[[7]]
    assert minimum_seam([[3],[2],[1]])['path']==[0,0,0]
    invalid=[lambda:energy([]),lambda:energy([[]]),lambda:energy([[1],[1,2]]),
             lambda:energy([[True]]),lambda:energy([[1.0]]),lambda:energy([[256]]),
             lambda:energy([[[-1,0,1]]]),lambda:minimum_seam([[-1]]),
             lambda:remove([[1]],[0]),lambda:remove([[1,2],[3,4]],[0]),
             lambda:remove([[1,2,3],[4,5,6]],[0,2]),lambda:remove([[1,2]],[2]),
             lambda:carve([[1,2]],2),lambda:carve([[1,2]],True),
             lambda:carve([[1,2]],1,[[0]]),lambda:carve([[1,2]],1,[[-1,0]])]
    for f in invalid:
        try:f()
        except ValueError:pass
        else:raise AssertionError('invalid input accepted')
    return {'exhaustive_3x3_ternary_costs':n,'random_grayscale_cases':400,
            'invalid_contract_cases':len(invalid),'explicit_edge_assertions':4}

if __name__=='__main__':
    import json
    print(json.dumps(run_tests(),indent=2))
```

## 附录B｜复算文章中的关键结果

将以下内容放在同目录的`demo.py`，运行`python demo.py`。它打印手算表、连续两缝反例、掩码前后的暗带宽度，以及场景输出尺寸。画图用的是这些数值，不需要照片素材。

```python
from seam_lab import minimum_seam,energy,carve,best_two,scene

cost=[[8,3,7,9],[6,2,8,6],[9,5,1,7],[8,6,3,4],[9,7,2,5]]
print('hand example:',minimum_seam(cost))
trap=[[1,2,9],[1,9,2],[9,9,1]]
assert minimum_seam(trap)['cost']==5
image=[[120,0,200,80],[0,160,80,0],[200,80,200,160]]
print('energy:',energy(image))
result,trace=carve(image,2)
print('greedy paths:',[t['path'] for t in trace])
print('greedy total:',sum(t['cost'] for t in trace))
print('exhaustive best (cost,path1,path2):',best_two(image))
assert sum(t['cost'] for t in trace)==880
assert best_two(image)[0]==640
failure=[[30 if 4<=x<12 else (210 if x%3==0 else 70)
          for x in range(16)] for _ in range(12)]
mask=[[1000 if 4<=x<12 else 0 for x in range(16)] for _ in range(12)]
plain,_=carve(failure,5)
protected,_=carve(failure,5,mask)
assert all(row.count(30)==3 for row in plain)
assert all(row.count(30)==8 for row in protected)
print('dark band widths:',plain[0].count(30),protected[0].count(30))
for k in (0,10,20):
 out,_=carve(scene(),k)
 print('scene width,height:',len(out[0]),len(out))
```


---

## 附：短读版

## 三分钟读懂：为什么删一条弯曲的像素缝，能让图变窄？

横着压缩图片，会把东西一起压瘦。缝隙雕刻换了个办法：从顶到底找一条连续像素路径，每行删一个像素，把余下的像素拼拢。难点不在“删”，而在“删哪条”。

先给像素标价。能量取左右灰度差与上下灰度差的绝对值之和：变化越大越贵。但这只是一个人为定义的指标，平滑的人脸不一定比有纹理的背景贵。

接着做动态规划。每个格子记住“到这里最低一共花多少”，它只需要比较上一行可到达的最多三个格子。填到最后一行，选最小值，沿父指针向上回溯，就能得到一条最低总代价的缝。教学小表实际算出的路径总代价是11。删一条还不够？再来一遍。不过必须对新图重算能量：删除改变了邻居，不能只把旧能量表少抹一列。

最重要的三个限制：

1. 低能量不等于不重要。真实数组实验里，中间平滑暗带被连续删薄，从8列变成3列。程序并没算错，是目标表达得不够好。
2. 软保护不是绝对保证。 给暗带加惩罚，在本例中保住了8列宽；但整行都受保护时，任何竖缝都得穿过它。要绝不触碰，需要硬约束，并接受无解。
3. 一条最优，不等于多条一起最优。 同一个3×4输入，逐次DP删两条付出880；枚举所有两次序列，只需640。这比较的是定义好的数值代价，不是人的画质评分。

2007年Avidan与Shamir的工作给出缝隙雕刻算子；2008年的后续工作提出前向能量，进一步考虑删除后新出现的邻接差异。这里只实现简单的灰度backward-energy版本，不宣称实现了前向算法、人脸识别或照片级效果验证。

长文配16幅原创数值图，附完整可执行代码。所有3×3三值代价表共19,683个，都已与直接枚举合法路径核对。图里的结果是程序真算出来的，不是生成或手工修饰的“算法效果”。先学会问“这个最优究竟在优化什么”，再去问“这个算法够不够聪明”。

---

[来源、材料权利与编写说明](sources.md)
