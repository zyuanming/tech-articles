from pathlib import Path
from dataclasses import dataclass
import json,random,math
import numpy as np
from scipy.spatial import cKDTree
import scipy
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle,Circle
base=Path(__file__).resolve().parent;assets=base/'assets';assets.mkdir(exist_ok=True)
P=[(1,1),(2,8),(3,3),(4,9),(5,0),(5,9),(6,5),(8,2),(9,8)]
Q=(4,5)
@dataclass
class Node:
 idx:int;axis:int;left:object=None;right:object=None
def build(P,ids=None,depth=0):
 if ids is None:
  if not P: return None
  ids=list(range(len(P)))
 if not ids:return None
 a=depth%len(P[0]);s=sorted(ids,key=lambda i:(P[i][a],i));m=len(s)//2
 return Node(s[m],a,build(P,s[:m],depth+1),build(P,s[m+1:],depth+1))
def d2(a,b):return sum((x-y)**2 for x,y in zip(a,b))
def brute(P,q):return min((d2(p,q),i) for i,p in enumerate(P)) if P else None
def search(P,tree,q,record=False):
 best=None;vis=[];checks=[];events=[]
 def rec(n):
  nonlocal best
  if n is None:return
  point=P[n.idx];cur=(d2(point,q),n.idx)
  prev=best;best=cur if best is None or cur<best else best
  vis.append(n.idx)
  if record:events.append(dict(kind='visit',node=n.idx,best_before=prev,best_after=best,distance2=cur[0]))
  gap=q[n.axis]-point[n.axis];near,far=(n.left,n.right) if gap<0 else (n.right,n.left)
  rec(near)
  if far is not None:
   cross=gap*gap<=best[0]
   ck=dict(kind='check_far',node=n.idx,axis=n.axis,plane=point[n.axis],gap2=gap*gap,best=best,far_root=far.idx,visit=cross)
   checks.append(ck)
   if record:events.append(ck)
   if cross:rec(far)
 rec(tree);return dict(best=best,visited=vis,checks=checks,events=events)
def treeinfo(n,depth=0,side='root'):
 if n is None:return []
 return [dict(idx=n.idx,axis=n.axis,depth=depth,side=side,left=n.left.idx if n.left else None,right=n.right.idx if n.right else None)]+treeinfo(n.left,depth+1,'left')+treeinfo(n.right,depth+1,'right')
T=build(P);s=search(P,T,Q,True);assert s['best']==brute(P,Q)
qpr=(1,1);sp=search(P,T,qpr,True);assert sp['best']==brute(P,qpr)
tie=[(0,10),(0,0),(-2,0)];tieq=(-1,0);ts=search(tie,build(tie),tieq,True);assert ts['best']==(1,1)
dup=[(3,3)]*31;ds=search(dup,build(dup),(3,3));assert ds['best']==(0,0) and len(ds['visited'])==31
# Independent brute and SciPy distance comparison on generated integer coordinates;
# tie ID policy is defined only by our own search/brute.
rng=random.Random(20270402);random_rows=[];max_scipy=0
for dim in [1,2,3,4,8]:
 for n in [1,2,15,63,127]:
  p=[tuple(rng.randint(-15,15) for _ in range(dim)) for __ in range(n)]
  tr=build(p);sc=cKDTree(p);rec=[]
  for k in range(20):
   q=tuple(rng.randint(-17,17) for _ in range(dim));r=search(p,tr,q);b=brute(p,q);assert r['best']==b
   dd,ii=sc.query(q,k=1,eps=0,p=2);err=abs(dd**2-b[0]);max_scipy=max(max_scipy,err);assert err<1e-9
   rec.append(dict(q=q,best=list(b),visits=len(r['visited'])))
  random_rows.append(dict(dim=dim,n=n,points=p,queries=rec))
