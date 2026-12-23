# 大整数乘法怎样把四次小乘法变成三次？Karatsuba 算法
## Karatsuba 怎样把两块信息合在一起算

把 1234 和 5678 各从中间切开，第一个数分成 12 和 34，第二个数分成 56 和 78。四块两两相乘，积当然能拼回去。可看一眼纸上的账，有两个交叉积最后都乘 100：既然落在同一列，干嘛非分开算？

我们要直接拿到那一列的合计。没有四舍五入，也不用猜某块大致是多少；只要允许加减法参与，乘法就有机会从四次减成三次。

这个便宜要在数字够长时才显眼。下文的 n 位指写下整数用的二进制位数或固定进制的数字个数，不是整数本身的数值。纸笔例子用十进制，程序按二进制位切；数的是实际调用和结果，不是速度。

Karatsuba 和 Ofman 的论文在 1962 年已有出版记录。比起转述未经核实的故事，我们先看能在算纸上复核什么；文末再交代实际查到的一手资料。


![图1](images/01-four.png)
图1｜四块都乘仍需四次小乘法，两个中间块共享同一个位权100。


## 1. 拆成四块，为什么还没有省事？
把1234写成12×100+34，把5678写成56×100+78。用字母记就是：

x=aB+b，y=cB+d。

这次两边共用 B=100。a、c 是两个高块，b、d 是低块。高块乘高块，位权乘两次；一高一低，只乘一次；两个低块直接乘：

xy=acB²+(ad+bc)B+bd。

依次算出 672、936、1904、2652。换回各自位权，再加起来：6720000+284000+2652=7006652。

看中间那一列，936 和 1904 各自是什么，最后其实没人问。只要它们合起来是 2840 就够了。下面的格子图画的是摆放位置，格子面积不拿来表示数字大小。


![图2](images/02-blocks.png)
图2｜图中的格面积只是四项排布，不按数值大小；我们真正需要的是ad+bc的合计。


## 2. 多算两次加法，换掉一次乘法
让四个积先挤进同一次乘法：p=(a+b)(c+d)。直接展开，ac、ad、bc、bd 都在里面；已知的首尾两项扣掉，就只剩交叉项：

ad+bc=p−ac−bd。

这次两边先凑成 46 和 134，乘得 6164，扣去 672 和 2652，恰好拿到 2840。于是贵的动作只做三次，另添几笔加减。

多出来的加减也要一位一位算，不是白送。可如果每次拆题都少派出一道长乘法，那就值得掂量：新增的几遍扫描能不能比它便宜？

刚才的 134 已经暴露一个麻烦：原来都是两位块，和却可能突然长一位。和的办法算得对，为了接下来容易控制每个子任务的长度，我们换个组法。


![图3](images/03-sum.png)
图3｜和形式用三次乘法得到中间项；46与134已不都保持原两位块的宽度。


## 3. 差形式：第三次乘法可以更“瘦”
试着把乘号两边的加号都换成减号：

q=(a−b)(c−d)=ac−ad−bc+bd。

移项便得到：

ad+bc=ac+bd−q。

需要的仍是 ac、bd 和差积。两块都是非负的，相减以后无论哪边更大，绝对值都不会超过大块；相比求和，这里不会凭空多一位。

对我们的数，两边都是 −22，q=484。中间一列即 672+2652−484=2840。代码把这列记成 cross，不是新符号，只是那两个交叉积加在一起。

内部函数只收非负数，就先乘两个差的绝对值。拿到积后，用两个差是否异号决定 q 的符号。检查异号只要比较；若写一次完整的差乘差来判正负，刚省掉的工作又被请回来了。


![图4](images/04-difference.png)
图4｜差形式复用ac与bd，第三次乘绝对差，再恢复q的符号。


## 4. 负号弄丢，算法会把正确答案拉到另一边
用一个更小的例子：3×12，取B=4。

3=0×4+3，12=3×4+0，因此ac=0，bd=0。两个差是−3和3，q应当是−9。cross=0+0−(−9)=9，最后9×4=36。

只记绝对值的话，这个例子会把 +36 算成 −36。它还专门挑了长短不同的两个数：高块为零不影响旧公式，别为它另造一套合并方法。

入口若有负数，整道题先对输入取绝对值，临交卷才恢复积的正负。q 的正负却事关每一层的中间列。两道手续发生在不同地方。


