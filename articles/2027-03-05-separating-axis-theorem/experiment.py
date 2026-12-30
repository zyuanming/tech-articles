"""Exact integer SAT and independent segment + winding intersection oracle."""
from pathlib import Path
import json,random,math, numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Polygon,Rectangle
from PIL import Image
P=Path(__file__).resolve().parent;O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';assert Path(font).exists()
font_manager.fontManager.addfont(font);plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
BLUE='#166a91';ORANGE='#b85d28';GREEN='#227c5f';RED='#a73d45';GRAY='#677580';PURPLE='#79579a'
A=[(0,0),(2,0),(2,2),(0,2)];B=[(1,4),(4,1),(4,4)]
def shift(p,dx,dy):return [(x+dx,y+dy) for x,y in p]
T=shift(B,-1,0);H=shift(B,-1,-1)
U=[(0,0),(6,0),(6,6),(4,6),(4,2),(2,2),(2,6),(0,6)]
V=[(3,3),(4,3),(4,4),(3,4)] # change to strictly interior notch using doubled coordinates below
V=[(5,6),(7,6),(7,8),(5,8)];U=[(2*x,2*y) for x,y in U]
def edges(p):return zip(p,p[1:]+p[:1])
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def hull(points):
 points=sorted(set(points))
 if len(points)<3:return points
 def half(ps):
  h=[]
  for p in ps:
   while len(h)>=2 and cross(h[-2],h[-1],p)<=0:h.pop()
   h.append(p)
  return h
 return half(points)[:-1]+half(points[::-1])[:-1]
def normals(p):
 for a,b in edges(p):
  dx=b[0]-a[0];dy=b[1]-a[1]
  if dx or dy:yield (-dy,dx)
def interval(p,d):
 q=[x*d[0]+y*d[1] for x,y in p];return min(q),max(q)
def separated(a,b,d):
 l,r=interval(a,d);s,t=interval(b,d);return r<s or t<l
def sat(a,b,ds=None):
 return not any(separated(a,b,d) for d in (list(normals(a))+list(normals(b)) if ds is None else ds))
# independent oracle: closed segment intersection and winding containment for simple polygons.
def on(a,b,p):return cross(a,b,p)==0 and min(a[0],b[0])<=p[0]<=max(a[0],b[0]) and min(a[1],b[1])<=p[1]<=max(a[1],b[1])
def segment(a,b,c,d):
 if any([on(a,b,c),on(a,b,d),on(c,d,a),on(c,d,b)]):return True
 return cross(a,b,c)*cross(a,b,d)<0 and cross(c,d,a)*cross(c,d,b)<0
def inside(p,q):
 winding=0
 for a,b in edges(p):
  if on(a,b,q):return True
  if a[1]<=q[1]<b[1] and cross(a,b,q)>0:winding+=1
  elif b[1]<=q[1]<a[1] and cross(a,b,q)<0:winding-=1
 return winding!=0
def oracle(a,b):
 return any(segment(p,q,r,s) for p,q in edges(a) for r,s in edges(b)) or inside(a,b[0]) or inside(b,a[0])
allaxes=list(normals(A))+list(normals(B))
assert not sat(A,B) and not oracle(A,B) and sat(A,B,[(1,0),(0,1)]) and sat(A,B,list(normals(A)))
assert sat(A,T) and oracle(A,T) and sat(A,H) and oracle(A,H)
assert sat(U,V) and not oracle(U,V)
Cpoints=[(a[0]-b[0],a[1]-b[1]) for a in A for b in B];C=hull(Cpoints)
assert not inside(C,(0,0))
seed=20261231;rng=random.Random(seed);counts={'intersect':0,'disjoint':0,'mismatch':0,'a_only_false_positive':0,'xy_false_positive':0,'tested':0}; examples={}
def random_poly(dx,dy):
 while True:
  p=hull([(rng.randint(-8,8)+dx,rng.randint(-8,8)+dy) for _ in range(rng.randint(3,12))])
  if len(p)>=3:return p
for i in range(2000):
 a=random_poly(0,0);b=random_poly(rng.randint(-20,20),rng.randint(-20,20));s=sat(a,b);o=oracle(a,b);counts['tested']+=1;counts['intersect' if o else 'disjoint']+=1;counts['mismatch']+=s!=o
 if not o and sat(a,b,list(normals(a))):counts['a_only_false_positive']+=1;examples.setdefault('a_only',{'a':a,'b':b})
 if not o and sat(a,b,[(1,0),(0,1)]):counts['xy_false_positive']+=1;examples.setdefault('xy',{'a':a,'b':b})
