# 两个三角形共用一条边，边上的像素究竟归谁？

纸上画个正方形，再补一条对角线。什么都没少吧？放到光栅器里却不一定。两块三角形各说边上的点归自己，对角线就被画两次；要是各让一步，又可能谁也不画。

颜色一样时，很容易看不出画过几次。我们把画笔换成计数器：接受一个中心就加一。这样，少画和多画都瞒不过去。

这回还不管远近。深度测试负责在多个候选之间挑更近的那个；我们先写一个只用标准库的光栅器，决定谁有资格成为候选，并从同一组数拿到精确的重心权重。

直线该经过哪些像素、纹理透视怎样校正、浮点方向怎么判准，都可以另外讲。眼下只追这一道接缝。

![图1](images/01-centers.png)
图1｜整数网格线之间的点是像素中心；橙圈标出后文验算的 P=(2.5,2.5)。

## 1. 先约定：屏幕上的点到底在哪里

从屏幕左上往右、往下数，(2,2) 是一格的左上角。这格真正拿来问的点，是中间的 (2.5,2.5)。一般把 (i,j) 加上两个半格。

先给每个格子一次机会：只检查中心。三角形擦了一下格角但没盖到中心，这格就不产生片元；中了中心，也不能说整个小方格都在图形里。

所以“都碰到了怎么没画”，往往是问了另一件事。特别窄的一片可能蹭过许多格，却一个中心也没盖住。

想多问几个预先定好的位置，那是多采样；想把碰到面积的格也收进去，又是另一种覆盖约定。这里都不做。顶点可以放得更精细，却不会凭空多出采样位置。

![图2](images/02-sliver.png)
图2｜细三角形与多格相交，但本例所有像素中心都在它外面；这不是保守光栅化。

## 2. 把一条边当作一个“有正负的尺子”

沿边从 A 看向 B，先把横、竖变化记作 dx=Bx−Ax、dy=By−Ay。给某个中心 P 打分：

E(A,B,P) = dx×(Py−Ay) − dy×(Px−Ax)。

拿一条平的边试秤：A=(1,2)、B=(6,2)，dy 是 0，分数只剩 5×(Py−2)。往屏幕下方走分数变正，往上为负，压线就是零。倾斜时换了边的方向，分数仍这样把两侧分开。

这个数不只是类别：取绝对值就是 ABP 面积的两倍。调转 A、B 会反号，所以要先说好走三条边时沿哪个方向绕，才谈得上正分在哪一侧。

y 往下，若 E(A,B,C)>0，画在屏幕上看是顺时针。遇到负面积，程序把后两个顶点对换；零面积没地方可填，返回空。这不是背面剔除：两种绕法都可以画，最后再把权重放回输入的顶点顺序。

![图3](images/03-halfplane.png)
图3｜y 向下时，向右水平边下方为正；交换端点，整个符号翻转。

## 3. 一条边给半个平面，三条边留下一个三角形

三条边的方向统一以后，每条边把三角形内部放在自己不为负的那半边。找个中心，让三条边逐一回答：

E(B,C,P)≥0，E(C,A,P)≥0，E(A,B,P)≥0。

一张同意票还不够，它只放行一整个半平面。三张同时同意，才关出有限的那片。包围盒也不是第四张票，它只在前面少找几个点来问。

这里先收零，只为了讲清闭三角形的几何。两个三角形真要接起来，麻烦恰恰全在那个零。

![图4](images/04-intersection.png)
图4｜浅深表示通过一、二、三个半平面测试；有限三角形来自三个条件的交集。

## 4. 顺手得到的，不只是一个布尔值

来看开头橙圈的中心 P=(2.5,2.5)。这次 A=(1,1)、B=(6,1)、C=(2,5)，面积两倍为 20。把三条边的分数排到各自对面的顶点名下：

wA 的分子 E(B,C,P)=8；
wB 的分子 E(C,A,P)=4.5；
wC 的分子 E(A,B,P)=7.5。

三者相加恰好是 20。除以总量，得到 (2/5,9/40,3/8)。它们既非负又总和为 1，而且能重建 P：

