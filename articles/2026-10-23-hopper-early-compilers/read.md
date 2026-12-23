# 电脑还不能直接读懂高级语言时，霍珀怎样减少编程中的手工工作？

## 1. 一页广告把什么摆到了最前面？

1957 年的 FLOW-MATIC 宣传册封面上，“新语言”和“自动编程”比机器照片醒目。那是厂商把卖点换成了写程序的方法。它是实物史料，但不是 1952 年 A-0 的封面。先想想什么活真能交给机器：程序刚写好，换一个任务还要抄一遍，放的位置不一样，地址还得重填。算式没变，出错的机会却多了一次。[馆藏目录](https://www.computerhistory.org/brochures/doc-4372956d57d94/)。

![图1](images/01-original-brochure.png)

图1：1957年 FLOW-MATIC 宣传册封面，Sperry Rand Corporation, Univac Data Processing Division；Computer History Museum 藏，馆藏号 102646140。仅引用封面用于分析其“新语言／自动编程”表述，不表示开放许可，也不是 A-0 的封面。

## 2. 下一回还得用，能不能别再抄？

三份程序想用同一个计算步骤。与其盼三位抄写的人都不错一位数，不如把可靠的版本留成一份部件。下次取出来摆好位置，把几个部件连上。电脑这时不用猜需求，只须按规定取件、放置和接线。CHM 展览把 A-0 放在降低早期编程负担的背景里，而各机器如何编程序仍有差别。

[CHM：Higher Level Languages](https://www.computerhistory.org/revolution/story/117)。

![图2](images/02-copy.png)

图2：三个任务各手抄一次同一段代码，是自造的问题示意；可靠的原稿并不能自动消除抄写错误。

## 3. 先把会重复用的工作留下来

手上只有一个整数。double 乘 2，inc 加 1；main 依次安排它俩，然后结束。因此 3 应变成 7。先把三个例程按名字存在字典里，main 只写 CALL double 和 CALL inc：这句话表达想做什么，没说它们现在住哪儿。下面的 Python 模型是解释工具，不模拟 UNIVAC 的指令、字长或磁带，更不是 A-0 复刻。

![图3](images/03-library.png)

图3：自造库包含三个例程。名字 double、inc、main 以及指令都属这个教学模型，不是 A-0 的实际记号。

## 4. 头一遍只拿尺量代码有多长

从地址 100 起排，每条指令占一格。main 三条住 100 到 102；double 两条住 103、104；inc 住 105、106。把它们的门牌号写进符号表：main=100，double=103，inc=105。

main 排在最前，它叫人时人还没分配到屋。先量出全套布局，再回头填地址，就不必一边摆一边猜未知位置。哪些例程参与要事先列清，这个模型不替你搜索依赖。

![图4](images/04-layout.png)

图4：每条模型指令占一个地址单位，故三个入口为100、103、105。这里的单位不是 UNIVAC 的实际字长或机器格式。

## 5. 同样是数字，一个该搬，一个得留

JMP 2 想去自己例程内从零数的第 2 个偏移，也就是第三条。基址是 20，跳到 22；搬到 100，就要跳到 102。ADD 1 却只是加 1，房子挪到哪儿都不能变成加 101。挨个给指令里的数加基址，会把程序算坏。

模型凭指令种类辨认地址和常量：JMP 用局部位置，ADD 和 MUL 保持常量原样。真正的目标文件可以专门记录哪些字段要修补，这里不模拟其格式。

![图5](images/05-relocation.png)

图5：重定位只处理标为地址的字段。JMP 的局部目标需要加例程基址，ADD 的数值常量不能一起平移。

## 6. 门牌都定了，才轮到填 CALL

打开符号表，把 CALL double 填成 CALL 103，把 CALL inc 填成 CALL 105。库若换了摆法，再做一遍，名字所指的工作不变。找不到某个名字时报错；填 0 会把错误拖到执行时，甚至跳进无关代码。

这是借现代“链接”来称呼模型的职责。IEEE 人物条目谈到早期编译工具与库组织、宏式汇编的联系；上述两遍解法有助理解那类劳动，不能当成 A-0 的内部实录。[IEEE人物条目](https://history.computer.org/hopper.html)。

![图6](images/06-symbols.png)

图6：第二遍把 CALL 的名字解析为入口地址。一次构建中的符号表不是跨所有程序永远固定的地址表。

## 7. 刚接好的程序，此时还没算出 7

这一步送进去的是库、排列次序和基址，出来的是一份地址补好的程序。要让 3 发生变化，还需把这份结果交给虚拟机，让它真的沿地址执行。两个程序用 Python 写，链接器不必先由自己生成；可以先用已有工具写下一代工具。这个实验不负责回答历史第一台机器怎样开始执行。

![图7](images/07-stages.png)

图7：链接阶段只生成地址已确定的模型程序；算出7发生在随后执行阶段。“自动编程”不等于机器自行决定要解决什么问题。

## 8. 从例程出来，该往哪里走？

到 100 读到 CALL 103 时，先把 101 压进返回栈，然后去 103，把 3 乘成 6。在 104 读到 RET，拿出 101，才接得上 main 的第二条。101 又叫了 inc，走前记 102；105 把 6 加成 7，106 拿回 102，那里正好是 HALT。

同一部件可能被不同调用点使用，也可能自己再去叫另一个部件。先走得最远的那一层先回来，所以记门牌的地方用后进先出。图只把这一轮实际的七次取指排开，不替其他程序担保。

![图8](images/08-trace.png)

图8：模型真实执行顺序为100、103、104、101、105、106、102。RET 从返回栈取地址；它不是固定跳回某个全局位置。

## 9. 程序装得起来，不代表它做对了

CALL 写了不存在的名字，或本地 JMP 越过例程末尾，构建时就能拦住。没有返回点却执行 RET，或计数器跑到代码区外，则在运行时发现。合法跳转也能一直绕圈，所以模型用 fuel 截止实验，耗尽时报错；这只说明预算内没停，不是永远不会停的证明。

若 double 被写成乘 3，链接器却没理由反对。地址是对的，指令也合法，需求仍然错了。自动化清掉的是一种错误机会，不是所有错误。

![图9](images/09-failures.png)

图9：四类模型故障分布在构建期和执行期。步数预算只是实验保护，不证明程序可以自动解决停机问题。

## 10. 把输入改成一条算式，工作就不同了

若收到的是 2*x+1，还没现成例程可摆。先要认出 x、两个常量和运算符，弄清楚先乘后加，之后才能用别的表示把含义交下去。LLVM 教程把词法、语法树、IR 和目标文件分开讲。图只是一套读法；不同工具可合并步骤、即时执行或输出另一种目标表示，不一定直接交付物理 CPU 的机器码。[LLVM官方教程](https://llvm.org/docs/tutorial/MyFirstLanguageFrontend/index.html)。

![图10](images/10-compiler.png)

图10：概念管线不是所有现代工具链的固定分层。编译器可能输出汇编、目标码或其他形式，且链接并不等同于语法翻译。

## 11. 与其争名字，不如问手里拿的是什么

如果输入已有的符号指令，要写成机器可识别的表示，接近汇编；手里已有可组合的单元，要填调用关系，就是链接工作。编译强调从一种程序表示变到另一种，装载强调怎样送进可运行的环境。职责不是四道不能跨的墙，同一个历史工具也可能同时干几件。

判断一件工具贡献，不妨把它做前做后各摆一张纸：谁提供材料，谁接起这些部分，最后又由谁判断算式符合要求？

![图11](images/11-roles.png)

图11：四类工具可能共享或合并职责。用今天的分工解释 A-0 的某些工作有帮助，但不能据此直接复原它的全部内部实现。

## 12. 这几件史料，不是同一天留下的

1949 年霍珀加入 Eckert–Mauchly；时间线随后有 1952 年的 A-0 和 1953 年的 A-2。到 1957 年，已有开头那份可以查看的 FLOW-MATIC 宣传册。它们让我们看见一条推进路线，但后来的宣传册不能用来补写 A-0 的源码，而且这条路线里一直有同事参与，也有其他研究工作同时发生。[IEEE人物条目](https://history.computer.org/hopper.html)。

![图12](images/12-timeline.png)

图12：时间锚点来自已读机构史料与1957年宣传册；这不是完整语言史，也没有宣称某一个人独自完成所有阶段。

## 13. 再看封面，那句「自动」就没那么玄了

厂商介绍的是从近似业务处理方式的说明生成程序、再记录到磁带，还声称能减省准备和训练。宣传册能证明厂商这样销售，不能替今天给出实测快了多少。本例也没有做旧机器的性能实验。

有些劳动挪到了别处：库归谁维护，业务规则由谁写，生成结果由谁检查。原先手改地址的活少了，不代表团队连需求都不用商量。[原宣传册](https://d1yx3ys82bpsa0.cloudfront.net/brochures/univac.flowmatic.1957.102646140.pdf)。

![图13](images/13-advertisement.png)

图13：把厂商宣传与机制说明、独立实测分开。宣传册的节省时间说法不因此变成已验证的效率数字。

## 14. 写得像业务，也仍得知道单位

“金额翻倍再加 1”看起来容易读。这个 1 是一元还是一分？若约定每项是整数分，输入 [3,8]，数学整数按 2*x+1 算，得到 [7,17]。缺记录怎样算仍没写。若用固定宽整数，还要规定是否溢出。模型借用 Python 的整数，不能据此讨论 UNIVAC 的精度。这段话不是 FLOW-MATIC 源码；它只是说明好读和说得精确可以同时要求。

![图14](images/14-business.png)

图14：自造业务式例子说明数据与处理规则都要明确。它不是 FLOW-MATIC 的合法源码，也未声称重现其数据描述语言。

## 15. 历史人物不必被讲成孤胆发明家

CHM 叙述霍珀在早期工具与 COBOL 上的参与和推广；IEEE 更具体讲到 FLOW-MATIC 的影响和经由同事参与后续工作的关系。两份说法详略并不一样，都不支持她一个人做完一门语言及其标准和实现。把贡献讲成能看见的工作，比把库、业务表达、实现和委员会全塞进一个称号更有说服力。[CHM](https://www.computerhistory.org/revolution/story/117)；[IEEE](https://history.computer.org/hopper.html)。

![图15](images/15-credit.png)

图15：贡献关系示意，不是完整人员或组织名录。已读资料支持 FLOW-MATIC 对 COBOL 的影响，不支持“霍珀独自发明 COBOL”。

## 16. 把基址改掉，看结果该不该变

先把 100 换成 10000，再把顺序改为 inc、main、double。每回重新连，入口不同，从 main 开始的结果仍该是 7。接着把 inc 的加数改成 5，结果应当变为 11。最后把调用写成 absent，这回根本不该生成程序。

这四次里我最想保留的是头一次：换了门牌，没换意思。能放心把这种区别从人的抄写本挪进工具，才是“自动”二字值得纪念的地方。

![图16](images/16-experiments.png)

图16：前三项区分位置变化与语义变化，最后一项检验缺失符号。答案对应附录里的完整代码，不是历史 A-0 的测试。

## 附录：完整可运行的教学模型

保存为 linker_lab.py，用 Python 3 运行。仅使用标准库；不执行下载来的历史程序。示例是原创的、刻意简化的模型，非通用链接器、安全沙箱、A-0模拟器或历史机器复原。Image由link生成后应视为只读；不接收任意外部构造的可执行映像。代码自测覆盖三例程全部6种布局、4个起始地址和101个输入，另含局部跳转与故障用例。这是有限测试，不是对任意程序的形式化证明。

```python
"""Original teaching VM/linker, NOT a reconstruction of A-0 or UNIVAC."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Image:
    code: tuple
    symbols: dict
    base: int

def link(library, order, base=100):
    if type(base) is not int or base < 0:
        raise ValueError('base must be a nonnegative integer')
    if not order or len(set(order)) != len(order):
        raise ValueError('order must contain unique routine names')
    symbols = {}
    cursor = base
    for name in order:
        if name not in library or not library[name]:
            raise ValueError('missing or empty routine')
        symbols[name] = cursor
        cursor += len(library[name])
    code = []
    for name in order:
        routine = library[name]
        for ins in routine:
            if not isinstance(ins, tuple) or not ins:
                raise ValueError('bad instruction')
            op = ins[0]
            if op in ('RET', 'HALT') and len(ins) == 1:
                code.append(ins)
            elif op in ('ADD', 'MUL') and len(ins) == 2 and type(ins[1]) is int:
                code.append(ins)
            elif op == 'JMP' and len(ins) == 2 and type(ins[1]) is int and 0 <= ins[1] < len(routine):
                code.append(('JMP', symbols[name] + ins[1]))
            elif op == 'CALL' and len(ins) == 2 and isinstance(ins[1], str) and ins[1] in symbols:
                code.append(('CALL', symbols[ins[1]]))
            else:
                raise ValueError('invalid operation or unresolved target')
    return Image(tuple(code), symbols, base)

def run(image, entry='main', value=3, fuel=1000):
    if entry not in image.symbols or type(fuel) is not int or fuel <= 0:
        raise ValueError('invalid entry or fuel')
    pc = image.symbols[entry]
    stack, trace = [], []
    for _ in range(fuel):
        i = pc - image.base
        if not 0 <= i < len(image.code):
            raise RuntimeError('PC outside image')
        ins = image.code[i]
        trace.append((pc, ins, value, tuple(stack)))
        op = ins[0]
        if op == 'HALT':
            return value, trace
        if op == 'RET':
            if not stack:
                raise RuntimeError('return stack empty')
            pc = stack.pop()
        elif op == 'CALL':
            stack.append(pc + 1)
            pc = ins[1]
        elif op == 'JMP':
            pc = ins[1]
        elif op in ('ADD', 'MUL'):
            value = value + ins[1] if op == 'ADD' else value * ins[1]
            pc += 1
        else:
            raise RuntimeError('unknown VM instruction')
    raise RuntimeError('step budget exhausted')

LIBRARY = {
    'main': (('CALL', 'double'), ('CALL', 'inc'), ('HALT',)),
    'double': (('MUL', 2), ('RET',)),
    'inc': (('ADD', 1), ('RET',)),
}

if __name__ == '__main__':
    import itertools, json
    count = 0
    for order in itertools.permutations(LIBRARY):
        for base in (0, 20, 100, 10000):
            img = link(LIBRARY, order, base)
            for x in range(-50, 51):
                assert run(img, value=x)[0] == 2*x+1
                count += 1
    lib = {'main': (('CALL','skip'),('HALT',)),
           'skip': (('JMP',2),('ADD',999),('ADD',1),('RET',))}
    for order in itertools.permutations(lib):
        for base in (0, 100):
            assert run(link(lib, order, base), value=3)[0] == 4
            count += 1
    bad = [({'main':(('CALL','missing'),)}, ['main']),
           ({'main':(('JMP',-1),)}, ['main']),
           ({'main':(('JMP',1),)}, ['main']),
           ({'main':()}, ['main']),
           (LIBRARY, ['main','main']),
           ({'main':(('ADD',True),)}, ['main'])]
    for lib, order in bad:
        try: link(lib, order)
        except ValueError: count += 1
        else: raise AssertionError('bad input accepted')
    for lib in ({'main':(('RET',),)}, {'main':(('JMP',0),)}):
        try: run(link(lib,['main']),fuel=10)
        except RuntimeError: count += 1
        else: raise AssertionError('runtime failure missed')
    img=link(LIBRARY,['main','double','inc'])
    out,trace=run(img)
    print(json.dumps({'checks':count,'value':out,'symbols':img.symbols,'trace':trace},ensure_ascii=False,indent=2))
```



## 图片、来源与使用边界

图1是原宣传册封面的有限引用，专用于识别并评论该材料如何呈现“自动编程”；未转载其余7个扫描页面。原作品版权归 Sperry Rand Corporation, Univac Data Processing Division，数字馆藏由 Computer History Museum 提供。原图保留内容与署名，不作开放许可、官方背书或通用商业使用授权声明。CHM条款要求商业用途及超出合理使用的用途取得书面许可；若把本稿用于商业推广、扩展转载原图或脱离评论语境，需另行确认相应许可，不能沿用本稿引用说明。

图2—16为原创程序绘制教学示意，并非历史截图。正文与示意由AI辅助起草和代码制作，历史来源与原创模型明确分开。依据的只有实际读到的机构条目、1957年宣传册及LLVM教程总览；未完整读到 A-0 原程序、1952年论文或霍珀原始口述，故不声称还原其实现。原图与代码的有限检查不等于真实平台预览或历史硬件验证。主要资料：[CHM馆藏目录](https://www.computerhistory.org/brochures/doc-4372956d57d94/)、[原宣传册](https://d1yx3ys82bpsa0.cloudfront.net/brochures/univac.flowmatic.1957.102646140.pdf)、[CHM展览](https://www.computerhistory.org/revolution/story/117)、[IEEE人物条目](https://history.computer.org/hopper.html)、[LLVM官方教程总览](https://llvm.org/docs/tutorial/MyFirstLanguageFrontend/index.html)、[CHM使用条款](https://computerhistory.org/terms/)。

---



## 短篇导读｜换了门牌，算式用不用换？

同一段代码要用三遍，最容易抄错的也许是地址。格蕾丝·霍珀的探索可以从这项可以交给工具的工作讲起。1957 年 FLOW-MATIC 广告的大字说“自动编程”；正文借一套小模型，让这句话碰到可以实算的问题。

输入 3，先乘 2，再加 1。例程搬地方，要重填 JMP 和 CALL，却不能把“加 1”的 1 一并加上基址。改摆放顺序也能算回 7；改加数才是在改需求。运行时返回栈记住每次从哪里离开，缺名字则应在构建时就被发现。

广告不是 A-0 文件，也不是效率实测；教学模型不复刻历史机器。霍珀与同事推动的早期编程工具和 FLOW-MATIC 影响了后来的 COBOL，不能据此把语言和标准归给一个人。原封面随史料分析有限引用，不开放另用；其他解释图由原创程序绘制并使用 AI 辅助，细节见长文。

---

[来源、AI 辅助与许可范围](sources.md)
