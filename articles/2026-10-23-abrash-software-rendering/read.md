# 一面墙没变，为什么还要算第二遍？Abrash笔下的Quake表面缓存

把视角往左推一点，原本靠在画面右边的砖墙一下子挪到了中间。画面得重画，这没什么悬念；问题是砖缝上那道光还要再算一遍吗？Michael Abrash 在《Quake's Lighting Model: Surface Caching》里拆的正是这两件事。文章说的是软件路径里的静态世界表面，不是游戏中所有对象都按一种办法绘制。

他把关键设计思路归于John Carmack；这是合作开发的技术记录，不是“一个人写出整个引擎”的故事。[Abrash原文](https://valvedev.info/archives/abrash/chap68.html)

先把光照和花纹合成一份表面数据，再用它作纹理映射的输入。转到下一帧，只要那份数据仍然对，就找出来接着用。这张表归软件管理，跟处理器自动管理的高速缓存是两回事；口袋里装着某块表面，不代表 CPU 当下就能从最快的地方摸到它。

我们这次不造地图，也不做遮挡，用一张手算得过来的灰度纸片，盯住三件事：哪一部分真的没变，过时的结果如何识别，空间不够时这块纸片又会不会被赶出去。图里的数字来自附录实验，没有跑 Quake，也没给 Pentium 做计时。

![图1](images/01-schedule.png)

图1｜六次相同请求：无缓存构建六次，容量足够且输入未变的模型构建一次、命中五次。

## 1. 先分清三种“格子”

拿一块有格纹的布放到台灯底下。布上的小方格是纹素，屏幕上的小方格是像素；灯的亮度还可以只在少数点上记录，夹在那些点中间的地方再推出来。三张网格叠着看容易混，先问自己现在指的是布、眼前的画面，还是用于记录光强的采样纸。

挪动眼睛，只改变这块布落到画面哪里。只要不动布、不动灯，一道花纹在布上原来的位置仍然是原来的亮度。我们想留住的是这份已经照好的布，不是眼睛刚才看到的那幅画。

把布缩成宽 32、高 16 的数组，横下标 0 到 31，竖下标 0 到 15。铺一个每四格重复的花纹：每片 2×2 同色，灰度要么 80，要么 200；换到纹理版本 1，就把两种颜色交换。再铺一张稀一点的亮度网，每隔四格记一个介于 0 和 255 的值，在边界也补上节点，合计 9 列 5 行。

这些“4格”和“灰度乘法”都是教学选择，不是声称还原原引擎的数据格式。

![图2](images/02-fields.png)

图2｜花纹、粗光照节点和实际构建结果分别可见；两种输入各自决定不同信息。

## 2. 稀疏节点之间，怎么给出亮度？

从最左上角的光照方格开始。上边两头是 40 和 57，下边两头是 71 和 88。我们要找 (1,2)，等于从左到右走四分之一，从上往下正好一半。先把这一步投到上下两条边，各找一个值；再把那两个值折中。也可以把两步并成四个权重。

上面和下面各分到一半，每半里又按左三右一分：左上 3/8、右上 1/8、左下 3/8、右下 1/8。四份加起来是完整的 1，谁也没拿到负权重，结果自然在最暗与最亮的节点之间。

把四份真加起来：`L=40×3/8+57×1/8+71×3/8+88×1/8=59.75`。模型现在才去掉小数，记 59。要是加之前每份先截断，或是改用四舍五入，最后生成的图就不是同一张了。

![图3](images/03-bilinear.png)

图3｜权重 `3/8、1/8、3/8、1/8` 产生 `59.75`，模型先把光照向下取整为 `59`。接着，把这里的花纹灰度T与亮度L组合成输出S：

用 `S=floor(T×L/255)` 让亮度控制花纹保留多少。这里 T 是 200，乘 59 再除 255 向下取整，得 46。若亮度给 0 就全黑，给 255 就保留本色。循着同一套规则走遍全布，花纹和照明终于变成一张可直接取值的数组。

真实软件渲染还涉及调色板、整数尺度等实现选择，不能把本文乘法公式贴回历史代码，断言它逐字节相同。

![图4](images/04-values.png)

图4｜四个采样值由实际程序给出；(1,2)使用T=200、`L=59`，最终灰度46。

## 3. 缓存的不是一张“上帧屏幕截图”

要是把上一帧截下来再贴到下一帧，墙已经错位了。图 5 做了个更干净的对照：不做任何透视，只拿两个窗口裁同一张数组。窗口读的下标不同，照亮后的底图没动。真的渲染还得解决屏幕像素往表面哪里采、采完如何输出。缓存命中，省的是合成底图的活，画屏幕的活一项也没自动消失。

![图5](images/05-windows.png)

图5｜移动窗口只改变读取位置，不改变花纹或光照；两幅下图是数组裁剪，不是引擎摄像机画面。

## 4. 缓存最难的地方：知道它什么时候不再正确

现在可以给每份结果做张卡片。先按表面身份和 mip 找到格位，再看看写着的纹理版本、照明版本能否和这次对上，还要检查这次和上次有没有动态光。A、B、C 即使长一样，也是三份不同的东西，本例故意复用花纹公式，好单看空间冲突。版本号也是凭证：调用者换了纹理却还发旧版本，留下的卡片再整齐也没有用。

原引擎也不能看到一块现成数据就算命中。源码里 D_CacheSurface 要核对纹理、各项照明调整值，还要看动态光；至于内存怎么分，D_SCAlloc 是循着 rover 管块，不是下文那种 LRU。[id官方d_surf.c](https://github.com/id-Software/Quake/blob/master/WinQuake/d_surf.c)

第 1、2 次一模一样，所以第 2 次命中。第 3 次换花纹，第 4 次换静态光，第 5 次加动态光，三次各自重做。接着第 6 次把动态光撤掉。请求里已经没有它，缓存里却还有，这才是容易把条件写漏的地方。

![图6](images/06-invalidation.png)

图6｜第 6 次必须重建；第 7 次才能使用新留下的结果。

第 6 次如果拿旧图来交差，就像灯已经从房间搬走，画面却还自带它的高光。第 6 次重做的是没有动态光的版本，所以到第 7 次，旧图才真的符合眼下的请求。

为了让差别一眼看见，演示直接给光强加 60，超过 255 则截住，不去模拟灯的位置、衰减或墙角阴影。动态项即使和上次刚好同值，也照样重做，这是选择少命中而不赌正确。图 7 把两张实算的数组以及差值都亮出来了：如果灯一撤就走命中分支，那块亮斑会留在原处。

![图7](images/07-ghost.png)

图7｜动态数组与静态数组真实不同；灯消失后若直接复用动态数组，就会保留错误亮度。差值色阶0–60。

## 5. mip不是装饰，它改变了这份结果有多大

一张很细的底图不一定次次都要使用。这里拿照亮的结果分成 2×2 小块，每块取整数平均，宽和高一起缩半；下一层再对上一层做同一件事。每层都会取整，所以不能想当然地改成最后一次对原图求大块平均。这个缩法只属于演示。

历史引擎的纹理mip与表面构建流程不能被它替代；模型也没有根据摄像机距离自动选级别，而是让调用者明确传入 `0、1、2、3`。

![图8](images/08-mips.png)

图8｜四级尺寸依次为 `32×16`、`16×8`、`8×4`、`4×2`。

每格按一字节装，最大那份占 512 字节，下面三份分别占 128、32、8 字节。全留下总计 680 字节，比光存最大的一份还重 168 字节。节省的前提是这次本来就只要较粗的一份，不用为它塞进最大那份。这里算的只是灰度值打包后的有效载荷；Python 的元组、整数、索引、对齐和临时空间不在这 680 里面，实际内存也不能照着设上限。

![图9](images/09-bytes.png)

图9｜四级各占 `512、128、32、8` 字节，同时存齐共680字节；新增小级不等于免费。

## 6. 空间用满后，留谁、赶谁？

桌上能摊两份各 512 字节的全尺寸底图。先用 A，再用 B，摆成 A→B；回头再用 A，就把 A 换到队尾，B→A；此时来个 C，要腾地方就先拿走 B。按“不用得最久的先走”写出的规则叫 LRU。被拿走的 B 并不一定算错了，它只是没留在这张桌上；历史引擎并未照搬这条规则。

![图10](images/10-lru.png)

图10｜两槽跑 ABACBA，只有第 3 次请求命中。

再换成 ABCABCABCABC，故意让三份结果轮流登场。桌上只有两个位置，每次刚赶走一份，很快就有人要用它，最后十二回全在重做。若放宽到 1536 字节，前三回各建一块，后来九回便能原样取用。

真正挤在门口的是反复轮到的三份结果，工程里常把这组必须反复够到的东西叫工作集。两格空间里装不进三块同样大的东西。也别把这个例子当成任何序列都必然失败：如果每次赶走的恰好是以后都不再用的，就完全是另一笔账。

![图11](images/11-thrash.png)

图11｜512与1024字节都构建12次；1536字节构建3次、命中9次。容量不足会反复驱逐。

## 7. “值得缓存”可以先算一笔账

先问保存究竟能省哪笔。假如建一份要 B，读一次要 R，用同一份静态数据 N 次。每次都重做是 N(B+R)，第一遍做好一直留着则是 B+NR。相抵以后，只有其余 N−1 次的构建费省了。图 12 给 B 和 R 分别填 512、64，是为了能重算数字，不是为了假装知道毫秒。

代 N=12，得到 6912 对 1280。可真去落地，缓存每次还得找地址、判断是否失效、维护记录，假设多费 H，则留下来那侧成了 B+N(R+H)。要划算，得满足 (N−1)B>NH。一个原本做起来就便宜、又很少碰第二次的表面，还可能是不缓存更省。

测量具体实现，才能给B、R、H填入有意义的时间。

![图12](images/12-amortize.png)

图12｜请求十二次，逐次重建花 6912 单位，只建一次花 1280 单位。

但头一回也可能赔在面积上。假如屏幕只露出墙角八格，却得先做足 512 格才有得取，那一次构建的面积是读取的 64 倍。下一帧墙转出画面，这笔支出根本不会分摊给后续请求。图 13 没算遮挡，只是让可见格数变化；按需延建、分块或改级别都可能缓解，但会带来新的边界和失效条件。

![图13](images/13-partial.png)

图13｜可见部分越小，整块面积相对可见面积的倍数越大：1、4、16、64。

还有一种情况连第二次都留不住：空间够，但光总在变。图 14 仍用同样的请求串，静态时只建 3 次，每回都带动态项则建 12 次。后者是明确拒绝拿旧照明冒充新照明，并不是缓存出了毛病。排查性能不能只报命中率：大表面错过一次复用，可能比很多块小表面直接取到还要贵。

![图14](images/14-dynamic.png)

图14｜静态3次、每次动态12次；模型保守不重用动态结果，即使简化动态值碰巧相同也重建。

## 8. 少重建几次，不等于精确快了几倍

把容量拨回 1024，用同一串 ABC 重复四遍，只换请求的 mip。全尺寸时每次重建的是 512 格，共 6144 格；第 1 级每份 128 格，三份只占 384 字节，头三次之后都直接复用。第 2、3 级累计输出分别是 96、24 格。我们只是量了一下每次产物有多大，再把面积相加，并没有数 Python 实际执行多少行。

代码还有个故意没优化的地方：就算来取那张只剩 8 格的小图，内部也先做满 32×16，再一级一级缩。另一种实现若直接生成目标级别，确实可能少干更多活，但得把那段代码写出来并计时，不能从面积表上领功。

所以 6144 对 384 是输出面积差 16 倍，不是帧率差 16 倍。前面压根没数完基础构建，更没数投影映射、内存访问和分配，也没把这一帧别的工作装进表格。结论到“少重建这几份”就站得住，再往前一步要靠实测。

![图15](images/15-area-work.png)

图15｜四级累计输出格数分别 `6144、384、96、24`。仅是面积记账；Python仍先建基础数组，实际运行时间不按此缩放。

## 9. 回到Abrash：学机制，也学证据的边界

再回到最初那面墙：一转头，屏幕坐标变了，表面上的光却未必变。决定把那两项工作分开的人，还得找出缓存何时作废、留住它要花多少空间。读 Abrash 能看见为什么会这样拆，查代码才能知道当年判定了哪些条件，小实验则可以专门删掉一条失效检查来看错在哪里。它们回答的是不同的问题。

源文件README明确把引擎代码许可与游戏数据分开，不能因为源码公开，就把游戏纹理、关卡或截图当作自由素材。[id官方README](https://github.com/id-Software/Quake/blob/master/readme.txt)想继续探索，可以改三个参数，不必一上来写完整3D引擎：

1. 把ABC循环改成AAABBBCCC，观察两份容量的命中情况为什么不同。
2. 在第5次改变照明版本，核对“失效重建”与“被驱逐后重建”是否是不同原因。
3. 比较相同命中次数下的大、小数组构建格数，再解释为什么光报命中率不够。

预测完再运行。若结果与直觉冲突，先看请求序列、版本和容量，而不是先修改结论。

![图16](images/16-evidence.png)

图16｜历史源码、原创简化模型与未进行的实机测量明确区分；模型正确不等于实现了Quake。

## 可以直接运行的完整模型

把下方保存为cache_lab.py，使用Python 3运行；核心只依赖标准库。默认输出应是 `hits=9`、`builds=3`、`built_texels=1536`、`used=1536`。输出数组不可变，调用者不会通过返回引用偷偷改缓存内容。每个name在模型中使用同一套可选花纹/亮度公式，不代表不同游戏材质。

版本只接受整数0或1，mip只接受整数 `0到3`，dynamic必须为bool，容量必须为非负整数；bool不冒充整数版本。容量不足一份时仍计算并返回，但不保存，所以不会凭空命中。输入数组尺寸在本例固定，时间/空间上界因此有限。若推广到W×H基础表面，构建本函数需要O(WH)时间与临时空间；多级平均的面积是递减几何和。缓存中有效载荷总量不超过capacity，索引等额外开销另算。一次失效请求可能驱逐多条，不能把它的最坏时间说成恒定；把名字长度视为有界、采用通常哈希表假设时，命中只做常数次索引/队列操作，返回数组引用而不是复制全图。

费用图中的B、R与累计输出格数是另一个明确写出的分析模型，不是上述函数的实际计时。

```python
"""Original gray-array teaching model; not Quake source or a renderer."""
from collections import OrderedDict

def surface(texture=0, light=0, mip=0, dynamic=False):
    """32x16 base, periodic 4x4 tile; bilinear 4-texel light grid."""
    if type(texture) is not int or type(light) is not int or texture not in (0,1) or light not in (0,1):
        raise ValueError('versions must be 0 or 1 integers')
    if type(mip) is not int or mip not in range(4) or type(dynamic) is not bool:
        raise ValueError('mip 0..3 and bool dynamic required')
    base=[]
    for y in range(16):
        row=[]
        for x in range(32):
            t=80+120*((x//2+y//2+texture)%2)
            gx,gy=x//4,y//4; fx,fy=x%4,y%4
            node=lambda a,b: 40+((17*a+31*b+70*light)%180)
            num=(node(gx,gy)*(4-fx)*(4-fy)+node(gx+1,gy)*fx*(4-fy)
                 +node(gx,gy+1)*(4-fx)*fy+node(gx+1,gy+1)*fx*fy)
            # Dynamic term here is deliberately simple, unlike Quake's lights.
            intensity=min(255,num//16+(60 if dynamic else 0))
            row.append(t*intensity//255)
        base.append(tuple(row))
    # Teaching choice: box-filter the already lit image (not Quake mip builder).
    for _ in range(mip):
        base=[tuple(sum(base[y+dy][x+dx] for dy in (0,1) for dx in (0,1))//4
                    for x in range(0,len(base[0]),2))
              for y in range(0,len(base),2)]
    return tuple(base)

class Cache:
    """Byte-budgeted LRU of gray values, ignoring interpreter/object overhead."""
    def __init__(self, capacity):
        if type(capacity) is not int or capacity < 0: raise ValueError('nonnegative int capacity')
        self.capacity=capacity; self.used=0; self.items=OrderedDict()
        self.builds=0; self.built_texels=0; self.hits=0
    def get(self, name, mip=0, texture=0, light=0, dynamic=False):
        if not isinstance(name,str): raise ValueError('name must be str')
        # Validate even on a would-be hit; cost is not charged to model building.
        if type(mip) is not int or mip not in range(4): raise ValueError('bad mip')
        if type(texture) is not int or texture not in (0,1): raise ValueError('bad texture')
        if type(light) is not int or light not in (0,1): raise ValueError('bad light')
        if type(dynamic) is not bool: raise ValueError('bad dynamic')
        key=(name,mip); old=self.items.get(key)
        if old and old[0:2]==(texture,light) and not old[2] and not dynamic:
            self.items.move_to_end(key);self.hits+=1;return old[3],True
        if old:
            self.used-=len(old[3])*len(old[3][0]);del self.items[key]
        out=surface(texture,light,mip,dynamic);size=len(out)*len(out[0])
        self.builds+=1;self.built_texels+=size
        if size<=self.capacity:
            while self.used+size>self.capacity:
                _,ev=self.items.popitem(last=False);self.used-=len(ev[3])*len(ev[3][0])
            self.items[key]=(texture,light,dynamic,out);self.used+=size
        return out,False

def run(names, capacity=1536, mip=0, dynamic=False):
    c=Cache(capacity); hits=[]
    for name in names:
        _,hit=c.get(name,mip=mip,dynamic=dynamic);hits.append(hit)
    return c,hits

if __name__=='__main__':
    c,h=run(list('ABC')*4)
    print(dict(hits=c.hits,builds=c.builds,built_texels=c.built_texels,used=c.used,trace=h))
```

## 短导读｜别重算没变的那一面墙

转头以后，屏幕上的墙换了位置，墙自己的花纹和照明却可能没变。Abrash关于Quake的技术记录，让人看到一种值得拆开研究的工作安排：算好的表面结果能否跨请求复用？本篇用 `32×16` 原创灰度数组逐格算亮度，再把缓存的三道门拆开：输入还相同吗，旧结果带不带已经消失的动态项，内存里还留得住吗？ABC循环四遍，两份容量会重建12次，三份容量只建3次。改变照明则是另一回事：容量足够，也不能复用错误结果。

16幅图把插值、失效、mip面积、LRU驱逐、工作集与费用假设分别画清楚，附完整可运行代码。教学LRU不是Quake的rover分配器，灰度乘法不是历史调色板；所有数字来自明确模型，不冒充游戏截图、Pentium基准或帧率提升承诺。

---

[来源、材料权利与编写说明](sources.md)
