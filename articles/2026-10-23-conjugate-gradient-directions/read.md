# 最速下降总在山谷两侧折返，共轭梯度法为什么能减少这种情况？

狭长的谷地里，朝脚下最陡的地方走，结果是下一步又得往另一边折回。找一组线性方程的解也有这个毛病。别忙着求逆矩阵：先算两个未知数，亲眼看看怎样走过一个方向，以后就不用为它返工。

我们只处理实数、对称正定矩阵上的线性共轭梯度法，简称 CG。等高线与计算结果来自附录的教学程序，不是工程软件测评，也不把这个办法直接搬去做非线性优化。



![图1](images/01-system.png)

图1｜本文自己的二元系统，交点为(1/11,7/11)。



## 1. 两条直线的交点，为什么也是碗底？

把两条线写下来：4x₁＋x₂＝1，x₁＋3x₂＝2。左边的系数排成 A=[[4,1],[1,3]]，右边是 b=(1,2)。先消一次元，得到 (1/11,7/11)，把这对数留作终点验算。

给平面上每一点 x 标一个高度 f(x)＝½xᵀAx−bᵀx。xᵀAx 没什么玄妙：先算 Ax，再与 x 对应分量相乘加总。眼前这个碗写开就是 2x₁²＋x₁x₂＋1.5x₂²−x₁−2x₂。

为什么刻意挑这个高度？A 对称，求坡度后就是 Ax−b；坡度为零时，原方程恰好成立。还要防止那处平坦其实是山顶。正定保证非零的位移 v 都有 vᵀAv>0，只要 x≠x*，从解挪到 x 就一定上坡：

f(x)−f(x*)=½(x−x*)ᵀA(x−x*)>0。

本例把 vᵀAv 配成 4(v₁＋v₂/4)²＋(11/4)v₂²。只要 v 不是零，两项就不可能同时为零。于是两条线的交点，确实也是唯一的碗底。



![图2](images/02-bowl.png)

图2｜独立计算的二次函数等高线；正定使解成为唯一最低点。



## 2. “还差多少”可以告诉我们往哪走

猜一个 x，算出方程的左边，离右边还差 r＝b−Ax。这个差叫残差。它问的是「方程还差多少」，不是「猜的坐标离真解多远」；两者后面要各记一笔。

残差还有另一份工作：它正好和坡度 Ax−b 反向。在原点 x₀=(0,0)，下坡箭头为 r₀=(1,2)。脚要踩在 x₀＋αr₀ 上，方向已经选好，剩下就是沿这条线走多少。



![图3](images/03-residual.png)

图3｜负梯度r₀与第一步位移同向，箭长为α₀r₀而非r₀本身。



把 (α,2α) 填进高度，得到 10α²−5α。沿这条线最低时的导数为零：20α−5＝0。走 α₀＝1/4，就到 (1/4,1/2)。再去算方程差额，新的 r₁ 是 (−1/2,1/4)。

换成任意一个非零方向 p，也能沿线找谷底。对 α 求导，pᵀ(Ax−b)＋αpᵀAp＝0，所以 α=(pᵀr)/(pᵀAp)。正定保住了正分母，沿线最低点是唯一的。每一次都拿 p＝r，就成了最速下降，步子不是靠猜出来的。



![图4](images/04-line.png)

图4｜沿r₀的能量为10α²−5α；最优步长1/4。



## 3. 每次都挑最陡，为什么还在折返？

看看更窄的碗。换成 A＝diag(1,25)、b＝0，从 (−2,1) 出发。纵向曲率是横向的 25 倍，方向很容易被那块陡坡拽过去。沿这条方向走到头，下一次坡度又指向另一侧。

图里前 12 步都做过精确线搜索。每一步的成绩单都能打勾，可整条轨迹还在左右折返。先把它和最初两条方程分开，这是另一只碗；它暴露的是贪图眼前最陡的代价。



![图5](images/05-zigzag.png)

