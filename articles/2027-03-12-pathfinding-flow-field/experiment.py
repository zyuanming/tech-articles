"""Goal-based discrete flow fields. All images and numeric experiments original."""
from pathlib import Path
from collections import deque
import heapq,json,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
from PIL import Image
P=Path(__file__).resolve().parent; O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';font_manager.fontManager.addfont(font);plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False})
BLUE='#176b91';GREEN='#237b5b';ORANGE='#ad5b29';RED='#a53c46';GRAY='#677380';DARK='#34454e';PURPLE='#8253ac'
D4=((0,-1),(1,0),(0,1),(-1,0)); D8=D4+((1,-1),(1,1),(-1,1),(-1,-1))
def grid(w,h,blocked=(),special=None):
 a=np.ones((h,w),int)
 for x,y in blocked:a[y,x]=0
 for (x,y),v in (special or {}).items():a[y,x]=v
 return a
def nodes(a):return [(x,y) for y in range(a.shape[0]) for x in range(a.shape[1]) if a[y,x]]
def openat(a,p):x,y=p;return 0<=y<a.shape[0] and 0<=x<a.shape[1] and a[y,x]>0
def adjacent(a,p,diagonal=False,corner=False):
 x,y=p
 for dx,dy in (D8 if diagonal else D4):
  q=(x+dx,y+dy)
  if not openat(a,q):continue
  if dx and dy and not corner and not (openat(a,(x+dx,y)) and openat(a,(x,y+dy))):continue
  yield q
def edge(a,p,q,diag=False):return int(a[q[1],q[0]])*(14 if diag and p[0]!=q[0] and p[1]!=q[1] else 10 if diag else 1)
def reverse(a,g,diag=False,weighted=False,corner=False):
 ds={g:0}; settled=[];h=[(0,g)]
 while h:
  d,q=heapq.heappop(h)
  if d!=ds[q]:continue
  settled.append(q)
  for p in adjacent(a,q,diag,corner):
   c=edge(a,p,q,diag) if weighted or diag else 1;new=d+c
   if new<ds.get(p,math.inf):ds[p]=new;heapq.heappush(h,(new,p))
 return ds,settled
def bfs(a,g,stop=None):
 ds={g:0}; Q=deque([g]);settled=[]
 while Q:
  p=Q.popleft();settled.append(p)
  if p==stop:break
  for q in adjacent(a,p):
   if q not in ds:ds[q]=ds[p]+1;Q.append(q)
 return ds,settled
def policy(a,ds,g,diag=False,weighted=False,corner=False):
 choices={}
 for p,d in ds.items():
  if p==g:continue
  options=[q for q in adjacent(a,p,diag,corner) if q in ds and (edge(a,p,q,diag) if weighted or diag else 1)+ds[q]==d]
  assert options;choices[p]=options
 return choices
def path(choices,p,g):
 seq=[p];seen=set()
 while p!=g:
  assert p not in seen;seen.add(p);p=choices[p][0];seq.append(p)
 return seq
def allpairs(a,g,diag=False,weighted=False,corner=False):
 # Independent forward edge construction by examining every pair of vertices; all-pairs Floyd–Warshall.
 ns=nodes(a);N=len(ns);mat=np.full((N,N),np.inf);np.fill_diagonal(mat,0)
 for i,(x,y) in enumerate(ns):
  for j,(u,v) in enumerate(ns):
   dx,dy=abs(x-u),abs(y-v)
   if dx+dy==1:mat[i,j]=int(a[v,u])*(10 if diag else 1) if weighted or diag else 1
   elif diag and dx==dy==1 and (corner or (a[y,u] and a[v,x])):mat[i,j]=14*int(a[v,u])
 for k in range(N):mat=np.minimum(mat,mat[:,k,None]+mat[None,k,:])
 return {p:int(mat[i,ns.index(g)]) for i,p in enumerate(ns) if np.isfinite(mat[i,ns.index(g)])}
