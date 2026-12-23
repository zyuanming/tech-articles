# 把三台机器的单词计数合在一起：MapReduce 的分组与汇总

三份短文里共有五个 cat。把每份短文分给一台电脑，第一台见了两个，第二台见了一个，第三台又见了两个。三台都说「做完了」时，你手里还没有那个 5：三个数字待在三个地方。接下来还可能有人掉线，重来一遍。那两个迟到的猫，又该从哪一份结果里领回来？

![词频基准：cat五次，dog三次，bird与fish各两次，每个色块表示一次出现](assets/02-baseline.png)

先记下基准：cat 五次、dog 三次、bird 和 fish 各两次。这四个数不是并行计算应该创造的新答案；它们是接下来打乱顺序、重跑任务，也得原样交回来的东西。MapReduce 的主意，是给每份贡献写上汇合的名字，再让程序循着这个名字，把同类结果送到一起。

![计算机历史博物馆展示的Google早期服务器机架，多层板卡和密集网络线缆](assets/google-rack-original.jpg)

照片是计算机历史博物馆展出的早期 Google 服务器机架，Photographing Travis 摄于 2012 年 8 月 12 日，原图未改。[照片来源与署名](https://commons.wikimedia.org/wiki/File:Google%27s_First_Server_Rack.jpg) · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) · [馆藏记录（标为 1999 年）](https://www.computerhistory.org/revolution/the-web/20/391/2074)。它不是 2004 年论文的实验集群，但板卡之间那一束线很值得看：电脑连在一起，并没有突然共用同一块内存。交结果要搬东西，没人回信时，还得分辨对方是真的坏了，还是只比预计慢。

Jeffrey Dean 与 Sanjay Ghemawat 的 [2004 年 OSDI 论文](https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/) 把经常重复的工作抽出来：你写一条记录该产生什么、同组记录该怎么合并，运行系统安排任务位置、搬数据、处理失败。下面这十二个词只是把分工放在桌面上看，不是 Google 的性能实验。

## 给每张小票写上它要去的地方

![三份输入A、B、C，各有四个用空格分开的英文词](assets/01-corpus.png)

A 是 `cat dog cat bird`；B 是 `dog cat fish dog`；C 是 `cat bird fish cat`。只按空格切词，全是小写，没有标点；重复也要逐次算。这条规则在所有电脑上一样。中文分词、大小写处理都是另行约好的输入定义，增加机器解决不了。

![输入A经过map，依次产生cat1、dog1、cat1、bird1四个键值对](assets/03-map-one.png)

处理 A 时，逐个写 `(cat,1)`、`(dog,1)`、`(cat,1)`、`(bird,1)`。这一步叫 map。它拿到的输入可以用文档名 A 为键，输出却把键换成了词。一条输入产生四张票；它还没问其他电脑看到了几个 cat。

![三行中间结果保留A、B、C来源；每行有四个键值对](assets/04-mapped-all.png)

三份任务一共写了十二张。把三叠文件丢在同一个目录，cat 也不会自己归到一起。得先商量：所有 cat 去 R0，所有 dog 去 R1，bird 与 fish 都去 R2。每个 map 都用同一张表，这一步是分区。相同的键一定同路，不同的键也可以先搭同一辆车。

![路由表：cat到R0，dog到R1，bird与fish都到R2](assets/05-route.png)

表格方便手算。另一种路由是用一致的哈希规则，再对分区总数取余；假设得到编号 14，分到三个区时余数为 2，就去 2 号。这里没说哪个词恰巧哈希成 14。哈希也不会让所有路一样忙：五张 cat 仍然会一起走同一条路。

## 同一辆车下来，不代表算同一个答案

![三个map结果中的cat贡献沿不同路线汇入R0，得到五个1](assets/06-shuffle-cat.png)

追着 cat 看一次：A 两张、B 一张、C 两张，跨过三份原来按文档划开的输入，一起被 R0 取走。这个为了同键汇合而重新搬运的步骤叫 shuffle。「洗牌」听起来像乱打散，实际上目的地规定得很清楚。按[原论文第 3.1 节](https://storage.googleapis.com/gweb-research2023-media/pubtools/4449.pdf#page=4)，map 把中间结果分区写入本机磁盘；reduce 知道位置，再读各处属于自己的那部分。

![R2收到交错的bird和fish记录，按键整理成bird两个1、fish两个1](assets/07-group-within-partition.png)

R2 收到 bird、fish、bird、fish。它得先把两份 bird 放一起、两份 fish 放一起，而不是把四个 1 一口气加成 4。这是归组，分区只是提前决定谁负责。排序让同键挨着，数据大时可以用磁盘分批排和合并。搬运与归组也可重叠，[Hadoop 的 Shuffle 与 Sort 说明](https://hadoop.apache.org/docs/stable/hadoop-mapreduce-client/hadoop-mapreduce-client-core/MapReduceTutorial.html#Reducer) 有一个实际例子。

![cat的五份贡献按来源分成A两个、B一个、C两个，再合计为5](assets/08-reduce-cat.png)

直到这时，reduce 的加法才拿到足够的材料。R0 给同一组 cat 的五个 1 求和，交回 5。reduce 可以做别的归约或汇总；「归到一个键」不是「任取一堆数」，也不必每个任务最后只留一个数字。

![R0输出cat5，R1输出dog3，R2输出bird2和fish2](assets/09-output-files.png)

三个输出文件分别写 cat 5、dog 3、bird 2 与 fish 2。最后一个文件有两行，合计计数仍是十二。下一项作业可以直接收这三份；按 R0、R1、R2 拼起来也不是全局字典序。

## 派活的人没必要背着十二张票跑

![调度者通过虚线向map和reduce工作程序传递任务与位置，数据通过实线在工作程序间移动](assets/10-control-data.png)

2004 年的实现把调度进度和中间文件位置交给 master，worker 才去处理任务与搬数据。虚线是发工作和位置消息，实线是结果真在机器间走。调度者不用过手那十二张票。图中一份短文对应一个 map；真正的任务可以是符合读取规则的一批记录，不是任意截断一条记录。

![两台机器沿时间方向各自先后处理三个任务，任务数多于机器数](assets/11-task-machine.png)

两台 worker 也能依次领六项任务。空出来的先领下一份，掉线的可以改派。图是解释任务数与机器数并不相等，本文程序没真的启动六项集群任务。

![一台机器已有输入副本，将map安排在这台机器上，可以先本地读取，再发送必要的中间结果](assets/20-data-locality.png)

原始输入若就在某台机的磁盘上，尽量让 map 上那台，至少少搬一次输入。之后要按词重新分开，照样可能走网络。只有十二个词时，一台机器直接数更踏实；拆得太碎还要不断派工与追踪。

## A 说算完了，文件却拿不到

![A的原输入仍有可用副本，旧机器的中间文件无法读取后，由新机器重新执行A](assets/12-worker-failure.png)

A 的 map 把四张票写到本机后失联。R0 知道「A 算完了」，但拿不到其中两个 cat。只要 A 的原输入还有可读副本，就可以在别处重跑，尚未取到旧结果的 reduce 改去新位置。在[原论文第 3.3 节](https://storage.googleapis.com/gweb-research2023-media/pubtools/4449.pdf#page=4) 的存储设计里，已完成的 reduce 文件写入全局文件系统，不因那个 worker 失联便重做。master 若失败，当时的实现中止作业，由客户端决定是否重试。这些边界不能从 MapReduce 这个名字就推到任何实现上。

![A的两个执行尝试各自产生同样结果，全部合并得到cat7 dog4 bird3 fish2；只采用一份则保留正确答案](assets/13-duplicate-attempt.png)

假如故障前后的 A 两份都加进去：cat 变 7、dog 变 4、bird 变 3，fish 还是 2，总和到了十六。词没多，票重复记了。重试时得分清「负责 A 的任务」与「代它出工的 A.0、A.1 两次尝试」。原论文的做法是让尝试结果先各自保存；master 已登记一个完成的 map，就不再把重复完成消息当成另一份贡献；原位置失效才登记替代结果。

![执行尝试先写临时文件，再让完整结果出现在最终位置；外部邮件和扣款不在这个文件提交保证内](assets/14-commit-boundary.png)

reduce 的尝试可以先写 `R0.1.tmp`，写全再原子换到正式名字 `R0.out`。哪次尝试最终占据这个位置是一回事，读者看不到半份输出是另一回事。同一输入做出同样的逻辑结果，才适合把这些尝试当作同一份工作。[原论文的失败语义](https://storage.googleapis.com/gweb-research2023-media/pubtools/4449.pdf#page=5) 也带着确定性前提。可若读到一个词就真发一封邮件，重来一次邮件也发两遍：文件最后只留一份，不能让发生过的外部操作只发生一次。

![教学时间线：原尝试从0到8秒，备用尝试从3到5秒，5秒采用先完成的结果](assets/15-straggler.png)

还可能 A 没坏，只是估计第 8 秒才结束。第 3 秒启动一个需要 2 秒的备用尝试，教学时间线里第 5 秒就有结果。论文用备用执行缩短某些慢任务拖长的尾部，但它也要额外的机时和 I/O。这里的秒数只为示意，不是集群跑分。

## 给 A 多写一百个 cat，再派一台机器试试

![同一刻度下，原始分区条数5、3、4与追加cat后的105、3、4形成强烈差异](assets/16-hot-key.png)

让 A 的末尾多一百个 cat，各分区的记录数从 5／3／4 变成 105／3／4。R0 不是抽中了特别慢的机器；它就是分到了特别繁忙的键。这叫热点键，造成数据倾斜。只复制一份 R0 干同样的活，另一人也得处理那 105 张，空闲机器多并没有把同一份答案切开。

![三个map分别把同键记录合并成小计：A三个键、B三个键、C三个键，共九对](assets/17-combiner.png)

对词频有更便宜的办法：让 A 先把 102 个 cat 装在一张 `(cat,102)` 里，B 和 C 仍交 `(cat,1)` 与 `(cat,2)`。这叫 combiner，提前做一次局部小计。原十二词的记录数 12→9，值的总和没变；cat 可以写成 2＋1＋2，还是 5。要是要保留每个 cat 在文中的位置，就不能只运一个数。正确性不能靠「每处保证小计一次」，不小计或再分几层小计都得对。

![平均值反例：A只有4，B有五个1，平均值的平均2.5错误；保留总和与条数后得到1.5](assets/18-mean-counterexample.png)

平均值恰恰能暴露这种侥幸。把只有一个数 4 的组、五个数都是 1 的组，各自平均后再平均，得到 2.5。可六个原数平均是 9／6＝1.5。两组重量不一样，先算平均时丢了条数。把总和和条数分别合并，最后才做除法，才恢复得回来。

## 给那五个 cat 对个账

```python
def map_record(document, text):
    return [(word, 1) for word in text.split()]


def reduce_group(word, values):
    return word, sum(values)
```

这段直接数贡献和求和；两句代码没替中间省掉分区、搬运、归组的责任。[完整教学程序](examples/wordcount.py) 读[三份输入](examples/corpus.json)，用单进程展示各阶段、重复尝试、热点与局部合并，不是实际集群。

![本地程序结果卡：输入12词、正确计数、12到9对、热点分区105、3、4、415个测试情景通过](assets/19-program-result.png)

[结果数据](examples/results.json) 和[逐行输出](examples/output.txt) 生成了这张卡。到附属的 examples 目录运行：

```sh
python3 wordcount.py
```

原程序验证了 415 个情景，含输入顺序调整、局部合并开关、固定随机种子的 200 份小语料、两种重试先后和空输入。重新制图才需要 Pillow 和字体，见[复现指南](README.md)。

不运行也可以沿纸上的三条线查清楚：五个 cat 是否都到了 R0；去了同一处的 bird、fish 有没有分开；A 重跑那四张票是否只登记一次。最有用的也正是这三问：数据去了哪，谁说的是同一件事，出了故障之后哪一份才算数。不同作业慢在不同位置，不能只看这个小例就说 shuffle 总是最慢；不过如果中间这三笔答不清楚，加再多机器，也不该相信最后那个 5。

历史参阅 [MapReduce: Simplified Data Processing on Large Clusters](https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/)（Jeffrey Dean、Sanjay Ghemawat，OSDI 2004），[官方 PDF](https://storage.googleapis.com/gweb-research2023-media/pubtools/4449.pdf)，论文图版未转载。逐图权属、证据范围与制作声明见[来源说明](sources.md)。正文、原创教学图及封面由 zyuanming 发布，使用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)；原创代码 MIT；机架照片保留 CC BY 2.0。
