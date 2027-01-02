"""Stable natural merge teaching model vs fixed bottom-up merges and CPython sorted."""
from pathlib import Path
from dataclasses import dataclass, field
from itertools import permutations, product
from fractions import Fraction
from collections import Counter
import json, math, os, platform, random
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
SEED=20270102
rng=random.Random(SEED)
@dataclass
class Metrics:
    detect:int=0
    merge:int=0
    writes:int=0
    rounds:list=field(default_factory=list)
    traces:list=field(default_factory=list)
def records(keys):return [(v,i) for i,v in enumerate(keys)]
def runs(seq,m):
    result=[];i=0;n=len(seq)
    while i<n:
        j=i+1;descending=False
        if j<n:
            m.detect+=1
            descending=seq[j][0]<seq[i][0]
            j+=1
            while j<n:
                m.detect+=1
                less=seq[j][0]<seq[j-1][0]
                if less!=descending:break
                j+=1
        raw=seq[i:j]
        norm=raw[::-1] if descending else raw[:]
        result.append((norm,i,j,descending))
        i=j
    assert m.detect==max(n-1,0)
    return result
def merge(left,right,m,trace=False):
    i=j=0;out=[];events=[]
    before=m.merge
    while i<len(left) and j<len(right):
        m.merge+=1
        # Strictly smaller on the right wins; ties go to the earlier left interval.
        right_wins=right[j][0]<left[i][0]
        choose=right[j] if right_wins else left[i]
        if trace:events.append(dict(left=left[i],right=right[j],winner=choose,side='R' if right_wins else 'L'))
        if right_wins:j+=1
        else:i+=1
        out.append(choose)
    tail=left[i:]+right[j:]
    out.extend(tail);m.writes+=len(out)
    assert m.merge-before<=len(left)+len(right)-1
    if trace:m.traces.append(dict(left=left,right=right,events=events,tail=tail,out=out))
    return out
def pair_rounds(groups,m,trace=False):
    m.rounds=[dict(lengths=[len(g) for g in groups],comparisons=0,writes=0)]
    while len(groups)>1:
        new=[];mc=m.merge;mw=m.writes
        for i in range(0,len(groups),2):
            if i+1==len(groups):new.append(groups[i])
            else:new.append(merge(groups[i],groups[i+1],m,trace))
        groups=new;m.rounds.append(dict(lengths=[len(g) for g in groups],comparisons=m.merge-mc,writes=m.writes-mw))
    return groups[0] if groups else []
def natural(seq,trace=False):
    m=Metrics();rr=runs(seq,m)
    op=pair_rounds([g[0] for g in rr],m,trace)
    r=len(rr);L=(r-1).bit_length() if r else 0
    assert len(m.rounds)-1==L and m.writes<=len(seq)*L
    assert m.merge<=max(len(seq)*L-(r-1),0) if r else m.merge==0
    return op,m,rr
def fixed(seq,trace=False):
    m=Metrics();op=pair_rounds([[a] for a in seq],m,trace)
    return op,m
def left_chain(seq):
    m=Metrics();rr=runs(seq,m);groups=[t[0] for t in rr]
    if not groups:return [],m
    op=groups[0]
    for g in groups[1:]:op=merge(op,g,m)
    return op,m
def insertion_oracle(seq):
    # Independent stable reference: insertion by scanning backwards over larger keys.
    out=[]
    for z in seq:
        i=len(out)
        while i>0 and z[0]<out[i-1][0]:i-=1
        out.insert(i,z)
    return out
class Key:
    def __init__(self,key,tally):self.key=key;self.tally=tally
    def __lt__(self,other):
        self.tally[0]+=1
        return self.key<other.key
def builtin(seq):
    tally=[0]
    op=sorted(seq,key=lambda z:Key(z[0],tally))
    return op,tally[0]