![图5](images/05-sign.png)
图5｜差值异号使q为负，减负数应变为加；只取绝对值会算错。


## 5. 把十进制方格换成二进制代码
程序不需要按十进制分组。取两数二进制位数的较大者 n，m=n//2，位权 B=2^m。高块向右移 m 位，低块用掩码留下：

a=u>>m，b=u & (B−1)。

另一边照用同一个 m。各切各的看似方便，但两个交叉积就未必落在同一列，没法套刚才那笔账。

实际拿 27 和 22 试切。较长的二进制数有 5 位，下刀处是 m=2，位权 B=4，于是 27=6×4+3，22=5×4+2。高块积 30，低块积 6，差积 9，把中间那列算成 30+6−9=27。放回各自的位权：30×16+27×4+6=594。

这刀不是从正中平分五位：右边留两位，左边最多三位。图上仍用十进制写块的值，只是为了省去在脑子里把一串 0、1 译回来的步骤。


![图6](images/06-binary.png)
图6｜奇数位长5拆成最多3位高块、2位低块；两个操作数使用同一个B。


## 6. 一次省一点，为什么值得递归？
第一轮只把题目改写成三道小题，后面还没做。把它们再交回同一套方法，直到足够小，才交给直接乘法。

对 27×22，第一层派出 6×5、3×2、3×3。代码顺着做，一个算完了先把结果放好，再算下一个。支路说的是谁等谁的结果，不是并行跑的三个任务。

等三个答案都回到手里，这一层才补回符号、凑齐中间列，再把三项移到各自的位权上。看到图里只有三个框，很容易顺手把账记成“三次乘法”；但这只列了第一层的任务，还没数哪道小题会再往下分。


![图7](images/07-three.png)
图7｜这里只画实际递归树的第一层，不把整个树伪装成三次机器指令。


## 7. 零分支，是真实树与理想树的区别
把阈值设为 1 位，跟踪 27×22 全程：一共进函数 19 次。6 次继续拆，8 次遇到零直接回家，剩下 5 次才执行非零基例乘法。

一棵画满的三叉树反而不像真实运行。除了原块就可能是零，长得一样的两块一相减也会做出零。零叶没有子任务；别的分支也可能比位长上界短。

统计表的 `base_products` 只在代码真的到达非零基例、调用一次乘法时才加一。把阈值调成 128 位之后，乘两个 128 位数也不过记一笔；阈值是 8 时，一笔至多乘两个 8 位数。同叫“一次”，不是同样厚的一摞工作。


![图8](images/08-depth.png)
图8｜实际19次调用、5个非零基例乘法、8个零叶；层计数来自完整trace。


## 8. “块”不等于“最后一位”，进位不能靠拼接
再看看 99×99，取 B=10，它的 ac=bd=81，q=0，cross=162。中间列甚至超过了 B，但它不是一格个位数：允许着三个积在各自位权上重叠，然后让加法负责进位。

写成 81×100+162×10+81，恰好等于 9801。要是拿字符串来拼，“81”后面接“162”再接“81”，就把相互重叠的位全摆成了并排的位。那并不是竖式的简写。

这里把进位交给 Python 的任意精度整数，是为了腾出篇幅看递归。真要用固定宽度的字做底层库，合并时的加减、移位和临时量溢出都要另外算清，不能直接抄这段。


![图9](images/09-carry.png)
图9｜中间项不是合法单个“数字”；用整型加法完成重叠和进位，不能直接拼接字符串。


## 9. 递归为什么一定走得完？
要证明肯定能停下，从那一刀的切口看：n>1 时 m=floor(n/2)，低块不到 2^m、高块不到 2^(n−m)。四块都不超过 ceil(n/2) 位，同范围的两个非负块相减，绝对值跨不出这个上界。

三个子任务的最大位长于是都≤ceil(n/2)<n。每次继续递归，规模严格下降；最后到零或阈值以内。

停得下来，还得合得正确。基例直接乘；假定比眼前小的三道题都答对，父节点恢复中间列并按位相加，就得到正确乘积。这是归纳的工作。测试则另查一件事：代码有没有照这个结构写。

阈值必须至少1。代码拒绝0、布尔值和非整数阈值，不让“一个看起来像数字的输入”悄悄改变终止规则。


![图10](images/10-width.png)
图10｜非负a,b都小于2^ceil(n/2)，所以|a−b|也小于此界；n>1时严格缩小。


