from pathlib import Path
from itertools import permutations
from fractions import Fraction as F
import json,random
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
base=Path(__file__).resolve().parent;assets=base/'assets';assets.mkdir(exist_ok=True)
W,H=240,160;Y,X=np.indices((H,W));X=X+.5;Y=Y+.5
bg=np.empty((H,W,3));bg[:]=[.035,.055,.08];bg+=(np.floor(X/20)%2==np.floor(Y/20)%2)[...,None]*.035
RED=np.array([1.,.08,.04]);BLUE=np.array([.04,.15,1.]);GREEN=np.array([.04,.9,.22])
def layer(color,mask,alpha,z):return dict(color=np.broadcast_to(np.asarray(color),(H,W,3)),alpha=np.asarray(mask)*alpha,depth=np.broadcast_to(z,(H,W)))
A=layer(RED,(X-94)**2+(Y-78)**2<56**2,.58,1.0)
B=layer(BLUE,(X-146)**2+(Y-83)**2<56**2,.54,2.0)
C=layer(GREEN,(X-119)**2+(Y-111)**2<41**2,.46,1.5)
def over(dst,src,alpha):return src*alpha[...,None]+dst*(1-alpha[...,None])
def render(layers,order,bg=bg,opaque_depth=None,write=False):
 dst=bg.copy();depth=np.full((H,W),np.inf) if opaque_depth is None else opaque_depth.copy()
 for i in order:
  s=layers[i];pass_=(s['depth']<depth)&(s['alpha']>0);aa=np.where(pass_,s['alpha'],0)
  dst=over(dst,s['color'],aa)
  if write:depth=np.where(pass_,s['depth'],depth)
 return dst
def exact(layers,bg=bg,opaque_depth=None):
 # Far-to-near per-pixel order in this synthetic orthographic model, lower z=near.
 depths=np.stack([l['depth'] for l in layers]);alphas=np.stack([l['alpha'] for l in layers]);cols=np.stack([l['color'] for l in layers]);order=np.argsort(-depths,axis=0,kind='stable');out=bg.copy();y,x=np.indices((H,W))
 for k in range(len(layers)):
  idx=order[k];a=alphas[idx,y,x]
  if opaque_depth is not None:a=np.where(depths[idx,y,x]<opaque_depth,a,0)
  out=over(out,cols[idx,y,x],a)
 return out
def weighted(layers,bg=bg,order=None):
 # Unit weighting teaching variant: sum alpha*color, sum alpha, product transmission.
 # Not the tuned depth weights or complete JCGT implementation.
 accum=np.zeros_like(bg);w=np.zeros((H,W));T=np.ones((H,W))
 for i in (range(len(layers)) if order is None else order):
  s=layers[i];a=s['alpha'];accum+=a[...,None]*s['color'];w+=a;T*=1-a
 avg=np.divide(accum,w[...,None],out=np.zeros_like(accum),where=w[...,None]>0)
 return avg*(1-T[...,None])+bg*T[...,None]
pair=[A,B];correct=exact(pair);wrong=render(pair,[0,1]);assert np.max(abs(correct-render(pair,[1,0])))==0
nearwrite=render(pair,[0,1],write=True);farwrite=render(pair,[1,0],write=True)
assert np.max(abs(farwrite-correct))==0
both=(A['alpha']>0)&(B['alpha']>0)
opaque_mask=(X>104)&(X<134)&(Y>35)&(Y<125);opaque_depth=np.where(opaque_mask,1.5,np.inf)
opaque_bg=np.where(opaque_mask[...,None],np.array([.56,.42,.13]),bg)
occ=exact(pair,opaque_bg,opaque_depth)
# Same two screen-aligned rectangles; their varying depths cross at x=120.
cross_mask=(X>=32)&(X<208)&(Y>=38)&(Y<122)
P=layer(RED,cross_mask,.6,1.5+.006*(X-120));Q=layer(BLUE,cross_mask,.5,1.5-.006*(X-120));cross=[P,Q];cross_exact=exact(cross);cross0=render(cross,[0,1]);cross1=render(cross,[1,0])
tri=[A,B,C];tri_exact=exact(tri);tri_p={''.join(map(str,k)):render(tri,k) for k in permutations(range(3))}
w=weighted(tri);wp=[weighted(tri,order=k) for k in permutations(range(3))];assert max(np.max(abs(v-w)) for v in wp)<1e-14
wc=weighted(cross)
def err(a,b):return float(np.sqrt(np.mean((a-b)**2)))
# exact rational arithmetic single-pixel examples
def ov_pm(s,d):
 return tuple(s[i]+d[i]*(1-s[3]) for i in range(4))