图5｜相同谷地上最速下降的真实轨迹，逐步精确线搜索仍会折返。



## 4. 需要的不是普通垂直，而是A共轭

这次希望先沿 p 把一份账算完，再沿 q 把另一份算完。沿两个方向分别走 s、t，代入 f(x＋sp＋tq)，把展开的项翻一遍：唯一同时沾 s 和 t 的，是 st·pᵀAq。如果它为零，后面怎么改 t 都不会改掉先前求好的 s。这道条件叫 A 共轭。

纸上画直角只检验 pᵀq＝0。这里要用 A 检验。回最初的两元例子：第一步有 p₀=(1,2)，第二步往残差 r₁ 上加一段旧方向，写 p₁＝r₁＋β₁p₀。把 p₀ᵀAp₁ 设成零，解出 β₁＝1/16，所以 p₁=(−7/16,3/8)。普通内积算出 5/16，没垂直；换 A 来量，交叉项恰好消失。



![图6](images/06-conjugacy.png)

图6｜两个实际CG方向并非欧氏垂直，却在A度量下共轭。



沿新方向走 4/11。横坐标从 1/4 减去 7/44，得 1/11；纵坐标从 1/2 加上 3/22，得 7/11。刚好和消元一致。第二步没有擦掉第一步，只补了第一步缺的那部分。



![图7](images/07-two-steps.png)

图7｜实际二元CG的两步轨迹，不代表任意浮点系统都按维数结束。



## 5. 不用相信示意箭头，把账列出来

图8的数字可以在纸上追：r₀ 的平方长度是 5，r₁ 的是 5/16，两者相除得 β₁＝1/16。p₁ᵀAp₁ 算到 55/64，再拿 5/16 除它，得 α₁＝4/11。别先背两个希腊字母，顺着平面上那个点怎么走来验算。

把两张标签贴牢：p 是搜索方向，两两 A 共轭；r 是方程的残差，普通 CG 的不同时刻在精确算术下欧氏正交。方法名字来自前者。



![图8](images/08-table.png)

图8｜二元例的全部迭代，第二步参数β₁=1/16、α₁=4/11。



## 6. 两步的巧合，怎样推广成n维的办法？

如果一个人给你 n 条非零、两两 A 共轭的路，它们就能张成 n 维空间，不会有哪条路由前面几条拼出。沿每条各找一次最低点，这些选项互不牵扯。精确算术里，普通 CG 不会多于 n 步，已经到解就可以提早离场。

别急着把 n 写成程序的停止条件。「走完一组不耦合的方向」是线性代数的说法，舍入后的方向不再严格满足这个条件。先记住，24 维例子马上会用到它。



![图9](images/09-cross-term.png)

图9｜展开二次式即可看到混合项为零；这是共轭方向不互相返工的含义。



用短递推就能产生下一条路。普通 CG 不必存下所有旧方向、每轮再做完一遍正交化；对固定的对称正定 A，眼前的残差与最近的方向足够把下一步接起来。

1. r₀=b−Ax₀，p₀=r₀。
2. αₖ=(rₖᵀrₖ)/(pₖᵀApₖ)。
3. xₖ₊₁=xₖ+αₖpₖ；rₖ₊₁=rₖ−αₖApₖ。
4. 若已达到停止条件，立刻结束，不再拿零残差做下一轮除法。
5. βₖ₊₁=(rₖ₊₁ᵀrₖ₊₁)/(rₖᵀrₖ)；pₖ₊₁=rₖ₊₁+βₖ₊₁pₖ。

式子里的 α 原本分子是 pᵀr。如果这些方向确实按 CG 的方式生成，由正交关系才可换成 rᵀr。β 并非人为设的惯性开关：它让新方向留下一点旧方向，数量刚好用来消掉耦合。



![图10](images/10-recurrence.png)

图10｜普通CG的短递推；已收敛时必须在除法之前停止。



## 7. 浮点数会把“至多n步”变成什么？

