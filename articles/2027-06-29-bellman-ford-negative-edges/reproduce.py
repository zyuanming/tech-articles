"""Exact integer shortest-walk experiments and original teaching figures."""
from pathlib import Path
from collections import deque, Counter
import itertools, heapq, random, json, math, platform, os
from PIL import Image, ImageDraw, ImageFont, ImageColor
from fontTools.ttLib import TTFont

HERE=Path(__file__).resolve().parent
OUT=HERE/'assets'; OUT.mkdir(exist_ok=True)
SEED=20270102
rng=random.Random(SEED)

# None = +infinity; finite entries are exact Python integers.
def rows(n, edges, s, rounds=None):
    d=[None]*n; d[s]=0
    hist=[d.copy()]
    for _ in range(n if rounds is None else rounds):
        new=d.copy()
        for u,v,w in edges:
            if d[u] is not None:
                q=d[u]+w
                if new[v] is None or q<new[v]: new[v]=q
        d=new
        hist.append(d.copy())
    return hist

def graph_out(n, edges):
    out=[[] for _ in range(n)]
    for i,(u,v,w) in enumerate(edges): out[u].append((v,w,i))
    return out

def closure(n, edges, starts):
    out=graph_out(n,edges); seen=set(starts); q=deque(starts)
    waves=[sorted(seen)]
    while q:
        nxt=[]
        for _ in range(len(q)):
            u=q.popleft()
            for v,_,_ in out[u]:
                if v not in seen: seen.add(v);q.append(v);nxt.append(v)
        if nxt:waves.append(sorted(nxt))
    return seen,waves

def solve(n,edges,s):
    h=rows(n,edges,s); old=h[n-1]; new=h[n]
    seeds=[v for v in range(n) if new[v] is not None and (old[v] is None or new[v]<old[v])]
    bad,waves=closure(n,edges,seeds)
    # Only finite unaffected vertices participate in tight-edge BFS.
    dist=['-inf' if v in bad else old[v] for v in range(n)]
    pred=[None]*n
    if s not in bad:
        out=graph_out(n,edges); seen={s}; q=deque([s])
        while q:
            u=q.popleft()
            for v,w,i in out[u]:
                if v not in seen and isinstance(dist[v],int) and dist[u]+w==dist[v]:
                    seen.add(v);pred[v]=i;q.append(v)
        assert seen=={i for i,x in enumerate(dist) if isinstance(x,int)}
    return dist,h,seeds,waves,pred

def path_to(n,edges,s,t,dist,pred):
    if not isinstance(dist[t],int):return None
    p=[]; v=t
    while v!=s:
        i=pred[v]; assert i is not None
        u,v0,w=edges[i];assert v==v0
        p.append(i);v=u
        assert len(p)<n
    p.reverse()
    assert sum(edges[i][2] for i in p)==dist[t]
    return p

# Independent oracle: all simple paths (minimum weight) and all simple
# cycles returning to an enumerated start, including self-loops.
# Reachability is separately enumerated by bit masks, not DP distances.
def oracle(n,edges,s):
    out=graph_out(n,edges)
    best=[None]*n; neg=set()
    reach=[]
    for start in range(n):
        seen=1<<start
        while True:
            nextmask=seen
            for u,v,_ in edges:
                if seen>>u&1: nextmask|=1<<v
            if nextmask==seen: break
            seen=nextmask
        reach.append(seen)
    def walk(u,mask,cost):
        if best[u] is None or cost<best[u]:best[u]=cost
        for v,w,_ in out[u]:
            if not (mask>>v&1):walk(v,mask|1<<v,cost+w)
    walk(s,1<<s,0)
    def cyc(start,u,mask,cost):
        for v,w,_ in out[u]:
            if v==start:
                if cost+w<0:neg.add(start)
            elif not (mask>>v&1):
                cyc(start,v,mask|1<<v,cost+w)
    for start in range(n):cyc(start,start,1<<start,0)
    affected=0
    for c in neg:
        if reach[s]>>c&1:affected|=reach[c]
    return ['-inf' if affected>>v&1 else best[v] for v in range(n)]