red=(F(1,2),F(0),F(0),F(1,2));blue=(F(0),F(0),F(1,2),F(1,2));black=(F(0),F(0),F(0),F(1))
ex_r=ov_pm(red,ov_pm(blue,black));ex_b=ov_pm(blue,ov_pm(red,black))
rng=random.Random(20270401);assoc=0
for i in range(400):
 def randpm():
  a=F(rng.randrange(0,11),10);return tuple(F(rng.randrange(0,11),10)*a for _ in range(3))+(a,)
 p,q,r=[randpm() for _ in range(3)]
 assert ov_pm(p,ov_pm(q,r))==ov_pm(ov_pm(p,q),r);assoc+=1
# independently compare vectorized exact to scalar closed front-to-back compositing for sampled pixel grid
scalar_checks=0;max_scalar=0
for layers,truth,dstop,basecolor in [(pair,correct,None,bg),(cross,cross_exact,None,bg),(tri,tri_exact,None,bg),(pair,occ,opaque_depth,opaque_bg)]:
 for yy in range(0,H,7):
  for xx in range(0,W,7):
   inds=sorted(range(len(layers)),key=lambda k:(layers[k]['depth'][yy,xx],-k));T=1.;v=np.zeros(3)
   for k in inds:
    l=layers[k];al=l['alpha'][yy,xx]
    if dstop is not None and l['depth'][yy,xx]>=dstop[yy,xx]:continue
    v+=T*al*l['color'][yy,xx];T*=1-al
   v+=T*basecolor[yy,xx];max_scalar=max(max_scalar,float(np.max(abs(v-truth[yy,xx]))));scalar_checks+=1