assert counts['mismatch']==0
axes=[{'axis':d,'a':interval(A,d),'b':interval(B,d),'separated':separated(A,B,d)} for d in allaxes]
assert interval(A,(1,1))==(0,4) and interval(B,(1,1))==(5,8)
parts=[[(0,0),(12,0),(12,4),(0,4)],[(0,4),(4,4),(4,12),(0,12)],[(8,4),(12,4),(12,12),(8,12)]]
assert all(not sat(p,V) for p in parts)
contained=[(1,1),(2,1),(2,2),(1,2)];outer=[(0,0),(4,0),(4,4),(0,4)]
assert sat(outer,contained) and oracle(outer,contained)
R={'python_seed':seed,'numpy':np.__version__,'matplotlib':matplotlib.__version__,'A':A,'B':B,'touch':T,'overlap':H,'axes':axes,'xy':{str(d):[interval(A,d),interval(B,d)] for d in [(1,0),(0,1)]},'diagonal':[interval(A,(1,1)),interval(B,(1,1))],'touch_diagonal':[interval(A,(1,1)),interval(T,(1,1))],'overlap_diagonal':[interval(A,(1,1)),interval(H,(1,1))],'difference_points':Cpoints,'difference_hull':C,'counterexample_concave':{'u':U,'v':V,'sat':sat(U,V),'oracle':oracle(U,V),'parts':parts},'random':counts,'examples':examples,'containment':{'outer':outer,'inner':contained},'gap_normalized':1/math.sqrt(2)}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(json.dumps(R,ensure_ascii=False,indent=2))
meta=[]
def fig(title,x='x',y='y',size=(6,4.6),lim=None):
 f,a=plt.subplots(figsize=size);a.set(title=title,xlabel=x,ylabel=y);a.grid(alpha=.15)
 if lim:a.set(xlim=lim[:2],ylim=lim[2:],aspect='equal')
 return f,a
def end(f,i,role):
 f.tight_layout(pad=.8);p=O/f'{i:02}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
 with Image.open(p) as im:im.load();meta.append({'path':'assets/'+p.name,'width':im.width,'height':im.height,'role':role,'type':'原创精确坐标几何模型及计算结果','minimum_font_px':33})
def poly(a,p,c,label=None,alpha=.2):
 a.add_patch(Polygon(p,closed=True,facecolor=c,edgecolor=c,alpha=alpha,lw=2));q=np.array(p+[p[0]]);a.plot(q[:,0],q[:,1],c=c,lw=2.4,label=label)
def main(a,b=B):
 poly(a,A,BLUE);poly(a,b,ORANGE);a.text(.8,.85,'A',color=BLUE,fontsize=22);c=np.mean(b,axis=0);a.text(c[0]+.05,c[1],'B',color=ORANGE,fontsize=22)
def arr(a,p,q,c=GRAY):
 a.annotate('',xy=q,xytext=p,arrowprops={'arrowstyle':'->','lw':2.5,'color':c})
def intervalrow(a,aa,bb,y=0):
 a.plot(aa,[y+.15]*2,'o-',c=BLUE,lw=5,ms=7);a.plot(bb,[y-.15]*2,'o-',c=ORANGE,lw=5,ms=7)
