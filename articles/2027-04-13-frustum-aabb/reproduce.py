import json,itertools,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle,Polygon
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
title=font.copy();title.set_size(22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':18,'axes.unicode_minus':False})
B='#176a9b';O='#dd7737';P='#8055a2';D='#243749';G='#99a8b1';green='#3a976b'
# inward halfspaces n dot p + d >=0; row order near/far/left/right/bottom/top
planes=np.array([[0,0,1,-1],[0,0,-1,5],[1,0,1,0],[-1,0,1,0],[0,1,1,0],[0,-1,1,0]],float)
def box(lo,hi):return np.array([lo,hi],float)
def corners(q):return np.array(list(itertools.product(*q.T)))
def support(q,p):
 n=p[:3];pos=np.where(n>=0,q[1],q[0]);neg=np.where(n>=0,q[0],q[1])
 return pos,neg,float(n@pos+p[3]),float(n@neg+p[3])
def classify(q):
 state='inside';checks=0
 for p in planes:
  _,_,mx,mn=support(q,p);checks+=1
  if mx<0:return 'outside',checks
  if mn<0:state='candidate'
 return state,checks
def exact(q):
 lo,hi=q
 def minabs(a,b):return 0 if a<=0<=b else min(abs(a),abs(b))
 low=max(lo[2],1,minabs(lo[0],hi[0]),minabs(lo[1],hi[1]))
 high=min(hi[2],5)
 return low<=high
def inside_exact(q):
 lo,hi=q
 return lo[2]>=1 and hi[2]<=5 and max(abs(lo[0]),abs(hi[0]),abs(lo[1]),abs(hi[1]))<=lo[2]
main=dict(A=box([-.5,-.5,2],[.5,.5,3]),B=box([2,-.5,1.5],[3,.5,2.5]),C=box([4,-1,1.5],[5,1,2.5]),D=box([-1,-.5,5.5],[1,.5,6.5]),E=box([5.5,-.5,4.5],[6.5,.5,6]),F=box([-2,-.5,.25],[-.75,.5,1.25]))
# one box containing entire frustum despite no corner in frustum
huge=box([-6,-6,0],[6,6,6]);touch=box([5,-.5,5],[6,.5,6])
rng=np.random.default_rng(716);n=1800;random=[]
for i in range(n):
 lo=rng.integers(-16,15,3)/2;lo[2]+=3
 size=rng.integers(1,10,3)/2
 q=box(lo,lo+size);s,ch=classify(q);ex=exact(q);inside=inside_exact(q)
 assert not(s=='outside' and ex);assert (s=='inside')==inside
 for p in planes:
  pp,nn,mx,mn=support(q,p);v=corners(q)@p[:3]+p[3];assert mx==v.max() and mn==v.min()
 random.append(dict(box=q.tolist(),state=s,exact=bool(ex),checks=ch))
degenerate=0;zero_normals=0
for _ in range(500):
 lo=rng.integers(-20,20,3)/2;hi=lo+rng.integers(0,15,3)/2;q=box(lo,hi)
 degenerate+=int(np.any(lo==hi));p=rng.integers(-8,9,4);zero_normals+=int(np.all(p[:3]==0));_,_,mx,mn=support(q,p);v=corners(q)@p[:3]+p[3];assert mx==max(v) and mn==min(v)
counts={s:sum(z['state']==s for z in random) for s in ['outside','inside','candidate']}
falsepos=sum(z['state']=='candidate' and not z['exact'] for z in random)
checks=sum(z['checks'] for z in random)
constant_checks=[]
for d in [-2,0,3]:
 p=np.array([0,0,0,d]);_,_,mx,mn=support(main['B'],p);assert mx==mn==d;constant_checks.append([d,mx,mn])
result=dict(planes=planes.tolist(),main={k:dict(box=q.tolist(),state=classify(q)[0],exact=bool(exact(q)),extrema=[list(support(q,p)[2:]) for p in planes]) for k,q in main.items()},huge=dict(box=huge.tolist(),state=classify(huge)[0],exact=bool(exact(huge)),inside_corners=int(np.count_nonzero(np.all(corners(huge)@planes[:,:3].T+planes[:,3]>=0,axis=1)))),touch=dict(box=touch.tolist(),state=classify(touch)[0],exact=bool(exact(touch))),random_n=n,random_seed=716,counts=counts,falsepos=falsepos,exact_hits=sum(z['exact'] for z in random),checks=checks,full_checks=n*6,arbitrary_plane_checks=500,degenerate_boxes=degenerate,zero_normals=zero_normals,constant_function_checks=constant_checks,random=random)
(ROOT/'results.json').write_text(json.dumps(result,indent=2))
meta=[]
def fig(t,s=(7.2,4.7)):
 f,a=plt.subplots(figsize=s,dpi=110,layout='constrained');a.set_title(t,fontproperties=title);return f,a
def save(f,n,role):
 p=ROOT/'assets'/f'{n:02}.png';f.savefig(p);plt.close(f)
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path=f'assets/{n:02}.png',type='原创几何计算或结构示意',role=role,width=w,height=h,minimum_font_px=23))
def top(a,xlim=(-7,7),zlim=(0,7)):
 a.add_patch(Polygon([(-1,1),(1,1),(5,5),(-5,5)],closed=True,fc='#dbe9f2',ec=B,lw=2))
 a.plot(0,0,'o',color=D);a.set(xlim=xlim,ylim=zlim,xlabel='横向 x',ylabel='深度 z');a.set_aspect('equal');a.grid(alpha=.15)
