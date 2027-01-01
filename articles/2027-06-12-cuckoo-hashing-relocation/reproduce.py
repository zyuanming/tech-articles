"""Original educational two-table cuckoo hashing, atomic relocation, exact graph oracle."""
from pathlib import Path
import math,json,random,os,itertools,statistics
from PIL import Image,ImageDraw,ImageFont
import numpy as np
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next(f for f in [os.getenv('CUCKOO_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file())
def integer(v,lo,hi):
    if isinstance(v,(bool,np.bool_)) or not isinstance(v,(int,np.integer)):raise ValueError('integer required')
    v=int(v)
    if not lo<=v<=hi:raise ValueError('integer out of range')
    return v
class Cuckoo:
    def __init__(self,m,pairs,limit=32):
        self.m=integer(m,1,256);self.limit=integer(limit,1,1024)
        if type(pairs) is not dict:raise ValueError('dict required')
        self.pairs={}
        for k,p in pairs.items():
            k=integer(k,0,10**9)
            if type(p) not in (tuple,list) or len(p)!=2:raise ValueError('pair required')
            self.pairs[k]=tuple(integer(v,0,self.m-1) for v in p)
        self.tables=[[None]*self.m for _ in range(2)]
    def key(self,k):
        k=integer(k,0,10**9)
        if k not in self.pairs:raise ValueError('unknown key')
        return k
    def lookup(self,k):
        k=self.key(k);i,j=self.pairs[k]
        if self.tables[0][i]==k:return True,1
        return self.tables[1][j]==k,2
    def remove(self,k):
        k=self.key(k)
        for t,i in enumerate(self.pairs[k]):
            if self.tables[t][i]==k:self.tables[t][i]=None;return True
        return False
    def insert(self,k):
        k=self.key(k)
        if self.lookup(k)[0]:return True,[]
        tmp=[r.copy() for r in self.tables];steps=[];t=0
        for _ in range(self.limit):
            i=self.pairs[k][t];old=tmp[t][i];tmp[t][i]=k
            steps.append({'table':t,'slot':i,'placed':k,'evicted':old,'state':[r.copy() for r in tmp]})
            if old is None:self.tables=tmp;return True,steps
            k=old;t=1-t
        return False,steps
    def keys(self):return {v for row in self.tables for v in row if v is not None}
def graph_stats(m,pairs):
    # Independent disjoint-set aggregation: each edge is a distinct key, even parallel edges.
    parent=list(range(2*m))
    def root(x):
        while parent[x]!=x:x=parent[x]
        return x
    for a,b in pairs:parent[root(a)]=root(m+b)
    count={}
    for v in range(2*m):
        r=root(v);count.setdefault(r,[0,0])[0]+=1
    for a,b in pairs:count[root(a)][1]+=1
    return sorted(count.values()),all(e<=v for v,e in count.values())
def brute(m,pairs):
    for bits in itertools.product((0,1),repeat=len(pairs)):
        slots=[p[t]+t*m for p,t in zip(pairs,bits)]
        if len(set(slots))==len(slots):return True
    return False
# Running example keys 0=A,1=B,2=C,3=D; exact two equal pairs.
pairs={0:(0,0),1:(0,0),2:(0,1),3:(0,0),4:(2,2)}
toy=Cuckoo(3,pairs,12);assert toy.insert(1)[0] and toy.insert(0)[0]
before=[r.copy() for r in toy.tables];ok,steps=toy.insert(2);assert ok and len(steps)==4
after=[r.copy() for r in toy.tables];badok,badsteps=toy.insert(3);assert not badok and toy.tables==after and toy.keys()=={0,1,2}
assert toy.lookup(2)==(True,2) and toy.lookup(3)==(False,2)
assert toy.insert(2)==(True,[]) and toy.remove(2) and not toy.remove(2)
assert toy.lookup(2)==(False,2) and toy.insert(2)[0]
# Cap can reject even a feasible graph.
cap=Cuckoo(3,pairs,1);assert cap.insert(1)[0];capbefore=[r.copy() for r in cap.tables];assert not cap.insert(0)[0] and cap.tables==capbefore and brute(3,[pairs[k] for k in [0,1]])
# Exhaustively compare graph criterion and actual matching; sufficiently large finite cap, verify transaction.
checked=0;fail_atomic=0
for n in range(6):
 for pp in itertools.product(list(itertools.product(range(2),repeat=2)),repeat=n):
    feasible=brute(2,pp);components,g=graph_stats(2,pp);assert g==feasible
    cb=Cuckoo(2,dict(enumerate(pp)),64)
    for k in range(n):
        previous=cb.keys();snapshot=[r.copy() for r in cb.tables];o,st=cb.insert(k)
        if not o:assert cb.tables==snapshot and cb.keys()==previous;fail_atomic+=1;break
        assert cb.keys()==previous|{k} and all(cb.lookup(a)[0] for a in cb.keys())
    assert (len(cb.keys())==n)==feasible;checked+=1
# Random mapping experiment: independent uniform positions by seeded RNG, finite samples.
rng=random.Random(20270102);m=128;trials=80;stats=[]
def trial(pp,lim):
    ct=Cuckoo(m,dict(enumerate(pp)),lim);moves=[];fails=0
    for k in range(len(pp)):
        old=ct.keys();o,st=ct.insert(k)
        if not o:
            assert old==ct.keys();fails=1;break
        moves.append(len(st))
    return ct,moves,fails
for n in [38,64,90,102,115,128,141,154,166]:
    good=0;capgood=0;attemptgood=0;writecounts=[];failures=[];attempts=[]
    for t in range(trials):
        pp=[(rng.randrange(m),rng.randrange(m)) for _ in range(n)]
        gs,g=graph_stats(m,pp);good+=g
        ct,mv,fail=trial(pp,32);capgood+=not fail;writecounts.extend(mv)
        if fail:failures.append(len(mv)+1)
        # independently rebuild all n keys, up to 8 mappings including initial.
        for a in range(1,9):
            if a==1:o=not fail
            else:
                p2=[(rng.randrange(m),rng.randrange(m)) for _ in range(n)]
                o=not trial(p2,32)[2]
            if o:attemptgood+=1;attempts.append(a);break
        else:attempts.append(8)
    stats.append({'n':n,'load':n/(2*m),'graph_feasible':good,'cap32_all_inserted':capgood,'rebuild_success_within8':attemptgood,'mean_writes_successful_insert':statistics.mean(writecounts),'max_writes_successful_insert':max(writecounts),'mean_attempts_including_exhausted':statistics.mean(attempts),'first_failed_insert_mean':statistics.mean(failures) if failures else None})
bad=[lambda:Cuckoo(0,{}),lambda:Cuckoo(True,{}),lambda:Cuckoo(3,{True:(0,0)}),lambda:Cuckoo(3,{0:(True,1)}),lambda:Cuckoo(3,{0:(0,3)}),lambda:Cuckoo(3,{0:[0]}),lambda:Cuckoo(3,{0:(0,1.5)}),lambda:Cuckoo(3,{},0),lambda:Cuckoo(3,[],32),lambda:Cuckoo(3,pairs).insert(99),lambda:Cuckoo(3,pairs).lookup(True),lambda:Cuckoo(3,pairs).remove(-1),lambda:Cuckoo(3,{0:(np.uint64(2**64-1),0)}),lambda:Cuckoo(3,{10**100:(0,0)})]
for f in bad:
    try:f()
    except ValueError:pass
    else:raise AssertionError('accepted invalid data')
assert Cuckoo(np.uint64(3),{np.int32(0):(np.uint32(1),2)}).insert(np.int64(0))[0]
r={'toy':{'pairs':pairs,'before':before,'moves':steps,'after':after,'failed_moves':badsteps,'unchanged_after_failure':True},'oracle':{'graphs':checked,'atomic_failed_inserts':fail_atomic,'invalid_rejected':len(bad),'duplicate_delete_unsigned_cap_passed':True},'statistics':stats,'m':m,'trials':trials,'seed':20270102}
(HERE/'results.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
# Original figures.
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,1600),BG);self.d=ImageDraw.Draw(self.im);self.y=38;self.title=title;self.txt(40,self.y,title,43,INK);self.y+=74
    if sub:self.txt(40,self.y,sub,32,GRAY);self.y+=65
 def txt(self,x,y,t,size=36,color=INK,anchor=None):self.d.text((x,y),str(t),font=ImageFont.truetype(FONT,size),fill=color,anchor=anchor)
 def note(self,t,color=GRAY):self.txt(40,self.y,t,34,color);self.y+=58
 def line(self,xy,fill=GRAY,width=4):self.d.line(xy,fill=fill,width=width)
 def table(self,heads,rows,widths):
    for rowi,row in enumerate([heads]+rows):
      x=40
      if rowi%2:self.d.rectangle((40,self.y-4,920,self.y+53),fill=PALE)
      for val,w in zip(row,widths):self.txt(x+10,self.y,str(val),34,BLUE if not rowi else INK);x+=w
      self.y+=65
 def save(self,n,role):
    p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,self.y+28));im.save(HERE/p);meta.append({'path':p,'type':'原创布谷鸟哈希教学图与实算结果','role':role,'width':im.width,'height':im.height,'minimum_font_px':32})
