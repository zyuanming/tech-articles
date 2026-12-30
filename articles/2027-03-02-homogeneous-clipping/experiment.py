from pathlib import Path
from fractions import Fraction as F
import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Polygon, Rectangle
from PIL import Image
P=Path(__file__).parent; out=P/'assets';out.mkdir(exist_ok=True)
font=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc');assert font.exists()
font_manager.fontManager.addfont(str(font));plt.rcParams.update({'font.family':font_manager.FontProperties(fname=str(font)).get_name(),'font.size':18,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
BLUE='#24749c';ORANGE='#d67832';GREEN='#22815d';PURPLE='#82559a';GRAY='#6a6f73';RED='#bc424b'; meta=[]
A=np.array([0.,1.,-1]);B=np.array([-1.,-1.,3]);C=np.array([1.,-1.,3]); tri=np.array([A,B,C]);n=1.;far=5.;N=256

def clipcoord(p):
 x,y,d=p;return np.array([x,y,1.5*d-2.5,d])
planes=np.array([[1,0,0,1],[-1,0,0,1],[0,1,0,1],[0,-1,0,1],[0,0,1,1],[0,0,-1,1]],float)
def clip_poly(v,ps):
 v=list(np.asarray(v,float));
 for p in ps:
  dest=[]
  for a,b in zip(v,v[1:]+v[:1]):
   fa=a@p;fb=b@p
   if fa>=0:dest.append(a)
   if (fa>=0)!=(fb>=0):dest.append(a+(b-a)*(fa/(fa-fb)))
  v=dest
  if not v:break
 return np.array(v)
def ndc(v):return v[:,:3]/v[:,3,None]
clips=np.array([clipcoord(p) for p in tri]); clipped=clip_poly(clips,planes);correct=ndc(clipped);raw=ndc(clips)
assert np.all(clipped@planes.T>=-1e-10); assert np.all(clipped[:,3]>0)
# Include same naive post-divide geometry clip in NDC (planes are now regular cube).
post=clip_poly(np.c_[raw,np.ones(3)],planes)
xy=(np.arange(N)+.5)*2/N-1; xv,yv=np.meshgrid(xy,xy)
def mask(poly):
 if len(poly)<3:return np.zeros((N,N),bool)
 edges=[]
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  edges.append((b[0]-a[0])*(yv-a[1])-(b[1]-a[1])*(xv-a[0]))
 e=np.array(edges);return np.all(e>=-1e-12,axis=0)|np.all(e<=1e-12,axis=0)
cm=mask(correct[:,:2]); nm=mask(raw[:,:2]); pm=mask(post[:,:2])
# Independent intersection: analytic plane y=1/2-d/2, horizontal half span (d+1)/4.
# For a ray (x_ndc*d,y_ndc*d,d), solve d then check near/far and triangle bounds.
D=np.divide(.5,yv+.5,out=np.full_like(yv,np.inf),where=np.abs(yv+.5)>1e-15)
ray=(D>=1)&(D<=3)&(np.abs(xv*D)<=(D+1)/4+1e-12)
assert np.array_equal(cm,ray)
# Positive-w counterexample: clip in homogeneous and NDC should agree geometrically.
pos=np.array([[0.,.3,.5], B,C]); pc=np.array([clipcoord(p) for p in pos]); pcorrect=ndc(clip_poly(pc,planes)); ppost=clip_poly(np.c_[ndc(pc),np.ones(3)],planes)[:,:3]; assert np.array_equal(mask(pcorrect[:,:2]),mask(ppost[:,:2]))
# Motion sweep: A moves in depth while x,y and B,C fixed; w=0 is undefined for raw projection.
ds=np.round(np.linspace(-1.5,2.0,71),8); area=[]; naive=[]
for d in ds:
 vs=np.array([clipcoord([0.,1.,d]),clipcoord(B),clipcoord(C)]);q=clip_poly(vs,planes);area.append(int(mask(ndc(q)[:,:2]).sum()) if len(q)>=3 else 0);naive.append(None if d==0 else int(mask(ndc(vs)[:,:2]).sum()))
res={'camera_xyz_d':tri.tolist(),'near':1,'far':5,'clip':clips.tolist(),'clipped':clipped.tolist(),'correct_ndc':correct.tolist(),'naive_ndc':raw.tolist(),'postdivide_vertices':post.tolist(),'N':N,'correct_pixels':int(cm.sum()),'raw_pixels':int(nm.sum()),'postdivide_pixels':int(pm.sum()),'independent_ray_pixels':int(ray.sum()),'ray_mismatch':int(np.count_nonzero(cm^ray)),'raw_false_positive':int((nm&~cm).sum()),'raw_false_negative':int((cm&~nm).sum()),'post_false_positive':int((pm&~cm).sum()),'post_false_negative':int((cm&~pm).sum()),'positive_w_pixels':int(mask(pcorrect[:,:2]).sum()),'positive_w_ndc_pixels':int(mask(ppost[:,:2]).sum()),'motion':{'depths':ds.tolist(),'correct':area,'naive':naive},'versions':{'numpy':np.__version__,'matplotlib':matplotlib.__version__}}
(P/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)); print({k:v for k,v in res.items() if k!='motion'})

def end(fig,i,role):
 fig.tight_layout(pad=1);p=out/f'{i:02d}.png';fig.savefig(p,dpi=150,facecolor='white');plt.close(fig)
 with Image.open(p) as im:im.load(); meta.append({'path':f'assets/{p.name}','width':im.width,'height':im.height,'role':role,'type':'原创数学模型图','minimum_font_px':35})
def axes(title,xlabel='',ylabel='',xlim=None,ylim=None,figsize=(6,4.5)):
 f,a=plt.subplots(figsize=figsize);a.set(title=title,xlabel=xlabel,ylabel=ylabel); 
 if xlim:a.set_xlim(*xlim)
 if ylim:a.set_ylim(*ylim)
 return f,a
def screen(a):
 a.set(xlim=(-1,1),ylim=(-1,1),xticks=[-1,0,1],yticks=[-1,0,1],aspect='equal',xlabel='归一化屏幕 x',ylabel='归一化屏幕 y');a.grid(alpha=.18)
def poly(a,p,col=BLUE,alpha=.3,lw=2.5):a.add_patch(Polygon(np.array(p),closed=True,facecolor=col,edgecolor=col,alpha=alpha,lw=lw));q=np.vstack([p,p[0]]);a.plot(q[:,0],q[:,1],c=col,lw=lw)
def lab(a,x,y,t,dx=0,dy=0,c='black'):a.annotate(t,(x,y),xytext=(x+dx,y+dy),color=c,ha='center',va='center')
# 01 two raster masks with consistent coordinate axes
f,axs=plt.subplots(1,2,figsize=(6,4.2));
for a,m,c,t in zip(axs,[cm,nm],[BLUE,ORANGE],['先裁剪','直接除法']):
 rgb=np.full((N,N,3),255,np.uint8);rgb[m]=np.array(matplotlib.colors.to_rgb(c))*255;a.imshow(rgb,origin='lower',extent=(-1,1,-1,1));a.set(title=t,xticks=[-1,0,1],yticks=[-1,0,1],xlabel='x');a.set_ylabel('y' if a is axs[0] else '')
end(f,1,'同一三角形两种实际软件掩膜')
f,a=axes('摄像机看到的侧面','向前距离 d','高度 y',(-1.6,5.2),(-2,2));a.axvline(0,c=GRAY,ls='--');a.axvline(1,c=GREEN,lw=2.5);a.axvline(5,c=PURPLE,lw=2.5);a.axvspan(1,5,color=GREEN,alpha=.08);a.plot([-1,3],[1,-1],c=ORANGE,lw=3);a.scatter([-1,3],[1,-1],s=80,c=[ORANGE,BLUE]);lab(a,-1,1,'A',dy=.3);lab(a,3,-1,'B、C 重合',dy=-.4);a.scatter([0],[0],s=95,c=GRAY,zorder=5);a.annotate('镜头原点',(0,0),xytext=(-.7,-1.1),ha='left',arrowprops={'arrowstyle':'->','color':GRAY});lab(a,1,1.6,'近面 d=1',dx=.8,c=GREEN);lab(a,5,1.1,'远面 d=5',dx=-.9,c=PURPLE);end(f,2,'侧视实际输入与近面位置')
f,a=axes('同一条射线投到同一个点','向前距离 d','高度 y',(-.2,4.4),(-.3,2.9));a.axvline(0,c=GRAY);a.axvline(1,c=GREEN,ls='--');a.plot([0,4],[0,2],c=BLUE,lw=3);a.scatter([1,2,4],[.5,1,2],s=80,c=[GREEN,BLUE,BLUE]);lab(a,1,.5,'(1, 0.5)',dy=.35);lab(a,2,1,'(2, 1)',dy=.4);lab(a,4,2,'(4, 2)',dx=-.4,dy=.45);a.text(.06,.88,'同一条射线：y/d = 0.5',transform=a.transAxes,color=BLUE);end(f,3,'相似三角形展示同射线投影')
f,a=axes('同一个 x，除以正或负的 d','向前距离 d','投影 x/d',(-2,4),(-3.5,3.5));d1=np.linspace(-2,-.08,220);d2=np.linspace(.08,4,220);a.plot(d1,1/d1,c=ORANGE,lw=3);a.plot(d2,1/d2,c=BLUE,lw=3);a.axvline(0,c=GRAY,ls='--');a.axvline(1,c=GREEN,ls=':');a.scatter([-1,1],[-1,1],c=[ORANGE,BLUE],s=80);lab(a,-1,-1,'背后翻面',dx=-.1,dy=-.6);lab(a,1,1,'近面',dx=.8,dy=.6);end(f,4,'除法跨零的极点与反号')
# edge A->C at t=.25, singular. Both projected x and y.
f,a=axes('A→C 边的投影在 t=1/4 断开','沿边比例 t','投影 y',(-.03,1.03),(-4,4));
for lo,hi in [(0,.245),(.255,1)]:
 t=np.linspace(lo,hi,250);d=-1+4*t;y=1-2*t;a.plot(t,y/d,c=ORANGE,lw=3)
a.axvline(.25,c=RED,ls='--');a.axvline(.5,c=GREEN,ls=':');a.scatter([0,1,.5],[-1,-1/3,0],s=75,c=[ORANGE,BLUE,GREEN]);lab(a,.25,3.3,'w=0',dx=.12);lab(a,.5,-2.9,'近面',dx=.11,c=GREEN);end(f,5,'线段的投影不是简单连接端点')
f,a=axes('裁剪体：四个侧面加前后面','向前距离 d','横向坐标 x',(-.6,5.5),(-5.7,5.7)); poly(a,[(1,-1),(5,-5),(5,5),(1,1)],GREEN,.15);a.plot([0,5],[0,5],c=GRAY,ls='--');a.plot([0,5],[0,-5],c=GRAY,ls='--');a.axvline(1,c=GREEN,ls=':');a.axvline(5,c=PURPLE,ls=':');a.text(1.15,4.5,'近面');a.text(3.7,-4.6,'远面');a.scatter([0],[0],c=GRAY,s=60);end(f,6,'视锥剖面对应六个半空间')
f,a=axes('近面测试量 f=z+w','顶点','f（带符号测试值）',None,(-6,6)); vals=clips[:,2]+clips[:,3];a.bar(['A','B','C'],vals,color=[ORANGE,BLUE,BLUE]);a.axhline(0,c=GRAY);[a.text(i,v+(.35 if v>=0 else -.6),f'{v:g}',ha='center') for i,v in enumerate(vals)];end(f,7,'线性测试值区分内外')
f,a=axes('从 A 走到 C，恰好走到一半','沿边比例 t','测试量 f',(-.05,1.05),(-6,6));a.plot([0,1],[-5,5],c=BLUE,lw=3);a.axhline(0,c=GRAY);a.axvline(.5,c=GREEN,ls='--');a.scatter([0,.5,1],[-5,0,5],s=100,c=[ORANGE,GREEN,BLUE]);lab(a,.5,0,'交点',dx=.15,dy=-1,c=GREEN);end(f,8,'线性求交 t=1/2')
f,a=axes('舍去 d：x-y 正投影','横向 x','高度 y',(-1.3,1.3),(-1.35,1.35));poly(a,tri[:,:2],ORANGE,.12);poly(a,[[-.5,0],[-1,-1],[1,-1],[.5,0]],GREEN,.3);a.plot([-.5,.5],[0,0],c=GREEN,lw=4);a.scatter([0,-.5,.5,-1,1],[1,0,0,-1,-1],c=[ORANGE,GREEN,GREEN,BLUE,BLUE],s=75);lab(a,0,1,'A',dy=.2);lab(a,-.5,0,'I',dx=-.2,dy=.18);lab(a,.5,0,'J',dx=.2,dy=.18);lab(a,-1,-1,'B',dy=-.2);lab(a,1,-1,'C',dy=-.2);end(f,9,'裁剪后三角形变四边形（x-y投影）')
f,a=axes('先求交，再投到屏幕','归一化屏幕 x','归一化屏幕 y',(-.75,.75),(-.6,.25));a.set_aspect('equal');poly(a,correct[:,:2],BLUE,.25);a.scatter(correct[:,0],correct[:,1],s=75,c=BLUE);lab(a,-.5,0,'I (-0.5, 0)',dx=.13,dy=.12);lab(a,.5,0,'J (0.5, 0)',dx=-.13,dy=.12);lab(a,-1/3,-1/3,'B',dy=-.14);lab(a,1/3,-1/3,'C',dy=-.14);end(f,10,'正确四边形的NDC坐标')
f,a=axes('教学实现：四边形可拆成两片','归一化屏幕 x','归一化屏幕 y',(-.75,.75),(-.6,.25));a.set_aspect('equal');q=correct[:,:2];poly(a,q[[0,1,2]],BLUE,.25);poly(a,q[[0,2,3]],GREEN,.25);a.plot([q[0,0],q[2,0]],[q[0,1],q[2,1]],c=GRAY,ls='--',lw=2);a.text(-.18,-.14,'片 1',c=BLUE);a.text(.19,-.14,'片 2',c=GREEN);end(f,11,'三角化用于光栅化')
f,a=axes('直接除法再裁深度，仍然错','归一化屏幕 x','归一化屏幕 y',(-.9,.9),(-1.08,.2),figsize=(6,5));a.set_aspect('equal');poly(a,raw[:,:2],ORANGE,.12);poly(a,correct[:,:2],BLUE,.22);poly(a,post[:,:2],RED,.4);from matplotlib.lines import Line2D; a.legend(handles=[Line2D([0],[0],color=BLUE,lw=3,label='正确'),Line2D([0],[0],color=ORANGE,lw=3,label='裸除法'),Line2D([0],[0],color=RED,lw=3,label='后裁剪')],loc='upper center',bbox_to_anchor=(.5,-.19),ncol=3,fontsize=17,frameon=False);end(f,12,'真正进行三维NDC立方体后裁剪的反例')
f,a=axes('逐像素核对：射线独立求交','校验项','像素数',None,None); vals=[int(cm.sum()),int(ray.sum()),int((cm^ray).sum())];a.bar(['裁剪填充','射线求交','不一致'],vals,color=[BLUE,GREEN,RED]);[a.text(i,v+max(vals)*.025,str(v),ha='center') for i,v in enumerate(vals)];a.set_ylim(0,max(vals)*1.2);end(f,13,'独立射线法逐像素核对')
f,a=axes('反例：三个 w 都为正时','归一化屏幕 x','归一化屏幕 y',(-.8,.8),(-.55,.7));a.set_aspect('equal');poly(a,pcorrect[:,:2],BLUE,.28);q2=np.vstack([ppost[:,:2],ppost[0,:2]]);a.plot(q2[:,0],q2[:,1],c=ORANGE,lw=2.5,ls='--');a.legend(handles=[Line2D([0],[0],color=BLUE,lw=3,label='先裁'),Line2D([0],[0],color=ORANGE,lw=3,ls='--',label='后裁')],loc='upper center',bbox_to_anchor=(.5,-.18),ncol=2,fontsize=17,frameon=False);end(f,14,'全正w的几何后裁剪控制')
f,a=axes('连续移动 A，裸除法在零点失效','A 的向前距离 d','覆盖像素数',(-1.55,2.05),None);a.plot(ds,area,c=BLUE,label='先裁剪',lw=3);a.plot(ds,[np.nan if x is None else x for x in naive],c=ORANGE,label='裸除法',lw=2);a.axvline(0,c=GRAY,ls='--');a.axvline(1,c=GREEN,ls=':');a.legend(loc='upper right',fontsize=17);end(f,15,'移动实验覆盖面积变化')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