把数字弄得相差很大，看看电脑怎么走。24 个对角项从 1 到 10⁸ 等比排开，右端 b 就取这列数，因此全 1 是真解。本地从零开始，重算残差降到 10⁻¹²‖b‖₂ 才停，双精度实走 96 步。高条件数下舍入误差搅动了共轭与残差，这个步数是给定输入与程序的结果，不是每个平台的承诺。即使在理想 CG 中 A 范数误差每步不增，残差的欧氏范数也可能上上下下。

特征值最大和最小的比 κ₂(A) 有助于看出哪两头尺度差得远。两只碗这个比相同，也可能有不同的中间特征值分布；初始误差沿哪边，照样会左右步数。



![图11](images/11-float.png)

图11｜本机双精度实际运行96步满足阈值，超过维数24；残差未必逐步下降。



## 8. 程序说残差小，我能放心相信解了吗？

故意试一个糟糕猜法。A＝diag(10⁻⁸,1)，真解 (1,1)，猜 (0,1)。人的眼睛看第一坐标丢了整整 1，方程只报 10⁻⁸。因为 r＝−A(x−x*)，那个小特征值把误差压扁了。用它反推只能保证 ‖x−x*‖₂≤‖r‖₂/λ最小。读求解报告时请同时看残差门槛、问题尺度和实际要精确到哪里。

这份教学程序在 ‖b−Ax‖₂≤max(atol,rtol·‖b‖₂) 时才报成功。相对的参照是右端 b；b＝0 时，可以单靠合适的绝对阈值。用完预算还没验过，只算未收敛。



![图12](images/12-residual-error.png)

图12｜小特征值可把明显解误差压成很小残差，阈值需要结合尺度和条件性。



写代码会看到两个 r。一个是循着递推从上一轮扣出来的，另一个是用当前 x 重算 b−Ax。理论一致，电脑却能算开。图13保留这份差，附录每步多算一次 Ax 用于判停；它不会借这一乘就恢复共轭。若 pᵀAp 或残差量 ρ 非正、真残差又没到线，就报 breakdown。是否用残差替换、重启或换算法，需要在别处决定，这段程序没暗中做。



![图13](images/13-gap.png)

图13｜同一轨迹中的残差差距；零差距仅为对数显示截到10⁻²⁰，判停使用未裁切的重新计算残差。



## 9. 预条件不是“再求一个逆”，而是便宜地换把尺

可以先给不同坐标换把尺。选一个同样正定对称的 M，让 Mz＝r 便宜、变换后的问题更顺手。Jacobi 只拿 A 的对角作 M，等于每项各除一次。PCG 的起步方向是 z；用 ρ＝rᵀz 算 α＝ρ/(pᵀAp)，下一轮 β＝ρ新/ρ旧，方向改为 z新＋βp旧。只把 r 除一次而不改分子，并不是同一个算法。

对称变换是 M⁻¹ᐟ²AM⁻¹ᐟ²。把 M⁻¹A 直接当普通 CG 的输入可能丢掉欧氏对称性。这次 A 正好是对角矩阵，M 就是 A，变换后是单位矩阵，一步当然够。带强非对角耦合时不一定能占这份便宜；费时建 M、省下多少迭代，也得统算。



![图14](images/14-pcg.png)

图14｜对角矩阵用自身对角预条件，一步收敛；不能推广为Jacobi总有效。



## 10. 真正的大问题，贵在哪里？

稀疏系统里，通常最贵的一栏是 Ap。只存 s 个非零元素时，乘法量级 O(s)，其余点积与更新 O(n)。短递推的工作向量用 O(n) 空间，不需要造一份通常稠密的逆矩阵。

附录是 1～128 维的稠密教学版，费用另算：启动时浮点 Cholesky 做检查，时间 O(n³)、额外 O(n²)；每步两次稠密乘合计 O(n²)，k 轮共 O(kn²)。保存所有方向与 trace 还要 O(kn)，再加矩阵和检查的空间 O(n²)。这些是固定精度标量运算的量级，不是 Python 对象的内存报价。