def summarize(m):return dict(detect=m.detect,merge=m.merge,total=m.detect+m.merge,writes=m.writes,rounds=m.rounds)
mainkeys=[2,4,4,7,6,3,1,3,3,5,2,0]
main=records(mainkeys)
mainout,mrun,rr=natural(main,True);fixout,mfix=fixed(main,True);assert mainout==fixout==insertion_oracle(main)
assert [(i,j,d) for _,i,j,d in rr]==[(0,4,False),(4,7,True),(7,10,False),(10,12,True)]
N=2048
patterns={'ascending':list(range(N)),'descending':list(range(N-1,-1,-1)),'two_runs':list(range(N//2,N))+list(range(N//2)),'eight_runs':sum([list(range(i,i+N//8)) for i in range(N-N//8,-1,-N//8)],[]),'paired':sum([[i+1,i] for i in range(0,N,2)],[]),'shuffled':rng.sample(list(range(N)),N),'duplicates':[rng.randrange(8) for _ in range(N)]}
labels={'ascending':'全升序','descending':'全降序','two_runs':'两段升序','eight_runs':'八段升序','paired':'相邻成对逆序','shuffled':'随机排列','duplicates':'随机重复键'}
bench={}
for name,keys in patterns.items():
    seq=records(keys);op,m,groups=natural(seq);fo,f=fixed(seq);py,k=builtin(seq)
    assert op==fo==py==insertion_oracle(seq)
    lengths=[len(g[0]) for g in groups]
    bench[name]=dict(N=len(seq),r=len(groups),natural=summarize(m),fixed=summarize(f),python=k,run_hist=dict(sorted(Counter(lengths).items())),run_min=min(lengths),run_max=max(lengths))
# Verify alternate adjacent schedules with identical sorted runs; record total copied
# output records of ordinary merge only, excluding detection and reversals.
skewkeys=list(range(12,76))+list(range(8,12))+list(range(4,8))+list(range(0,4))
skew=records(skewkeys);mm=Metrics();rg=runs(skew,mm);assert [len(g[0]) for g in rg]==[64,4,4,4]
S=[g[0] for g in rg];q=Metrics();b=pair_rounds(S,q)
p=Metrics();rs=merge(S[2],S[3],p);rt=merge(S[1],rs,p);u=merge(S[0],rt,p)
assert b==u==insertion_oracle(skew)
skewstats=dict(lengths=[len(g) for g in S],round_pair=dict(comparisons=q.merge,writes=q.writes,merge_sizes=[68,8,76]),right_first=dict(comparisons=p.merge,writes=p.writes,merge_sizes=[8,12,76]))
# Adjacent boundary powers, using all normalized run midpoint coordinates.
def boundary_power(a,b):
    k=1
    while int(a*2**k)==int(b*2**k):k+=1
    return k
bounds=[Fraction(32,76),Fraction(66,76),Fraction(70,76),Fraction(74,76)]
powers=[boundary_power(a,b) for a,b in zip(bounds,bounds[1:])]
assert powers==[1,3,4]
# Chain cost exact even on pairs that become globally ordered after reversing.
chain=[]
for nn in [16,32,64,128,256,512]:
    seq=records(sum([[i+1,i] for i in range(0,nn,2)],[]));a,m,g=natural(seq);b,t=left_chain(seq);c,f=fixed(seq)
    assert a==b==c==insertion_oracle(seq) and len(g)==nn//2
    r=len(g);assert t.merge==r*(r-1)
    chain.append(dict(n=nn,r=r,natural_merge=m.merge,left_chain_merge=t.merge,natural_total=m.detect+m.merge,left_chain_total=t.detect+t.merge))
# Independent prefix-bound example for stable merge block copying.
left=list(range(0,80,2));right_head=55
linear=0
for z in left:
    linear+=1
    if z>right_head:break
# right head 55: all left keys <= it can be copied. Exponential probe
# then binary search in remaining interval. This is a separate teaching example.
probes=[];step=1
while step<=len(left):
    idx=step-1;probes.append(idx)
    if left[idx]>right_head:break
    step*=2
lo=step//2 if step>1 else 0;hi=min(step,len(left));binary=[]
while lo<hi:
    mid=(lo+hi)//2;binary.append(mid)
    if left[mid]<=right_head:lo=mid+1
    else:hi=mid
cut=lo
assert cut==28 and linear==29
gallop=dict(left=left,right_head=right_head,cut=cut,linear=linear,probes=probes,binary=binary,comparison_count=len(probes)+len(binary))
# Tiny insertion on identical keys: new identity follows earlier equals.
ins=[(4,0),(4,1),(4,2),(7,3)]
assert insertion_oracle(ins)==ins
# Exhaustive tests using stable insertion reference, plus random lists and built-in.
counts=dict(permutations=0,repeated=0,random=0,comparisons_bound_cases=0)
for nn in range(8):
    for family,key in [(permutations(range(nn)),'permutations'),(product(range(3),repeat=nn),'repeated')]:
        for keys in family:
            v=records(keys);a,m,g=natural(v);b,t=fixed(v);c=insertion_oracle(v)
            assert a==b==c
            counts[key]+=1;counts['comparisons_bound_cases']+=1
for _ in range(500):
    nn=rng.randrange(0,129);v=records([rng.randrange(-10,11) for _ in range(nn)]);a,m,g=natural(v);b,t=fixed(v);c=insertion_oracle(v);d,k=builtin(v)
    assert a==b==c==d
    counts['random']+=1;counts['comparisons_bound_cases']+=1
assert counts['permutations']==5914 and counts['repeated']==3280
res=dict(scope='Synthetic stable nondecreasing ordering of integer keys with origin IDs; count strict key comparisons only; no time/pointer memory benchmark. Natural detects maximal forward strict-descending or nondecreasing runs, reverses descending runs then pair-round adjacent merges; fixed starts with singletons and same merge; no minrun, boundary trimming or gallop in either toy; merge writes count emitted records only.',python=platform.python_version(),implementation=platform.python_implementation(),seed=SEED,main=dict(input=main,runs=[dict(raw=main[i:j],normalized=g,start=i,stop=j,descending=d) for g,i,j,d in rr],output=mainout,natural=summarize(mrun),fixed=summarize(mfix),merges=mrun.traces),bench=bench,skew=skewstats,powers=dict(midpoints=[str(x) for x in bounds],powers=powers),chain=chain,gallop=gallop,audits=counts)
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False,indent=2))

# Compact, mobile-legible original figures.
W=960;BG='#f8fafc';INK='#172b42';GRAY='#405771';BLUE='#104a95';ORANGE='#a93d08';GREEN='#08684e';PALE='#e7edf5';GRID='#9aafc4';PURPLE='#72398c'
BGS=['#e1eefb','#f9e9d6','#dceee7','#eee4f6'];COL=[BLUE,ORANGE,GREEN,PURPLE]
FONT=next(p for p in [os.getenv('SORT_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if p and Path(p).is_file())
INDEX=int(os.getenv('SORT_FONT_INDEX','2'));CMAP=TTFont(FONT,fontNumber=INDEX).getBestCmap()
def rgb(c):return tuple(int(c[i:i+2],16) for i in (1,3,5))
def lum(c):
    v=[x/255 for x in rgb(c)]
    return sum(w*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x,w in zip(v,[.2126,.7152,.0722]))
def contrast(a,b):
    l,h=sorted([lum(a),lum(b)]);return (h+.05)/(l+.05)
meta=[]
def name(z):return str(z[0])+chr(65+z[1])
class Sheet:
    def __init__(self,title,sub=None):
        self.im=Image.new('RGB',(W,3600),BG);self.d=ImageDraw.Draw(self.im);self.boxes=[];self.y=30
        self.txt(35,self.y,title,42);self.y+=72
        if sub:self.note(sub,GRAY)
    def txt(self,x,y,t,size=36,color=INK,anchor=None,back=BG,frame=None):
        t=str(t);assert size>=34 and all(ord(c) in CMAP or c.isspace() for c in t),(t,[c for c in t if ord(c) not in CMAP])
        font=ImageFont.truetype(FONT,size,index=INDEX);b=self.d.textbbox((x,y),t,font=font,anchor=anchor)
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=3600,(t,b)
        if frame:assert frame[0]+4<=b[0] and b[2]<=frame[2]-4 and frame[1]+4<=b[1] and b[3]<=frame[3]-4,(t,b,frame)
        for q in self.boxes:assert min(b[2],q[2])<=max(b[0],q[0]) or min(b[3],q[3])<=max(b[1],q[1]),(t,b,q)
        assert contrast(color,back)>=4.5,(color,back)
        before=self.im.crop(b).tobytes();self.d.text((x,y),t,fill=color,font=font,anchor=anchor);assert self.im.crop(b).tobytes()!=before,t
        self.boxes.append(b)
    def note(self,t,color=INK):self.txt(35,self.y,t,35,color);self.y+=56
    def line(self,xy,color=GRID,width=4):self.d.line(xy,fill=color,width=width)
    def box(self,b,fill=PALE,outline=GRID):self.d.rounded_rectangle(b,radius=11,fill=fill,outline=outline,width=3)
    def table(self,heads,rows,widths):
        for i,row in enumerate([heads]+rows):
            x=35;back=PALE if i%2 else BG
            if i%2:self.d.rectangle((35,self.y-3,925,self.y+52),fill=back)
            for t,ww in zip(row,widths):
                self.txt(x+8,self.y,t,34,BLUE if i==0 else INK,back=back,frame=(x,self.y-6,x+ww,self.y+55));x+=ww
            self.y+=64
    def block(self,t,sub=None):
        hh=116 if sub else 75;b=(45,self.y,915,self.y+hh);self.box(b);self.txt(480,self.y+12,t,38,BLUE,'mt',PALE,b)
        if sub:self.txt(480,self.y+63,sub,35,INK,'mt',PALE,b)
        self.y+=hh+20
    def cards(self,seq,colorfn=lambda z:0,cols=8):
        # Read sequentially, left to right with explicit line wraps.
        unit=890/cols
        for r in range(0,len(seq),cols):
            for j,z in enumerate(seq[r:r+cols]):
                color=colorfn(z)%4;x=35+j*unit;b=(x+3,self.y,x+unit-4,self.y+76)
                self.box(b,BGS[color]);self.txt(x+unit/2,self.y+17,name(z),36,COL[color],'mt',BGS[color],b)
            self.y+=93
    def bars(self,items,cap=None):
        maximum=cap if cap is not None else max(v for _,v,_ in items)
        rlength=[]
        for label,val,c in items:
            self.note(f'{label}：{val:,}',c)
            length=870*val/maximum;rlength.append((val,length));x=35;y=self.y+3
            self.box((35,y,905,y+29),PALE,PALE)
            if length>0:self.d.rectangle((35,y,35+length,y+29),fill=c)
            self.y+=53
        assert sorted(rlength)==sorted(rlength,key=lambda t:t[1])
    def plot(self,series,xlim,ylim,xticks,yticks,xlabel,ylabel,height=335):
        self.note(ylabel,GRAY);L,R=175,910;T,B=self.y+20,self.y+height
        xmap=lambda q:L+(q-xlim[0])/(xlim[1]-xlim[0])*(R-L)
        ymap=lambda q:B-(q-ylim[0])/(ylim[1]-ylim[0])*(B-T)
        for v,t in yticks:
            y=ymap(v);self.line([(L,y),(R,y)],GRID,2);self.txt(L-12,y,t,34,GRAY,'rm')
        for v,t in xticks:
            x=xmap(v);self.line([(x,T),(x,B)],GRID,2);self.txt(x,B+20,t,34,GRAY,'mt')
        self.line([(L,T),(L,B),(R,B)],INK,3)
        for x,y,c in series:
            assert all(xlim[0]<=v<=xlim[1] for v in x) and all(ylim[0]<=v<=ylim[1] for v in y)
            pts=[(xmap(a),ymap(b)) for a,b in zip(x,y)]
            self.line(pts,c,6)
            for a,b in pts:self.d.ellipse((a-6,b-6,a+6,b+6),fill=c)
        self.y=B+69;self.txt(540,self.y,xlabel,35,GRAY,'mt');self.y+=62
    def save(self,n,role):
        h=self.y+22;assert max(b[3] for b in self.boxes)<h<=3600
        p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,h));im.save(HERE/p)
        meta.append(dict(path=p,type='原创排序算法机制与程序实算',role=role,width=W,height=h,minimum_font_px=34))
def orig_color(z):
    return next(k for k,(_,i,j,_) in enumerate(rr) if i<=z[1]<j)
def ticks(v):return [(x,str(x)) for x in v]
# 1: real measured opener, same length & key collection.
f=Sheet('同样排序 2048 项，比较次数不同','CPython '+res['python']+' 实算；同样的键 0 至 2047')
f.bars([('原本有序',bench['ascending']['python'],GREEN),('两段升序',bench['two_runs']['python'],BLUE),('随机排列',bench['shuffled']['python'],ORANGE)])
f.note('只统计排序触发的键小于比较');f.note('不是耗时，也不代表所有 Python 实现');f.save(1,'真实Python同键集合不同排列的比较次数')
# 2: main original runs, all identities
f=Sheet('十二张卡片，原来已有四个单调段','数字为排序键；字母保留原始身份')
for g,i,j,d in rr:
    f.note(f'{chr(65+rr.index((g,i,j,d)))} 段：'+('严格降序' if d else '非降序'),COL[rr.index((g,i,j,d))])
    f.cards(main[i:j],orig_color,cols=6)
f.note('由上往下连接，就是原始输入');f.save(2,'贯穿十二项原始单调段与身份')
# 3: actual detector boundary decision matrix
f=Sheet('按相邻两项判断该段是否继续','所有相邻比较恰好一次')
rows=[]
for i in range(11):
    old,new=main[i],main[i+1];group=orig_color(old);same=orig_color(old)==orig_color(new)
    rows.append([name(old),name(new),'是' if new[0]<old[0] else '否','留在本段' if same else '切到下段'])
f.table(['前一项','后一项','更小？','处理'],rows,[190,190,190,320])
f.save(3,'逐邻键检查与四个切段决策')
# 4: stability counterexample
f=Sheet('相等的键，不能一起盲目反转','只按数字排序，不按身份字母排序')
bad=records([6,3,3,1])
f.note('原始次序');f.cards(bad,lambda z:0,4)
f.note('错误：把整个非递增段反转',ORANGE);f.cards(bad[::-1],lambda z:1,4)
gg,_,_=natural(bad)
f.note('正确：保持两张 3 的先后次序',GREEN);f.cards(gg,lambda z:2,4)
f.note('3B 应当在 3C 前面');f.save(4,'宽松降序反转会破坏稳定性的明确反例')
# 5: normalized groups
f=Sheet('反转严格降序段，得到四个升序段')
for k,(g,i,j,d) in enumerate(rr):
    f.note(f'{chr(65+k)} 段：'+('已反转' if d else '直接保留'),COL[k]);f.cards(g,orig_color,6)
f.note('段内已排序，段间仍然可能乱序');f.save(5,'归一化四段的真实记录结果')
# 6: merge first trace
f=Sheet('两段归并：每次只看两个队首','A、B 段的实际比较顺序')
t=mrun.traces[0]
f.table(['左首','右首','取出','来源'],[[name(e['left']),name(e['right']),name(e['winner']),'左' if e['side']=='L' else '右'] for e in t['events']],[210,210,230,240])
f.note('不必继续比较的尾部：'+' '.join(name(z) for z in t['tail']))
f.note('归并结果');f.cards(t['out'],orig_color,7)
f.save(6,'前两段逐项归并实际决策与剩余尾部')
# 7: remainder copy visual for second merge
f=Sheet('一边用完，另一边直接追加','C、D 段的实际归并')
t=mrun.traces[1]
f.note('左段 C');f.cards(t['left'],orig_color,6)
f.note('右段 D');f.cards(t['right'],orig_color,6)
f.note(f'执行了 {len(t["events"])} 次比较')
f.note('比较取出');f.cards([e['winner'] for e in t['events']],orig_color,6)
f.note('原样追加剩余左段');f.cards(t['tail'],orig_color,6)
f.note('无需再进行键比较');f.save(7,'一侧耗尽后追加尾部的实际归并')
# 8: tie events final merge
f=Sheet('碰到相同数字，必须先拿左边','最终归并中的相等键实际决策')
t=mrun.traces[-1];ties=[e for e in t['events'] if e['left'][0]==e['right'][0]]
f.table(['左首','右首','先取'],[[name(e['left']),name(e['right']),name(e['winner'])] for e in ties],[290,300,300])
f.note('最终顺序（按行从左到右读）');f.cards(mainout,orig_color,6)
f.note('2A 在 2K 前；3F 在 3H、3I 前');f.save(8,'跨原始段同键稳定性与最终完整排序')
# 9: nonadjacent trap
f=Sheet('为什么只归并相邻的两段？','反例：每段都含键 5')
abc=records([5,5,5])
f.note('原始 A、B、C 三段');f.cards(abc,lambda z:z[1],5)
f.note('先把 A、C 合并，再放左边归并 B',ORANGE);f.cards([abc[0],abc[2],abc[1]],lambda z:z[1],5)
f.note('合法的相邻归并结果',GREEN);f.cards(abc,lambda z:z[1],5)
f.note('简单的左先规则不再能修复中间身份');f.save(9,'相邻段约束保持等键顺序的反例')
# 10: schedule lengths
f=Sheet('同一输入，两种划分和归并轮次','下表为十二项实际初段与分轮归并')
f.note('自然归并',GREEN)
for k,rd in enumerate(mrun.rounds):
    f.note(f'第 {k} 轮后：'+ ' / '.join(str(x) for x in rd['lengths']))
f.note('固定归并',BLUE)
for k,rd in enumerate(mfix.rounds):
    f.note(f'第 {k} 轮后：'+ ' / '.join(str(x) for x in rd['lengths']))
f.note('初始段也记作第 0 轮')
f.save(10,'同一输入两策略实际轮次和段长')
# 11: exact cost
f=Sheet('哪一步省下了比较？','十二项的实际计数；不计赋值和索引')
f.table(['操作','自然','固定'],[['扫描已有段',str(mrun.detect),str(mfix.detect)],['归并比较',str(mrun.merge),str(mfix.merge)],['合计',str(mrun.detect+mrun.merge),str(mfix.detect+mfix.merge)]],[425,230,235])
f.note('各归并轮实际输出记录数')
f.table(['方法','第1轮','第2轮','第3轮','第4轮'],[['自然']+[str(q['writes']) for q in mrun.rounds[1:]]+['-','-'],['固定']+[str(q['writes']) for q in mfix.rounds[1:]]],[220,167,167,167,169])
f.save(11,'扫描额外成本和归并成本分账')
# 12: round-halving upper bound
f=Sheet('每轮段数约减半，不按元素重新切割','旁边没有搭档的段直接带到下一轮')
for i,lengths in enumerate([[1]*7,[2,2,2,1],[4,3],[7]]):
    count=len(lengths)
    f.note(f'第 {i} 轮：{count} 个段')
    width=850/7;start=0
    for j,val in enumerate(lengths):
        left=45+start*width;selfwidth=val*width-4;f.box((left,f.y,left+selfwidth,f.y+36),BGS[min(j,3)]);start+=val
    f.y+=55
f.note('7 个段最多需 3 轮归并');f.note('每轮参与归并的记录不超过全部 n 项');f.save(12,'归并段数逐轮折半与每轮扫描上界')
# 13: all ascending actual model
f=Sheet('全升序时，自然归并不发生合并','2048 个键；两种教学实现实算')
r=bench['ascending'];f.bars([('自然：检测比较',r['natural']['detect'],GREEN),('固定：归并比较',r['fixed']['merge'],BLUE)])
f.note('自然归并的初始段数是 1')
f.note('固定归并从 2048 个单项段开始')
f.save(13,'全升序输入扫描比较与固定归并真实开销')
# 14: seven distributions, comparisons table
f=Sheet('预先有序的程度，直接影响工作量','同长度 2048；每格为严格比较次数')
f.table(['输入','初段数','自然','固定','CPython'],[[labels[k],str(v['r']),str(v['natural']['total']),str(v['fixed']['total']),str(v['python'])] for k,v in bench.items()],[285,135,155,155,160])
f.note('随机重复键另为 0 至 7 的多重集合')
f.note('其余六组是同一套不同排列的整数键')
f.save(14,'同长度多类输入三种排序比较次数对照')
# 15: length distribution histogram true bars
f=Sheet('这次随机排列留下很多短段','同一 2048 项随机排列；初始自然段长')
hist=bench['shuffled']['run_hist'];choose=[(i,hist[i]) for i in sorted(hist)]
f.bars([(f'长度 {i}',cnt,BLUE) for i,cnt in choose])
f.note(f'总段数 {bench["shuffled"]["r"]}；最长 {max(hist)}')
f.save(15,'随机排列实际初段长度分布')
# 16: pathological scheduling comparison
f=Sheet('每次都从最左合并，可能变成平方级','相邻两项倒序；仅比较归并阶段')
nn=[r['n'] for r in chain]
f.note('蓝：成对分轮；橙：一直向左累加')
f.plot([(nn,[r['natural_merge'] for r in chain],BLUE),(nn,[r['left_chain_merge'] for r in chain],ORANGE)],(16,512),(0,66000),ticks([16,128,256,512]),[(0,'0'),(20000,'2万'),(40000,'4万'),(60000,'6万')],'输入长度 n','归并键比较次数')
f.table(['长度','成对分轮','左链归并'],[[str(r['n']),f"{r['natural_merge']:,}",f"{r['left_chain_merge']:,}"] for r in chain],[200,345,345])
f.save(16,'真实左链与成对调度在逆序对构造上的成本')
# 17: skew alternatives and sizes
f=Sheet('段的长短不均，归并顺序也值得考虑','输入自然段长度 64、4、4、4')
f.note('成对分轮：先 (64+4)、(4+4)',BLUE)
f.block('合并 68 与 8','最终产生 76 条记录')
f.note('另一个相邻调度：先 (4+4)',GREEN)
f.block('合并 4 与 8，再合并 64 与 12','最终仍产生 76 条记录')
f.table(['调度','输出记录数','键比较次数'],[['成对分轮',str(skewstats['round_pair']['writes']),str(skewstats['round_pair']['comparisons'])],['右段先归并',str(skewstats['right_first']['writes']),str(skewstats['right_first']['comparisons'])]],[340,275,275])
f.note('记录数只数每轮合并输出，非内存峰值')
f.save(17,'段长偏斜时可变相邻调度的实际成本')
# 18: stable extension illustration
f=Sheet('短段可以通过稳定插入扩展','示例：已排序的 4A、4B、7D')
f.note('即将插入键相等的新记录 4C')
f.cards([(4,0),(4,1),(7,3)],lambda z:0,5);f.cards([(4,2)],lambda z:1,5)
f.note('找到所有等于 4 的旧记录之后')
f.cards([(4,0),(4,1),(4,2),(7,3)],lambda z:1 if z[1]==2 else 0,5)
f.note('此为插入思想，不是 CPython 源码复刻')
f.save(18,'稳定短段扩展的等键上界插入示例')
# 19: actual gallop-like search example
f=Sheet('一大段较小键，可以整批找到边界','左段 0,2,4,...,78；右侧队首为 55')
f.note('原样依次比较：检查 29 个左键')
f.note('先按 1、2、4、8... 扩大探测范围')
f.table(['阶段','探测键下标'],[['指数探测',' '.join(map(str,gallop['probes']))],['二分缩小',' '.join(map(str,gallop['binary']))]],[265,625])
f.note(f'实算边界：前 {gallop["cut"]} 项可整批取走')
f.note(f'比较次数：{gallop["linear"]} 对 {gallop["comparison_count"]}')
f.note('仅是可复现的搜索思想示例，不是内置计数')
f.save(19,'指数范围探测与二分搜索辅助批量归并')
# 20: adjacent run power dyadic concept and test summary
f=Sheet('看段中心落在二分区间的哪一侧','由长度 64、4、4、4 计算四个中心')
l,r=50,910;top=f.y+45
for j,(start,length) in enumerate(zip([0,64,68,72],[64,4,4,4])):
    x=l+860*start/76;end=l+860*(start+length)/76
    f.d.rectangle((x,top,end,top+75),fill=BGS[j],outline=GRID)
    c=l+860*float(bounds[j]);f.line([(c,top-22),(c,top+94)],COL[j],5)
f.line([(480,top-35),(480,top+110)],INK,3);f.y=top+123
f.note('彩线：从左至右依次为 A、B、C、D 中心')
f.note('黑线：把整个区间分成左右两半')
f.table(['相邻段中心','首次落在不同二分格的层数'],[[f'{chr(65+i)} 与 {chr(66+i)}',str(p)] for i,p in enumerate(powers)],[310,580])
f.note('较浅边界对应较高的归并树节点')
f.note('这只是中心与节点层数的解释示例')
f.save(20,'Powersort用段中心与二分层次安排相邻合并的直观')
assert len(meta)==20
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
for q in meta:
    with Image.open(HERE/q['path']) as im:assert im.size==(q['width'],q['height'])