def greedy(n,edges,s):
    out=graph_out(n,edges);d=[None]*n;d[s]=0;q=[(0,s)];done=set();pops=[]
    while q:
        du,u=heapq.heappop(q)
        if u in done:continue
        done.add(u);pops.append((u,du))
        for v,w,_ in out[u]:
            if v not in done and (d[v] is None or du+w<d[v]):
                d[v]=du+w;heapq.heappush(q,(d[v],v))
    return d,pops

def inplace(n,edges,s):
    d=[None]*n;d[s]=0;hist=[d.copy()]
    for _ in range(n-1):
        for u,v,w in edges:
            if d[u] is not None and (d[v] is None or d[u]+w<d[v]):d[v]=d[u]+w
        hist.append(d.copy())
    return hist

NAMES=['S','A','B','T','C','D','U','X','Y']
base=[(0,1,2),(0,2,5),(2,1,-4),(1,3,2),(2,3,6)]
extra=[(0,4,3),(4,5,2),(5,4,-5),(5,6,4),(7,8,-2),(8,7,0)]
big=base+extra
b,bh,bs,bw,bp=solve(4,base,0)
g,gh,gs,gw,gp=solve(9,big,0)
assert b==[0,1,5,3] and g==[0,1,5,3,'-inf','-inf','-inf',None,None]
assert greedy(4,base,0)[0][3]==4
assert oracle(9,big,0)==g
chain=[(0,1,1),(1,2,2),(2,3,3),(3,4,4)]
chain_rows=rows(5,chain,0,4)
chain_forward=inplace(5,chain,0)
chain_backward=inplace(5,list(reversed(chain)),0)
# Explicit zero-cycle and parallel/self-loop fixtures.
zero=[(0,1,1),(1,2,0),(2,1,0),(2,3,2),(0,3,9)]
zero_d,_,_,_,zero_p=solve(4,zero,0)
assert zero_d==[0,1,1,3]
assert path_to(4,zero,0,3,zero_d,zero_p)==[0,1,3]
fixtures=[(1,[],0),(1,[(0,0,-1)],0),(1,[(0,0,0)],0),(2,[(0,1,4),(0,1,-2)],0),(3,[(0,1,0),(1,1,-1),(0,2,7)],0)]
for n,e,s in fixtures:assert solve(n,e,s)[0]==oracle(n,e,s)
# 4^6 directed non-self edge possibilities on 3 labeled vertices; all sources.
stats=Counter(); groups={}
def check(n,e,s,stats):
    got,h,seed,waves,p=solve(n,e,s)
    want=oracle(n,e,s)
    assert got==want,(n,e,s,got,want)
    if not seed:assert h[n-1]==h[n]
    stats['queries']+=1
    for v,x in enumerate(got):
        k='finite' if isinstance(x,int) else 'unreachable' if x is None else 'affected'
        stats[k]+=1
        if isinstance(x,int):path_to(n,e,s,v,got,p)
    # Independent literal enumeration of all walks up to k on small random subset below.
pairs=[(u,v) for u in range(3) for v in range(3) if u!=v]
for state in itertools.product([None,-1,0,2],repeat=6):
    e=[(u,v,w) for (u,v),w in zip(pairs,state) if w is not None]
    for s in range(3):check(3,e,s,stats)
groups['exhaustive']=dict(stats)
for n in range(1,7):
    st=Counter()
    for _ in range(100):
        e=[(u,v,rng.randint(-5,6)) for u in range(n) for v in range(n) if rng.random()<.30]
        if rng.random()<.25 and n:e.append((rng.randrange(n),rng.randrange(n),rng.randint(-5,6)))
        for s in range(n):check(n,e,s,st)
    groups['random_n'+str(n)]=dict(st)
# Literal path enumeration validates the <=k row semantics independent of oracle.
walk_cases=0; walk_values=0
for _ in range(120):
    n=rng.randint(1,4); e=[(u,v,rng.randint(-3,4)) for u in range(n) for v in range(n) if rng.random()<.35];s=rng.randrange(n)
    out=graph_out(n,e);h=rows(n,e,s,4)
    paths=[(s,0)]
    for k in range(5):
        ref=[None]*n
        for v,w in paths:
            if ref[v] is None or w<ref[v]:ref[v]=w
        assert ref==h[k]
        walk_values+=n
        paths=paths+[(v,c+w) for u,c in paths for v,w,_ in out[u]]
    walk_cases+=1