# 01 first spatial scene
f,a=fig('看起来挨得很近，实际仍有缝',lim=(-.4,4.5,-.4,4.5));main(a);a.plot([.5,4.5],[4,-0.0],c=GREEN,ls='--',lw=2);end(f,1,'真实几何间隙和一条分隔线')
# 02 AABB
f,a=fig('外接矩形已经重叠',lim=(-.4,4.5,-.4,4.5));main(a);a.add_patch(Rectangle((1,1),3,3,fill=False,edgecolor=ORANGE,ls='--',lw=2));a.add_patch(Rectangle((1,1),1,1,facecolor=PURPLE,alpha=.25));a.text(1.05,1.24,'重叠',fontsize=17,color=PURPLE);end(f,2,'外接矩形重叠的假阳性')
# 03 AABB intervals, rows distinct x/y
f,a=fig('只看 x / y，两个区间都相交','坐标值','',size=(6,3.7));intervalrow(a,interval(A,(1,0)),interval(B,(1,0)),1);intervalrow(a,interval(A,(0,1)),interval(B,(0,1)),0);a.axvspan(1,2,color=PURPLE,alpha=.13);a.set(xlim=(-.5,4.5),ylim=(-.5,1.5),yticks=[0,1],yticklabels=['y','x'],xticks=[0,1,2,3,4]);a.text(.1,1.26,'A',c=BLUE);a.text(3.7,.55,'B',c=ORANGE);end(f,3,'x和y方向投影区间都重叠')
# 04 projection foot for A corner and B witness onto diagonal axis, feet exact
f,a=fig('把点沿垂线投到同一直线',lim=(-.3,4.55,-.3,4.55));poly(a,A,BLUE);poly(a,B,ORANGE);a.plot([0,4.2],[0,4.2],c=GREEN,lw=2);p=np.array([1,4]);q=np.array([2.5,2.5]);a.plot([p[0],q[0]],[p[1],q[1]],ls='--',c=ORANGE,lw=2);a.scatter([1,2.5,2],[4,2.5,2],c=[ORANGE,ORANGE,BLUE],s=60,zorder=4);a.annotate('(2.5, 2.5)',q,xytext=(2.3,.65),fontsize=17,arrowprops={'arrowstyle':'->','color':ORANGE});a.annotate('(1, 4)',p,xytext=(.1,4.12),fontsize=17);end(f,4,'真正几何投影落点与轴方向')
# 05 edge normal right angle, local origin (1,4)
f,a=fig('边的方向与法线相差 90°',lim=(-.2,5.5,.5,5.5));poly(a,B,ORANGE);p=np.array([1.,4]);e=np.array([3.,-3]);mid=p+e/2;arr(a,p,p+e,ORANGE);arr(a,mid,mid+np.array([1.3,1.3]),GREEN);a.plot([2.75,3.0,2.75],[2.25,2.5,2.75],c=GREEN,lw=2);a.text(.2,1.3,'边 (3, -3)',c=ORANGE);a.text(3.15,4.05,'法线 (3, 3)',c=GREEN,fontsize=17);end(f,5,'从三角形边向量得到垂直候选方向')
# 06 actual dot values per vertex
f,a=fig('把每个顶点的 x + y 算出来','顶点','x + y');valsA=[x+y for x,y in A];valsB=[x+y for x,y in B];labs=['A0','A1','A2','A3','B0','B1','B2'];vals=valsA+valsB;a.bar(labs,vals,color=[BLUE]*4+[ORANGE]*3);a.set_ylim(0,9.5);[a.text(i,v+.25,str(v),ha='center') for i,v in enumerate(vals)];end(f,6,'各顶点的真实点积构造区间')
# 07 diagonal interval gap
f,a=fig('这个方向终于出现投影缝隙','点积 x + y','',size=(6,3.4));intervalrow(a,interval(A,(1,1)),interval(B,(1,1)));a.axvspan(4,5,color=GREEN,alpha=.15);a.set(xlim=(-.4,8.4),ylim=(-.6,.65),yticks=[],xticks=range(9));a.text(1.6,.31,'A',c=BLUE);a.text(6.3,-.46,'B',c=ORANGE);a.text(4.5,.43,'间隙',ha='center',color=GREEN,fontsize=17);end(f,7,'斜轴投影区间[0,4]与[5,8]严格分离')
# 08 candidate directions from both shapes, separate arrows outside
f,a=fig('候选轴来自双方所有边',lim=(-.8,5.4,-.8,5.2));main(a)
for p,q in [((1,0),(1,-.65)),((0,1),(-.65,1)),((2,1),(2.65,1)),((1,2),(1,2.65)),((2.5,2.5),(1.98,1.98)),((4,2.5),(4.65,2.5)),((2.5,4),(2.5,4.65))]:arr(a,p,q,GREEN)
end(f,8,'两个多边形各条边的法线，包含重复平行方向')
# 09 three spatial states; three rows intervals on same diagonal
f,axs=plt.subplots(1,3,figsize=(6,3.7),sharex=True,sharey=True)
for a,b,t in zip(axs,[B,T,H],['分离','刚好接触','重叠']):
 main(a,b);a.set(title=t,xlim=(-.2,4.2),ylim=(-.2,4.2),aspect='equal',xticks=[0,2,4],yticks=[0,2,4]);a.grid(alpha=.15)
 # right axis labels reduced but A and B clear
 for p in a.texts:p.set_fontsize(17)
 if t=='刚好接触':
  a.scatter([2],[2],c=RED,s=65,zorder=7);a.set_title('接触 (2,2)')