## 10. 指数从2变成约1.585，来自哪里？
为了算清量级，暂时让 n 是 2 的幂，把三道小题都按 n/2 算。一层仍要切、加减、移位，非递归位成本至多 cn：

T(n)≤3T(n/2)+cn。

深度 log₂n，末层上界 3^(log₂n)=n^(log₂3)，指数约 1.585，小于 2。只数叶子还不够：第 j 层有 3^j 道题，每道自己的活是约 cn/2^j，合计 cn(3/2)^j。逐层相加是几何级数，仍是 O(n^log₂3)。

前面用 5 位数切过一次，知道实际有时分成 3 位和 2 位。分析可以用 ceil(n/2) 容纳长的那半，也可以把 n 向上取到下一档 2 的幂，最多变成原来的不到两倍。两种办法都不改指数；程序没有真的垫这些零。

还有两项账不在图 11 里。第一，这个指数讲的是固定阈值下的位成本，不是 Python 跑了几毫秒；4096 位是教学接口限额，谈增长率时考察的是放宽这个限额的算法。第二，若给代码里的统计、节点编号都按整数位数计费，一个保守上界是 O(n^log₂3·log n)。图里的乘法核心不替这些仪表买单。


![图11](images/11-exponent.png)
图11｜理想叶子数对比；真实零分支可更早停止，实际加减与调度成本另计。


## 11. 为什么还留一个阈值，不一路拆到1位？
如果小到能一口气乘完，又何必拆三次再合？函数调用和临时对象也要花时间。附录把默认阈值定成 8 位，是为了让递归图画得清楚，并不表示 8 就是跑得最快的数字。

对同一对 128 位整数改三次阈值：1 位时调用 430 次，8 位时 46 次，128 位时只剩一次。最后这个“一次”可是直接用 Python 乘整个数，不能拿 430 除以 1 当作快了多少倍。

要回答速度快慢，得选机器、运行时、基例实现和一组能代表用途的输入，再反复计时。这里先把问题收窄：换个阈值，树长成什么样，答案是否还是那个整数？


![图12](images/12-threshold.png)
图12｜基例越大越接近直接用Python乘法；一次大基例不等于一次便宜的位运算。


## 12. 不平衡输入，也会改变树的形状
这次固定阈值为 1，并让最长的操作数仍是 128 位。刚才指定的两组数字有 430 次调用；两个 128 位数的二进制位全为 1 时是 382 次；让全 1 的长数乘 3，变成 22 次。不是 128 这个数字变了，是递归中更频繁撞见了可以立即返回的 0。

这还没证明遇到短乘数时这套写法最好。它仍照最长操作数下刀。复杂度上界只约束树最多能长到多大，不规定每一棵都得那么密。若值是秘密，别拿这段代码去乘：长短、零分支和运行路径都可能随输入变，它并非常数时间实现。


![图13](images/13-shape.png)
图13｜430、382、22来自实际输入；不平衡和重复块影响零分支，复杂度是上界不是固定工作表。


## 13. 存下整棵树，会花掉另一笔内存
不保存全树时，父节点只拿着常数个 O(n) 位的临时量，再向下一层走；活动支路的后续位长按 n/2、n/4 估计。相加仍为 O(n)，栈帧 O(log n)。这是固定阈值下的有效位模型，不是 Python 实测堆字节，也不意味着原地做完。

打开 `trace=True` 就不能在算完后把草稿扔掉了。每个访问过的节点都要留下输入、子积和结果，节点数最坏能到 O(n^log₂3)。再把深度、索引和整数元数据统一按位算，O(n^log₂3·log n) 是个宽松上界，不能再拿一条活动路径的 O(n) 套它。为图存的完整草稿只取 27×22；大题只记统计。

这也解释了为什么接口限 4096 位不能当成内存保证。哪怕输入符合限额，阈值设成 1 仍能画出很大的树；正式服务得另管请求和资源用量。


![图14](images/14-space.png)
图14｜无trace的O(n)是固定阈值下大整数临时有效位模型；完整trace会保留整棵已访问树。


## 14. 该相信哪一层证据？
到这儿我们作了三种检查：算等式、证每一层题目变短、从基例向上证明结果都对。另有人对 Karatsuba 做过真正的机器形式化验证；那会不会连这份附录也一起担保？不会，程序和它要满足的条件都得是同一份。

