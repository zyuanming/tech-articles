# 两个人都能读到有人值班，MVCC 为什么仍可能让值班名单变空？

A 申请离岗，页面说可以。B 也申请离岗，页面还是说可以。两人各自认真查过值班名单，都数出了两个人。等窗口关掉，名单上却一个人也没有。问题不一定出在读到一半就跳了页。恰恰相反，他们可能各自拿到了一份完整、从头到尾都说得通的快照。

先别急着抓这个故障。还是 A 和 B，先看一场正常交班：A 原来在岗，B 来接班。下文按 [A,B] 的顺序记两行，1 表示在岗、0 表示离岗。同一份表可以让早些时候的读者看到 A 在岗，也可以让稍晚的读者看到 B 在岗。

![旧快照读到 A 在岗、B 离岗；新快照读到 A 离岗、B 在岗，两份视图都来自同一份版本历史](images/01-two-worlds.png)

这不是每个人都拿走了一份数据库。数据库暂时保留同一行的不同版本，让一个读者依同一套规则选取它该看到的那些。这个办法叫 MVCC，多版本并发控制。以下具体规则对照 [PostgreSQL 18 的事务隔离文档](https://www.postgresql.org/docs/18/transaction-iso.html)，不拿同名隔离级别去猜其他数据库的行为。图片都是教学示意，例子里的值班人数不是实测数据。

## 换班有两步，值班页不该只拿到一步

A 离岗和 B 上岗是两条更新。如果它们属于一次交班，就要进同一笔事务：

```sql
BEGIN;
UPDATE duty SET on_duty = false WHERE name = 'A';
UPDATE duty SET on_duty = true  WHERE name = 'B';
COMMIT;
```

如果停在第一条 UPDATE 后，这笔事务自己还没把 B 改成在岗，内部确实暂时是 [0,0]。这个状态不该被发布给其他读者。COMMIT 是把一整笔交班提交；中止就不能把它的一半留下当正式结果。若应用非要分开提交两条更新，那个 [0,0] 就真的进了历史。数据库不会猜下一笔是来补救的。上面的 SQL 是说明，不是实测日志。

![一次交班的三步：提交前为 1、0，事务内部中间态为 0、0，提交后为 0、1](images/02-atomic-handoff.png)

由此有两条线。第一条划给写者：两条更新提交时一起生效。第二条划给读者：查到第二行，不要突然把可见的世界换掉。前者说的是原子性，后者说的是隔离。读者可以只查一行，只统计人数；「完整」不是非得返回全库，而是不能把不属于同一视角的半笔结果拼进来。

如果有人写的时候整表锁住、所有读者排队，办法虽直观，读得久和改得勤就会互相挡路。另一头是每查几行就拷贝全库，同样不值。实际在 PostgreSQL 里，A 的旧版本可以暂时留下，更新再生成一个新版本，B 也是如此。改过的行才有新旧之分；并不需要给每个读者多存一整张表。

![两条逻辑记录分别有旧、新版本；旧版本由 T10 创建并被 T20 替代，新版本由 T20 创建](images/03-row-versions.png)

图里 T10 建立旧名单，T20 交班。它们是这两笔事务的教学编号。交班前的旧读者可以继续从两条行的旧版本读出 [1,0]；新读者则有机会读到 [0,1]。这就是 [PostgreSQL 对 MVCC 的介绍](https://www.postgresql.org/docs/18/mvcc-intro.html)所说的普通读写通常不必彼此挡路。用 FOR UPDATE 来锁行，或是同时更新同一行、改表结构，则另有冲突。留下旧版本不是把锁删光了。

## 两次取值，总得认同一张名单

光保留版本还不能解决问题。假如查 A 时拿现在最新的行，走到 B 时又拿那一刻最新的行，刚好 T20 在中间提交，那还是会拼错。数据库给读者的快照，可以想成同一张准入名单：T10 的提交算不算？T20 的提交算不算？拿同一套答案去查 A 和 B。

![A、B 的版本沿时间排列；旧快照选择提交边界左侧两项，新快照选择右侧两项](images/04-one-cut.png)

该拿 A 的哪个版本？先问创建它的人对你可见吗，再问替换它的人对你可见吗。旧 A 由 T10 创建，由 T20 替换。快照纳入 T10、排除 T20，旧 A=1 还是有效的；快照也纳入 T20，旧的就已经被替换，读新版 A=0。可见性不是从版本号中取最大值。

[系统列文档](https://www.postgresql.org/docs/18/ddl-system-columns.html)里的 xmin 对应行版本创建者的事务身份，xmax 与删除或替换行版本的事务有关。看见 xmax 非零不能直接宣布这行消失了，相关事务可能还没提交或者回滚，真实可见性检查还有状态和内部标志，图只给出最基本的两道问题。

编号也不是拿来切一刀就够用。设 T40 先开始却做得慢，T41 后开始却先提交。读者 S 正好在 T41 提交后、T40 提交前取得快照，这张名单收了 41，却没收 40。

![T40 先开始晚提交，T41 后开始先提交；快照 S 位于两次提交之间，纳入 T41 而排除 T40](images/05-active-transactions.png)

如果 S 还有效，T40 后来提交也不能再登上这张旧名单。否则查了两行，它就会悄悄变成另一张。快照既要有边界，也要能排除建立快照时仍在运行的事务；[事务 ID 与快照信息接口](https://www.postgresql.org/docs/18/functions-info.html#FUNCTIONS-INFO-SNAPSHOT)可以观察到这类信息。这里只画普通版本，自己的写入、子事务、编号回卷不能套这条简化公式；其他 MVCC 系统也可以用提交时间戳或撤销记录来组织版本。

## 是一条查询看一次，还是一整份报告看一次？

设你打开事务，查了一次值班表，等交班提交再查一遍。PostgreSQL 默认的读已提交（Read Committed）会给每条普通 SELECT 一张新快照，第一次 [1,0]，第二次 [0,1]。查询自己执行到一半时不会更新名单；只是下一条查询可以刷新。

可重复读（Repeatable Read）则从第一条非事务控制语句开始建立快照。光敲一个 BEGIN 还不算。第一次看见 [1,0]，第二次依旧是 [1,0]，先前外部已经提交的世界不会因你又按了一次查询就改变。第一段和第二段报告需要拼在一起时，这正是想要的；只要当前值班名单时，下一次刷新早点看到新班才方便。

![读已提交第二次查询改用新快照，得到 0、1；可重复读第二次仍用旧快照，得到 1、0](images/06-isolation-levels.png)

把教科书的词对回这张表，也就不绕了：把别人还没交好的那半笔读出来，是脏读；两条 SELECT 发现 A 前后不一样，是不可重复读；按「在岗」查一遍之后，另一笔已提交的变化让入选名单变了，是幻读。PostgreSQL 的可重复读也阻止这个例子中的幻读，比 SQL 标准对同名级别的最低要求更强。这里说的是普通 SELECT；读已提交下的 UPDATE 等到别人改完同一行，会有自己的重新检查规则。

现在让两个人都在岗，回到开头的离岗申请。A 开可重复读事务，数出人数 2，然后改自己的状态。再查一次，A 会如实读到自己已经离岗，B 还在。固定快照并没有藏起 **自己前面语句做过的修改**，它稳住的是外部并发写者的视角。所以它不是无条件保证两次查询的每个结果都一样。

![固定的外部快照为 A、B 都在岗，叠加事务自己把 A 改为离岗的写入后，自己的查询读到 A=0、B=1](images/07-own-writes.png)

如果 U、V 同时去改 A 的那行，V 可能得等 U。按图里的前提，V 已经建立快照，随后 U 提交了实际更新，V 在可重复读中不能据旧快照继续更新这行，可能以序列化失败收场。读已提交则可在等待结束后检查更新后的目标版本，并重新判断 WHERE 条件，[官方隔离级别文档](https://www.postgresql.org/docs/18/transaction-iso.html#XACT-READ-COMMITTED)有更精确的分支。无论哪种，行版本不会把同一行的写写冲突变没。

![两个事务都更新 A 时，V 等待 U；在本例的可重复读条件下，U 提交后 V 因并发更新被回滚](images/08-same-row-conflict.png)

但开头偏偏不是同抢一行。A 改的是 A，B 改的是 B。他们不用撞见对方，才会出问题。

## 两个人都数对了，却不能都走

请假程序是这样写的：

```text
开始事务
读取当前在岗人数
如果人数大于 1：
    把自己的 on_duty 改为 false
提交事务
```

两人都用可重复读，都在对方提交前查人数，看到 [1,1]。A 查到 2，改 A；B 也查到 2，改 B。两条 UPDATE 针对不同的键，不存在上一张图的直接写写冲突。在这个没有额外锁或触发器的例子里，两笔可以都提交，最终成为 [0,0]。

![两个事务都先读到人数 2，各自更新自己的行，并都提交；最终状态为 A=0、B=0](images/09-write-skew.png)

这叫写偏差（write skew）。没有人读到对方没提交的数据，也没有丢掉任何一笔写入。正是因为两笔写入都留下来了，才把规则改坏。再查一次也没救：A 查到自己 0、仍旧看见 B=1；B 查到自己 0、仍旧看见 A=1。两人自己都留了一人，提交后的第三个读者却只看到两个 0。

![A 的事务视图为 0、1，B 的事务视图为 1、0，而两者提交后的新快照为 0、0](images/10-three-views.png)

要证明这不是业务可以接受的另一种结果，把两笔决定按顺序重新做一遍。A 先，数到 2，走了；B 再查只剩 1，就得留下，结果 [0,1]。反过来是 [1,0]。找不出任何顺序解释 [0,0]。

![两种串行执行顺序分别得到 0、1 和 1、0，没有一种会得到 0、0](images/11-serial-orders.png)

这就是可串行化（Serializable）要守住的边界：不是强迫数据库实际把事务挨个跑，而是成功提交的结果及相应读写关系得有一种串行解释。它也不会自动替你写条件；如果程序本来就是「无条件走人」，按顺序当然也能得到无人值班。参与这个约束的入口都要遵守相容的保护办法，留一个入口能跳过检查，还是守不住。

## 看看谁读到的事实，需要谁排到后面

A 的理由是「我看到 B 在」。若 B 的离岗在串行解释中先发生，A 就不会读到 B 在岗。因此要保住 A 读到的旧结果，A 必须排在 B 前面。反向同理，B 要排在 A 前面。两张都要排在对方前面的票，根本放不到同一个队伍里。这两条是读写反依赖，不是锁的等待关系，也不是消息传递。

![两个事务之间形成读写反依赖环：A 读取旧 B 要求 A 在 B 前，B 读取旧 A 又要求 B 在 A 前](images/12-dependency-cycle.png)

PostgreSQL 的 Serializable 在快照基础上跟踪危险的依赖结构，这叫 SSI。它得关心读了哪些条件，不只关心那时存在的行：当时查到「没人」的范围，别人插一行也可能改变判断。用来跟踪这些读的谓词锁不把写者挡在外面，不等于普通写锁消失。系统可以保守中止，也不用真的每回先画出一张示意图那样的全量依赖图。

两边都用 Serializable、按原节奏读到 2 又各改各的，数据库不能放任这两笔离岗照此双双成功。图里选 A 成功、B 失败，实际哪边先报错、在更新还是提交时报错，不能当成固定脚本。SQLSTATE 40001 的处理重点不是把 UPDATE 重发一次，而是结束旧事务、新开一笔、重新查询人数、重新决定要不要更新。[官方重试说明](https://www.postgresql.org/docs/18/mvcc-serialization-failure-handling.html)要求把形成 SQL 和待写值的判断一起重做。

![A 的请假提交成功，B 因 SQLSTATE 40001 失败；B 重启事务后看见只剩自己，于是保持在岗](images/13-serializable-retry.png)

B 重来以后看到只有自己，原先那个「可以走」的决定不再成立；这是重试要达到的效果，不是费劲把失败的一笔硬写进去。应用还应避免无限忙重试。已经发出的通知不能跟着回滚，通常可以把待发送事项和业务变更一起记下，提交后再发送并做去重。数据库没法替你收回别人已经看到的短信。

## 想让两个离岗请求相遇，可以让它们先拿同一把钥匙

不换隔离级别也可以把冲突做成可见的。只锁自己的行不够，两人没有见面的地方。给值班组设一条独立的守卫行，任何会减少人数的入口都要先锁这同一行，再数人，再决定。这里用 Read Committed，计数要在拿到锁后**另开一条 SQL 语句**。不能因为等过锁，就假定可重复读的旧快照会自动换新。

![A 先锁同一条值班组记录，B 等待；A 完成并提交后，B 拿到锁，再用新语句快照读人数 1](images/14-shared-guard.png)

```sql
BEGIN ISOLATION LEVEL READ COMMITTED;

-- duty_group 中事先存在 id=1 这一行。
SELECT id FROM duty_group WHERE id = 1 FOR UPDATE;

-- 这是拿到锁之后才开始的另一条语句。
SELECT count(*) FROM duty WHERE on_duty;

-- 应用检查上面的结果；只有大于 1 才继续：
UPDATE duty SET on_duty = false WHERE name = 'A';

COMMIT;
```

这里没有运行这段守卫 SQL。表预先有 id=1 的行；例子只有一个组，实际计数和改动要限定于加锁的组，应用根据条件决定是否执行 UPDATE。A 持锁期间 B 等着；A 提交后 B 拿到锁，再用新语句快照计数，才能看见 A 已经离岗。锁要在检查前取得，持有到提交，删除入口、后台脚本、其他服务也得遵守。多把锁用不同顺序，还可能死锁，参见[PostgreSQL 的显式锁文档](https://www.postgresql.org/docs/18/explicit-locking.html)。把「至少一行」写进单行 CHECK 也不是出路，[约束文档](https://www.postgresql.org/docs/18/ddl-constraints.html#DDL-CONSTRAINTS-CHECK-CONSTRAINTS)不建议用这种方式跨行约束。

## 把请假的两个人放到两个窗口里

以下是根据 PostgreSQL 18 规则安排的练习步骤，不是实际数据库日志。请用独立练习库。先建只有两个主键的表：

```sql
CREATE TABLE mvcc_duty_demo (
    name text PRIMARY KEY,
    on_duty boolean NOT NULL
);

INSERT INTO mvcc_duty_demo VALUES
    ('A', true),
    ('B', true);
```

窗口 A 和 B 轮流执行。先在 A 查：

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT count(*) FROM mvcc_duty_demo WHERE on_duty;
```

先别让 A 提交，去 B 查：

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT count(*) FROM mvcc_duty_demo WHERE on_duty;
```

两边都数出 2，于是选择走程序允许离岗的分支。在 A 更新：

```sql
UPDATE mvcc_duty_demo SET on_duty = false WHERE name = 'A';
```

转去 B 更新：

```sql
UPDATE mvcc_duty_demo SET on_duty = false WHERE name = 'B';
```

A 先、B 再各提交：

```sql
COMMIT;
```

新事务检查名单：

```sql
SELECT name, on_duty FROM mvcc_duty_demo ORDER BY name;
SELECT count(*) FROM mvcc_duty_demo WHERE on_duty;
```

按本例预期会读到两个 false、人数 0；这是推演，没有拿实际 SQL 执行来冒充另一份证据。要跟 Serializable 比较，先在独立事务中把两行复原并提交，再把两边 BEGIN 的级别改掉，按同样顺序交错。不用赌哪边报错；失败的一边开新事务再数，才能知道有人已经走了。

不装数据库，也可以把「谁先数到 1」这个问题跑一遍。[snapshot_model.py](snapshot_model.py)去掉锁和行存储，只记已提交状态、每人读取时的副本、尚未提交的变更。为了模型一眼能看懂，复制两个整数；这不代表真正数据库复制表。

```python
def run(events):
    committed = {'A': 1, 'B': 1}
    snapshots, pending = {}, {'A': {}, 'B': {}}
    for event in events:
        who, step = event.split('.')
        if step == 'read':
            snapshots[who] = committed.copy()
        elif step == 'write':
            if sum(snapshots[who].values()) > 1:
                pending[who][who] = 0
        elif step == 'commit':
            committed.update(pending[who])
    return committed
```

每人都要按 read、write、commit 的顺序走，六个位置选三个给 A，只有 20 种排法，逐一跑即可：

```text
A then B: {'A': 0, 'B': 1}
B then A: {'A': 1, 'B': 0}
Order-preserving schedules: 20
Schedules ending with zero on duty: 18
```

其中只有 A 三步先做完、B 才读，或 B 完全先做完、A 才读，这两种能让第二个人看到已少了一人。其余 18 种的结果都是 0。这不是线上出错概率 90%，我们没有给不同交错发生的机会设分布；同样也没模拟 PostgreSQL 的锁、SSI、真实事务编号或故障恢复。这份输出回答的只是：你不需要特意撞上某一微秒，才能构造反例。

## 最后，别让旧名单一直留在窗口里

A 的状态更新多次后，一页页旧版本会多起来。新读者往往不需要它们，但还在用老快照做导出的人可能需要。图中的 v0 还不能随便回收，v1 也不保证会马上单独删掉。写者不用一直等读者，却要付这一笔留底的钱。

![A 的三个行版本沿更新方向排列，旧快照仍指向 v0，新快照指向 v2；回收必须等待可见性条件满足](images/15-old-version-lifetime.png)

[官方说明](https://www.postgresql.org/docs/18/routine-vacuuming.html#VACUUM-FOR-SPACE-RECOVERY)里的 VACUUM 把没人再可能需要的版本所占空间处理成可重用，普通 VACUUM 通常不会直接把表文件大幅缩小；VACUUM FULL 是涉及更多锁和空间的重写，不能当作随手清缓存。长事务也不仅占一个连接，它的快照可能阻挡部分旧版本回收。导出脚本查了一批数据，就开着事务等人吃午饭再回来，对数据库来说，这笔读还没完。

快照也不是备份，想找昨天删掉的记录，要另外有备份、日志归档或历史方案。它不会把第三方 API、本地变量一并冻结；PostgreSQL 序列、TRUNCATE 和某些表重写另有规则，要查[相关限制](https://www.postgresql.org/docs/18/mvcc-caveats.html)。回来看 16 张小图最终汇成的四个问题：这个版本能看见吗？下一条查询会不会换视角？这些决定能一起成立吗？读完以后，历史何时不必再留？只说数据库用了 MVCC，四个问题还答不到一半。

![一次并发请求需要依次考虑版本选择、快照生命周期、写入组合与旧版本回收四个问题](images/16-four-questions.png)

也可以把几个条件掰一下：改成读已提交，两人仍能先同时查到 2；最后再数一次，在固定快照里还可能各数到 1。试给 Python 模型加个共同守卫，再枚举一次，只有上一笔放手以后另一笔才能读，看还有没有 0。你改的是两人决定相遇的位置，不是把这个小模型变成真实的 PostgreSQL SSI。

我更愿意在看到「两个人都按流程做了」时先画两条时间线，而不是先把缓存清了、把查询多跑一遍。每个人拿到的名单可以是完整的，事情却不一定能同时办。值班表要守住的不是「谁都能在自己的窗口里看见一人」，而是等窗口都关了，库房的电话真还有人接。

进一步阅读：

- [PostgreSQL 18：事务隔离](https://www.postgresql.org/docs/18/transaction-iso.html)
- [PostgreSQL 18：行版本的系统列](https://www.postgresql.org/docs/18/ddl-system-columns.html)
- [PostgreSQL 18：序列化失败的处理](https://www.postgresql.org/docs/18/mvcc-serialization-failure-handling.html)
- [PostgreSQL 18：日常 VACUUM](https://www.postgresql.org/docs/18/routine-vacuuming.html)

图片来源：16 幅图为原创教学示意；机制参照 [PostgreSQL 官方并发控制文档](https://www.postgresql.org/docs/18/mvcc.html)。