# same sample count, independently generated uniform integer points in each dimension
sweep=[]
for dim in [2,4,8,16,32]:
 p=[tuple(rng.randrange(0,10000) for _ in range(dim)) for __ in range(1023)];tr=build(p);vis=[];queries=[]
 for _ in range(32):
  q=tuple(rng.randrange(0,10000) for _ in range(dim));r=search(p,tr,q);assert r['best']==brute(p,q);vis.append(len(r['visited']));queries.append(dict(q=q,best=list(r['best']),visits=vis[-1]))
 sweep.append(dict(dimension=dim,n=len(p),min=min(vis),max=max(vis),mean=sum(vis)/len(vis),median=float(np.median(vis)),points=p,queries=queries))
# 2D query map showing #visited for main fixed tree
gx=np.arange(0,11);gy=np.arange(0,11);grid=np.zeros((11,11),int)
for iy,y in enumerate(gy):
 for ix,x in enumerate(gx):
  r=search(P,T,(int(x),int(y)));assert r['best']==brute(P,(int(x),int(y)));grid[iy,ix]=len(r['visited'])
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);tf=FontProperties(fname=font.get_file(),size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#367b9f';green='#259887';orange='#ce6a31';gray='#dce3e6';purple='#8764a1';dark='#263c49'
meta=[]
def fg(title,sz=(7.2,5.2)):
 f,a=plt.subplots(figsize=sz,layout='constrained');a.set_title(title,fontproperties=tf,pad=12);return f,a
def save(f,num,role):
 path=assets/f'{num:02}.png';f.savefig(path,dpi=110);plt.close(f)
 with Image.open(path) as im:im.verify()
 with Image.open(path) as im:w,h=im.size
 meta.append(dict(path='assets/'+path.name,type='原创k-d树计算/几何图',role=role,width=w,height=h,minimum_font_px=23))
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def points(a,p=P,q=None,labels=True,col=None):
 a.set_aspect('equal');a.set_xlim(0,10);a.set_ylim(-.5,10);a.set_xlabel('x');a.set_ylabel('y')
 for i,(x,y) in enumerate(p):
  a.scatter(x,y,s=65,c=(col or {}).get(i,blue),zorder=5)
  if labels:text(a,x+.18,y+.27,str(i),ha='left',zorder=6)
 if q is not None:a.scatter(*q,marker='x',s=130,c=orange,lw=3,zorder=8);text(a,q[0]-.15,q[1]+.4,'Q',color=orange,ha='right')
def plane(a,node,lo=(0,-.5),hi=(10,10),color=gray,lw=2):
 x,y=P[node.idx]
 if node.axis==0:a.plot([x,x],[lo[1],hi[1]],c=color,lw=lw,ls='--')
 else:a.plot([lo[0],hi[0]],[y,y],c=color,lw=lw,ls='--')
def split(a,node,lo,hi,depth=0):
 if node is None:return
 if node.left or node.right:plane(a,node,lo,hi,[dark,green,purple][min(depth,2)],lw=2)
 a0=node.axis;z=P[node.idx][a0];lh=list(hi);lh[a0]=z;rl=list(lo);rl[a0]=z
 split(a,node.left,lo,lh,depth+1);split(a,node.right,rl,hi,depth+1)
f,a=fg('近分支先找，真正最近点却在另一边');points(a,P,Q,col={6:green});plane(a,T,color=dark);a.plot([Q[0],P[6][0]],[Q[1],P[6][1]],c=green,lw=2);save(f,1,'主例最近点6在根切分线另一侧')
f,a=fg('如果逐个比距离：九个候选都要看');points(a,P,Q)
for x,y in P:a.plot([Q[0],x],[Q[1],y],c=gray,lw=1.3)
save(f,2,'暴力距离比较的九个连接向量')
f,a=fg('第一刀：按x坐标选中位数');points(a,P,col={T.idx:orange});plane(a,T,color=dark);a.axvspan(0,P[T.idx][0],color=blue,alpha=.06);a.axvspan(P[T.idx][0],10,color=green,alpha=.08);save(f,3,'根节点4=(5,0)，真实左右x有序划分')
f,a=fg('第二刀：两个子区域改按y分');points(a);plane(a,T,color=dark)
for n,lo,hi in [(T.left,(0,-.5),(5,10)),(T.right,(5,-.5),(10,10))]:plane(a,n,lo,hi,color=green)
save(f,4,'根左右子树的实际y中位数切分')
f,a=fg('继续交替坐标切分空间');points(a);split(a,T,(0,-.5),(10,10));save(f,5,'实际递归非叶节点平面按子区域裁剪')
f,a=fg('与这些区域对应的二叉树',(7.2,5.4));a.axis('off');a.set_xlim(-.5,9.5);a.set_ylim(-.6,3.5)
# x positions assigned by inorder rank, y by depth.
rank={};counter=0
def inorder(n):
 global counter
 if n is None:return
 inorder(n.left);rank[n.idx]=counter;counter+=1;inorder(n.right)
inorder(T)
def treedraw(n,d=0):
 if n is None:return
 x=rank[n.idx];y=3-d
 for c in [n.left,n.right]:
  if c:a.plot([x,rank[c.idx]],[y,2-d],color=gray,lw=2)
 a.scatter(x,y,c=blue if n.axis==0 else green,s=320,zorder=4);text(a,x,y,str(n.idx),ha='center',va='center',color='white',zorder=5)
 treedraw(n.left,d+1);treedraw(n.right,d+1)
treedraw(T);text(a,4,-.4,'蓝：按x切分　绿：按y切分',ha='center');save(f,6,'实际二叉树拓扑与各节点切分轴')
f,a=fg('先访问根：当前最好只是距离√26');points(a,P,Q,col={T.idx:green});plane(a,T,color=dark);a.add_patch(Circle(Q,math.sqrt(26),fill=False,ec=orange,lw=2));save(f,7,'根结点初始距离平方26及搜索半径')
# after traversing root's near branch, find exact check record
rc=next(z for z in s['checks'] if z['node']==T.idx)
f,a=fg('近侧最优：找到距离√5的点3?');points(a,P,Q,col={rc['best'][1]:green});plane(a,T,color=dark);a.add_patch(Circle(Q,math.sqrt(rc['best'][0]),fill=False,ec=orange,lw=2));a.set_title(f'近侧最优：点{rc["best"][1]}，距离平方{rc["best"][0]}',fontproperties=tf,pad=12);save(f,8,'真实根检查时近分支返回的最好候选与半径')
f,a=fg('距离下界来自到切分线的距离');points(a,P,Q);plane(a,T,color=dark);a.plot([Q[0],P[T.idx][0]],[Q[1],Q[1]],lw=4,c=orange);text(a,4.52,5.25,'1',ha='center',color=orange);save(f,9,'查询到根切分线的轴向距离1，轴距平方1')
f,a=fg('半径跨过切分线，必须检查远侧');points(a,P,Q,col={6:green,rc['best'][1]:purple});plane(a,T,color=dark);a.add_patch(Circle(Q,math.sqrt(rc['best'][0]),fill=False,ec=orange,lw=2));a.plot([Q[0],P[6][0]],[Q[1],P[6][1]],c=green,lw=2);save(f,10,'真实近侧半径跨线，远侧点6更近')
f,a=fg('若找到距离0的点，许多远侧可跳过');points(a,P,qpr,col={0:green});plane(a,T,color=dark);a.scatter(*qpr,s=130,facecolors='none',edgecolors=orange,lw=3,zorder=10);save(f,11,'反例查询(1,1)精确匹配点0，根远侧距离下界非零')
f,a=fg('主例访问顺序与当前最好距离');vis=[e for e in s['events'] if e['kind']=='visit'];vv=[e['best_after'][0] for e in vis];a.step(range(1,len(vv)+1),vv,where='post',c=green,lw=3);a.scatter(range(1,len(vv)+1),vv,c=green);a.set_xticks(range(1,len(vv)+1),[str(e['node']) for e in vis]);a.set_xlabel('访问节点编号（按递归访问顺序）');a.set_ylabel('当前最小距离平方');save(f,12,'主例真实访问顺序及最优距离单调下降')
f,a=fg('边界相等也不能跳过：编号更小的并列点',(7.2,5.3));a.set_aspect('equal');a.set_xlim(-3,2);a.set_ylim(-1.5,10.8);a.axvline(0,c=gray,ls='--');a.set_xlabel('x');a.set_ylabel('y')
for i,(x,y) in enumerate(tie):a.scatter(x,y,c=green if i==1 else blue,s=80);text(a,x+.15,y+.25,str(i),ha='left')
a.scatter(*tieq,marker='x',s=110,c=orange);text(a,tieq[0],tieq[1]-.7,'Q',ha='center',color=orange);a.add_patch(Circle(tieq,1,fill=False,ec=orange,lw=2));save(f,13,'等距边界反例严格>剪枝，等于保留使编号1胜编号2')
f,a=fg('每个查询可能访问不同数量节点',(7.2,5.8));im=a.imshow(grid,origin='lower',extent=(-.5,10.5,-.5,10.5),cmap='viridis',vmin=1,vmax=9);a.scatter(*np.array(P).T,s=28,c='white',edgecolors='black');a.set_xlabel('查询x');a.set_ylabel('查询y');f.colorbar(im,ax=a,shrink=.8,label='访问节点数');save(f,14,'主树121个二维查询的实际访问次数热图')
f,a=fg('重合点：分割线无法排除并列候选',(7.2,4.2));a.axis('off');a.set_xlim(0,8);a.set_ylim(0,3);a.scatter(2,1.55,s=350,c=blue);text(a,2,.9,'31个重合点',ha='center');text(a,5.7,1.6,'访问31/31',ha='center',color=orange);text(a,5.7,.9,'要找最小编号',ha='center');save(f,15,'31个相同坐标点的退化数据实际全部访问')
f,a=fg('维度升高：访问数量可能接近全表');dims=[r['dimension'] for r in sweep];means=[r['mean'] for r in sweep];a.bar(range(len(dims)),means,color=[blue,blue,green,orange,orange]);a.axhline(1023,c=dark,ls='--',label='暴力1023点');a.set_xticks(range(len(dims)),dims);a.set_xlabel('维度');a.set_ylabel('32次查询平均访问点数');a.set_ylim(0,1200)
for i,v in enumerate(means):text(a,i,v+25,f'{v:.0f}',ha='center')
a.legend(prop=font,loc='upper left');save(f,16,'五种维度固定1023点，32查询平均访问数的真实模拟')
f,a=fg('即使同一维度，访问量也有波动');a.boxplot([[q['visits'] for q in r['queries']] for r in sweep],tick_labels=[str(k) for k in dims],patch_artist=True,boxprops=dict(facecolor='#92b7c7'));a.set_xlabel('维度');a.set_ylabel('访问点数');a.axhline(1023,c=gray,ls='--');save(f,17,'五个维度各32实际访问数的箱线分布')
res={'P':P,'Q':Q,'tree':treeinfo(T),'main':s,'prune':sp,'tie':{'points':tie,'q':tieq,'result':ts},'duplicates':{'n':31,'result':ds},'grid':grid.tolist(),'random':random_rows,'random_query_count':sum(len(r['queries']) for r in random_rows),'max_scipy_squared_error':float(max_scipy),'sweep':sweep,'seed':20270402,'scipy':scipy.__version__}
(base/'results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print('main',s,'prune',sp,'tie',ts,'sweep',[(r['dimension'],r['mean'],r['min'],r['max']) for r in sweep],max_scipy)
