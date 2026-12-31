from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
from collections import Counter
import random,json
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Polygon,Patch
root=Path(__file__).resolve().parent;assets=root/'assets';assets.mkdir(exist_ok=True)
P=[(0,0),(9,0),(10,8),(7,9),(6,3),(4,3),(3,9),(-1,8)]
def orient(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def area2(poly):return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(poly,poly[1:]+poly[:1]))
def inside_tri(p,t):
 o=[orient(t[i],t[(i+1)%3],p) for i in range(3)];return min(o)>=0 or max(o)<=0
def seg_on(p,a,b):return orient(a,b,p)==0 and all(min(a[i],b[i])<=p[i]<=max(a[i],b[i]) for i in range(2))
def segments_intersect(a,b,c,d):
 q=[orient(a,b,c),orient(a,b,d),orient(c,d,a),orient(c,d,b)]
 return q[0]*q[1]<0 and q[2]*q[3]<0 or any([seg_on(c,a,b),seg_on(d,a,b),seg_on(a,c,d),seg_on(b,c,d)])
def validate(poly):
 n=len(poly)
 if n<3:raise ValueError('too_few')
 if len(set(poly))!=n:raise ValueError('duplicate')
 # Restriction to no three collinear (including nonconsecutive), simplifies strict ear proof.
 if any(orient(a,b,c)==0 for a,b,c in combinations(poly,3)):raise ValueError('collinear')
 for i,j in combinations(range(n),2):
  if j==i+1 or (i==0 and j==n-1):continue
  if segments_intersect(poly[i],poly[(i+1)%n],poly[j],poly[(j+1)%n]):raise ValueError('self_intersection')
 if area2(poly)==0:raise ValueError('zero_area')
def get_candidates(poly,ring,stat=None):
 out=[]
 for j,i in enumerate(ring):
  a,b,c=ring[j-1],i,ring[(j+1)%len(ring)]
  o=orient(poly[a],poly[b],poly[c]);blocked=[]
  if stat is not None:stat['turn_tests']+=1
  if o>0:
   for k in ring:
    if k in [a,b,c]:continue
    if stat is not None:stat['point_tests']+=1
    if inside_tri(poly[k],[poly[a],poly[b],poly[c]]):blocked.append(k)
  out.append(dict(center=i,tri=[a,b,c],cross=o,blocked=blocked,ear=o>0 and not blocked))
 return out
def cut(poly):
 validate(poly);ring=list(range(len(poly)))
 if area2(poly)<0:ring.reverse()
 tris=[];trace=[];stat={'turn_tests':0,'point_tests':0}
 while len(ring)>3:
  cand=get_candidates(poly,ring,stat);ear=next((c for c in cand if c['ear']),None)
  if ear is None:raise RuntimeError('no ear')
  old=ring.copy();ring.remove(ear['center']);tris.append(ear['tri']);trace.append(dict(before=old,candidates=cand,chosen=ear,after=ring.copy()))
 tris.append(ring.copy())
 return tris,trace,stat
# independent exact rational triangle intersection, clipping by directed half-plane
def tri_overlap(t1,t2):
 q=[tuple(map(F,v)) for v in t1];t2=list(t2)
 if area2(t2)<0:t2=t2[::-1]
 for a,b in zip(t2,t2[1:]+t2[:1]):
  if not q:return F(0)
  out=[]
  for s,e in zip(q[-1:]+q[:-1],q):
   os,oe=orient(a,b,s),orient(a,b,e)
   if (os>=0)!=(oe>=0):
    u=F(os,os-oe);out.append(tuple(s[d]+u*(e[d]-s[d]) for d in (0,1)))
   if oe>=0:out.append(e)
  q=out
 return abs(area2(q))/2 if q else F(0)
