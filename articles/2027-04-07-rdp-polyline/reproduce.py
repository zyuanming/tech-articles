import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Circle, Polygon
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
title=font.copy();title.set_size(22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':18,'axes.unicode_minus':False})
B='#176a9b';O='#dd7737';P='#8055a2';G='#728794';D='#243749'
meta=[]
def fig(t,s=(7.2,4.7)):
 f,a=plt.subplots(figsize=s,dpi=110,layout='constrained');a.set_title(t,fontproperties=title);return f,a
def save(f,n,role):
 p=ROOT/'assets'/f'{n:02}.png';f.savefig(p);plt.close(f)
 with Image.open(p) as im: im.verify()
 with Image.open(p) as im: w,h=im.size
 meta.append(dict(path=f'assets/{n:02}.png',type='原创程序计算或示意',role=role,width=w,height=h,minimum_font_px=23))
def distance(p,a,b):
 p=np.asarray(p,float);a=np.asarray(a,float);b=np.asarray(b,float)
 v=b-a; den=v@v
 t=np.zeros(p.shape[:-1]) if den==0 else np.sum((p-a)*v,axis=-1)/den
 q=a+np.clip(t,0,1)[...,None]*v
 return np.linalg.norm(p-q,axis=-1),q,t
def rdp(p,e):
 p=np.asarray(p,float);assert e>=0
 if len(p)<2:return list(range(len(p))),[],0
 keep={0,len(p)-1};stack=[(0,len(p)-1)];log=[];checks=0
 while stack:
  lo,hi=stack.pop()
  if hi<=lo+1:continue
  ds,_,_=distance(p[lo+1:hi],p[lo],p[hi]);checks+=len(ds)
  j=int(np.argmax(ds))+lo+1;m=float(ds[j-lo-1]);split=m>e
  log.append(dict(lo=lo,hi=hi,index=j,d=m,split=split))
  if split:keep.add(j);stack.extend([(j,hi),(lo,j)])
 return sorted(keep),log,checks
def localerr(p,k):
 return max([float(distance(p[a:b+1],p[a],p[b])[0].max()) for a,b in zip(k,k[1:])]+[0])
def minimal(p,e):
 n=len(p);cost=[0]+[n+1]*(n-1);prev=[-1]*n
 for j in range(1,n):
  for i in range(j):
   if cost[i]+1<cost[j] and localerr(p[i:j+1],[0,j-i])<=e:
    cost[j]=cost[i]+1;prev[j]=i
 k=[];j=n-1
 while j>=0:k.append(j);j=prev[j]
 return k[::-1]
# exact continuous original-to-output guarantee via sampled points (independent test)
def sampled_error(p,k):
 if len(p)<2:return 0
 mx=0
 for a,b in zip(k,k[1:]):
  segs=p[a:b+1]
  samples=(segs[:-1,None,:]+np.linspace(0,1,11)[None,:,None]*(segs[1:,None,:]-segs[:-1,None,:])).reshape(-1,2)
  mx=max(mx,float(distance(samples,p[a],p[b])[0].max()))
 return mx
x=np.linspace(0,12,241)
y=1.1*np.sin(x*.9)+.28*np.sin(x*7)+1.2*np.exp(-((x-7.8)/.45)**2)
path=np.c_[x,y]
eps=[0,.08,.16,.25,.4,.65,1.,1.6,3.]
sweep=[]
for e in eps:
 k,log,c=rdp(path,e);sweep.append(dict(e=e,keep=k,n=len(k),err=localerr(path,k),checks=c))
main=sweep[4];k=main['keep']
# deterministic small example
small=np.array([[0,0],[1,.2],[2,.4],[3,2.6],[4,2.1],[5,1.8],[6,0],[7,.1],[8,0]],float)
sk,sl,sc=rdp(small,.55)
rng=np.random.default_rng(381);tests=0;max_violation=0;counter=None
for _ in range(300):
 q=np.cumsum(rng.integers(-3,4,(int(rng.integers(2,26)),2)),axis=0).astype(float)
 e=float(rng.choice([0,.3,.7,1,1.5,2,3]))
 kk,ll,c=rdp(q,e);assert kk[0]==0 and kk[-1]==len(q)-1
 er=sampled_error(q,kk);assert er<=e+1e-10
 max_violation=max(max_violation,er-e);tests+=1
 if counter is None and 5<=len(q)<=12:
  opt=minimal(q,e)
  if len(opt)<len(kk):counter=dict(path=q.tolist(),e=e,rdp=kk,opt=opt,rdp_error=localerr(q,kk),optimal_error=localerr(q,opt))
assert counter
# simple intuitive counterexample with x increasing if available
for _ in range(500):
 q=np.c_[np.arange(7),rng.integers(-4,5,7)].astype(float);e=1.5
 kk,_,_=rdp(q,e);opt=minimal(q,e)
 if len(opt)<len(kk):
  counter=dict(path=q.tolist(),e=e,rdp=kk,opt=opt,rdp_error=localerr(q,kk),optimal_error=localerr(q,opt));break
uniform=np.rint(np.linspace(0,len(path)-1,len(k))).astype(int).tolist()
# count worst-case family from alternating points with e 0, compare actual measurements
worst=[]
for n in [16,32,64,128,256,512]:
 q=np.c_[np.arange(n),np.arange(n)%2].astype(float)
 _,_,c=rdp(q,0);worst.append([n,c])
result=dict(main=main,sweep=sweep,small=dict(points=small.tolist(),e=.55,keep=sk,log=sl,checks=sc),uniform=dict(keep=uniform,err=localerr(path,uniform)),counter=counter,tests=tests,seed=381,max_violation=max_violation,worst=worst)
(ROOT/'results.json').write_text(json.dumps(result,indent=2))
def draw(a,p,k=None,points=True):
 a.plot(*p.T,color=G,lw=1.8,label='原折线')
 if points:a.scatter(*p.T,color=G,s=12)
 if k is not None:
  a.plot(*p[k].T,color=O,lw=2.5,label='保留折线');a.scatter(*p[k].T,color=O,s=40,zorder=5)
 a.set_aspect('equal');a.set(xlabel='x（单位）',ylabel='y（单位）');a.grid(alpha=.15)
def smallplot(a):
 draw(a,small)
 for i,(xx,yy) in enumerate(small):a.annotate(str(i),(xx,yy),xytext=(0,9),textcoords='offset points',ha='center')
 a.set(ylim=(-.6,3.35))
f,a=fig('241个点，缩成'+str(len(k))+'个点')
draw(a,path,k,False);a.set_ylim(-1.8,3.4);a.legend(loc='upper center',ncol=2,frameon=False);save(f,1,'同一人工轨迹简化前后形状实际叠合')
f,a=fig('一条折线不只是几个转角')
draw(a,path[:65]);save(f,2,'放大规则采样局部说明每个顶点与折线边')
f,a=fig('抽样间隔相同，不代表误差相同')
draw(a,path,uniform,False);a.set_ylim(-1.8,3.4);a.legend(loc='upper center',ncol=2,frameon=False);save(f,3,'相同保留点数下等间隔抽取实际形状')
f,a=fig('先尝试用一根首尾线段替代')
smallplot(a);a.plot(*small[[0,-1]].T,color=O,lw=3);save(f,4,'固定九点例的第一根候选弦')
f,a=fig('点到线段：先求垂足')
a.plot([0,4],[0,0],color=B,lw=4);a.scatter([0,4,2],[0,0,3],color=D,s=60);a.plot([2,2],[0,3],ls='--',color=O,lw=3)
for x,y,l in [(0,0,'A(0,0)'),(4,0,'B(4,0)'),(2,3,'P(2,3)'),(2,0,'Q(2,0)')]:a.annotate(l,(x,y),xytext=(0,12 if y else -24),textcoords='offset points',ha='center')
a.text(2.15,1.5,'距离 3',color=O);a.set(xlim=(-.7,4.7),ylim=(-.7,3.6));a.set_aspect('equal');a.axis('off');save(f,5,'代入投影参数得到垂足和距离')
f,a=fig('垂足在延长线上，不能当最近点')
a.plot([0,2],[0,0],color=B,lw=4);a.plot([2,4],[0,0],ls='--',color=G);a.scatter([0,2,4],[0,0,1],color=D,s=60);a.plot([4,2],[1,0],color=O,lw=3);a.plot([4,4],[0,1],ls='--',color=G);a.text(2.65,.65,'√5',color=O);a.text(4.15,.45,'1',color=G);a.text(0,-.25,'A');a.text(2,-.25,'B');a.text(4,1.18,'P');a.set(xlim=(-.3,4.6),ylim=(-.45,1.6));a.set_aspect('equal');a.axis('off');save(f,6,'无限直线与有限线段距离反例')
f,a=fig('找出离首尾线段最远的点')
smallplot(a);ds,q,t=distance(small,small[0],small[-1]);a.plot(*small[[0,-1]].T,color=O,lw=2)
for j in range(1,len(small)-1):a.plot([small[j,0],q[j,0]],[small[j,1],q[j,1]],ls='--',color=O)
j=sl[0]['index'];a.scatter(*small[j],c=O,s=85,zorder=6);a.text(3.25,1.4,f'{ds[j]:.1f}',color=O);save(f,7,'逐点距离最大值与分割位置')
f,a=fig('留下最远点，从这里分成两段')
smallplot(a);a.plot(*small[[0,j,8]].T,color=O,lw=3);a.scatter(*small[[0,j,8]].T,c=O,s=80,zorder=6);save(f,8,'第一次分裂后的左右候选线段')
f,a=fig('每个子区间再接受或拆分')
smallplot(a)
for l in sl:
 if not l['split']:
  a.plot(*small[[l['lo'],l['hi']]].T,color=B,lw=3)
 else:
  a.plot(*small[[l['lo'],l['hi']]].T,color=O,ls='--',alpha=.5)
a.scatter(*small[sk].T,s=60,color=B,zorder=5);save(f,9,'递归搜索中接受的子段和被拒绝的弦')
f,a=fig('最终留下 '+str(len(sk))+' 个原始顶点')
smallplot(a);a.plot(*small[sk].T,color=O,lw=3);a.scatter(*small[sk].T,color=O,s=65,zorder=5);save(f,10,'九点小例的真实最终结果')
f,a=fig('一条线段周围的容差区域')
theta=np.linspace(-np.pi/2,np.pi/2,50);right=np.c_[4+.55*np.cos(theta),.55*np.sin(theta)];left=np.c_[.55*np.cos(theta+np.pi),.55*np.sin(theta+np.pi)];a.add_patch(Polygon(np.vstack([right,left]),color=B,alpha=.18))
u=np.array([[0,0],[.7,.3],[1.8,-.4],[2.9,.45],[4,0]])
a.plot(*u.T,color=O,lw=2.5);a.scatter(*u.T,color=O,s=50);a.plot([0,4],[0,0],color=B,lw=3);a.text(2,-.85,'半径 0.55 的胶囊区域',ha='center');a.set(xlim=(-.7,4.7),ylim=(-1,1));a.set_aspect('equal');a.axis('off');save(f,11,'凸胶囊包含端点则包含原折线边的连续误差保证')
f,a=fig('容差增大，留下的顶点变少')
a.plot([s['e'] for s in sweep],[s['n'] for s in sweep],'-o',color=B);a.set(xlabel='容差（坐标单位）',ylabel='顶点数');a.grid(alpha=.2);a.text(.65,155,'容差 → 点数\n0.08 → 33\n0.25 → 25\n0.40 → 12',ha='left',va='center',color=D);save(f,12,'多个真实容差下的保留点数')
f,a=fig('实际最大局部距离没有超过容差')
ee=[s['e'] for s in sweep];a.plot(ee,ee,ls='--',color=G,label='容差上界');a.plot(ee,[s['err'] for s in sweep],'-o',color=O,label='计算的最大距离');a.set(xlabel='容差',ylabel='最大距离');a.legend(loc='upper left');a.annotate('0.4 时：0.3769',(.4,sweep[4]['err']),xytext=(1.25,.17),arrowprops=dict(arrowstyle='->',color=O),color=O,ha='center');save(f,13,'同一人工轨迹各容差下误差实算')
f,a=fig('过大的容差会抹掉原来的细节')
draw(a,path,sweep[-1]['keep'],False);a.set_ylim(-1.8,3.4);a.legend(loc='upper center',ncol=2,frameon=False);save(f,14,'大容差导致的真实形状损失')
f,a=fig('容差合格，却出现新的交叉')
q=np.array([[0,0],[2,3],[4,0]])
draw(a,q,[0,2]);a.plot([2,2],[-1,1],color=P,lw=4,label='另一条固定线');a.scatter([2],[0],c=P,s=90,zorder=6);save(f,15,'简化线满足容差但与另一条线新增交叉')
f,a=fig('贪心留下的顶点，不一定最少')
q=np.asarray(counter['path']);draw(a,q,counter['rdp']);a.set_title('RDP：保留 '+str(len(counter['rdp']))+' 个顶点',fontproperties=title);save(f,16,'实际非最优反例的RDP输出')
f,a=fig('同一容差，另一种保留方案更短')
draw(a,q,counter['opt']);a.set_title('最少顶点方案：'+str(len(counter['opt']))+' 个',fontproperties=title);save(f,17,'同输入同容差约束下的最少顶点动态规划方案')
f,a=fig('锯齿输入：距离检查可能接近平方增长')
a.plot([r[0] for r in worst],[r[1] for r in worst],'-o',color=O);a.set(xscale='log',yscale='log',xlabel='输入顶点数',ylabel='距离检查次数');a.grid(alpha=.2);a.annotate('16点：105',(16,105),xytext=(28,280),arrowprops=dict(arrowstyle='->'),ha='left');a.annotate('512点：130305',(512,130305),xytext=(65,65000),arrowprops=dict(arrowstyle='->'),ha='left');a.set_ylim(70,230000);save(f,18,'特定零容差锯齿的实际检查次数增长')
(ROOT/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in result.items() if k not in ('main','sweep')},ensure_ascii=False,indent=2))
print([(r['e'],r['n'],r['err']) for r in sweep])
