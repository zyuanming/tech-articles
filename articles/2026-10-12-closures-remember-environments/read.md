# 函数都返回了，闭包为什么还能访问里面的变量？

给游戏的普通关卡加 10 分，挑战关卡加 100 分。用一个工厂造出两只计分器以后，把它们分别交给关卡。玩家进门时，工厂早就收摊了。

直到通关，两边才各收到一个 7。普通关卡报 17，挑战关卡报 107。7 是刚送来的，那两个奖励却一直没有串台。接下来要找的，就是工厂早已退出，计分器还留着什么。

![图 01：同一段加法规则，带着不同的bonus环境，输入7得到17或107](assets/01-two-scorers.png)

这是本文自设的计分模型。全部程序都在CPython 3.12.14里实际执行过，不是某个游戏引擎的截图或性能测评。你只需要认识变量、加法和函数调用；接下来我们会把容易混淆的词一层层拆开。

## 先分清：交出一道答案，还是交出一台小机器

代码只有几行：

```python
def make_score(bonus):
    def score(points):
        return points + bonus
    return score

normal = make_score(10)
challenge = make_score(100)
print(normal(7), challenge(7))
```

输出是 17 和 107。往回看，这里实际上走了两次工厂。第一回把 bonus 绑定为 10，执行里面的 def，创建一只计分器；第二回绑定为 100，又创建一只。两回都没做加法。

看最后的 return score，括号是故意没有的。交出去的是可以稍后按下的按钮，而不是按完之后拿到的数。为了分清这几拍，可以把函数的创建、返回和真正做题在图上各占一格。

![图 02：创建函数、返回函数与后来调用函数，是三个不同的时刻](assets/02-create-return-call.png)

函数可以像别的值一样被保存、传给别的函数、作为结果返回，这通常叫函数是一等值。这不是说它比别的功能更高级，只是说它不必永远钉在某个调用位置上。
但光把「points + bonus」这行代码带走，还不够。

## points带了行李，bonus从哪里来？

等 normal 收到 7，points 就有了来源。bonus 呢？它既不是这次收到的参数，也不是 score 自己定义的名字。相对于 score，它是自由变量。代码要去外面找，可找的是哪一个外面，有明确的规矩。

![图 03：points来自本次参数，bonus来自外层定义环境，score是函数名字](assets/03-names-and-bindings.png)

先在纸上画两支箭头：一支从第一回的 bonus 指向 10，另一支从第二回的 bonus 指向 100。名字同样写着 bonus，箭头却不是同一支。闭包把函数代码和找这些外部名字所需的信息一起留住。图里的环境就是那份找路用的信息。

可以把它想成「操作说明加上配套的地址簿」。这比「函数把所有变量拍了一张合照」更准确，因为有些地址以后仍然会指向变化中的状态。

![图 04：两个函数可以共用代码，但分别连接bonus为10和100的环境](assets/04-code-and-environments.png)

这个模型的重点不在于盒子该画在内存的哪个角落，而在于两条关系：去哪里找代码，去哪里解释代码里的外部名字。

## 返回结束的是调用，不一定是所有关联信息的寿命

返回之后，外层调用确实不再执行了。它留下来的部分，像拆掉工厂后还可用的一张接线图。把调用是否结束与绑定是否还有人使用分开，才不会把一次返回想成把所有线一起拔掉。

![图 05：外层调用已经结束，返回函数到所需绑定的连接仍然存在](assets/05-call-and-lifetime.png)

图画的是谁还连着谁，不是 CPython 内存图。实现没有义务扛走整个现场，也不用让工厂偷偷暂停，等玩家通关才接着跑。下一次开始干活的是交出去的 score，不是已经返回的 make_score。

## 它记住的是定义处，还是谁来叫它？

再来一个容易暴露直觉漏洞的小实验：

```python
def use_score(fn):
    bonus = 1000
    return fn(7)

print(use_score(normal))
```