# Fixed main map: isolated corner and wall with one gap.
a=grid(10,8,[(1,0),(0,1)]+[(4,y) for y in range(8) if y!=5]);g=(8,2);starts=[(1,2),(1,4),(2,7),(8,7)];ds,order=bfs(a,g);assert ds==reverse(a,g)[0]==allpairs(a,g);choices=policy(a,ds,g);paths=[path(choices,p,g) for p in starts];dist=[ds[p] for p in starts]
shared=len(order);separate=sum(len(bfs(a,p,g)[1]) for p in ds);lookup={p:len(bfs(a,p,g)[1]) for p in ds};tie=next(p for p in sorted(choices) if len(choices[p])>1 and 0<p[0]<9 and 0<p[1]<7)
# Entry cost model: mud across middle path, cheap bypass.
b=grid(5,3,special={(2,1):8});gb=(4,1);sb=(1,1);db,settled=reverse(b,gb,weighted=True);assert db==allpairs(b,gb,weighted=True);pb=policy(b,db,gb,weighted=True);wb=path(pb,sb,gb);unw,_=bfs(b,gb);ub=path(policy(b,unw,gb),sb,gb)
trap=min(adjacent(b,sb),key=lambda p:db[p]);assert trap not in pb[sb];minopts=[(q,int(b[q[1],q[0]]),db[q]) for q in adjacent(b,sb)];cost=lambda a,p:sum(int(a[y,x]) for x,y in p[1:]);assert cost(b,wb)==db[sb]
# Direction of entry costs: single directed edge costs differ.
c=grid(3,1,special={(1,0):7,(2,0):2});gc=(2,0);dc,_=reverse(c,gc,weighted=True);assert dc==allpairs(c,gc,weighted=True)
# Diagonal corner case: diagonal destination separated by touching obstacles.
d=grid(3,3,[(1,0),(0,1)]);gd=(1,1);sd=(0,0);strict,_=reverse(d,gd,diag=True);loose,_=reverse(d,gd,diag=True,corner=True);assert sd not in strict and loose[sd]==14
# Close gap, compute changed connectivity.
cl=a.copy();cl[5,4]=0;dcl,_=bfs(cl,g);assert dcl==allpairs(cl,g)
# Random validation includes blocked cells, weighted directed edges and no corner cutting.
rng=np.random.default_rng(20261231);checks=[]
for i in range(40):
 m=rng.integers(1,9,size=(5,7));m[rng.random(m.shape)<.27]=0;gg=(6,4);m[4,6]=1
 diag=bool(i%2); dd,_=reverse(m,gg,diag,True); oracle=allpairs(m,gg,diag,True);assert dd==oracle;pp=policy(m,dd,gg,diag,True)
 for s in dd:
  route=path(pp,s,gg);assert sum(edge(m,p,q,diag) for p,q in zip(route,route[1:]))==dd[s]
 checks.append({'case':i+1,'diagonal':diag,'walkable':len(nodes(m)),'reachable':len(dd),'unreachable':len(nodes(m))-len(dd),'oracle_mismatches':0})
def serial(ds):return [{'xy':p,'d':v} for p,v in sorted(ds.items())]
R={'main':{'map':a.tolist(),'goal':g,'starts':starts,'distances':dist,'paths':paths,'field':serial(ds),'shared_pops':shared,'separate_pops':separate,'separate_queries':len(ds),'tie':tie,'tie_options':choices[tie],'closed_gap_reachable':len(dcl)},'weighted':{'map':b.tolist(),'start':sb,'goal':gb,'field':serial(db),'unweighted_path':ub,'unweighted_actual_cost':cost(b,ub),'weighted_path':wb,'weighted_cost':db[sb],'min_distance_only_neighbor':trap,'neighbor_options':minopts},'entry_cost_direction':{'map':c.tolist(),'field':serial(dc)},'diagonal':{'map':d.tolist(),'loose_start_cost':loose[sd],'strict_start_reachable':sd in strict},'random':{'seed':20261231,'cases':checks,'total_walkable':sum(q['walkable'] for q in checks),'total_reachable':sum(q['reachable'] for q in checks)},'versions':{'numpy':np.__version__,'matplotlib':matplotlib.__version__}}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in R.items() if k!='random'},ensure_ascii=False,indent=2));print({k:v for k,v in R['random'].items() if k!='cases'})
meta=[]
def fig(title,size=(6.4,5.4)):
 f,ax=plt.subplots(figsize=size);ax.set_title(title,pad=12);return f,ax