end(f,9,'平移三角形的分离、接触、穿入三状态')
# 10 actual two point differences vectors in original space
f,a=fig('a − b 是从 b 指向 a 的向量',lim=(-.3,4.45,-.3,4.45));main(a);a.scatter([2,1,4],[2,4,1],c=[BLUE,ORANGE,ORANGE],s=75);arr(a,(1,4),(2,2),GREEN);arr(a,(4,1),(2,2),PURPLE);a.text(.65,2.85,'(1, -2)',c=GREEN,fontsize=17);a.text(2.9,.7,'(-2, 1)',c=PURPLE,fontsize=17);end(f,10,'从两对顶点手算差向量')
# 11 difference hull of all 12 pair differences; origin excluded
f,a=fig('全部顶点差的凸包没有盖住原点','差向量 x','差向量 y',lim=(-4.7,1.8,-4.7,1.8));poly(a,C,BLUE);q=np.array(Cpoints);a.scatter(q[:,0],q[:,1],c=BLUE,s=38);a.scatter([0],[0],c=RED,s=95,zorder=5);a.annotate('原点',(0,0),xytext=(.55,.8),color=RED,arrowprops={'arrowstyle':'->','color':RED});a.plot([-2,1],[1,-2],c=GREEN,lw=4);end(f,11,'Minkowski差凸包及原点不在其中')
# 12 support face reflected triangle translated by A support vertex
f,a=fig('差集的边，可以来自原三角形的边','差向量 x','差向量 y',lim=(-4.7,1.8,-4.7,1.8));poly(a,C,BLUE,alpha=.10);rb=[(2-x,2-y) for x,y in B];poly(a,rb,ORANGE,alpha=.24);a.plot([-2,1],[1,-2],c=GREEN,lw=4);a.scatter([0],[0],c=RED,s=70);end(f,12,'支撑点减去支撑边得到差集暴露边')
# 13 independent oracle containment, no edge crossing
f,a=fig('没有边相交，也可能是包含',lim=(-.4,4.5,-.4,4.5));poly(a,outer,BLUE);poly(a,contained,ORANGE);a.scatter([contained[0][0]],[contained[0][1]],s=75,c=ORANGE);a.annotate('B的顶点在A内部',(1,1),xytext=(.15,2.8),fontsize=17,arrowprops={'arrowstyle':'->','color':ORANGE},color=ORANGE);end(f,13,'独立线段交叉法必须额外检查包含')
# 14 concave U and independent non-intersection
f,a=fig('凹形的空缺，投影却看不见',lim=(-.6,12.6,-.6,12.6));poly(a,U,BLUE);poly(a,V,ORANGE);a.text(5.4,6.55,'B',fontsize=17,c=ORANGE);a.text(.7,2.0,'U',fontsize=22,c=BLUE);end(f,14,'凹U形与缺口内独立方块，轴测试不适用')
# 15 exact convex decomposition
f,a=fig('把 U 拆成三个凸矩形',lim=(-.6,12.6,-.6,12.6));colors=[BLUE,GREEN,PURPLE]
for i,(p,c) in enumerate(zip(parts,colors),1):
 poly(a,p,c);q=np.mean(p,axis=0);a.text(*q,str(i),c=c,fontsize=24,ha='center',va='center')
poly(a,V,ORANGE);a.text(5.4,6.55,'B',fontsize=17,c=ORANGE);end(f,15,'凹多边形分解并逐块SAT')
# 16 independent random oracle comparison
f,a=fig('2000组凸多边形独立交叉验证','判定结果','组数');vals=[counts['intersect'],counts['disjoint'],counts['mismatch']];a.bar(['相交','分离','不一致'],vals,color=[BLUE,GREEN,RED]);[a.text(i,v+max(vals)*.03,str(v),ha='center') for i,v in enumerate(vals)];a.set_ylim(0,max(vals)*1.2);end(f,16,'固定种子随机案例，与线段相交+绕数独立oracle对比')
# 17 scale / tolerance
f,a=fig('倍乘轴向量，只会放大点积','点积坐标','',size=(6,3.5));intervalrow(a,interval(A,(1,1)),interval(B,(1,1)),1);intervalrow(a,interval(A,(3,3)),interval(B,(3,3)),0);a.set(xlim=(-1,25),ylim=(-.5,1.8),yticks=[0,1],yticklabels=['(3,3)','(1,1)']);a.text(4.6,1.38,'差 1',color=GREEN,fontsize=17);a.text(13.5,.38,'差 3',color=GREEN,fontsize=17);end(f,17,'轴长度缩放不改变分离布尔判定')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