演示都做了 Cholesky，当然可以顺便直接回代。这里保留迭代只是想看清楚方向怎么走；真正的大稀疏题一般从矩阵构造或别的分析获得正定保证，不为启动先弄一份稠密检查。



![图15](images/15-sparse.png)

图15｜深色仅表示非零结构而非具体系数；稀疏乘法可按非零项工作，附录仍是稠密教学实现。



## 11. 不合格的输入，别让漂亮曲线掩盖它

输入有明确合同：1～128 维，能取长度的矩阵与向量序列，有限 int/float 但不要 bool。输入浮点值必须严格对称；近似对称也不替你静默改。Cholesky 中非正主元会被拒绝，极端病态的真 SPD 也可能被有限精度挡下，不能把这步当正式证明。

报告分开写：pᵀAp 或 ρ 非正，算 breakdown；中间值非有限或溢出，报异常。极小正数也可能乘得下溢成零。真残差还在合格线外时，我宁可收到失败报告，也不想看到它从画面上悄悄变成「已收敛」。

随稿测试对照 NumPy 直接解共 500 次（普通与 Jacobi 各 250），还拒绝了 12 个非法输入，查了零右端、零迭代预算、初值就是解、二元方向共轭这 4 件具体事。它测的是附录，不是所有合法浮点输入的证明。



![图16](images/16-contract.png)

图16｜成功、未收敛与数值失效分开报告；拒绝非SPD只是有限精度检查，不是形式证明。



## 留一个能自己试的探索

如果只能试一次，我会把图11的最大对角项降到 10²，保持 24 维，记下真残差和步数。接着加一点真实的非对角耦合，看 Jacobi 还能不能一步走完。想排查停止判断，再用零右端、非零初值，分别试 atol＝0 和一个合适的小正数。谷地里的那道折返，说到底在问：今天迈的这一步，要不要明天回头重做？在精确的 SPD 二次问题里，CG 用不耦合的方向给出了一次干净的解答。

## 短读版

每条线都走到最低，仍可能在窄谷来回折。CG 用 pᵀAq＝0 保证两方向在二次高度里没有混合项：一个方向的账算完，另一个不会来改它。二元例从零到 (1/4,1/2) 再到 (1/11,7/11)，恰好走两步；双精度 24 维例则走了 96 步。看停没停也要核清用的是哪种残差，小残差不足以保证小解误差。

Jacobi 从对角项借一把新尺，恰好对角实验一步到终点；耦合强时就不能这么许诺。下面的代码可亲手检查这些条件，注意它是保留完整轨迹的稠密教学实现。

## 附录：完整可运行核心代码

保存为cg_lab.py，Python 3执行 `python cg_lab.py`。求解核心仅标准库；实验对照和制图另使用NumPy/Matplotlib/Pillow。