Schulz 与 Karayel 的 AFP 摘要及第 11—12 节谈的是低位优先布尔列表、固定阈值和填充表示，也使用绝对差及符号恢复，并有正确性和位成本证明。这里按整数的实际位长拆分，没有运行 Isabelle，更没有把他们的代码换个名字放进附录。

图 15 可以当作找错清单。比如三道小乘法都对，但父节点把高块移错了一位，这份答案仍错。又或者只丢了符号，那就先拿 3×12 来追。


![图15](images/15-proof.png)
图15｜这是自写算法的代数证明路线；另一个项目的形式化证明不会自动验证本Python程序。


## 15. 给这个程序安排几种会出错的题
附录先把 −80 至 80 的整数两两相乘，换 1、3、8 三个阈值，和 Python 的结果比了 77763 次。再用固定随机种子挑 700 组长短、正负和奇偶各异的输入，共 78463 次。光算答案还不够：27×22 的完整记录逐节点核了子积和中间列，也专门检查程序拒绝了 7 种非法输入。

再多的有限测试都不能替代上面的证明，更回答不了别的机器上要花多久。自己试的话，先复制附录，再把差积的符号固定为正，或者把高位移位从 `2*m` 改成 `m`。选一个能很快打出错的例子，比再随机乘十万次更容易知道自己到底防住了什么。


![图16](images/16-tests.png)
图16｜78463个结果与Python整数乘法一致；有限测试不是形式证明或密码学侧信道保证。


## 短读版｜少做一次大乘法，不是少算一个答案
把x=aB+b、y=cB+d展开，会得到ac、ad、bc、bd四个积。最终却只需要ac、bd和中间项ad+bc。

令q=(a−b)(c−d)，那么ad+bc=ac+bd−q。三次半大乘法，加上几次加减，就能精确恢复完整答案；对子任务继续这样拆，固定阈值下得到O(n^log₂3)的位成本上界，而不是竖式的O(n²)。

真正容易错的是边界：差可能是负数；奇数位长不能假装平均；两个操作数要共享同一位权；中间项可能超过B，必须加法进位而非拼字符串；保存完整递归树的空间也不同于只走一条栈。

本文16图都是自写代数与实际整数实验。27×22拆到1位实际19次调用，不是理想满树；78463个有限对照都精确一致，不代表代码已形式验证，更不代表比Python内建乘法快。完整代码支持正负普通整数，拒绝bool与浮点，每输入限4096位。