assert max_scalar<1e-14
def sRGB(z):return np.where(z<=.0031308,12.92*z,1.055*np.maximum(z,0)**(1/2.4)-.055)
def show(a,z):a.imshow(np.clip(sRGB(z),0,1),interpolation='nearest');a.axis('off')
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);tf=FontProperties(fname=font.get_file(),size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
bluec='#367b9f';green='#259887';orange='#ce6a31';gray='#dce3e6';purple='#8764a1'
meta=[]
def fg(title,sz=(7.2,4.7)):
 f,a=plt.subplots(figsize=sz,layout='constrained');a.set_title(title,fontproperties=tf,pad=12);return f,a
def save(f,num,role):
 path=assets/f'{num:02}.png';f.savefig(path,dpi=110);plt.close(f)
 with Image.open(path) as im:im.verify()
 with Image.open(path) as im:ww,hh=im.size
 meta.append(dict(path='assets/'+path.name,type='原创软件合成/教学图',role=role,width=ww,height=hh,minimum_font_px=23))
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def paired(title1,z1,title2,z2,num,role):
 f,a=plt.subplots(1,2,figsize=(7.2,3.8),layout='constrained')
 for ax,z,t in [(a[0],z1,title1),(a[1],z2,title2)]:show(ax,z);ax.set_title(t,fontproperties=font)
 save(f,num,role)
paired('正确：先远后近',correct,'错误：先近后远',wrong,1,'真实程序合成同样两个透明圆形，重叠颜色不同')
f,a=fg('从眼睛出发：近、远、背景',(7.2,3.8));a.axis('off');a.set_xlim(0,8);a.set_ylim(0,3)
for xx,c,l in [(2.3,'#dc5b4d','近：红'),(4.5,'#4c7ed5','远：蓝'),(6.6,'#314451','背景')]:
 a.add_patch(Rectangle((xx,1.1),.45,1.1,fc=c));text(a,xx+.22,.68,l,ha='center')
a.annotate('',(7.5,1.65),(.65,1.65),arrowprops=dict(arrowstyle='->',lw=2,color='black'));text(a,.45,2.1,'眼睛',ha='center');save(f,2,'沿视线的两个透射层和不透明背景示意')
f,a=fg('不透明背景上方的一层：颜色按α加权');a.axis('off');a.set_xlim(0,7);a.set_ylim(0,3)
for x,c,t in [(0.25,[1,0,0],'源红'),(2.75,[0,0,1],'背景蓝'),(5.25,[.5,0,.5],'合成')]:
 a.add_patch(Rectangle((x,1.1),1.45,1,fc=sRGB(np.array(c))));text(a,x+.72,.67,t,ha='center')
text(a,.97,2.32,'×½',ha='center');text(a,3.47,2.32,'×½',ha='center');text(a,2.2,1.59,'+',ha='center');text(a,4.7,1.59,'=',ha='center');save(f,3,'简单source-over：α=0.5红覆盖不透明蓝的线性RGB')
f,a=fg('两个α=0.5层交换顺序：线性RGB');xx=np.arange(3);ww=.31;a.bar(xx-ww/2,[float(z) for z in ex_r[:3]],ww,color='#d14d40',label='红在前');a.bar(xx+ww/2,[float(z) for z in ex_b[:3]],ww,color='#467dce',label='蓝在前');a.set_xticks(xx,['R','G','B']);a.set_ylim(0,.65);a.legend(prop=font);save(f,4,'精确分数计算的交换源层颜色系数（黑背景）')
f,a=fg('颜色背后：三个权重相加为1');a.barh([0,1],[.5,.25],color='#d14d40',label='红');a.barh([0,1],[.25,.5],left=[.5,.25],color='#467dce',label='蓝');a.barh([0,1],[.25,.25],left=[.75,.75],color=gray,label='背景');a.set_yticks([0,1],['红在前','蓝在前'],fontproperties=font);a.set_xlim(0,1);a.set_xlabel('线性颜色贡献权重');a.legend(prop=font,ncol=3,loc='upper center',bbox_to_anchor=(.5,-.26));save(f,5,'两种顺序对红蓝背景的精确权重，背景透射均.25')
f,a=fg('不透明：只需选择最近的可见表面',(7.2,3.9));a.axis('off');a.set_xlim(0,8);a.set_ylim(0,3)
for x,c,t in [(2,'#d14d40','近 z=1'),(4,'#467dce','远 z=2'),(6,'#314451','背景')]:
 a.add_patch(Rectangle((x,1),.6,1.1,fc=c));text(a,x+.3,.62,t,ha='center')
a.annotate('',(2,1.55),(.5,1.55),arrowprops=dict(arrowstyle='->',lw=2));a.plot([2.6,6.3],[1.55,1.55],'--',c=gray,lw=2);text(a,4.5,2.35,'后面的颜色完全无贡献',ha='center');save(f,6,'不透明深度测试只保留最近可见层的示意')
paired('先近后远，且写深度',nearwrite,'先远后近，且写深度',farwrite,7,'简化深度测试中近透明层先写入导致远层被拒绝，反序无该问题')
f,a=fg('只比较已有不透明深度时',(7.2,4.9));show(a,occ);save(f,8,'不透明金色矩形深度1.5遮住蓝远层，红近层继续混合')
f,a=fg('相交透明面：左右两侧近远互换');xx=np.arange(W)+.5;a.plot(xx,P['depth'][80,:],c='#d14d40',label='红面深度');a.plot(xx,Q['depth'][80,:],c='#467dce',label='蓝面深度');a.axvline(120,c=gray,ls='--');a.set_xlabel('屏幕横坐标 x');a.set_ylabel('模型深度（小=近）');a.legend(prop=font);save(f,9,'两个相交面深度交叉及屏幕位置变化')
paired('固定先红后蓝',cross0,'固定先蓝后红',cross1,10,'整物体两种全局顺序都无法正确处理另一半')
f,a=fg('逐像素排序：同一画面保留两侧次序');show(a,cross_exact);save(f,11,'相交面每像素按远到近深度排序的基准')
f,a=fg('错误侧与正确侧：固定排序误差',(7.2,4.9));m=np.sqrt(np.mean((cross0-cross_exact)**2,axis=2));im=a.imshow(m,cmap='magma',vmin=0,vmax=.3);a.axis('off');f.colorbar(im,ax=a,shrink=.78,label='线性RGB像素RMSE');save(f,12,'先红后蓝固定排序相对逐像素基准的误差热图')
f,a=fg('预乘alpha记的是颜色贡献，不改变顺序',(7.2,3.9));a.axis('off');a.set_xlim(0,8);a.set_ylim(0,3)
for x,c,t in [(0.5,[1,0,0],'C=(1,0,0)'),(4.7,[.5,0,0],'p=(.5,0,0)')]:
 a.add_patch(Rectangle((x,1),2.4,1.15,fc=sRGB(np.array(c))));text(a,x+1.2,.65,t,ha='center')
a.annotate('',(4.55,1.58),(3.02,1.58),arrowprops=dict(arrowstyle='->',lw=2));text(a,3.8,1.9,'×0.5',ha='center');save(f,13,'线性RGB乘以alpha的预乘表示，不是交换顺序算法')
f,a=fg('三层：全部六种提交顺序');labels=list(tri_p);v=[err(tri_p[k],tri_exact) for k in labels];a.bar(range(6),v,color=[green if r<1e-14 else orange for r in v]);a.set_xticks(range(6),labels);a.set_ylabel('相对精确顺序RMSE');a.set_xlabel('提交顺序（0红/1蓝/2绿）');text(a,3,.003,'0',ha='center');save(f,14,'三透明圆六种提交顺序对逐像素基准的实际误差')
paired('逐像素深度排序',tri_exact,'单位权重近似',w,15,'三透明圆实际精确与单位加权无序近似对照')
f,a=fg('单位权重近似误差出现在重叠区');m=np.sqrt(np.mean((w-tri_exact)**2,axis=2));im=a.imshow(m,cmap='magma',vmin=0,vmax=.22);a.axis('off');f.colorbar(im,ax=a,shrink=.78,label='线性RGB像素RMSE');save(f,16,'三层近似相对于精确计算的误差空间分布')
paired('正确相交层',cross_exact,'无序单位权重近似',wc,17,'交叉透明面反例：近似不表达任何一侧的真实前后遮挡')
f,a=fg('三个画面的近似误差');vp=[err(weighted(pair),correct),err(w,tri_exact),err(wc,cross_exact)];a.bar(range(3),vp,color=[bluec,green,orange]);a.set_xticks(range(3),['两圆','三圆','相交面'],fontproperties=font);a.set_ylabel('线性RGB RMSE');a.set_ylim(0,max(vp)*1.23)
for i,z in enumerate(vp):text(a,i,z+.004,f'{z:.4f}',ha='center')
save(f,18,'单位权重近似在三个实际软件场景上的误差，不是GPU性能')
res={'shape':[H,W],'pair_black_exact':{'red_front':[str(x) for x in ex_r],'blue_front':[str(x) for x in ex_b]},'pair':{'overlap_pixels':int(both.sum()),'wrong_rmse':err(wrong,correct),'near_write_rmse':err(nearwrite,correct),'far_write_rmse':err(farwrite,correct),'weighted_rmse':vp[0]},'cross':{'covered_pixels':int(cross_mask.sum()),'fixed_red_first_rmse':err(cross0,cross_exact),'fixed_blue_first_rmse':err(cross1,cross_exact),'weighted_rmse':vp[2]},'three':{'order_rmse':dict(zip(labels,v)),'weighted_rmse':vp[1],'weighted_order_max_delta':max(float(np.max(abs(p-w))) for p in wp)},'scalar_verification':{'pixel_checks':scalar_checks,'max_abs_error':max_scalar,'exact_fraction_assoc_checks':assoc}}
(base/'results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print(res)