def mapdraw(ax,a,g=None,ds=None,threshold=None,costs=False,coords=False):
 H,W=a.shape;ax.set(xlim=(-.5,W-.5),ylim=(H-.5,-.5),aspect='equal');ax.set_xticks(range(W) if coords else []);ax.set_yticks(range(H) if coords else []);ax.tick_params(length=0,labelsize=15)
 for y in range(H):
  for x in range(W):
   p=x,y;v=a[y,x];color='white'
   if v==0:color=DARK
   elif costs and v!=1:color='#ead0af'
   elif ds is not None and p in ds and (threshold is None or ds[p]<=threshold):color=plt.cm.Blues(.18+.58*ds[p]/max(max(ds.values()),1))
   elif ds is not None and threshold is None and p not in ds:color='#e1e4e4'
   ax.add_patch(Rectangle((x-.5,y-.5),1,1,facecolor=color,edgecolor='#c6ced2',lw=.8))
   if ds is not None and p in ds and (threshold is None or ds[p]<=threshold):ax.text(x,y,str(ds[p]),ha='center',va='center',fontsize=17,color='white' if ds[p]>.62*max(ds.values()) else DARK)
   elif ds is not None and v and threshold is None:ax.text(x,y,'×',ha='center',va='center',color=GRAY,fontsize=18)
   if costs and v:ax.text(x,y,str(v),ha='center',va='center',fontsize=22,color=DARK)
 if g is not None:ax.add_patch(Rectangle((g[0]-.49,g[1]-.49),.98,.98,fill=False,edgecolor=GREEN,lw=3))
 if g is not None and ds is None and not costs:ax.text(g[0],g[1]-.3,'终',ha='center',va='center',color=GREEN,fontsize=15,fontweight='bold')
 for s in ax.spines.values():s.set_visible(False)
def arrows(ax,choices,scale=.33,col=BLUE):
 for (x,y),opts in choices.items():
  u,v=opts[0];ax.annotate('',xy=(x+scale*(u-x),y+scale*(v-y)),xytext=(x-scale*.7*(u-x),y-scale*.7*(v-y)),arrowprops=dict(arrowstyle='-|>',lw=1.7,color=col,shrinkA=0,shrinkB=0))
def routes(ax,paths,colors):
 for i,(p,col) in enumerate(zip(paths,colors)):
  xy=np.array(p,float);off=(i-(len(paths)-1)/2)*.09;ax.plot(xy[:,0]+off,xy[:,1]+off,'o-',lw=2.8,ms=3.5,color=col,alpha=.9);ax.scatter(*xy[0],s=100,marker='o',c=col,edgecolors='white',zorder=5)
def save(f,n,role):
 f.tight_layout(pad=.6);p=O/f'{n:02}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
 with Image.open(p) as im:im.load();meta.append({'path':'assets/'+p.name,'width':im.width,'height':im.height,'role':role,'type':'原创网格数值实验图','minimum_font_px':31})