result=dict(python=platform.python_version(),seed=SEED,scope='Abstract directed integer weighted graph; walks may repeat vertices and edges, no energy constraint or actual game.',base_edges=base,base_dist=b,base_dp=bh,greedy=dict(dist=greedy(4,base,0)[0],pops=greedy(4,base,0)[1]),big_edges=big,big_dp=gh,big_dist=g,big_seeds=gs,big_waves=gw,big_pred=gp,base_path_to_T=path_to(4,base,0,3,b,bp),big_path_to_T=path_to(9,big,0,3,g,gp),cycle_walk_costs=[3+2+4-3*k for k in range(6)],chain_dp=chain_rows,chain_forward=chain_forward,chain_backward=chain_backward,zero_edges=zero,zero_dist=zero_d,zero_pred=zero_p,fixture_results=[dict(n=n,edges=e,dist=solve(n,e,s)[0]) for n,e,s in fixtures],groups=groups,literal_walk_cases=walk_cases,literal_walk_values=walk_values)
(HERE/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('base_dp','big_dp','big_dist','big_seeds','big_waves','groups','literal_walk_values')},ensure_ascii=False,indent=2))

# All figures are original, generated from the same integer fixtures/results.
W=960; BG='#f8fafc'; INK='#172b42'; GRAY='#405771'; BLUE='#104a95'; ORANGE='#a93d08'; GREEN='#08684e'; PALE='#e7edf5'; GRID='#9aafc4'; PURPLE='#72398c'; WHITE='#ffffff'; GOLD='#fff0d6'; MINT='#e2f3ec'
FONT=next(p for p in [os.getenv('BF_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if p and Path(p).is_file())
INDEX=int(os.getenv('BF_FONT_INDEX','2')); CMAP=TTFont(FONT,fontNumber=INDEX).getBestCmap()
def rgb(c):return ImageColor.getrgb(c)
def lum(c):
    v=[q/255 for q in rgb(c)]
    return sum(w*(q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4) for q,w in zip(v,[.2126,.7152,.0722]))
def contrast(a,b):
    l,h=sorted([lum(a),lum(b)]);return (h+.05)/(l+.05)
meta=[]
class Sheet:
    def __init__(self,title,sub=None):
        self.im=Image.new('RGB',(W,3800),BG);self.d=ImageDraw.Draw(self.im);self.boxes=[];self.y=30
        self.txt(36,self.y,title,42);self.y+=75
        if sub:self.note(sub,GRAY)
    def txt(self,x,y,t,size=36,color=INK,anchor=None,back=BG,frame=None):
        t=str(t);assert size>=34 and all(ord(q) in CMAP or q.isspace() for q in t),(t,[q for q in t if ord(q) not in CMAP])
        font=ImageFont.truetype(FONT,size,index=INDEX);b=self.d.textbbox((x,y),t,font=font,anchor=anchor)
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=3800,(t,b)
        if frame:assert frame[0]+4<=b[0] and b[2]<=frame[2]-4 and frame[1]+4<=b[1] and b[3]<=frame[3]-4,(t,b,frame)
        for q in self.boxes:assert min(b[2],q[2])<=max(b[0],q[0]) or min(b[3],q[3])<=max(b[1],q[1]),(t,b,q)
        assert contrast(color,back)>=4.5,(color,back)
        before=self.im.crop(b).tobytes();self.d.text((x,y),t,fill=color,font=font,anchor=anchor);assert self.im.crop(b).tobytes()!=before,t
        self.boxes.append(b)
    def note(self,t,c=INK):
        self.txt(36,self.y,t,35,c);self.y+=56
    def line(self,xy,c=GRID,w=4):self.d.line(xy,fill=c,width=w)
    def arrow(self,a,b,c=BLUE,w=6,head=20):
        self.line([a,b],c,w);dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
        if l:
            ux=dx/l;uy=dy/l;self.d.polygon([b,(b[0]-head*ux+.5*head*uy,b[1]-head*uy-.5*head*ux),(b[0]-head*ux-.5*head*uy,b[1]-head*uy+.5*head*ux)],fill=c)
    def table(self,heads,data,widths):
        for i,row in enumerate([heads]+data):
            x=36;back=PALE if i%2 else BG
            if i%2:self.d.rectangle((36,self.y-3,924,self.y+52),fill=back)
            for t,ww in zip(row,widths):
                self.txt(x+8,self.y,t,34,BLUE if i==0 else INK,back=back,frame=(x,self.y-6,x+ww,self.y+55));x+=ww
            self.y+=64
    def box(self,x,y,w,h,t,color=INK,back=WHITE):
        self.d.rounded_rectangle((x,y,x+w,y+h),radius=12,fill=back,outline=GRID,width=3)
        self.txt(x+w/2,y+h/2,t,36,color,'mm',back=back,frame=(x,y,x+w,y+h))
    def save(self,n,role):
        h=int(self.y+26);assert max(b[3] for b in self.boxes)<h<=3800
        p=f'assets/{n:02}.png';self.im.crop((0,0,W,h)).save(HERE/p)
        meta.append(dict(path=p,type='原创图解与精确整数实验',role=role,width=W,height=h,minimum_font_px=34))

def fmt(x):return '∞' if x is None else '−∞' if x=='-inf' else str(x).replace('-','−')
def edge(s,p,q,w,color=BLUE,label=None,rad=50):
    dx=q[0]-p[0];dy=q[1]-p[1];ln=math.hypot(dx,dy)
    a=(p[0]+rad*dx/ln,p[1]+rad*dy/ln);b=(q[0]-rad*dx/ln,q[1]-rad*dy/ln)
    s.arrow(a,b,color,w=6)
    if label:
        lx,ly=label; t=fmt(w)
        s.d.rounded_rectangle((lx-46,ly-26,lx+46,ly+27),radius=8,fill=BG)
        s.txt(lx,ly,t,34,color,'mm')
def node(s,p,name,back=WHITE,color=INK,rad=49):
    x,y=p;s.d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=back,outline=GRID,width=4)
    s.txt(x,y,name,40,color,'mm',back=back)
def base_graph(s,highlight=(),label_names=True):
    y=s.y;ps={0:(100,y+200),1:(468,y+48),2:(468,y+350),3:(850,y+200)}
    labels=[(255,y+92),(255,y+310),(520,y+205),(662,y+92),(661,y+310)]
    for i,(u,v,w) in enumerate(base):
        c=GREEN if i in highlight else ORANGE if w<0 else BLUE
        edge(s,ps[u],ps[v],w,c,labels[i])
    for i,p in ps.items():node(s,p,NAMES[i])
    s.y=y+430
def flow(s,items):
    x=36;y=s.y;w=180;gap=54
    for i,(t,c) in enumerate(items):
        s.box(x,y,w,84,t,back=c)
        if i<len(items)-1:s.arrow((x+w+4,y+42),(x+w+gap-4,y+42),BLUE)
        x+=w+gap
    s.y+=117

# 1 real graph, routing contrast.
s=Sheet('同一张路线图，两个不同的答案','箭头限定方向；边上的数为净消耗');base_graph(s,bp and [1,2,3]);s.note('绿线：真正最低消耗的路线',GREEN);s.note('S → B → A → T：5 − 4 + 2 = 3');s.note('贪心锁定的 S → A → T：2 + 2 = 4',ORANGE);s.save(1,'核心反例与真实最低路线')
# 2 two paths as receipts.
s=Sheet('为什么更贵的第一步可能更省？')
s.note('纵轴：累计净消耗（体力点）')
y=s.y; X0=145; X1=865; Y0=y+65; Y1=y+445
tr=lambda k,v:(X0+k*(X1-X0)/3,Y1-v*(Y1-Y0)/5)
for v in range(6):
    _,py=tr(0,v);s.line([(X0,py),(X1,py)],GRID,2);s.txt(X0-20,py,str(v),34,GRAY,'rm')
s.line([(X0,Y0),(X0,Y1),(X1,Y1)],INK,4)
for k in range(4):
    px,_=tr(k,0);s.txt(px,Y1+26,str(k),34,GRAY,'mt')
# Actual cumulative sums of explicit edge sequences.
for path,color in [([0,3],BLUE),([1,2,3],GREEN)]:
    vals=[0]
    for i in path:vals.append(vals[-1]+base[i][2])
    pts=[tr(k,v) for k,v in enumerate(vals)]
    s.line(pts,color,7)
    for x0,y0 in pts:s.d.ellipse((x0-8,y0-8,x0+8,y0+8),fill=color)
s.txt(X1,Y1+80,'已经走过的边数',34,GRAY,'rt')
s.y=Y1+144
s.note('蓝色：S-A-T，0 → 2 → 4',BLUE)
s.note('绿色：S-B-A-T，0 → 5 → 1 → 3',GREEN)
s.note('先花 5 点，最终反而比花 2 点起步更省。')
s.save(2,'两条路线累计消耗变化轨迹及终点差异')
# 3 frozen sequence
s=Sheet('一旦锁定，更新机会就失去了','含负边时，以下是错误的贪心版本');s.table(['出队','锁定值','被锁定节点'],[[str(i+1),fmt(d),NAMES[u]] for i,(u,d) in enumerate(greedy(4,base,0)[1])],[185,240,463]);s.note('B 最后才拿到 5，A 已经被锁定。');s.note('B → A 的候选值 1 被忽略。',ORANGE);s.save(3,'实际贪心出队序')
# 4 relax
s=Sheet('松弛：拿新候选和旧记录比一比');s.box(60,s.y,300,120,'B：5');s.box(600,s.y,300,120,'A：2');s.arrow((365,s.y+60),(595,s.y+60),ORANGE);s.txt(480,s.y+20,'−4',34,ORANGE,'mm');s.y+=155;s.note('新候选 = 5 − 4 = 1');s.note('min(旧记录 2, 新候选 1) = 1',GREEN);s.box(310,s.y,340,90,'A：1',back=MINT);s.y+=115;s.save(4,'一次边松弛的算术与更新')
# 5 synchronous row
s=Sheet('第 1 轮只准用一条边','从旧行读取，结果写入新行');s.table(['轮次']+NAMES[:4],[[str(k)]+[fmt(x) for x in bh[k]] for k in range(2)],[170,180,180,180,178]);s.note('A 和 B 已有记录，T 暂时仍不可达。');s.note('本轮不能顺便使用刚写出的 A = 2。');s.save(5,'同步预算首次扩展')
# 6 full table
s=Sheet('一个格子是一笔预算内的最低值','k：最多经过 k 条边');s.table(['k']+NAMES[:4],[[str(k)]+[fmt(x) for x in bh[k]] for k in range(5)],[170,180,180,180,178]);s.note('k=2 时 A 变为 1，T 还是 4。');s.note('下一轮 T 才能使用新的 A = 1。');s.save(6,'真实全部预算层表')
# 7 target candidates
s=Sheet('为什么第 3 轮要看旧值？');s.note('从第 2 轮计算 T 的第 3 轮记录。');s.table(['候选来源','算式','候选值'],[['保留旧 T','4','4'],['A → T','1 + 2','3'],['B → T','5 + 6','11']],[350,300,238]);s.note('取三个候选的最小值 3。',GREEN);s.save(7,'最后一步分解与不走新边的保留项')
# 8 cycle removal
s=Sheet('遇到重复顶点，能不能删掉一圈？')
for t,eq,c in [('净消耗 +2','4 + 2 + 3 = 9',ORANGE),('净消耗 0','4 + 0 + 3 = 7',GRAY),('净消耗 −2','4 − 2 + 3 = 5',GREEN)]:
    s.note(t,c);flow(s,[('入口 4',PALE),('闭合圈',GOLD),('出口 3',PALE)]);s.note(eq,c)
s.note('删一圈都得到 4 + 3 = 7。');s.save(8,'删除正零负闭合游走的对比')
# 9 extended reachable branch
s=Sheet('在同一地图上增加两条支路','有限主线的边完全不变')
y=s.y;ps={'S':(100,y+85),'C':(340,y+85),'D':(610,y+85),'U':(855,y+85)}
edge(s,ps['S'],ps['C'],3,BLUE,(220,y+40));edge(s,ps['C'],ps['D'],2,BLUE,(475,y+40))
s.line([(610,y+135),(610,y+215),(340,y+215)],ORANGE,6);s.arrow((340,y+215),(340,y+137),ORANGE)
s.txt(475,y+252,'−5',34,ORANGE,'mm')
edge(s,ps['D'],ps['U'],4,BLUE,(735,y+40))
for n,p in ps.items():node(s,p,n,back=GOLD if n in ['C','D'] else WHITE)
s.y=y+305;s.note('C 与 D 构成可达负环；U 是下游。')
y=s.y;node(s,(290,y+95),'X');node(s,(660,y+95),'Y')
edge(s,(290,y+65),(660,y+65),-2,ORANGE,(475,y+30),rad=48)
edge(s,(660,y+125),(290,y+125),0,BLUE,(475,y+167),rad=48)
s.y=y+225;s.note('X、Y 也有负环，但没有从 S 来的路。');s.save(9,'扩展图的两条新增支路')
# 10 loop cost actual sequence
s=Sheet('绕一圈少 3，再绕一圈还少 3','S → C，重复 C-D-C，最后 C-D-U')
s.note('纵轴：抵达 U 的净消耗')
values=result['cycle_walk_costs'];y=s.y;X0=160;X1=865;Y0=y+40;Y1=y+430
lo,hi=min(values),max(values)
tr=lambda k,v:(X0+k*(X1-X0)/5,Y1-(v-lo)/(hi-lo)*(Y1-Y0))
for v in [9,6,3,0,-3,-6]:
    _,py=tr(0,v);s.line([(X0,py),(X1,py)],INK if v==0 else GRID,3 if v==0 else 2);s.txt(X0-20,py,fmt(v),34,GRAY,'rm')
s.line([(X0,Y0),(X0,Y1),(X1,Y1)],INK,3)
for k in range(6):
    px,_=tr(k,lo);s.txt(px,Y1+24,str(k),34,GRAY,'mt')
pts=[tr(k,v) for k,v in enumerate(values)]
s.line(pts,GREEN,7)
for x0,y0 in pts:s.d.ellipse((x0-9,y0-9,x0+9,y0+9),fill=GREEN)
s.txt(X1,Y1+77,'重复绕圈次数 k',34,GRAY,'rt')
s.y=Y1+135;s.note('一般式：9 − 3k；k 无上限。',GREEN);s.note('负无穷不是可以走到的一个长度。');s.save(10,'重复负环改变总代价的实际离散曲线')
# 11 nth detection
s=Sheet('第 9 轮，哪些记录真的变小了？','9 个顶点；比较两个完整同步层')
s.table(['点','第 8 轮','第 9 轮','严格下降'],[[NAMES[v],fmt(gh[8][v]),fmt(gh[9][v]),'是' if v in gs else '否'] for v in range(9)],[165,235,235,253]);s.note('种子：'+ '、'.join(NAMES[i] for i in gs),ORANGE);s.save(11,'实际第 n 轮下降种子')
# 12 propagation
s=Sheet('只从下降种子顺着箭头传播','传播不是再求一遍最短距离')
for i,layer in enumerate(gw):
    s.note(('种子' if i==0 else f'第 {i} 批新增')+'：'+'、'.join(NAMES[v] for v in layer),ORANGE if i==0 else GREEN)
    for j,v in enumerate(layer):s.box(45+j*285,s.y,240,85,NAMES[v],back=GOLD if i==0 else MINT)
    s.y+=110
s.note('最终标记：C、D、U。');s.note('没有反向箭头，就不能往回扩散。');s.save(12,'真实下降种子传播波次')
# 13 classified outcomes
s=Sheet('三种结果，不是一句“有负环”')
for title,ids,back,color in [('有限：仍有最小值',[0,1,2,3],MINT,GREEN),('−∞：没有有限下界',[4,5,6],GOLD,ORANGE),('∞：从 S 不可达',[7,8],PALE,GRAY)]:
    s.note(title,color)
    for i,v in enumerate(ids):
        s.box(36+222*i,s.y,206,85,NAMES[v]+'：'+fmt(g[v]),back=back)
    s.y+=120
s.note('回到 T，最低净消耗仍为 3。',GREEN);s.note('可达负环不等于所有目的地都失效。');s.save(13,'针对目的地逐点分类与真实距离值')
# 14 inequalities sum
s=Sheet('负环中不可能所有边都已稳定','假设第 8 层 C、D 的两条边都不降')
s.note('D ≤ C + 2');s.note('C ≤ D − 5');s.line([(36,s.y),(900,s.y)],GRID,4);s.y+=25
s.note('两式相加：C + D ≤ C + D − 3');s.note('消去同一项：0 ≤ −3',ORANGE);s.note('矛盾，至少一条环边还会严格改善。');s.save(14,'为何每个可达负环至少贡献下降种子')
# 15 tight reconstruction
s=Sheet('从有限距离恢复一条真实路线','只沿 d[u] + w = d[v] 的合法边')
base_graph(s,[1,2,3]);s.table(['边','相等式'],[['S → B','0 + 5 = 5'],['B → A','5 − 4 = 1'],['A → T','1 + 2 = 3']],[360,528]);s.save(15,'恢复路径与紧边条件')
# 16 zero cycle
s=Sheet('零权环不会自动毁掉有限答案','但随意选择相等前驱可能绕圈')
y=s.y;ps=[(100,y+120),(350,y+120),(610,y+120),(855,y+120)]
edge(s,ps[0],ps[1],1,BLUE,(225,y+55));edge(s,(350,y+90),(610,y+90),0,GREEN,(480,y+25),rad=48);edge(s,(610,y+150),(350,y+150),0,ORANGE,(480,y+215),rad=48);edge(s,ps[2],ps[3],2,BLUE,(730,y+55))
for i,p in enumerate(ps):node(s,p,NAMES[i])
s.y=y+270;s.note('若 A 选 B 为前驱、B 又选 A，就会循环。');s.note('从 S 搜索紧边，首次到达才记前驱。');s.note('得到 S → A → B → T，代价 3。',GREEN);s.save(16,'零环与前驱树反例')
# 17 in-place order
s=Sheet('原地更新：同一轮能走过多少边？','链：S → A → B → C → D，权为 1,2,3,4')
s.table(['方式','第 1 轮五点'],[['双数组','  '.join(fmt(x) for x in chain_rows[1])],['原地正序','  '.join(fmt(x) for x in chain_forward[1])],['原地逆序','  '.join(fmt(x) for x in chain_backward[1])]],[330,558]);s.note('三者最后都得到 0、1、3、6、10。');s.note('只有双数组每轮准确表示边数预算。');s.save(17,'原地更新边枚举顺序实际对照')
# 18 oracle
s=Sheet('独立核验：不靠另一次同式松弛','枚举所有简单路径与简单负环')
a=groups['exhaustive'];rr={k:sum(groups['random_n'+str(n)].get(k,0) for n in range(1,7)) for k in ['queries','finite','unreachable','affected']}
s.table(['试验','源点查询','目标值'],[['三点穷举',str(a['queries']),str(sum(a[k] for k in ('finite','unreachable','affected')))],['随机 1-6 点',str(rr['queries']),str(sum(rr[k] for k in ('finite','unreachable','affected')))]],[328,280,280])
s.table(['分类','穷举目标数','随机目标数'],[[lab,str(a[key]),str(rr[key])] for lab,key in [('有限','finite'),('不可达','unreachable'),('无下界','affected')]],[300,294,294])
s.note('全部与独立参考一致。',GREEN);s.note(f'另有 {walk_cases} 图字面游走枚举验证行语义。');s.save(18,'独立穷举与随机验证分类计数')
# 19 scope and fixtures
s=Sheet('最小反例也值得单独检查')
s.table(['图结构','起点/目标结果'],[['单点无边','S：0'],['单点负自环','S：−∞'],['单点零自环','S：0'],['两条平行边 4、−2','第二点：−2'],['S 可达负自环','自环点：−∞'],['另一支路代价 7','该目标：7']],[480,408])
s.note('负自环也算一条闭合路线。');s.note('平行边恢复时要记具体边编号。');s.save(19,'自环、平行边与独立分支边界测试')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
assert len(meta)==19
for entry in meta:
    im=Image.open(HERE/entry['path'])
    assert im.size==(entry['width'],entry['height'])
