"""Successive shortest path min-cost assignment with residual reverse arcs."""
from pathlib import Path
from dataclasses import dataclass
from itertools import product
from numbers import Integral
import numpy as np
import random,math,json,os
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('MCF_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PALE='#dce8eb';W=960;meta=[]
@dataclass
class Edge:
    v:int; rev:int; cap:int; cost:int
class Net:
 def __init__(self,n):self.g=[[] for _ in range(n)];self.orig=[]
 def add(self,u,v,cap,cost):
    a=len(self.g[u]);b=len(self.g[v]);self.g[u].append(Edge(v,b,cap,cost));self.g[v].append(Edge(u,a,0,-cost));self.orig.append((u,a,cap,cost));return u,a
 def arcs(self):
    return [(u,i,e.v,e.cap,e.cost) for u,es in enumerate(self.g) for i,e in enumerate(es) if e.cap>0]
 def shortest(self,s,t):
    n=len(self.g);d=[math.inf]*n;d[s]=0;pred=[None]*n;hist=[d[:]];checks=0
    # in-place BF, strict improvements; skip zero capacity
    for _ in range(n-1):
      changed=False
      for u,es in enumerate(self.g):
       if d[u]==math.inf:continue
       for i,e in enumerate(es):
        if not e.cap:continue
        checks+=1;q=d[u]+e.cost
        if q<d[e.v]:d[e.v]=q;pred[e.v]=(u,i);changed=True
      hist.append(d[:])
      if not changed:break
    for u,i,v,cap,cost in self.arcs():
      if d[u]!=math.inf and d[u]+cost<d[v]:raise ValueError('reachable negative cycle')
    if d[t]==math.inf:return None,d,hist,checks
    path=[];v=t;seen={t}
    while v!=s:
      u,i=pred[v];assert u not in seen;seen.add(u);path.append((u,i));v=u
    path.reverse();assert sum(self.g[u][i].cost for u,i in path)==d[t]
    return path,d,hist,checks
 def augment(self,path,delta):
    for u,i in path:
      e=self.g[u][i];assert e.cap>=delta;e.cap-=delta;self.g[e.v][e.rev].cap+=delta
 def flows(self):
    return [(u,self.g[u][i].v,cap-self.g[u][i].cap,cost,cap) for u,i,cap,cost in self.orig]
 def negcycle(self):
    d=[0]*len(self.g)
    for k in range(len(self.g)):
      changed=False
      for u,i,v,cap,cost in self.arcs():
        if d[u]+cost<d[v]:d[v]=d[u]+cost;changed=True
      if not changed:return False
    return True
def construct(A):
    n,m=len(A),len(A[0]);s=0;t=n+m+1;N=Net(t+1)
    for i in range(n):N.add(s,i+1,1,0)
    for i,row in enumerate(A):
      for j,c in enumerate(row):
        if c is not None:N.add(i+1,n+1+j,1,c)
    for j in range(m):N.add(n+1+j,t,1,0)
    return N,s,t
def validated(A,need):
    if need is not None and (isinstance(need,(bool,np.bool_)) or not isinstance(need,Integral) or need<0):
      raise ValueError('need must be None or nonnegative integer')
    try:
      if isinstance(A,(str,bytes)):raise TypeError
      rows=list(A)
      if any(isinstance(row,(str,bytes)) for row in rows):raise TypeError
      rows=[list(row) for row in rows]
    except TypeError as ex:raise ValueError('nonempty rectangular cost matrix required') from ex
    if not rows or not rows[0] or any(len(row)!=len(rows[0]) for row in rows):raise ValueError('nonempty rectangular cost matrix required')
    for row in rows:
      for j,c in enumerate(row):
        if c is None:continue
        if isinstance(c,(bool,np.bool_)) or not isinstance(c,Integral):raise ValueError('cost must be None or integer')
        row[j]=int(c)
    return rows,None if need is None else int(need)
def solve(A,need=None):
    A,need=validated(A,need)
    n,m=len(A),len(A[0]);N,s,t=construct(A);flow=cost=0;logs=[]
    assert not N.negcycle()
    while need is None or flow<need:
      path,d,hist,checks=N.shortest(s,t)
      if path is None:break
      delta=min(N.g[u][i].cap for u,i in path)
      if need is not None:delta=min(delta,need-flow)
      desc=[(u,N.g[u][i].v,N.g[u][i].cost,N.g[u][i].cap) for u,i in path]
      unit=sum(c for u,v,c,a in desc);N.augment(path,delta);flow+=delta;cost+=unit*delta
      fs=N.flows();bal=[0]*len(N.g)
      for u,v,f,c,cap in fs:
        assert 0<=f<=cap;bal[u]-=f;bal[v]+=f
      assert bal[s]==-flow and bal[t]==flow and all(bal[i]==0 for i in range(1,t))
      assert cost==sum(f*c for u,v,f,c,a in fs);assert not N.negcycle()
      logs.append({'path':desc,'delta':delta,'increment':unit*delta,'flow':flow,'cost':cost,'dist':[None if x==math.inf else x for x in d],'passes':[[None if x==math.inf else x for x in row] for row in hist],'checks':checks,'flows':fs,'residual':N.arcs()})
    matches=[(u-1,v-n-1,c) for u,v,f,c,a in N.flows() if 1<=u<=n and n+1<=v<=n+m and f]
    return {'flow':flow,'cost':cost,'feasible':need is None or flow==need,'matches':matches,'logs':logs,'residual':N.arcs(),'flows':N.flows()}
def brute(A):
    n,m=len(A),len(A[0]);best={}
    def walk(i,used,k,cost):
      if i==n:best[k]=min(cost,best.get(k,math.inf));return
      walk(i+1,used,k,cost)
      for j,c in enumerate(A[i]):
        if c is not None and j not in used:walk(i+1,used|{j},k+1,cost+c)
    walk(0,set(),0,0);return best
def greedy(A):
    used_i=set();used_j=set();out=[]
    for c,i,j in sorted((c,i,j) for i,row in enumerate(A) for j,c in enumerate(row) if c is not None):
      if i not in used_i and j not in used_j:
        used_i.add(i);used_j.add(j);out.append((i,j,c))
    return len(out),sum(c for i,j,c in out),out
A=[[1,4],[2,100]];toy=solve(A);assert toy['cost']==6 and toy['flow']==2
bad=[[1,4],[2,100]]
# explicitly load the bad full greedy matching as original flows to observe a negative residual cycle
N,s,t=construct(bad)
for i,j in [(0,0),(1,1)]:
    p=[]
    for u,v in [(s,i+1),(i+1,3+j),(3+j,t)]:
      k=next(k for k,e in enumerate(N.g[u]) if e.v==v and e.cap>0);p.append((u,k))
    N.augment(p,1)
assert N.negcycle()
sparse=[[1,None],[2,None]];infeas=solve(sparse,2);maxs=solve(sparse)
A3=[[4,1,9],[2,7,3],[8,5,2]];r3=solve(A3)
rr6=random.Random(111);A6=[[rr6.randint(1,30) for j in range(6)] for i in range(6)];r6=solve(A6);g6=greedy(A6);assert r6['cost']==brute(A6)[6]
rr=random.Random(20270102);cases=demands=negcases=greedy_fewer=greedy_costlier=greedy_equal=0
for _ in range(180):
    n=rr.randint(1,5);m=rr.randint(1,5)
    a=[[None if rr.random()<.22 else rr.randint(-5,25) for j in range(m)] for i in range(n)]
    # DAG initial network no cycle even with negative original costs
    if any(c is not None and c<0 for row in a for c in row):negcases+=1
    ref=brute(a);k=max(ref);z=solve(a);assert z['flow']==k and z['cost']==ref[k]
    for need in range(min(n,m)+2):
      q=solve(a,need);kk=min(k,need);assert q['flow']==kk and q['cost']==ref[kk] and q['feasible']==(need<=k);demands+=1
    g=greedy(a)
    if g[0]<k:greedy_fewer+=1
    elif g[1]>ref[k]:greedy_costlier+=1
    else:assert g[1]==ref[k];greedy_equal+=1
    cases+=1
invalid=[([[1]],1.5),([[1]],-1),([[1]],True),([[1]],np.bool_(False)),([[1]],float('nan')),([[1]],np.int64(-1)),([],None),([[]],None),([[1,2],[3]],None),([[float('nan')]],None),([[1.5]],None),([[True]],None),([[np.bool_(True)]],None),([['1']],None),(1,None),([[float('inf')]],None)]
rejected=0
for a,need in invalid:
    try:solve(a,need)
    except ValueError:rejected+=1
    else:raise AssertionError((a,need))
legal=0
for a,need,flow,cost,ok in [([[1]],0,0,0,True),([[None]],1,0,0,False),([[-3]],1,1,-3,True),([[np.int64(-4)]],np.uint64(1),1,-4,True),([[np.uint64(2**64-1)]],np.int32(1),1,2**64-1,True),([[10**400]],1,1,10**400,True),([[-10**400]],1,1,-10**400,True),([[1]],10**400,1,1,False)]:
    q=solve(a,need);assert (q['flow'],q['cost'],q['feasible'])==(flow,cost,ok);legal+=1
r={'toy':{'matrix':A,'greedy':greedy(A),'optimal':toy,'fixed1':solve(A,1)},'sparse':{'matrix':sparse,'fixed2':infeas,'max':maxs},'matrix3':{'matrix':A3,'optimal':r3,'fixed_costs':[solve(A3,k)['cost'] for k in range(4)]},'matrix6':{'matrix':A6,'optimal':r6,'greedy':g6},'bad_full_negative_cycle':True,'oracle':{'random_matrices':cases,'fixed_demands':demands,'negative_original_cases':negcases,'greedy_fewer':greedy_fewer,'greedy_costlier_same_flow':greedy_costlier,'greedy_equal':greedy_equal,'invalid_input_rejections':rejected,'legal_contract_cases':legal}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,2400),BG);self.d=ImageDraw.Draw(self.im);self.box=[];self.sizes=[];self.text(title,44,26,46);self.y=100
    if sub:self.text(sub,44,self.y,34,GRAY);self.y+=72
 def text(self,s,x,y,size=36,c=INK):
    f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),str(s),font=f,anchor='lt');assert b[0]>=0 and b[2]<=W and b[1]>=0 and b[3]<2400,(s,b)
    assert all(b[2]<=a[0] or a[2]<=b[0] or b[3]<=a[1] or a[3]<=b[1] for a in self.box),(s,b)
    self.box.append(b);self.sizes.append(size);self.d.text((x,y),str(s),font=f,fill=c,anchor='lt')
 def line(self,p,c=INK,width=4):self.d.line(p,fill=c,width=width,joint='curve')
 def arrow(self,a,b,c=BLUE,width=6):
    self.line([a,b],c,width);dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy);ux=dx/l;uy=dy/l
    self.d.polygon([b,(b[0]-ux*20-uy*10,b[1]-uy*20+ux*10),(b[0]-ux*20+uy*10,b[1]-uy*20-ux*10)],fill=c)
 def note(self,s,c=INK):self.text(s,44,self.y,34,c);self.y+=55
 def table(self,heads,rows,widths):
    xs=[40]
    for ww in widths:xs.append(xs[-1]+ww)
    yy=self.y
    for i,a in enumerate(heads):self.text(a,xs[i]+8,yy,34,BLUE)
    yy+=56
    for j,row in enumerate(rows):
      if j%2==0:self.d.rectangle((40,yy-8,920,yy+46),fill='#e8efee')
      for i,a in enumerate(row):self.text(str(a),xs[i]+8,yy,34)
      yy+=61
    self.y=yy+12
 def graph(self,arcs,focus=(),labels=False):
    top=self.y+45; pos=[(100,top+200),(320,top+70),(320,top+330),(640,top+70),(640,top+330),(860,top+200)]
    for u,v,c in arcs:
      a,b=pos[u],pos[v];dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy);ux=dx/l;uy=dy/l
      aa=(a[0]+ux*39,a[1]+uy*39);bb=(b[0]-ux*39,b[1]-uy*39);color=ORANGE if (u,v) in focus and c<0 else GREEN if (u,v) in focus else GRAY
      self.arrow(aa,bb,color,7 if (u,v) in focus else 3)
      if labels and u in (1,2) and v in (3,4):
        f=.34 if (u,v)==(1,4) else .66 if (u,v)==(2,3) else .50
        xx=a[0]+dx*f;yy=a[1]+dy*f
        if u==1 and v==3:yy-=52
        elif u==2 and v==4:yy+=18
        elif u==1 and v==4:xx-=16;yy+=17
        else:xx-=15;yy-=48
        self.text(str(c),int(xx)-10,int(yy),34,BLUE)
    for i,(x,y) in enumerate(pos):
      self.d.ellipse((x-34,y-34,x+34,y+34),fill=BG,outline=INK,width=4);self.text(['S','A','B','X','Y','T'][i],x-12,y-19,42)
    self.y=top+405
 def save(self,n,role):
    hh=int(self.y+32);assert max(b[3] for b in self.box)<hh
    for b in self.box:assert max(hi-lo for lo,hi in self.im.crop(b).getextrema())>15,(role,b)
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'原创网络与实际计算图','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
names=['S','A','B','X','Y','T'];orig=[(u,v,c) for u,v,f,c,cap in toy['logs'][0]['flows']]
p1=toy['logs'][0];p2=toy['logs'][1]
sht=Sheet('两个任务，两种分配','目标完成2项；每人最多1项');sht.table(['工人','任务X','任务Y'],[['A','1','4'],['B','2','100']],[200,320,330]);sht.note('如果先选最便宜的1，剩下100。',ORANGE);sht.note('交换后改为4与2，合计6。',GREEN);sht.save(1,'贯穿任务成本问题')
sht=Sheet('为什么局部最便宜不等于全局','两种完整安排的实际成本');sht.table(['方案','A','B','总成本'],[['局部贪心','X=1','Y=100','101'],['全局最小','Y=4','X=2','6']],[220,220,220,190]);sht.save(2,'两种完整分配逐项比较')
sht=Sheet('分配问题变成流网络','所有箭头容量1；S发出任务名额，T收集');sht.graph(orig,labels=False);sht.note('A、B为工人；X、Y为任务。');sht.note('交叉连线没有额外节点。');sht.note('边S→工人和任务→T单位费用0。');sht.save(3,'实际源工人任务汇四层网络')
sht=Sheet('每条可行边还有费用','工人到任务边容量均为1');sht.table(['边','单位费用','初始可用量'],[['A→X','1','1'],['A→Y','4','1'],['B→X','2','1'],['B→Y','100','1']],[260,270,320]);sht.save(4,'实际中间边的费用与容量')
sht=Sheet('第一步：最便宜的路径','S→A→X→T，费用1');sht.graph(orig,[(u,v) for u,v,c,cap in p1['path']]);sht.note('一单位流：A已分配X。',GREEN);sht.save(5,'实际首次最短增广路径')
sht=Sheet('残量改变：已用边可以撤销','仅看A与X这条中间边');sht.table(['方向','残余容量','单位费用'],[['A→X','0','+1'],['X→A','1','−1']],[280,280,280]);sht.note('反向边表示撤回旧分配并退回成本。');sht.save(6,'实际反向残量容量与负费用')
sht=Sheet('第二步：不是只看B→Y','首次流后：灰色可走，绿色选中，橙色退款');sht.graph([(u,v,c) for u,i,v,cap,c in p1['residual']],[(u,v) for u,v,c,cap in p2['path']]);sht.note('S→B→X→A→Y→T。');sht.save(7,'第二次实算残量路径含撤销')
sht=Sheet('这一次增广的边费用','原路径中的A→X会被撤销');sht.table(['残量边','单位费用','实际变化'],[[names[u]+'→'+names[v],str(c),'撤回1' if c<0 else '增1'] for u,v,c,cap in p2['path']],[260,240,340]);sht.note(f'新增成本合计 {p2["increment"]}；总成本1+5=6。');sht.save(8,'第二次增广有符号费用逐项核算')
sht=Sheet('最后真正存在的原图流','仍是两个合法独立分配');sht.graph(orig,[(u,v) for u,v,f,c,cap in p2['flows'] if f]);sht.note('A→Y，B→X；A→X已经为0。');sht.save(9,'最终实际原图流高亮')
sht=Sheet('费用账本只计原图实际流','每条中间边的实际流量和费用');sht.table(['中间边','流量','贡献'],[[names[u]+'→'+names[v],str(f),f'{f}×{c}={f*c}'] for u,v,f,c,cap in p2['flows'] if u in (1,2) and v in (3,4)],[260,240,340]);sht.note('总费用为6，不需再扣一遍反向边。');sht.save(10,'最终四条中间边的真实费用账本')
sht=Sheet('流量守恒让分配有效','中间节点流入量等于流出量');fs=p2['flows'];sht.table(['节点','流入','流出'],[[names[v],sum(f for u,w,f,c,a in fs if w==v),sum(f for u,w,f,c,a in fs if u==v)] for v in [0,1,2,3,4,5]],[260,280,300]);sht.note('源S净流出2、汇T净流入2。');sht.save(11,'实际原网络各节点流入流出数')
sht=Sheet('Bellman–Ford如何传播费用','第二次残量网；每轮按邻接表就地松弛');sht.table(['轮','S','A','B','X','Y','T'],[[str(i)]+['∞' if x is None else str(x) for x in d] for i,d in enumerate(p2['passes'])],[100,125,125,125,125,125,125]);sht.note('汇点最短费用5；存在负费用反向边。');sht.save(12,'真实第二次最短路各轮距离')
sht=Sheet('同一网络，不同需求','最小费用并不自动等于最多任务');sht.table(['要求','实际完成','最小费用'],[['0项','0','0'],['1项','1','1'],['2项','2','6'],['最大流','2','6']],[260,270,320]);sht.save(13,'固定需求与最大流实际差别')
sht=Sheet('有人会做，不等于任务都能完成','两人都只能做X；Y无可行边');sht.table(['工人','X','Y'],[['A','1','不可'],['B','2','不可']],[210,300,340]);sht.note('要求2项：不可行，最多1项。',ORANGE);sht.note('最小费用最大流：1项，费用1。');sht.save(14,'实际固定需求不可行反例')
sht=Sheet('错误的满流仍可能降价','贪心A→X、B→Y已满2项');sht.table(['残量循环边','单位费用'],[['X→A','−1'],['A→Y','+4'],['Y→B','−100'],['B→X','+2']],[470,370]);sht.note('循环总费用 = −95；流量仍为2。');sht.note('说明费用101的原分配不是最优。');sht.save(15,'实际错误满流的负费用残量环')
sht=Sheet('负费用不代表负费用环','首次最优流后的距离给出势能');dist=p2['dist'];ar=[(u,v,c,c+dist[u]-dist[v]) for u,i,v,cap,c in p1['residual'] if dist[u] is not None and dist[v] is not None]
sht.table(['边','原费用','重标后'],[[names[u]+'→'+names[v],str(c),str(cp)] for u,v,c,cp in ar],[280,280,280]);sht.note('同一源汇路径的势能差相同。');sht.save(16,'实际首次残量网的非负重标权')
sht=Sheet('三人三任务：不同需求的费用','成本矩阵为人工数据');sht.table(['工人','X','Y','Z'],[[str(i+1)]+[str(v) for v in row] for i,row in enumerate(A3)],[180,210,210,240]);sht.note('完成0、1、2、3项的最小费用：');sht.note(', '.join(map(str,r['matrix3']['fixed_costs'])));sht.save(17,'三阶实际最小费用随需求')
sht=Sheet('六人六任务的实际小实验','固定种子111，费用1至30');sht.table(['人','1','2','3','4','5','6'],[[str(i+1)]+[str(c) for c in row] for i,row in enumerate(A6)],[120,120,120,120,120,120,120]);sht.note(f'贪心{g6[0]}项，费用{g6[1]}；最优{r6["flow"]}项，费用{r6["cost"]}。');sht.save(18,'实际6×6矩阵贪心与最小费用匹配')
sht=Sheet('180份随机矩阵的实际对照','枚举所有可行分配；含缺边及负费用');sht.table(['贪心结果与最优相比','次数'],[['完成更少任务',greedy_fewer],['同数量但费用更高',greedy_costlier],['数量与费用均相同',greedy_equal],['最小费用流正确',cases],['固定需求逐个核验',demands]],[610,230]);sht.note('不是现实工人或实际调度数据。');sht.save(19,'真实随机枚举oracle与贪心失败分类')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False,indent=2))