## 来源、权利与复现实验范围
1. [Karatsuba、Ofman的1962出版元信息](https://www.mathnet.ru/php/archive.phtml?jrnid=dan&option_lang=eng&paperid=26729&wshow=paper)：搜索结果显示卷145(2)、293–294页。未读到该原论文全文。此处只确认有限出版信息，不讲未核实的历史细节。
2. [Schulz与Karayel，Karatsuba Multiplication for Integers](https://www.isa-afp.org/browser_info/current/AFP/Karatsuba/outline.pdf)：实际读摘要、第11—12节与参考项，现有PDF首页日期2026-02-06。本文只用其机制与形式化工作定位，自己的公式数例逐步独立推导。实际查看物理第61页，它是证明/代码排版，没有为本文新增独有实验结果，因此只留核证，不复制页面/代码或描摹排版。未确认该页面图片再版许可，也不声称开放图像授权。
3. GNU GMP手册页 https://gmplib.org/manual/Karatsuba-Multiplication.html 未读到正文，不依据它作现行实现断言。

所有16张交付图均为本文原创数学布局或自写程序实际数据；没有历史照片、原论文截图或AI伪造证据。

复现：Python标准库可运行karatsuba_lab.py；checks/experiments.py输出固定实验JSON；绘图脚本另需Matplotlib和Pillow以及Noto CJK字体。附录给出完整核心求解器与完整实验脚本，图表构建源码随本地稿包保留；无第三方程序下载或执行。代码和实验用于解释整数算法，不承诺性能、侧信道安全或资源预算。



## 完整核心代码｜karatsuba_lab.py
```python
"""Exact signed integers, difference-form Karatsuba; instructional counts only."""
def multiply(x, y, threshold=8, trace=False):
    if type(x) is not int or type(y) is not int:
        raise ValueError('x and y must be ordinary Python integers')
    if type(threshold) is not int or not 1 <= threshold <= 4096:
        raise ValueError('threshold must be an integer in 1..4096')
    if type(trace) is not bool:
        raise ValueError('trace must be bool')
    if max(abs(x).bit_length(), abs(y).bit_length()) > 4096:
        raise ValueError('teaching limit: at most 4096 bits per input')
    stats = dict(calls=0, base_products=0, zero_leaves=0, max_depth=0)
    nodes = []
    def rec(u, v, depth):
        stats['calls'] += 1
        stats['max_depth'] = max(stats['max_depth'], depth)
        n = max(u.bit_length(), v.bit_length())
        row = dict(u=u, v=v, depth=depth, n=n)
        if trace:
            nodes.append(row)
        if u == 0 or v == 0:
            stats['zero_leaves'] += 1
            row.update(kind='zero', value=0)
            return 0
        if n <= threshold:
            stats['base_products'] += 1
            value = u*v
            row.update(kind='base', value=value)
            return value
        m = n//2
        a, b = u >> m, u & ((1 << m)-1)
        c, d = v >> m, v & ((1 << m)-1)
        z2 = rec(a, c, depth+1)
        z0 = rec(b, d, depth+1)
        q = rec(abs(a-b), abs(c-d), depth+1)
        signed_q = -q if ((a-b) < 0) != ((c-d) < 0) else q
        cross = z2 + z0 - signed_q
        value = (z2 << (2*m)) + (cross << m) + z0
        row.update(kind='split', m=m, a=a, b=b, c=c, d=d,
                   z2=z2, z0=z0, q=signed_q, cross=cross, value=value)
        return value
    value = rec(abs(x), abs(y), 0)
    if (x < 0) != (y < 0):
        value = -value
    return dict(value=value, stats=stats, nodes=nodes)

if __name__ == '__main__':
    assert multiply(27, 22, 1)['value'] == 594
    assert multiply(-1234, 5678)['value'] == -7006652
    assert multiply(0, 19)['value'] == 0
    print(multiply(27, 22, 1, True))
```

## 完整实验代码｜checks/experiments.py
```python
from pathlib import Path
import sys,json,random,collections
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P))
from karatsuba_lab import multiply
rng=random.Random(3003);checks=0
for x in range(-80,81):
 for y in range(-80,81):
  for t in [1,3,8]:
   assert multiply(x,y,t)['value']==x*y;checks+=1
for k in range(700):
 n=rng.choice([1,2,3,7,15,31,63,127,255,511,1023]);m=rng.randrange(1,n+1)
 x=rng.getrandbits(n)*rng.choice([-1,1]);y=rng.getrandbits(m)*rng.choice([-1,1]);t=rng.choice([1,4,8,16,32])
 assert multiply(x,y,t)['value']==x*y;checks+=1
invalid=[(True,1,8,False),(1,1.5,8,False),(1,2,0,False),(1,2,True,False),(1,2,4097,False),(1,2,8,1),(1<<4096,1,8,False)]
for a in invalid:
 try:multiply(*a)
 except ValueError:pass
 else:raise AssertionError(a)
samples={}
for label,x,y in [('dense',int('10110110'*16,2),int('11001011'*16,2)),('ones',(1<<128)-1,(1<<128)-1),('unbalanced',(1<<128)-1,3)]:
 samples[label]=[dict(threshold=t,**multiply(x,y,t)['stats']) for t in [1,2,4,8,16,32,64,128]]
example=multiply(27,22,1,True)
for r in example['nodes']:
 assert r['value']==r['u']*r['v']
 if r['kind']=='split':assert r['cross']==r['a']*r['d']+r['b']*r['c']
bound=[]
for n in [2,4,8,16,32,64,128,256]:
 x=int(('10110110'*40)[:n],2);y=int(('11001011'*40)[:n],2)
 r=multiply(x,y,1);bound.append(dict(bits=n,calls=r['stats']['calls'],base=r['stats']['base_products'],zero=r['stats']['zero_leaves'],depth=r['stats']['max_depth'],ideal_leaves=3**(n.bit_length()-1),school_pairs=n*n))
D=dict(checks=checks,invalid=len(invalid),example=example,samples=samples,bound=bound,sign_example=multiply(3,12,1,True),zero=multiply(0,19,1,True),carry=dict(a=9,b=9,c=9,d=9,B=10,z2=81,z0=81,q=0,cross=162,value=9801))
(P/'checks/experiments.json').write_text(json.dumps(D,indent=2));print({'checks':checks,'invalid':len(invalid),'example':example['stats'],'samples':samples})
```

---

[来源、AI 辅助与许可范围](sources.md)