```python
"""Dense educational CG/diagonal PCG; not a production sparse solver."""
import math

def dot(a,b):
    v=math.fsum(x*y for x,y in zip(a,b))
    if not math.isfinite(v): raise ArithmeticError('nonfinite dot')
    return v

def mv(A,x): return [dot(row,x) for row in A]
def norm(x): return math.hypot(*x)
def finite_vector(v,n):
    if len(v)!=n: raise ValueError('dimension')
    if any(isinstance(x,bool) or not isinstance(x,(int,float)) for x in v):
        raise ValueError('real numbers only')
    z=list(map(float,v))
    if not all(map(math.isfinite,z)): raise ValueError('finite only')
    return z

def validate(A,b,x):
    n=len(b)
    if not 1<=n<=128 or len(A)!=n: raise ValueError('size 1..128')
    a=[finite_vector(row,n) for row in A]
    b=finite_vector(b,n);x=finite_vector(x,n)
    if any(a[i][j]!=a[j][i] for i in range(n) for j in range(n)):
        raise ValueError('exact input symmetry required')
    # Small dense teaching guard; floating Cholesky is not a formal SPD proof.
    L=[[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            s=a[i][j]-dot(L[i][:j],L[j][:j])
            if not math.isfinite(s): raise ArithmeticError('factor overflow')
            if i==j:
                if s<=0: raise ValueError('nonpositive Cholesky pivot')
                L[i][j]=math.sqrt(s)
            else: L[i][j]=s/L[j][j]
    return a,b,x

def solve(A,b,x0=None,*,rtol=1e-10,atol=0.0,maxiter=200,jacobi=False,steepest=False):
    if type(maxiter) is not int or not 0<=maxiter<=10000: raise ValueError('maxiter')
    if type(jacobi) is not bool or type(steepest) is not bool: raise ValueError('flags')
    if jacobi and steepest: raise ValueError('demo modes separate')
    for t in (rtol,atol):
        if isinstance(t,bool) or not isinstance(t,(int,float)) or not math.isfinite(t) or t<0:
            raise ValueError('tolerances')
    n=len(b);A,b,x=validate(A,b,[0.0]*n if x0 is None else x0)
    threshold=max(float(atol),float(rtol)*norm(b))
    if not math.isfinite(threshold): raise ArithmeticError('threshold overflow')
    r=[bi-ai for bi,ai in zip(b,mv(A,x))]
    def pre(v): return [v[i]/A[i][i] for i in range(n)] if jacobi else v[:]
    z=pre(r);p=z[:];rho=dot(r,z);trace=[];directions=[]
    def record(k):
        true=[bi-ai for bi,ai in zip(b,mv(A,x))]
        if not all(map(math.isfinite,x+true+r)): raise ArithmeticError('nonfinite iterate')
        row=dict(k=k,x=x[:],r=r[:],true_r=true,recursive_norm=norm(r),true_norm=norm(true))
        trace.append(row);return row['true_norm']<=threshold
    if record(0):return dict(status='converged',x=x,trace=trace,directions=directions,threshold=threshold)
    status='maxiter'
    for k in range(1,maxiter+1):
        Ap=mv(A,p);denom=dot(p,Ap)
        if denom<=0 or rho<=0: status='breakdown';break
        alpha=rho/denom
        if not math.isfinite(alpha): raise ArithmeticError('step overflow')
        directions.append(p[:]);x=[xi+alpha*pi for xi,pi in zip(x,p)]
        r=[ri-alpha*ai for ri,ai in zip(r,Ap)]
        if record(k):status='converged';break
        z=pre(r);newrho=dot(r,z)
        if newrho<=0:status='breakdown';break
        beta=0.0 if steepest else newrho/rho
        p=[zi+beta*pi for zi,pi in zip(z,p)];rho=newrho
    return dict(status=status,x=x,trace=trace,directions=directions,threshold=threshold)

if __name__=='__main__':
    A=[[4.,1.],[1.,3.]];b=[1.,2.]
    out=solve(A,b)
    assert out['status']=='converged'
    assert abs(out['x'][0]-1/11)<1e-14 and abs(out['x'][1]-7/11)<1e-14
    print(out)
```

### 复现24维实验（完整demo.py）

另存下面为demo.py，与cg_lab.py放同目录，需要NumPy。运行 `python demo.py`。等比采样与原实验一致；不同数值环境的最后几位和步数可能不同。

```python
"""Reproduce the 24-dimensional experiment; requires NumPy and cg_lab.py."""
import numpy as np
from cg_lab import solve
values=np.geomspace(1.0,1e8,24)
A=np.diag(values).tolist()
b=values.tolist()
for jacobi in (False,True):
    out=solve(A,b,rtol=1e-12,maxiter=250,jacobi=jacobi)
    print('Jacobi' if jacobi else 'CG',out['status'],len(out['directions']),
          out['trace'][-1]['true_norm'],out['threshold'])
```

---

[来源、材料权利与编写说明](sources.md)