有人把计分器拿进另一个房间，房间里也贴着 bonus，写着 1000。结果还是 17。词法作用域回答的是从哪层代码找名字，不是上一次谁喊了这个函数。

![图 06：查找bonus沿着定义关系，而不是跳到调用者恰好同名的变量](assets/06-lexical-not-caller.png)

不过，认得是哪一支箭头，并不保证箭头永远指向同一个值。计分器碰巧不改它，换一只会计数的按钮，就能看到同一支箭头改了方向。

## 1964年，Landin给「函数连着环境」一个清楚的位置

在1964年的《The Mechanical Evaluation of Expressions》里，Peter J. Landin讨论了怎样机械地求表达式的值。论文316—317页把一组包含表达式及其求值环境的信息称为closure，并接着描述怎样应用它。[原论文](https://www.cs.tufts.edu/comp/150FP/archive/peter-landin/mechanical-eval.pdf)

![Peter Landin的公开肖像](assets/landin-public-portrait.jpg)

Peter Landin肖像；Queen Mary University of London通过EurekAlert公开提供，图片署名Daniel Landin，作品页标注Public Domain及No restrictions。此处保留原站公开提供的603×700版本，拍摄年份未核，不把它说成1964年现场照片。
论文还用四个部分描述求值状态：S保存中间结果，E保存名字的环境，C表示待处理的表达式，D保存之后需要恢复的状态。四个首字母组成SECD。

![图 07：SECD的四个角色是抽象求值状态，不是四块真实硬件](assets/07-secd-roles.png)

它是一台抽象机器：一组能逐步执行的状态和转换规则，不是照片里该出现的那台古董计算机。本文这张图也不是在复原某块历史电路板。
这里最值得带走的思想很小：函数的行为不只是那几行字，还取决于它解释名字的环境。本文没有把1964年的形式系统直接等同于Python 3的全部语法、可变状态或存储布局；几十年后的语言实现有它自己的规则。

## 打开Python的小窗口，看见它到底留下什么

Python提供了一些检查函数属性的办法。在我们的例子里，可以这样看：

```python
print(normal.__code__.co_freevars)
print(normal.__closure__[0].cell_contents)
```

输出分别是`('bonus',)`和10。
在 CPython 里，第一行列出代码要找的名字。第二行读到对应的 cell，也就是保存绑定的格子当前装着的对象。于是可以追问，这两只计分器是两套指令，还是同一套指令接了不同的格子？[Python3.12数据模型](https://docs.python.org/3.12/reference/datamodel.html#user-defined-functions)

![图 08：函数对象连接代码和closure中的cell，cell再关联当前对象](assets/08-python-cell.png)

这次CPython运行还核出了一件事：normal与challenge使用同一个代码对象，但bonus所在的cell不是同一个，内容分别是10和100。

![图 09：实际检查显示代码对象相同、环境cell不同；该观察不外推所有语言实现](assets/09-same-code-different-cell.png)

这是特定实现里能看见的证据，并不要求每种语言都采用名叫cell的对象。也别把`__closure__`当成函数携带的一切：Python函数还有指向模块全局命名空间的`__globals__`等等。本文只沿着「外层函数的局部绑定」这一条线往下看。

## 同一个「记忆位置」，可以让两个函数合作

如果闭包只能记住常量，它也已经很有用了。但我们还想造一个会记数的小装置：一个按钮加一，一个窗口读出当前的数。

```python
def make_counter(start=0):
    count = start
    def add():
        nonlocal count
        count += 1
        return count
    def read():
        return count
    return add, read
```

这里一次返回两个函数。add和read都在同一次make_counter调用里定义，所以它们访问的是同一个count绑定。

![图 10：add和read两份代码，共享同一次工厂调用产生的count位置](assets/10-shared-counter.png)

先给 A 的按钮按两下，窗口读到 2；按钮里没调用窗口，窗口也没有独立做过加法。两个函数都看的是同一处 count。整数 0 没被揉成 2，变的是这个位置现在关联哪个整数。

为了把两套装置放进同一张账本，我们重新创建A和B：`add_a, read_a = make_counter(0)`，`add_b, read_b = make_counter(100)`。现在按顺序调用A加、A加、B加、A读、B读，结果是1、2、101、2、101。

![图 11：交错调用两组计数器，同组共享状态，不同工厂调用保持独立](assets/11-counter-trace.png)

同样一份源代码、同样一个变量名count，并不意味着全世界只有一个计数器。区分它们的是不同调用产生的绑定。

## 多一个名字，不等于多造一份记忆

那如果写`also_add = add_a`，会得到另一套独立计数器吗？不会。
also_add和add_a指向同一个函数对象。上面的A已经到2，此时also_add()得到3，read_a()也读到3。

![图 12：别名指向原函数，而再次调用工厂才建立另一套绑定](assets/12-alias-or-new-factory.png)

调试要数的是接线，不是名字。alias 增添一张指向旧按钮的标签；另叫一次工厂才会带来独立的 count。这个区别等会儿正好解释为什么明明造了三个按钮，标签却贴成一样。

## nonlocal为什么不是可有可无的一行？

把 nonlocal count 删掉，先看看出错的是哪一下。加一要读旧值再写新值；Python 因为看到了赋值，先把 count 判作 add 的局部名。那份局部值还没写进去，读取就触发 UnboundLocalError。不是外层的计数凭空丢了，是代码忽然打算读另一处。

nonlocal的意思是：这里要重新绑定的count，来自最近的、已经存在该绑定的外层函数作用域。[当前语言规则](https://docs.python.org/3.12/reference/simple_stmts.html#the-nonlocal-statement)

![图 13：没有nonlocal时加一会读取尚未绑定的局部count；声明后指向外层绑定](assets/13-nonlocal-target.png)

read只是读取count，没有对这个名字赋值，所以不需要同样的声明。对列表执行append又是另一类操作：改变对象内容和重新绑定名字不是一回事。别把nonlocal概括成「只要修改任何东西都必须写」。

## 三个按钮为什么全说自己是C？

现在给游戏界面准备三个回调。回调就是先交给别人保存、等事件发生时再调用的函数；我们用普通函数调用模拟点击，不启动真实界面。

```python
def make_buttons():
    buttons = []
    for label in ["A", "B", "C"]:
        def click():
            return label
        buttons.append(click)
    return buttons

buttons = make_buttons()
print([fn() for fn in buttons])
```

输出为 `['C', 'C', 'C']`。三个按钮真的都造出来了。出厂清单是三份函数，挂出去的线却连到同一个 label。循环只是让这同一个位置依次关联 A、B、C。

![图 14：循环依次让同一个label位置关联A、B、C，三个函数都连接它](assets/14-loop-creation.png)

等到有人按按钮，循环早结束了。顺着三支线走，终点都是当前值 C；之前那两个值并没有被拍下来随按钮发货。

![图 15：循环结束后才调用，三个回调读取的是同一处当前为C的绑定](assets/15-late-invocation.png)

把 def 换成 lambda 也不会替你改接线。真正要问的是那门语言给每次循环新建绑定，还是不断更新旧绑定；这里的 Python 代码属于后者。

## 真想要三份，就明确制造三份

第一种办法是再放一个小工厂：

```python
def make_button(label):
    def click():
        return label
    return click

buttons = [make_button(x) for x in ["A", "B", "C"]]
```

三次调用make_button，建立三次label绑定。后来逐个调用，便得到A、B、C。

![图 16：工厂调用三次，产生三处独立label绑定](assets/16-factory-fix.png)

也可以在做每个按钮时就确定传给它的默认值：`def click(saved=label): return saved`。每次执行到 def 都先算右边的 label；以后不带参数按下按钮，读的是本地参数 saved。这次不用再去原来的位置找 label。

![图 17：默认参数在定义时保存对象，后来通过局部参数使用，不再查外层label](assets/17-default-argument.png)

这个版本确实得到A、B、C，但机制和「又创建一个捕获label的闭包」并不相同。在本例里检查`__closure__`会是None，相应字符串保存在`__defaults__`里。
而且，保存默认值并不意味着深复制任意对象。如果默认参数保存的是一个列表，别的代码往同一个列表里加东西，函数以后也能看见。

![图 18：默认参数保留对旧列表的引用：修改列表可见，改绑外部名字不替换旧列表](assets/18-reference-not-deep-copy.png)

配套实验用`['coin']`起步，随后向同一个列表追加`'key'`，函数读到了两项。再把外部bag这个名字改绑到新列表，不会自动替换函数已经保存的旧列表。
什么时候取值、保存的是哪种关系、后面改的是关系还是对象——这是三个要分开问的问题。

## 从语言魔法，走到编译器能处理的材料

闭包听起来抽象，其实可以手动把它拆成一份普通数据加一个普通函数：

```python
def score_code(env, points):
    return points + env["bonus"]

normal_pair = (score_code, {"bonus": 10})
code, env = normal_pair
print(code(env, 7))
```

仍然输出17。

![图 19：将闭包显式表示为代码入口和环境两部分，环境提供bonus](assets/19-explicit-pair.png)

拆出来以后，调用变成拿着 env 这份地址簿去执行 code。这个版本平淡得很有用：它把原来闭包替调用者悄悄交接的那一份数据摊在桌面上。

![图 20：原来的函数调用可以在教学模型中展开为代码入口、环境和普通参数](assets/20-call-with-environment.png)

这种把环境依赖变成明确数据和参数的方向，和编译器里的闭包转换有关。上面这个只是帮助理解的手写模型，不是CPython逐行生成的真实机器代码。真正的编译器还要考虑类型、布局、共享、逃逸和优化。
尤其是可变计数器：如果add和read原本共享count，转换之后也必须共享对应的存储。把环境随手复制成两份独立整数，会悄悄改变程序的含义。

![图 21：转换不能丢掉共享关系：两个入口仍须连接同一个计数状态](assets/21-preserve-sharing.png)

反过来，实现也不必机械地保留每一个从定义处「看得见」的临时对象。只要程序语义允许，环境可以只保存真正需要的绑定；某些环境还可能被优化掉。图上那些整齐的方框是关系模型，不是「每个闭包固定占多少字节」的承诺。

## 留一个能用纸笔推完的小实验

重新创建A，从5开始；再让alias指向A的加一函数。另行调用工厂创建B，也从5开始。
依次调用A加一、alias加一、B加一、A读取，结果应该是什么？

先画箭头，再看答案：6、7、6、7。前两个名字通往同一个计数状态，B来自另一次调用。
你还可以把三个按钮的实验改成「创建一个就立即调用一次」，再和「全部创建完之后才调用」比较。差别不在于函数有没有名字，而在于读取label的时刻。

![图 22：排查闭包时追问三个问题：名字归谁、何时读取、哪些绑定共享](assets/22-three-questions.png)

[完整实验](examples/closure_lab.py)保留了所有这些例子。在这次CPython运行中，2501组整数输入核对了闭包与显式代码—环境模型的一致性；另外用固定随机种子1964，对五个计数器的10000次交错操作，与独立的整数记录逐项比较。它们检查的是本文的例子，不是在证明所有语言的所有闭包实现。

关卡结束时，看看这次真正递进计分器的东西：玩家交了 7，它自己找到了工厂留下的 10。再换成那三个按下才发现都叫 C 的按钮，问题也能沿同样的线去查：名字连到哪，什么时候才读，旁边还有谁连在上面。


图片来源：22幅原创程序关系教学示意；Landin肖像为原站公开提供版本，署名与权利声明见[sources.md](sources.md)。所有图示均不宣称是真实内存地址、编译器截图或游戏界面实测。