def verify(poly,tris):
 tt=[[poly[i] for i in t] for t in tris];aa=[F(orient(*t),2) for t in tt]
 assert all(a>0 for a in aa);assert len(tt)==len(poly)-2;assert sum(aa)==F(abs(area2(poly)),2)
 overlaps=[tri_overlap(a,b) for a,b in combinations(tt,2)];assert all(v==0 for v in overlaps)
 boundary={tuple(sorted((i,(i+1)%len(poly)))) for i in range(len(poly))}
 edges=Counter(tuple(sorted((t[i],t[(i+1)%3]))) for t in tris for i in range(3))
 assert {e for e,c in edges.items() if c==1}==boundary
 assert all(v==2 for e,v in edges.items() if e not in boundary)
 return aa,overlaps,edges
def poly_inside(p,poly):
 # exact ray parity; separately return None for boundary
 if any(seg_on(p,a,b) for a,b in zip(poly,poly[1:]+poly[:1])):return None
 hit=False
 for a,b in zip(poly,poly[1:]+poly[:1]):
  if (a[1]>p[1])!=(b[1]>p[1]):
   x=F(a[0])+F(p[1]-a[1],b[1]-a[1])*(b[0]-a[0]);hit^=x>p[0]
 return hit
tris,trace,stat=cut(P);aa,ov,edges=verify(P,tris);fan=[[0,i,i+1] for i in range(1,len(P)-1)];fana=[F(orient(*(P[i] for i in t)),2) for t in fan]
bad=next(c for c in trace[0]['candidates'] if c['cross']>0 and c['blocked'])
# quarter-grid samples shifted so many triangle boundaries excluded separately for strict coverage compare.
xs=[F(k,4)+F(1,8) for k in range(-4,40)];ys=[F(k,4)+F(1,8) for k in range(0,36)];grid=np.zeros((len(ys),len(xs)),int);fan_grid=grid.copy();correct=grid.copy();excluded=0;checked=0;badfan=0;overfan=0;outsidefan=0
for iy,y in enumerate(ys):
 for ix,x in enumerate(xs):
  p=(x,y);pin=poly_inside(p,P)
  if pin is None:grid[iy,ix]=-1;excluded+=1;continue
  T=[[P[i] for i in t] for t in tris];FF=[[P[i] for i in t] for t in fan]
  if any(seg_on(p,t[i],t[(i+1)%3]) for t in T+FF for i in range(3)):grid[iy,ix]=-1;excluded+=1;continue
  f=sum(inside_tri(p,t) for t in FF);g=sum(inside_tri(p,t) for t in T);assert g==int(pin);checked+=1
  fan_grid[iy,ix]=f;correct[iy,ix]=g;grid[iy,ix]=1 if pin else 0;badfan+=f!=int(pin);overfan+=f>1;outsidefan+=not pin and f>0
rng=random.Random(20270328);rays=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
random_results=[];rejected=Counter()
while len(random_results)<100:
 poly=[(x*r,y*r) for (x,y),r in zip(rays,[rng.randrange(2,20) for _ in rays])]
 try:tt,tr,st=cut(poly)
 except ValueError as e:rejected[str(e)]+=1;continue
 ar,oo,ee=verify(poly,tt)
 random_results.append(dict(poly=poly,triangles=tt,turn_tests=st['turn_tests'],point_tests=st['point_tests'],area=str(sum(ar)),pair_checks=len(oo)))