cols=[BLUE,ORANGE,PURPLE,RED]
f,t=fig('四个起点，一处目标');mapdraw(t,a,g);routes(t,paths,cols);save(f,1,'四条真实最短路径共享唯一缺口并逐渐汇合')
f,t=fig('先规定这张地图的走法');mapdraw(t,a,g,coords=True);t.scatter(*np.array(starts).T,color=BLUE,s=90);t.set_xlabel('列 x');t.set_ylabel('行 y');save(f,2,'主例坐标、可走四邻格、墙与孤立角格')
f,t=fig('直奔目标，会撞上墙');mapdraw(t,a,g);p=starts[0];t.scatter(*p,c=BLUE,s=100);t.annotate('',xy=g,xytext=p,arrowprops=dict(arrowstyle='-|>',lw=3,color=RED));t.text(4,2.8,'墙',ha='center',color='white',fontsize=22);save(f,3,'只按目标的几何方向移动会穿越墙')
f,ts=plt.subplots(2,1,figsize=(6.4,9.7))
for t,k in zip(ts,[3,9]):mapdraw(t,a,g,ds,k);t.set_title(f'反向搜索：距离 ≤ {k}',fontsize=23)
save(f,4,'BFS早期和绕过缺口后的实际已确定层')
f,t=fig('每个可达格，到目标还剩多少步');mapdraw(t,a,g,ds,coords=True);save(f,5,'主网格各格完整反向BFS距离与不可达孤立格')
f,t=fig('只保留下一步的方向');mapdraw(t,a,g);arrows(t,choices);t.text(0,0,'×',ha='center',va='center',color=GRAY,fontsize=21);save(f,6,'从距离场导出共享局部下一步箭头')
f,t=fig('同样短的路，可能不止一条',(5.5,4.9));x,y=tie;mini=a[y-1:y+2,x-1:x+2];local={(px-x+1,py-y+1):val for (px,py),val in ds.items() if x-1<=px<=x+1 and y-1<=py<=y+1};mapdraw(t,mini,ds=local);t.add_patch(Rectangle((.5,.5),1,1,fill=False,edgecolor=ORANGE,lw=3))
for u,v in choices[tie]:t.annotate('',xy=(1+.82*(u-x),1+.82*(v-y)),xytext=(1+.22*(u-x),1+.22*(v-y)),arrowprops=dict(arrowstyle='-|>',color=ORANGE,lw=3))
save(f,7,'主例(1,1)有两个等距最优下一步')
f,t=fig('从起点出发，每步剩余距离减1',(6.5,3.8));p=paths[0];t.plot(range(len(p)),[ds[q] for q in p],'o-',c=BLUE,lw=2);t.set(xlabel='已走步数',ylabel='到目标剩余步数',xticks=[0,3,6,9,13],yticks=[0,3,6,9,13]);t.grid(alpha=.15);save(f,8,'沿主例第一条真实路径的距离严格下降保证终止')
f,t=fig('缺口封住，箭头必须重新计算');mapdraw(t,cl,g,dcl);save(f,9,'关闭唯一通道后的重算距离与不可达区域')
f,t=fig('进入泥地花8，普通格花1',(6.3,3.6));mapdraw(t,b,gb,costs=True);t.add_patch(Rectangle((.51,.51),.98,.98,fill=False,edgecolor=BLUE,lw=3));save(f,10,'加权例费用是进入目标格的费用，非停留成本')
f,t=fig('三步直走花10，五步绕路只花5',(6.3,3.6));mapdraw(t,b,gb);t.add_patch(Rectangle((1.5,.5),1,1,facecolor='#ead0af',edgecolor=GRAY));routes(t,[ub,wb],[ORANGE,BLUE]);t.text(2,1.36,'泥地',ha='center',color=ORANGE,fontsize=18);save(f,11,'同起终点按步数最短与费用最小的两条真实路径')
f,t=fig('距离场改为最小剩余费用',(6.3,3.6));mapdraw(t,b,gb,db);t.add_patch(Rectangle((.5,.5),1,1,fill=False,edgecolor=ORANGE,lw=3));save(f,12,'进入费用模型真实反向Dijkstra积分场')
f,t=fig('下一步要比较：进入费用 + 剩余费用',(6.6,3.8));names=['上','右（泥地）','下','左'];xx=np.arange(4);enter=np.array([z[1] for z in minopts]);rest=np.array([z[2] for z in minopts]);t.bar(xx,enter,color=ORANGE,label='进入');t.bar(xx,rest,bottom=enter,color=BLUE,label='剩余');t.set_xticks(xx,names);t.legend(loc='upper left',frameon=False,fontsize=16);t.set_ylim(0,12)
for i,v in enumerate(enter+rest):t.text(i,v+.2,str(v),ha='center',fontsize=18)
save(f,13,'实际四个邻点的立即费用与未来费用相加，不能只选最小D')
f,t=fig('反向扩展，仍用正向费用',(6.4,4.0));mapdraw(t,c);t.set_ylim(1.8,-.75)
for x,v in enumerate([1,7,2]):t.text(x,-.23,f'进入 {v}',ha='center',fontsize=17,color=GRAY);t.text(x,.27,f'D={dc[(x,0)]}',ha='center',fontsize=20,color=BLUE)
for x,v in [(0,7),(1,2)]:t.annotate('',xy=(x+.85,.68),xytext=(x+.15,.68),arrowprops=dict(arrowstyle='-|>',lw=2.5,color=ORANGE));t.text(x+.5,.98,str(v),ha='center',color=ORANGE,fontsize=18)
for x in [0,1]:t.annotate('',xy=(x+.15,1.25),xytext=(x+.85,1.25),arrowprops=dict(arrowstyle='-|>',lw=2.5,color=GREEN,linestyle='--'))
t.text(.5,1.63,'正向移动',ha='center',color=ORANGE,fontsize=17);t.text(1.5,1.63,'搜索扩展',ha='center',color=GREEN,fontsize=17)
save(f,14,'三格方向性入格费用与反向Dijkstra更新例：橙色正向移动、绿色虚线反向搜索')
f,ts=plt.subplots(1,2,figsize=(6.8,3.8))
for t,ok in zip(ts,[True,False]):
 mapdraw(t,d,gd);t.scatter(*sd,s=100,c=BLUE);t.annotate('',xy=gd,xytext=sd,arrowprops=dict(arrowstyle='-|>',lw=3,color=ORANGE if ok else RED,linestyle='-' if ok else '--'));t.set_title('允许穿角：14' if ok else '禁止穿角：不可达',fontsize=18)
 if not ok:t.text(.5,.5,'×',color=RED,fontsize=37,fontweight='bold',ha='center',va='center',zorder=10,bbox=dict(facecolor='white',edgecolor='none',pad=.1))
save(f,15,'相邻障碍夹角限制使可达性改变，整数14对角步长')
f,t=fig('同一目标：70个起点的实际出队量',(6.4,3.9));vals=[shared,separate];t.barh([0,1],vals,color=[BLUE,ORANGE]);t.set_yticks([0,1],['一次反向BFS','各自BFS到目标']);t.set_xlim(0,3100);t.set_xlabel('节点出队次数');
for i,v in enumerate(vals):t.text(v+35,i,str(v),va='center',fontsize=19)
save(f,16,'主例实际统计一次与70个早停单源BFS节点出队量，非计时')
f,t=fig('40组随机加权地图：独立算法验证',(6.4,3.9));xx=np.arange(1,41);t.plot(xx,[q['walkable'] for q in checks],'o-',color=GRAY,ms=3,label='自由格');t.plot(xx,[q['reachable'] for q in checks],'o-',color=GREEN,ms=3,label='可达格');t.set(ylim=(0,36),xlabel='随机试验编号',ylabel='格数');t.legend(frameon=False,fontsize=15,loc='lower left');t.grid(alpha=.13);save(f,17,'40组固定随机地图与独立Floyd–Warshall全部距离相符且逐路径复核')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