x = (2/5)×1 + (9/40)×6 + (3/8)×2 = 2.5；
y = (2/5)×1 + (9/40)×1 + (3/8)×5 = 2.5。

这些比例叫重心权重。如果 P 就是 A，A 拿满，另外两份是零。到了三角形外，也能算出比例，只是可能有负份额；能描述这个点，不等于光栅器就该接纳它。

屏幕上按线性比例变化的属性，也能照这三份混合。不过投影后的纹理一般另需透视校正；加起来等于 1 并没有替你完成校正。

![图5](images/05-weights.png)
图5｜三个子三角形的带符号两倍面积除以总量 20，得到 P 的重心权重。

## 5. 正方形的对角线，暴露了 ≥ 的问题

现在回到接缝：A=(1,1)、B=(5,1)、C=(5,5)、D=(1,5)。蓝片取 ABC，橙片取 ACD。里面有十六个中心，刚好四个踩在共同的 A→C 上。

都用 ≥0，四个踩线点一人领两次，计数表是 20 次，不同的中心仍只有 16 个。都用 >0，四个一起弃权，只领到 12 个。

图上的“漏”指四个采样没主人。至于某块 GPU 用某种混合后肉眼看见什么颜色，不是这组计数在回答的问题。

![图6](images/06-three-rules.png)
图6｜同一正方形拆成两片：全闭重复四点，全开漏四点，top-left 恰好覆盖十六点。

## 6. top-left：不是挪动几何，而是约定边界所有权