# reversed winding, malformed and unsupported degeneracies
rev=P[::-1];rt,_,_=cut(rev);verify(rev,rt)
invalid={'bowtie':[(0,0),(4,4),(0,4),(4,0)],'duplicate':[(0,0),(4,0),(4,4),(0,4),(4,0)],'collinear':[(0,0),(2,0),(4,0),(4,4),(0,4)]}
invalid_results={}
for k,p in invalid.items():
 try:cut(p);assert False
 except ValueError as e:invalid_results[k]=str(e)
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);tf=FontProperties(fname=font.get_file(),size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#367b9f';green='#259887';orange='#ce6a31';gray='#dce3e6';purple='#8764a1';dark='#263c49'
meta=[];colors=[blue,green,orange,purple,'#a58d40','#9e6686']
def fg(title,sz=(7.2,5.5)):
 f,a=plt.subplots(figsize=sz,layout='constrained');a.set_title(title,fontproperties=tf,pad=12);return f,a
def save(f,num,role):
 path=assets/f'{num:02}.png';f.savefig(path,dpi=110);plt.close(f)
 with Image.open(path) as im:im.verify()
 with Image.open(path) as im:w,h=im.size
 meta.append(dict(path='assets/'+path.name,type='原创计算几何/教学图',role=role,width=w,height=h,minimum_font_px=23))
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def outline(ax,poly=P,ring=None,fill=True,labels=True):
 if ring is None:ring=list(range(len(poly)))
 q=[poly[i] for i in ring];ax.add_patch(Polygon(q,closed=True,fc=gray if fill else 'none',ec=dark,lw=2,zorder=1));ax.set_aspect('equal');ax.autoscale();ax.margins(.15);ax.axis('off')
 if labels:
  center=np.mean(np.array(q),axis=0)
  for i in ring:
   x,y=poly[i];off=np.array([x,y])-center;off=off/(np.linalg.norm(off) or 1)*.37;text(ax,x+off[0],y+off[1],str(i),ha='center',va='center',zorder=10)
def triangle(ax,t,c,alpha=.45,poly=P):
 ax.add_patch(Polygon([poly[i] for i in t],closed=True,fc=c,ec=c,alpha=alpha,lw=2,zorder=3))
def lines(ax,poly,tt):
 for t,c in zip(tt,colors):triangle(ax,t,c,.55,poly)
f,a=plt.subplots(1,2,figsize=(7.2,4.6),layout='constrained')
outline(a[0],labels=False);lines(a[0],P,fan);a[0].set_title('单点扇形',fontproperties=font);outline(a[1],labels=False);lines(a[1],P,tris);a[1].set_title('耳切三角化',fontproperties=font);save(f,1,'同一凹多边形扇形与耳切输出，颜色区分三角形')
f,a=fg('八个边界顶点：中间有凹口');outline(a);save(f,2,'固定凹八边形原始边界、顶点编号')
f,a=fg('凸多边形：扇形可以完整铺开');Q=[(0,0),(4,0),(6,3),(3,6),(-1,3)];outline(a,Q);lines(a,Q,[[0,i,i+1] for i in range(1,len(Q)-1)]);save(f,3,'独立凸五边形的单顶点扇形合法示意')
f,a=fg('凹多边形：扇形误填凹口');outline(a,fill=False);triangle(a,[0,3,4],orange,.55);triangle(a,[0,2,3],blue,.4);save(f,4,'凹八边形中扇形的两个真实三角重叠及域外示意')
f,a=fg('扇形面积：有向求和会发生抵消',(7.2,4.7));v=[float(x) for x in fana];a.bar(range(1,7),v,color=[blue if x>0 else orange for x in v]);a.axhline(0,c=dark);a.set_xlabel('扇形三角形编号');a.set_ylabel('有向面积')
for i,z in enumerate(v):text(a,i+1,z+(1 if z>=0 else -4),f'{z:g}',ha='center');a.set_ylim(-26,42)
save(f,5,'扇形六个有向面积，负项抵消但不能代表几何覆盖')
f,a=fg('转向叉积：凸角与凹角');outline(a);cand=trace[0]['candidates']
for c in cand:
 i=c['center'];u,v=P[i];a.scatter(u,v,s=100,c=green if c['cross']>0 else orange,zorder=8)
save(f,6,'实际逆时针环局部叉积符号，绿凸橙凹')
f,a=fg('凸角不一定是耳：三角形里还有顶点');outline(a);triangle(a,bad['tri'],orange,.55)
for i in bad['blocked']:a.scatter(*P[i],s=130,facecolors='none',edgecolors='#b62241',lw=3,zorder=9)
save(f,7,'真实被其他顶点堵住的凸候选')
f,a=fg('三角形内部测试：三个同向叉积');q=[(0,0),(6,0),(2,5)];outline(a,q,labels=False);a.scatter([2,5],[2,4],c=[green,orange],s=100,zorder=6);text(a,2,2.45,'内点',ha='center');text(a,5,4.45,'外点',ha='center');save(f,8,'独立点在三角形测试的内点外点示意')
f,a=fg('第一只耳：可以放心剪掉');outline(a,ring=trace[0]['before']);triangle(a,trace[0]['chosen']['tri'],green,.65);save(f,9,'真实第一轮选择的耳三角形')
f,a=fg('删除耳尖后，相邻关系改变');outline(a,ring=trace[0]['after']);tip=trace[0]['chosen']['center'];a.scatter(*P[tip],marker='x',c=orange,s=100,zorder=6);save(f,10,'首轮删点后的剩余七边形及被删顶点')
for idx,num in [(1,11),(2,12),(3,13),(4,14)]:
 f,a=fg(f'第{idx+1}次剪耳：剩余边界正在缩小');outline(a,ring=trace[idx]['before']);triangle(a,trace[idx]['chosen']['tri'],green,.65);save(f,num,f'第{idx+1}次实际剪耳，前一轮剪下区域已不在剩余环内')
f,a=fg('六个三角形：内部没有正面积交叠');outline(a);lines(a,P,tris);save(f,15,'实际耳切最终六个三角形几何分区')
f,a=fg('检查：六个面积刚好加回原面积',(7.2,4.5));a.bar(range(1,7),[float(x) for x in aa],color=colors);a.set_xlabel('耳切输出顺序');a.set_ylabel('三角形面积')
for i,z in enumerate(aa):text(a,i+1,float(z)+.5,str(float(z)).rstrip('0').rstrip('.') if z.denominator==2 else str(z),ha='center')
a.set_ylim(0,max(aa)*1.25);save(f,16,'耳切三角形各自正面积，总和等于原八边形')
f,a=plt.subplots(1,2,figsize=(7.2,4.5),layout='constrained')
for ax,grid1,title in [(a[0],fan_grid,'扇形覆盖次数'),(a[1],correct,'耳切覆盖次数')]:
 display=grid1.copy();display[grid<0]=-1;ax.imshow(display,origin='lower',cmap=matplotlib.colors.ListedColormap(['#9faab1','#fbfaf6',green,orange,purple]),vmin=-1,vmax=3,interpolation='nearest');ax.axis('off');ax.set_title(title,fontproperties=font)
save(f,17,'实际1584个格点检查，边界灰、0白、1绿、2橙、3紫')
f,a=plt.subplots(1,3,figsize=(7.2,3.5),layout='constrained')
for ax,(k,p),title in zip(a,invalid.items(),['自交','重复点','三点共线']):
 outline(ax,p,fill=False,labels=False);xx,yy=np.array(p).T;ax.scatter(xx,yy,s=35,color=orange);ax.set_title(title,fontproperties=font)
 if k=='duplicate':
  ax.scatter(*p[1],facecolors='none',edgecolors='#b62241',s=130,lw=2,zorder=8);ax.annotate('1=4',p[1],xytext=(-18,-22),textcoords='offset points',fontsize=15,color='#b62241',ha='center')
save(f,18,'本实现拒绝的三种明确输入')
result={'polygon':P,'area':str(F(area2(P),2)),'fan':fan,'fan_signed_areas':[str(a) for a in fana],'fan_absolute_sum':str(sum(abs(a) for a in fana)),'ear_triangles':tris,'ear_areas':[str(a) for a in aa],'trace':trace,'stat':stat,'pair_overlap_areas':[str(v) for v in ov],'edge_counts':{str(k):v for k,v in edges.items()},'grid':{'total':len(xs)*len(ys),'excluded':excluded,'checked':checked,'fan_wrong':badfan,'fan_overlap':overfan,'fan_outside':outsidefan,'ear_wrong':0},'random':random_results,'random_rejected':dict(rejected),'invalid':invalid_results,'seed':20270328,'reversed_triangles':rt}
(root/'results.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');(root/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print({k:v for k,v in result.items() if k not in ('random','trace','edge_counts')},'bad candidate',bad)