names={0:'A',1:'B',2:'C',3:'D',4:'E',None:'空'}
def slots(s,state,label='',highlight=None):
    if label:s.note(label,INK)
    for t,row in enumerate(state):
      s.txt(40,s.y+38,'L' if t==0 else 'R',40,INK,'lm')
      for i,k in enumerate(row):
        x=144+i*242;co=ORANGE if highlight==(t,i) else BLUE if k is not None else GRAY
        s.d.rounded_rectangle((x,s.y,x+205,s.y+84),radius=10,outline=co,width=5,fill=PALE if k is not None else BG)
        s.txt(x+102,s.y+42,names[k],40,co,'mm');s.txt(x+10,s.y+5,str(i),32,GRAY)
      s.y+=104
    s.y+=15
def graph(s,edges,assign=None):
    top=s.y+115;ys=[top+i*105 for i in range(3)];lx,rx=180,780
    s.txt(lx,top-75,'L',40,INK,'mm');s.txt(rx,top-75,'R',40,INK,'mm')
    labels=[]
    for z,(a,b) in enumerate(edges):
      a0=(lx,ys[a]);b0=(rx,ys[b]);group=[i for i,p in enumerate(edges) if p==(a,b)]
      offset=(group.index(z)-(len(group)-1)/2)*76
      mid=((lx+rx)//2,(ys[a]+ys[b])/2+offset)
      color=[BLUE,ORANGE,GREEN,PURPLE][z%4];s.line([a0,mid,b0],color,5)
      x=330+100*z
      if x<=mid[0]:y=a0[1]+(mid[1]-a0[1])*(x-lx)/(mid[0]-lx)
      else:y=mid[1]+(b0[1]-mid[1])*(x-mid[0])/(rx-mid[0])
      labels.append((x,int(y),chr(65+z),color))
    for x,y,label,color in labels:
      s.d.rectangle((x-23,y-24,x+23,y+23),fill=BG);s.txt(x,y,label,36,color,'mm')
    for t,x in enumerate([lx,rx]):
      for i,y in enumerate(ys):
        s.d.ellipse((x-32,y-32,x+32,y+32),fill=BG,outline=INK,width=4);s.txt(x,y,str(i),34,INK,'mm')
    s.y=ys[-1]+60
s=Sheet('两处候选，不等于两个副本','三格 L + 三格 R；每个键只储存一次。');slots(s,after);s.note('找 C：先 L0，再 R1。');s.save(1,'实际两个表及C命中')
s=Sheet('每个键的合法地址','固定映射，不会随一次搬迁而改变。');s.table(['键','hL','hR'],[[names[k],a,b] for k,(a,b) in pairs.items()],[280,280,280]);s.save(2,'完整手算候选映射')
s=Sheet('查询最多读取两格','本例两处不相邻，也不沿探测链。');slots(s,after,'A：L0 不是 A；R0 是 A');slots(s,after,'D：两个位置都不是 D');s.save(3,'命中和未命中的两探针示意')
s=Sheet('先建立两键状态','先 B，再 A：B 搬到 R0。');slots(s,[[None]*3,[None]*3],'空表');slots(s,before,'插入 B、A 后');s.save(4,'手算起始状态')
s=Sheet('插入 C，第一次碰撞','C 占 L0；原来的 A 先拿在手中。');slots(s,before,'搬迁前');slots(s,steps[0]['state'],'第 1 次写入',(0,0));s.note('待放键：A');s.save(5,'第一步逐格搬迁')
s=Sheet('A 搬到另一张表','A 的 R0 原本是 B；因此轮到 B。');slots(s,steps[1]['state'],'第 2 次写入',(1,0));s.note('待放键：B');s.save(6,'第二步逐格搬迁')
s=Sheet('B 回到左表，C 又被挤出','这是有限的回访，并非立即证明失败。');slots(s,steps[2]['state'],'第 3 次写入',(0,0));s.note('待放键：C');s.save(7,'第三步回访同一槽位')
s=Sheet('C 的另一候选格终于空着','第四次写入后，所有三个键就位。');slots(s,steps[3]['state'],'第 4 次写入',(1,1));s.note('现在提交暂存的两个表。');s.save(8,'第四步完成并提交')
s=Sheet('插入 D：为什么始终放不下？','12 次写入上限；显示前 8 次实际记录。');s.table(['次','位置','写入','被挤出'],[[i+1,('L' if z['table']==0 else 'R')+str(z['slot']),names[z['placed']],names[z['evicted']]] for i,z in enumerate(badsteps[:8])],[170,230,230,230]);s.note('上限失败：原表未变，D 不在表中。');s.save(9,'失败搬迁链与原子回滚')
s=Sheet('把槽位变成图的顶点','每个键是一条连接候选位置的边。');graph(s,[pairs[k] for k in [0,1,2]]);s.note('A、B 是两条不同的平行边。');s.note('非孤立部分：3 顶点、3 边。');s.save(10,'运行例对应二部多重图')
s=Sheet('树：可以从叶子开始分配','示意 3 边、4 顶点。');graph(s,[(0,0),(1,0),(1,1)]);s.note('每次把边分给度为 1 的顶点。');s.note('最后剩一个未占用顶点。');s.save(11,'树分量的叶剥离构造')
s=Sheet('单环：每条边沿环分给一个点','示意 4 边、4 顶点。');graph(s,[(0,0),(1,0),(1,1),(0,1)]);s.note('分给 L0、R0、L1、R1 可一一对应。');s.save(12,'单环可行分配')
s=Sheet('多环分量：局部格子不够','加入 D，4 边只连接 3 个顶点。');graph(s,[pairs[k] for k in range(4)]);s.note('其他 3 个格子空着，也不是合法地址。');s.save(13,'多环及局部容量不可行')
s=Sheet('搬迁预算不是可行性判定','只有 A、B：双平行边可分配。');graph(s,[pairs[0],pairs[1]]);s.note('真实 limit=1 实验失败，原表未变。');s.note('换更大预算即可搬完；不必改映射。');s.save(14,'有限kick上限假阴性')
s=Sheet('重新选映射，要重放全部键','不是只替换 D 的一个槽。');slots(s,after,'旧映射保持有效');slots(s,[[0,1,3],[2,None,None]],'示意新映射全量重建');s.note('仅新表完整成功，才整体换表。');s.save(15,'重建事务示意')
s=Sheet('随机映射：负载与可行性','每表128格；每行80次独立初始映射。');s.table(['目标负载','键数','图可行','实际成功'],[[f"{z['load']:.3f}",z['n'],z['graph_feasible'],z['cap32_all_inserted']] for z in stats],[210,210,210,210]);s.note('每键最多32次写入；列为成功试验数。');s.save(16,'固定种子负载实验')
s=Sheet('成功插入也可能需要许多写入','只统计每次试验首个失败之前成功的插入。');s.table(['目标负载','平均写入','最多写入'],[[f"{z['load']:.3f}",f"{z['mean_writes_successful_insert']:.2f}",z['max_writes_successful_insert']] for z in stats],[270,300,270]);s.save(17,'实际搬迁写入数')
s=Sheet('重建能帮忙，但不能无限重试','每组80次；共8个映射预算，含初始。');s.table(['目标负载','8次内成功','平均尝试'],[[f"{z['load']:.3f}",z['rebuild_success_within8'],f"{z['mean_attempts_including_exhausted']:.2f}"] for z in stats],[270,300,270]);s.note('耗尽预算的试验按8次计。');s.save(18,'实际有限重建试验')
s=Sheet('不靠搬迁代码自己证明自己','独立穷举每键分给 L 或 R，与图判据对照。');s.table(['验证','结果'],[['每表2格、0–5键',checked],['失败时原表不变',fail_atomic],['非法输入拒绝',len(bad)],['重复、删除、有限预算','通过']],[600,260]);s.save(19,'独立穷举及边界验证')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print('STATS',json.dumps(stats,ensure_ascii=False),'ORACLE',r['oracle'])