Microsoft 的三角形光栅规则用 top-left 约定处理边界，让相邻三角形共同边上的样本只归一片。[Microsoft：Rasterization Rules](https://learn.microsoft.com/en-gb/windows/win32/direct3d11/d3d10-graphics-programming-guide-rasterizer-stage-rules)

落实到本文自己的坐标与绕序，边 A→B 的“含边”条件为：

include = (dy < 0) 或 (dy == 0 且 dx > 0)。

在这套约定里，向上的斜边或竖边收下边界，水平向右也收下。拿 A=(1,1)、B=(5,1)、C=(1,5) 来比：AB 在上、CA 在左，都算；从 B 到 C 的斜边不算。

换张坐标纸，口令就得重写。比如 y 轴改成往上，刚才说的“上”在公式里换了符号。可借鉴 [Giesen：Triangle rasterization in practice](https://fgiesen.wordpress.com/2013/02/08/triangle-rasterization-in-practice/) 的推导，但要按自己的方向、边值和采样约定重做判断。

先判 E 的正负，严格在内或在外时照常办。仅当它是零，才翻出这条归属规则。几何原封不动，不必挪半格遮缝。

![图7](images/07-directions.png)
图7｜此判据依赖坐标方向和绕序；不能把另一套约定的代码直接贴过来。

这个规矩为什么不打架？两块无面积重叠的非退化三角形若真有同一对共享端点，绕序规范后会沿该边反方向走。非平边一个 dy 正、一个负；平边则是 dx 反号。恰好只一边点头。

把它用回蓝、橙两片。蓝片接 C→A，橙片不接 A→C。十六个中心分成十个和六个，没搁在没人认领的地方。

不过两片得先共享同一条边。如果不同舍入让端点错开，或者内部本来就叠在一起，接缝规则不会替你修几何。T 型接头也得先保证细分后的形状吻合。

![图8](images/08-ownership.png)
图8｜蓝片 (A,B,C) 获得十点，橙片 (A,C,D) 获得六点；共同边在两片中方向相反。

边上还能同时踩两道边，就是顶点。把正方形四角接到中心 O=(2.5,2.5)，正好用一个采样点来为难四片。

四片各自必须过三关；O 最终还是只归一片。把四片的输入方向分别翻不翻，共试 16 种，不去承诺坏网格，只检查最容易被漏掉的那个中心。

![图9](images/09-vertex.png)
图9｜四片扇形分割覆盖同一十六个中心；相交中心 O 只有一个所有者，测试也枚举绕序翻转。

## 7. 用整数偏置统一比较，但把它关在覆盖这一步

把一个像素切成 S=16 份，(1,1) 写成 (16,16)，P 写成 (40,40)。图形坐标和中心都换成整数，面积的分数也就是整数。

在整数上，不收零的 E>0 可以写成 E−1≥0。收边加 0，不收边加 −1，三条边便能统一做一种比较。这个 1 是面积单位，不是平移一个像素，也不是随手放一个 epsilon。

这笔扣除只管领门票，不准带去插值。P 的三个原始值放大 S²=256 倍后是 (2048,1152,1920)，总量 5120；不含边只在 B→C 那项扣账，临时变成 2047。拿扣完的三项算权重，加起来便成 5119/5120。

想个简单的验算：三顶点全填 1，中心也应该是 1。错把扣完的数带进去，即使肉眼不明显也会变暗。程序留着原 values，只在 all(...) 的覆盖询问里加 bias。

![图10](images/10-bias.png)
图10｜非含边只在覆盖测试里加 −1；原始边值单独保留，否则连常量插值都可能变错。

## 8. 把“每次重新算”改成“往前加一步”

展开边函数，固定一条边后，它对 P 是一个仿射表达式：

E = (Ay−By)×Px + (Bx−Ax)×Py + Ax×By−Ay×Bx。

沿一行向右挪，分数每次少 dy；向下换行，每次多 dx。整数坐标中一像素是 S 步，所以实际加的分别是 −dy×S、dx×S，两个方向量本身也已经用子像素单位。

让 B=(6,1) 朝 C=(2,5) 走，这条边的 dx=−4、dy=4。先不换子像素单位，中心每右移或下移一像素，分数都减四。所以只需在包围盒开头完整算一次三个值，后来列与列、行首与行首分别累加即可。[Giesen：Optimizing the basic rasterizer](https://fgiesen.wordpress.com/2013/02/10/optimizing-the-basic-rasterizer/) 也用同样的仿射性质解释了为什么能这么算。

直算和走一步加一次，两种模式都保留。测试对比完整的“中心→精确权重”字典，不光对一遍总点数。两个错法照样可能画出一样多的点；我们也没有拿这份 Python 去承诺 GPU 性能。

![图11](images/11-steps.png)
图11｜表格来自边函数直接计算；固定点代码中的一步是 S，所以增量还要乘 S。

## 9. 包围盒、屏幕边界，以及没做的裁剪

中心坐标是 iS+S/2。若三角形顶点 x 的最小、最大整数坐标为 xmin、xmax，候选列可限制为：

i_min = ceil((xmin−S/2)/S)，
i_max = floor((xmax−S/2)/S)。

再与 [0,width−1] 求交；行也一样。注意负数的向上、向下取整，不能想当然用截断到零。代码的 ceildiv(a,b)=−((-a)//b) 配合 Python 向下整除，能处理负坐标。

裁掉的是要访问的候选中心，不是三角形本身。三条边照原二维顶点计算，不负责齐次坐标、近裁剪面或 w=0。

输入也有明确合同：三组整数子像素坐标；S 为 2 到 256 的二次幂；视口宽高为 0 到 256 的整数。尺寸上限只是防止教学程序随手跑出巨大循环，不是数学或硬件上限。退化面积为零时返回空；视口为空也返回空。代码不在函数内部猜测用户想用什么舍入策略。

![图12](images/12-viewport.png)
图12｜橙框是 6×6 视口；限制候选像素范围不是对跨近裁剪面的三维三角形做齐次裁剪。

## 10. 子像素、浮点和溢出，分别管什么

把顶点移 1/4 像素，再移到半像素，格里的中心可没跟着走。只有边越过这个中心时，覆盖才变。S=16 让顶点移动的最小量成了 1/16 像素，不会替单采样消除锯齿。

代码的 fixed() 只接收恰好落在选定网格上的数，转成 Fraction 后检查分母；例如 1.5 可精确表达。任意十进制输入应先由调用者明确采用哪种量化约定，最好直接给 Fraction 或整数字符串的精确值，不要让二进制浮点近似悄悄替你决定边界。

特别薄的三角形扔到网格上，三个顶点可能挤在同一直线。代码只能诚实报告量化后的几何；共同顶点最好直接共用那份量化结果。

![图13](images/13-subpixel.png)
图13｜三幅使用同样单中心采样；子像素网格细化顶点坐标，不会自动消除锯齿。

Python 的整数可以按需增长，所以本模型不会遭遇 32 位整数回绕。这不意味着把类型改成 int32 就安全。独立做一个保守估计：若全部坐标，包括待测样本，都在 [−M,M]，每个差的绝对值不超过 2M，每个乘积不超过 4M²，两项相减不超过 8M²。

例如 M=16000，这个保守估计给 2048000000，尚未超过 2147483647。但别把这当成 int32 版本的验收单：初始化、带偏置的比较、增量中间值和循环末尾多走一步，都该按实际语句核界。地址偏移也有自己的上限。

子像素越密，整数坐标和面积需要的位数也越多。改用浮点则是另一种麻烦：理论上等于零，算出来却可能一正一负。人为放宽容差也不是万灵药，因为两片可能从原来恰好一收一拒，变成同收或同拒。此处不做稳健谓词，只在已统一量化的精确输入上给结论。

![图14](images/14-range.png)
图14｜给出独立推导的保守范围示例，不把 Python 测试通过冒充 32 位实现安全。

## 11. 从逐点到小块：知道可以做，不假装已经做了

边函数在矩形区域内的最大最小值可以从角点取得。因此，若某一条边在整个采样块四角的值都小于零，块内不可能有一个点同时通过全部三条边，整块可以拒绝。更准确的实现应把同一个含边偏置纳入比较。

反过来，若三条边在所有角点的带偏置最小值都非负，则块内全部样本通过覆盖测试。介于两者之间，仍需细分或逐点检查。这里的“角点”应包住实际采样位置，例如从第一到最后一个中心的矩形；若使用像素外框，也可得到保守但可能较松的判定。

这给分块遍历留下了入口，但交付代码只有直算与逐行增量，没有 tile 快速路径、SIMD、并行调度或多采样。图中的橙块只是用具体数值解释拒绝条件，不是硬件内部结构截图。

![图15](images/15-tile.png)
图15｜橙块四角对 B→C 的值都是负数，因此块内无采样点能通过该边；本模型未实现 tile 遍历。

## 12. 用能失败的测试，替代“看着还行”

运行后报告四类案例数量：

- 648 对矩形分割：子像素网格 S=4，左上坐标分别遍历 −2、−1、0，宽高分别 1、2、3 像素，两种对角线，两片各自的两种绕序。期望集合直接由矩形半开区间 x∈[left,right)、y∈[top,bottom) 计算，不用再调用三角形判据来造答案。要求并集等于矩形、交集为空，并要求逐项直算/增量一致。
- 504 个顶点排列案例：在九个格点中选三点，再枚举每组三点的六种排列。对每个接受的中心，验证权重总和为 1、权重非负、精确重建 x 和 y，并比较两种遍历模式。
- 16 个四片扇形绕序案例：验证共享采样顶点与全部内部中心都只被接收一次。
- 3 个显式退化案例：重复点、共线、重复端点都不产生覆盖。另检查零宽视口、正文的数值权重，以及超过常见机器整型范围的精确整数运算。

跑完这些有限穷举，不必夸大成对任何硬件的证明。真正划算的是，错一条边的符号、交换顶点造成属性错位、取错负坐标的整，都可以在看图之前就报出来。

回到开头的方块：三条边给内外，零分的归属避免抢同一格，原始面积算顶点的份额。三个职责不混用，后面深度测试才有一份干净的候选名单。

![图16](images/16-tests.png)
图16｜648 个矩形分割案例、504 个顶点排列案例、16 个扇形绕序案例、3 个退化案例全部通过。

## 自己动手的三个小实验

1. 把正方形案例 rule 改成 closed、open，分别统计总接收次数和不同中心数量。两者为什么不能混为一谈？
2. 删除权重顺序恢复的 order 映射，再交换 B、C。覆盖不变时，插值属性还会不会变？给三个顶点不同颜色更容易看出错误。
3. 把 shared edge 的一个端点只移动 1/S，观察“无缝”保证为什么不再适用。先检查输入是否仍共享同一条边，再讨论规则有没有坏。

这三项是建议实验，不计入已经报告的测试次数。

---

## 短导读｜两个三角形之间，谁负责那条边？

把正方形切成两个三角形，如果两边都收下边界，对角线上的采样点会被处理两遍；如果两边都不收，它们又一起漏掉。

解法不是把边挪开，而是制定一致的所有权协议。三个有向边函数先判断点在各边哪侧；top-left 规则只处理恰好等于零的情况，让共同边只属于一片。

正文固定 y 向下、像素中心在半整数位置，并用自写整数子像素模型逐点核对：16 个中心分成蓝片 10 个、橙片 6 个，无漏点也无重复。更容易踩的坑是把覆盖判断的 −1 偏置拿去插值——这样连权重总和都不再等于 1。

16 幅原创数学图，从半平面、重心权重、共享顶点走到逐步求值与范围边界；附完整标准库代码。它讨论“这个点归不归三角形”，不是“哪个三角形更近”，也不冒充 GPU 实测。

---

## 完整可运行代码

保存为 edge_lab.py，Python 3 执行：python edge_lab.py。只用标准库；绘图工具不属于这段运行依赖。

```python
"""Original teaching model: y down, integer subpixels, exact weights. Python 3."""
from fractions import Fraction
from itertools import permutations, product
import json

def edge(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])

def inclusive(a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    return dy<0 or (dy==0 and dx>0)

def setup(vertices,width,height,scale):
    if type(scale) is not int or scale<2 or scale>256 or scale&(scale-1):
        raise ValueError('scale must be a power of two in [2,256]')
    if any(type(x) is not int or not 0<=x<=256 for x in (width,height)):
        raise ValueError('viewport dimensions must be integers in [0,256]')
    if len(vertices)!=3 or any(len(p)!=2 or any(type(x) is not int for x in p) for p in vertices):
        raise ValueError('three integer coordinate pairs required')
    v=list(vertices); order=[0,1,2]
    area=edge(*v)
    if area<0:
        v[1],v[2]=v[2],v[1]; order[1],order[2]=order[2],order[1]; area=-area
    edges=[(v[1],v[2]),(v[2],v[0]),(v[0],v[1])]
    h=scale//2
    ceildiv=lambda a,b:-((-a)//b)
    lo=[max(0,ceildiv(min(p[k] for p in v)-h,scale)) for k in (0,1)]
    hi=[min(d-1,(max(p[k] for p in v)-h)//scale) for k,d in enumerate((width,height))]
    return area,order,edges,lo,hi

def raster(vertices,width=8,height=8,scale=16,incremental=False,rule='top-left'):
    """Return {(pixel_x,pixel_y): exact weights in ORIGINAL vertex order}.
    No backface culling. Degenerate triangles return empty. Not a GPU emulator.
    'closed' and 'open' are deliberately wrong shared-edge comparison controls.
    """
    if rule not in ('top-left','closed','open'): raise ValueError('unknown rule')
    area,order,edges,lo,hi=setup(vertices,width,height,scale)
    if not area or any(a>b for a,b in zip(lo,hi)): return {}
    biases=[0 if rule=='closed' or (rule=='top-left' and inclusive(a,b)) else -1 for a,b in edges]
    p=(lo[0]*scale+scale//2,lo[1]*scale+scale//2)
    row=[edge(a,b,p) for a,b in edges]
    sx=[-(b[1]-a[1])*scale for a,b in edges]
    sy=[(b[0]-a[0])*scale for a,b in edges]
    out={}
    for y in range(lo[1],hi[1]+1):
        values=row.copy()
        for x in range(lo[0],hi[0]+1):
            if not incremental:
                values=[edge(a,b,(x*scale+scale//2,y*scale+scale//2)) for a,b in edges]
            if all(z+b>=0 for z,b in zip(values,biases)):
                w=[None]*3
                for k,i in enumerate(order): w[i]=Fraction(values[k],area)
                out[x,y]=tuple(w)
            if incremental: values=[z+d for z,d in zip(values,sx)]
        row=[z+d for z,d in zip(row,sy)]
    return out

def fixed(points,scale=16):
    """Only exact representable coordinates; no silent floating rounding."""
    out=[]
    for p in points:
        q=[Fraction(x)*scale for x in p]
        if any(x.denominator!=1 for x in q): raise ValueError('off subpixel grid')
        out.append(tuple(int(x) for x in q))
    return out

def tests():
    counts={'rectangle_pairs':0,'triangle_order_cases':0,'fan_cases':0,'degenerate_cases':0}
    S=4
    # 3*3 origins, 3*3 sizes, both diagonals, both windings for each triangle.
    # Rectangle expected coverage is independently computed from half-open x/y.
    for l,t,w,h,diag,rev1,rev2 in product(range(-2,1),range(-2,1),range(1,4),range(1,4),range(2),range(2),range(2)):
        r,b=l+w*S,t+h*S; A=(l,t);B=(r,t);C=(r,b);D=(l,b)
        pair=[(A,B,C),(A,C,D)] if diag==0 else [(A,B,D),(B,C,D)]
        pair=[v[::-1] if rev else v for v,rev in zip(pair,(rev1,rev2))]
        a,bm=[raster(v,5,5,S) for v in pair]
        expected={(x,y) for x in range(5) for y in range(5) if l<=x*S+S//2<r and t<=y*S+S//2<b}
        assert not (a.keys() & bm.keys()) and a.keys()|bm.keys()==expected
        for v,m in zip(pair,(a,bm)): assert m==raster(v,5,5,S,True)
        counts['rectangle_pairs']+=1
    # Exhaust all triangles in a 3x3 vertex grid; test every input ordering.
    points=list(product((0,3,7),repeat=2))
    from itertools import combinations
    for v in combinations(points,3):
        base=set(raster(v,3,3,S))
        for perm in permutations(v):
            out=raster(perm,3,3,S)
            assert set(out)==base and out==raster(perm,3,3,S,True)
            for (x,y),ww in out.items():
                assert sum(ww)==1 and all(q>=0 for q in ww)
                assert sum(q*p[0] for q,p in zip(ww,perm))==x*S+S//2
                assert sum(q*p[1] for q,p in zip(ww,perm))==y*S+S//2
            counts['triangle_order_cases']+=1
    # Four triangles meeting at an exact sample center, all 16 winding patterns.
    A,B,C,D,O=fixed([(1,1),(5,1),(5,5),(1,5),(2.5,2.5)],S)
    for flips in product(range(2),repeat=4):
        acc={}
        for tri,flip in zip([(A,B,O),(B,C,O),(C,D,O),(D,A,O)],flips):
            for p in raster(tri[::-1] if flip else tri,7,7,S): acc[p]=acc.get(p,0)+1
        assert acc=={(x,y):1 for x in range(1,5) for y in range(1,5)}
        counts['fan_cases']+=1
    for v in [((0,0),)*3,((0,0),(2,2),(6,6)),((0,0),(0,0),(4,0))]:
        assert raster(v)=={}; counts['degenerate_cases']+=1
    v=fixed([(1,1),(6,1),(2,5)])
    assert raster(v)[2,2]==(Fraction(2,5),Fraction(9,40),Fraction(3,8))
    assert raster(v,0,8)=={}
    # Exact arbitrary precision translation, beyond fixed-width machine integers.
    huge=10**30
    assert edge((huge,huge),(huge+3,huge),(huge,huge+4))==12
    return counts

if __name__=='__main__': print(json.dumps({'result':'PASS','counts':tests()},indent=2))
```

---

[来源、材料权利与编写说明](sources.md)