def rect(a,q,c,label=None):
 lo,hi=q;patch=Rectangle((lo[0],lo[2]),hi[0]-lo[0],hi[2]-lo[2],facecolor=c,alpha=.38,edgecolor=c,lw=2);a.add_patch(patch)
 if label:a.text((lo[0]+hi[0])/2,(lo[2]+hi[2])/2,label,ha='center',va='center',color=D)
def color(q):return {'outside':G,'inside':green,'candidate':O}[classify(q)[0]]
f,a=fig('相机不必把所有包围盒都交给渲染')
top(a,zlim=(0,7.6))
for name,q in main.items():rect(a,q,color(q),name)
a.text(-6.7,7.15,'绿：全内　橙：候选　灰：排除',fontsize=17);save(f,1,'六个实际AABB视锥分类俯视投影')
f=plt.figure(figsize=(7.2,5.0),dpi=110,layout='constrained');a=f.add_subplot(111,projection='3d');a.set_title('三维视锥：旋转观察示意',fontproperties=title)
z1=np.array([[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]]);z5=np.array([[-5,-5,5],[5,-5,5],[5,5,5],[-5,5,5]])
fac=[z1,z5]+[np.array([z1[i],z1[(i+1)%4],z5[(i+1)%4],z5[i]]) for i in range(4)]
a.add_collection3d(Poly3DCollection(fac,facecolor=B,alpha=.10,edgecolor=B,lw=1.5));a.scatter([0],[0],[0],color=D);a.set(xlim=(-5,5),ylim=(-5,5),zlim=(0,5.5),xlabel='x',ylabel='y',zlabel='z');a.view_init(elev=20,azim=-65);a.set_box_aspect((1,1,.7));save(f,2,'真实三维截锥与六平面几何')
f,a=fig('俯视：z=1与z=5限制前后')
top(a,xlim=(-6,6),zlim=(0,6));a.axhline(1,color=O,ls='--');a.axhline(5,color=O,ls='--');a.text(-4.8,1.15,'近面 z=1',color=O);a.text(1.8,5.15,'远面 z=5',color=O);save(f,3,'俯视平面与近远裁量范围')
f,a=fig('右侧面：z-x非负是内半空间')
top(a,xlim=(-5,7),zlim=(0,7));a.plot([0,7],[0,7],ls='--',color=O,lw=2);a.annotate('内侧',(1.5,3.5),(3.9,3.5),arrowprops=dict(arrowstyle='->',color=O),color=O);a.text(5.8,2.2,'外侧',color=O);save(f,4,'单个右侧平面内向符号和无限延长')
f,a=fig('AABB：用轴对齐的最小最大值描述')
q=main['B'];rect(a,q,O);lo,hi=q;pts=np.array([[lo[0],lo[2]],[hi[0],lo[2]],[hi[0],hi[2]],[lo[0],hi[2]]]);a.scatter(*pts.T,c=D,s=55)
a.annotate('(2,1.5)',(2,1.5),(1.15,1.15),arrowprops=dict(arrowstyle='->'));a.annotate('(3,2.5)',(3,2.5),(3.1,2.8),arrowprops=dict(arrowstyle='->'));a.set(xlim=(1,4),ylim=(.9,3),xlabel='x',ylabel='z',aspect='equal');save(f,5,'固定B盒xz投影的最小最大角坐标')
f,a=fig('单个平面：看八个角的最大最小值')
v=corners(q)@planes[3,:3];a.bar(np.arange(8),v,color=[green if x>=0 else G for x in v]);a.axhline(0,color=D);a.set(xticks=range(8),xticklabels=range(1,9),xlabel='三维角点编号',ylabel='z-x');save(f,6,'实际B盒八个三维角的右面函数值')
f,a=fig('两个支撑角给出最大与最小值')
a.plot([0,4],[0,4],ls='--',color=O,lw=2);rect(a,q,O);a.scatter([2,3],[2.5,1.5],c=[green,G],s=85,zorder=4);a.annotate('最大：0.5',(2,2.5),(.4,3.15),arrowprops=dict(arrowstyle='->'));a.annotate('最小：-1.5',(3,1.5),(3.25,.8),arrowprops=dict(arrowstyle='->'));a.set(xlim=(0,4.5),ylim=(0,4),xlabel='x',ylabel='z',aspect='equal');save(f,7,'正负支撑角的真实投影与函数极值')
f,a=fig('求最大值时，每维如何选端点')
for j,(l,r) in enumerate([('nx=-1','x取小'),('ny=0','y任意'),('nz=+1','z取大')]):
 a.add_patch(Rectangle((0,j),2,.78,fc='#dbe9f2',ec=B));a.add_patch(Rectangle((2.3,j),2,.78,fc='#f7e1d4',ec=O));a.text(1,j+.39,l,ha='center',va='center');a.text(3.3,j+.39,r,ha='center',va='center')
a.set(xlim=(-.1,4.5),ylim=(-.2,3),yticks=[],xticks=[]);a.axis('off');save(f,8,'右面法向各分量对应最大值角选择规则')
f,a=fig('同一平面上的三种盒子位置')
for j,(name,c,q2) in enumerate([('全内',green,box([0,0,3],[.7,.5,3.8])),('跨面',O,box([2,0,1.5],[3,.5,2.5])),('全外',G,box([3.4,0,.8],[4.3,.5,1.7]))]):
 rect(a,q2,c);lo,hi=q2;a.text((lo[0]+hi[0])/2,(lo[2]+hi[2])/2,name,ha='center')
a.plot([0,4.5],[0,4.5],ls='--',color=B);a.set(xlim=(-.3,4.8),ylim=(.3,4.3),xlabel='x',ylabel='z',aspect='equal');save(f,9,'单平面三态分类实际相对位置')
f,a=fig('B盒六个平面函数值范围')
ranges=np.array([support(q,p)[2:] for p in planes]);y=np.arange(6)
for j,(mx,mn) in enumerate(ranges):a.plot([mn,mx],[j,j],color=O if mn<0 else B,lw=4);a.scatter([mn,mx],[j,j],c=D,s=32)
a.axvline(0,color=D,ls='--');a.set(yticks=y,yticklabels=['近','远','左','右','下','上'],xlabel='平面函数值（未归一化）');a.invert_yaxis();save(f,10,'B盒对全部六平面实际最小最大值')
f,a=fig('C盒：右侧面就能证明在外')
top(a);rect(a,main['C'],G,'C');a.plot([0,7],[0,7],ls='--',color=O);a.text(3.4,3.2,'所有点 z-x<0',color=O);save(f,11,'C盒完全位于右侧面的外半空间')
f,a=fig('八角都在外，也可能包住视锥')
top(a,xlim=(-7,7),zlim=(-.3,7));rect(a,huge,O);lo,hi=huge;a.scatter([lo[0],lo[0],hi[0],hi[0]],[lo[2],hi[2],lo[2],hi[2]],color=O,s=50);save(f,12,'巨大盒无角在视锥内却包含整个视锥体')
f,a=fig('E盒：每个平面都没有排除它')
top(a,xlim=(2.5,7),zlim=(3,7));rect(a,main['E'],O,'E');a.plot([2.5,7],[2.5,7],ls='--',color=O);a.axhline(5,color=P,ls='--');a.scatter([5.5,5.5],[6,4.5],color=[O,P],s=70,zorder=5);a.annotate('右面内',(5.5,6),(3.2,6.4),arrowprops=dict(arrowstyle='->'));a.annotate('远面内',(5.5,4.5),(3.2,4.2),arrowprops=dict(arrowstyle='->'));save(f,13,'同一候选盒不同点分别通过单平面却整体不交反例')
f,a=fig('E盒没有共同满足两个条件的深度')
a.plot([4.5,6],[2,2],lw=6,color=O);a.plot([1,5],[1,1],lw=6,color=B);a.plot([5.5,6.75],[0,0],lw=6,color=P);a.annotate('',(6.9,0),(6.5,0),arrowprops=dict(arrowstyle='->',color=P,lw=2));a.text(5.5,-.26,'z≥5.5',color=P,ha='left');a.axvline(5,color=B,ls='--');a.axvline(5.5,color=P,ls='--');a.set(yticks=[2,1,0],yticklabels=['盒内z','近远面','右侧约束'],xlabel='深度 z',xlim=(.8,7),ylim=(-.5,2.5));save(f,14,'E盒的深度区间交集为空')
f,a=fig('恰好碰到边界不能排除')
top(a,xlim=(3,7),zlim=(3,7));rect(a,touch,O);a.scatter([5],[5],c=P,s=90,zorder=5);a.annotate('接触 x=z=5',(5,5),(3.3,6.6),arrowprops=dict(arrowstyle='->'));save(f,15,'边界接触的严格不等式反例')
f,a=fig('1800个人工包围盒的实际分类')
vals=[counts['outside'],counts['inside'],counts['candidate']];a.bar(range(3),vals,color=[G,green,O]);a.set(xticks=range(3),xticklabels=['排除','全内','候选'],ylabel='盒数',ylim=(0,max(vals)*1.15))
for j,v in enumerate(vals):a.text(j,v+18,str(v),ha='center')
save(f,16,'随机1800盒实际三态分类结果')
f,a=fig('候选还需进一步判断')
a.bar([0,1],[counts['candidate']-falsepos,falsepos],color=[O,P]);a.set(xticks=[0,1],xticklabels=['实际相交','实际不相交'],ylabel='候选盒数',ylim=(0,max(counts['candidate']-falsepos,falsepos)*1.2))
for j,v in enumerate([counts['candidate']-falsepos,falsepos]):a.text(j,v+7,str(v),ha='center')
save(f,17,'精确交集判据识别候选中的误报')
f,a=fig('排除时可以提前结束平面测试')
a.bar([0,1],[n*6,checks],color=[G,B]);a.set(xticks=[0,1],xticklabels=['总查6面','遇外即停'],ylabel='平面检查次数',ylim=(0,n*6*1.16))
for j,v in enumerate([n*6,checks]):a.text(j,v+200,str(v),ha='center')
save(f,18,'固定平面顺序实际提前退出的检查次数')
(ROOT/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in result.items() if k!='random'},indent=2))
