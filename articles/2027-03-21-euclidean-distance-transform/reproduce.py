from pathlib import Path
from fractions import Fraction
import argparse,hashlib,json
import numpy as np
from scipy import ndimage
import scipy
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
base=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--scan',type=Path,default=base.parent/'2027-03-14-binary-morphology/originals/photos/typewriter-letter.jpg')
args=ap.parse_args()
assert hashlib.sha256(args.scan.read_bytes()).hexdigest()=='a36c310b21925d2d13b408d89cae69ebaf3491f46bf331fe4b7b44f4a8c7b81e'
crop=np.array(Image.open(args.scan).convert('L').crop((22,215,290,263)))
ink=crop<120
dest=base/'assets';dest.mkdir(exist_ok=True)
def intersection(f,p,q):
 return Fraction(int(f[q])+q*q-int(f[p])-p*p,2*(q-p))
def edt1(f):
 f=np.asarray(f)
 active=[];starts=[];push=pop=0
 for q in range(len(f)):
  if not np.isfinite(f[q]):continue
  while active:
   s=intersection(f,active[-1],q)
   if len(active)==1 or s>starts[-1]:break
   active.pop();starts.pop();pop+=1
  starts.append(s if active else None)
  active.append(q);push+=1
 out=np.full(len(f),np.inf)
 if active:
  j=0
  for i in range(len(f)):
   while j+1<len(active) and starts[j+1]<i:j+=1
   p=active[j];out[i]=(i-p)**2+f[p]
 return out,active,starts,push,pop
def edt2(mask):
 f=np.where(mask,0.,np.inf)
 intermediate=np.empty_like(f);out=np.empty_like(f);push=pop=0
 for y,row in enumerate(f):
  intermediate[y],_,_,n,m=edt1(row);push+=n;pop+=m
 for x,col in enumerate(intermediate.T):
  out[:,x],_,_,n,m=edt1(col);push+=n;pop+=m
 return out,intermediate,push,pop
def brute(mask):
 yy,xx=np.indices(mask.shape);out=np.full(mask.shape,np.inf)
 for y,x in np.argwhere(mask):
  out=np.minimum(out,(yy-y)**2+(xx-x)**2)
 return out
seeds=np.zeros((7,10),bool)
for x,y in [(1,2),(5,4),(8,1)]:seeds[y,x]=True
d,inter,_,_=edt2(seeds);assert np.array_equal(d,brute(seeds))
real,_,_,_=edt2(ink);assert np.array_equal(real,brute(ink));assert np.max(np.abs(np.sqrt(real)-ndimage.distance_transform_edt(~ink)))<1e-12
rng=np.random.default_rng(20270321);checked=0
for _ in range(60):
 shape=tuple(rng.integers(2,23,size=2));m=rng.random(shape)<rng.uniform(.03,.9);m[0,0]=True
 got=edt2(m)[0];assert np.array_equal(got,brute(m))
 assert np.max(np.abs(np.sqrt(got)-ndimage.distance_transform_edt(~m)))<1e-12;checked+=m.size
assert np.all(np.isinf(edt2(np.zeros((5,6),bool))[0]))
weights=np.full(12,np.inf);weights[[1,4,7,10]]=[0,20,1,0];out,active,starts,push,pop=edt1(weights)
assert np.array_equal(out,np.min(np.stack([(np.arange(12)-q)**2+weights[q] for q in [1,4,7,10]]),axis=0))
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
titlefont=FontProperties(fname=font.get_file(),size=21)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'axes.unicode_minus':False,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#18689b';orange='#ce622d';green='#197f75';purple='#8554a6'
meta=[]
def fig(title,x='',y='',height=4.8):
 f,a=plt.subplots(figsize=(7.2,height),layout='constrained');a.set_title(title,fontproperties=titlefont,pad=12);a.set_xlabel(x,fontproperties=font);a.set_ylabel(y,fontproperties=font);return f,a
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def save(f,num,role,identity='原创实算图'):
 p=dest/(f'{num:02}.png');f.savefig(p,dpi=100);plt.close(f)
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path='assets/'+p.name,width=w,height=h,role=role,type=identity,minimum_font_px=23))
def grid(a,shape):
 H,W=shape;a.set_xticks(np.arange(W));a.set_yticks(np.arange(H));a.set_xlim(-.5,W-.5);a.set_ylim(H-.5,-.5);a.set_aspect('equal')
def plot_seed(a,m):
 y,x=np.where(m);a.scatter(x,y,s=110,color=orange,marker='s',edgecolor='black')
def heat(a,m,cmap='viridis',annotate=False):
 c=np.ma.masked_invalid(np.where(np.isfinite(m),m,np.nan))
 im=a.imshow(c,cmap=cmap,interpolation='nearest');grid(a,m.shape)
 if annotate:
  mx=float(np.nanmax(np.where(np.isfinite(m),m,np.nan))) if np.isfinite(m).any() else 1
  for y,x in np.ndindex(m.shape):
   val=m[y,x];text(a,x,y,str(int(val)) if np.isfinite(val) else '∞',ha='center',va='center',color='white' if np.isfinite(val) and val<mx*.45 else 'black')
 return im
f,axes=plt.subplots(2,1,figsize=(7.2,4.2),layout='constrained')
axes[0].imshow(crop,cmap='gray',vmin=0,vmax=255,interpolation='nearest');axes[0].set_title('1924刊物扫描局部',fontproperties=font);axes[0].axis('off')
im=axes[1].imshow(np.sqrt(real),cmap='viridis',interpolation='nearest');axes[1].set_title('每格到最近墨点的距离',fontproperties=font);axes[1].axis('off')
f.colorbar(im,ax=axes[1],orientation='horizontal',fraction=.16,pad=.03,label='像素');save(f,1,'真实扫描裁剪与计算的欧氏距离图','公有领域原件的真实处理结果')
f,a=fig('三个目标点放在整数网格','x','y');grid(a,seeds.shape);a.grid(color='#c8ced2');plot_seed(a,seeds);save(f,2,'合成种子布局，像素中心整数坐标')
f,a=fig('同一个查询点的三个平方距离','x','y');grid(a,seeds.shape);a.grid(color='#c8ced2');plot_seed(a,seeds);a.scatter([4],[3],color=blue,s=100)
for y,x in np.argwhere(seeds):
 a.plot([4,x],[3,y],color=blue,lw=2);a.text((4+x)/2,(3+y)/2-.32,str((x-4)**2+(y-3)**2),fontsize=19,color=blue,ha='center',bbox=dict(facecolor='white',edgecolor='none',pad=1))
save(f,3,'查询(4,3)三种平方距离，候选为10、2、20')
f,a=fig('暴力遍历的平方距离图','x','y',height=5.5);heat(a,d,annotate=True);save(f,4,'暴力到最近目标平方距离，精确整数')
f,axes=plt.subplots(1,2,figsize=(7.2,4.5),layout='constrained');Y,X=np.indices((13,13));eu=(X-6)**2+(Y-6)**2<=25;ma=abs(X-6)+abs(Y-6)<=5
for a,m,lab in zip(axes,[eu,ma],['欧氏≤5','曼哈顿≤5']):
 a.imshow(m,cmap='Blues',vmin=0,vmax=1,interpolation='nearest');a.set_title(lab,fontproperties=font);a.scatter([6],[6],color=orange,s=50);a.set_xticks([]);a.set_yticks([])
save(f,5,'圆盘与曼哈顿菱形不同，非路径规划')
f,a=fig('一维两个种子的平方距离','查询位置 i','平方距离');t=np.linspace(0,10,401);p1=(t-2)**2;p2=(t-8)**2;a.plot(t,p1,color=orange,lw=2);a.plot(t,p2,color=green,lw=2);a.plot(t,np.minimum(p1,p2),color=blue,lw=4);a.axvline(5,ls='--',color='gray');a.set_ylim(0,50);save(f,6,'无权种子2和8对应抛物线下包络')
f,a=fig('带初始代价的两条抛物线','i','总代价');t=np.linspace(0,11,441);P=(t-1)**2;Q=(t-4)**2+20;a.plot(t,P,color=blue,lw=2.8,label='p=1');a.plot(t,Q,color=orange,lw=2.8,label='q=4');s=float(intersection(weights,1,4));a.scatter([s],[(s-1)**2],color='black',s=75);a.axvline(s,ls='--',color='gray');a.legend(prop=font);text(a,6.1,11,'35/6');a.set_ylim(0,85);save(f,7,'两曲线交点35/6，带权而非仅几何中点')
f,a=fig('新候选让旧候选失去区间','i','总代价')
for q,c in [(1,blue),(4,orange),(7,green)]:a.plot(t,(t-q)**2+weights[q],color=c,lw=2,label='q='+str(q))
a.plot(t,np.minimum((t-1)**2,(t-7)**2+1),color=purple,lw=4)
a.axvline(float(intersection(weights,4,7)),color='gray',ls='--');a.axvline(s,color='gray',ls='--');text(a,2.33,47,'7/3',ha='center');text(a,5.83,47,'35/6',ha='center');a.set_ylim(0,50);a.legend(prop=FontProperties(fname=font.get_file(),size=16));save(f,8,'旧候选4对1起点35/6，但对7终点7/3，整个区间无效')
f,a=fig('只需按剩余区间寻找赢家','查询位置 i','候选位置 q')
ii=np.arange(len(weights));stack=np.stack([(ii-q)**2+weights[q] for q in active]);winners=np.array(active)[np.argmin(stack,axis=0)]
a.step(ii,winners,where='mid',color=blue,lw=3);a.scatter(ii,winners,color=blue,s=60);a.set_yticks(active);a.set_xticks([0,2,4,6,8,10]);save(f,9,'四个候选最终保留1、7、10，逐整数查询，阶梯仅连接整数查询')
f,a=fig('第一遍：各行独立做横向距离','x','y',height=5.5);heat(a,inter,annotate=True);save(f,10,'每行横向平方距离，没有种子的行为∞')
f,a=fig('取 x=4 这一列的有限代价','行 y','横向平方距离')
ys=np.flatnonzero(np.isfinite(inter[:,4]));a.bar(ys,inter[ys,4],color=blue,width=.65);a.set_xticks(range(7))
for y in ys:text(a,y,inter[y,4]+.6,str(int(inter[y,4])),ha='center')
a.set_ylim(0,20);save(f,11,'列4仅1、2、4行有限代价16、9、1，其他为∞')
f,a=fig('第二遍：纵向距离加上旧代价','查询行 y','总代价')
tt=np.linspace(0,6,241);plots=[]
for y,c in zip(ys,[orange,blue,green]):
 pp=(tt-y)**2+inter[y,4];plots.append(pp);a.plot(tt,pp,color=c,label='y='+str(y),lw=2)
a.plot(tt,np.min(plots,axis=0),color=purple,lw=4);a.scatter([3],[d[3,4]],s=100,color='black');a.legend(prop=FontProperties(fname=font.get_file(),size=17));a.set_ylim(0,45);save(f,12,'列4加权抛物线，下包络在y3取2')
f,a=fig('两遍后得到真正的欧氏距离','x','y',height=5.2);im=a.imshow(np.sqrt(d),cmap='viridis',interpolation='nearest');grid(a,seeds.shape);plot_seed(a,seeds);f.colorbar(im,ax=a,fraction=.05,pad=.02);save(f,13,'平方距离开方后的实际二维图，橙色目标点')
f,a=fig('扫描件中低于120的格子作种子',height=3.4);a.imshow(ink,cmap='gray_r',interpolation='nearest');a.axis('off');save(f,14,'真实扫描的阈值掩膜','公有领域原件真实处理结果')
f,axes=plt.subplots(2,1,figsize=(7.2,4.0),layout='constrained')
for a,radius in zip(axes,[2,6]):
 a.imshow(real<=radius**2,cmap='gray_r',interpolation='nearest');a.set_title('半径 '+str(radius)+' 像素',fontproperties=font);a.axis('off')
save(f,15,'对同一精确距离图阈值化产生两个圆盘邻域','公有领域原件真实处理结果')
cases=[]
for S in [1,16,64,144,288]:
 m=np.zeros((24,24),bool);m.flat[rng.choice(m.size,S,replace=False)]=True
 dd,_,npush,npop=edt2(m);assert np.array_equal(dd,brute(m));queries=int(m.any(axis=1).sum()*m.shape[1]+m.size)
 cases.append([S,m.size*S,npush,npop,queries])
f,a=fig('目标增加，暴力候选数随之增长','目标点数量','操作数量（对数轴）')
cases=np.array(cases);a.plot(cases[:,0],cases[:,1],color=orange,marker='o',lw=3,label='距离候选');a.plot(cases[:,0],cases[:,2]+cases[:,3]+cases[:,4],color=blue,marker='o',lw=3,label='入栈/出栈/查询');a.set_yscale('log');a.legend(prop=FontProperties(fname=font.get_file(),size=16));save(f,16,'固定24×24实际计数，所计操作不同非性能')
edge=np.zeros((5,6),bool);edge[2,2]=True;none=np.zeros_like(edge);ee=edt2(edge)[0];nn=edt2(none)[0]
f,axes=plt.subplots(1,2,figsize=(7.2,4.4),layout='constrained')
for a,arr,lab in zip(axes,[ee,nn],['有限图内一点','没有目标点']):
 a.imshow(np.where(np.isfinite(arr),arr,np.nan),cmap='viridis',interpolation='nearest');a.set_title(lab,fontproperties=font)
 a.set_xticks([]);a.set_yticks([])
 for y,x in np.ndindex(arr.shape):
  if (y,x)==(0,0) or not np.isfinite(arr).any():a.text(x,y,str(int(arr[y,x])) if np.isfinite(arr[y,x]) else '∞',ha='center',va='center',fontsize=17,color='white' if np.isfinite(arr[y,x]) else 'black')
save(f,17,'边外不补种子时的角点距离与无目标∞边界')
res={'numpy':np.__version__,'scipy':scipy.__version__,'toy':{'shape':list(seeds.shape),'seed_xy':[[1,2],[5,4],[8,1]],'squared':d.astype(int).tolist(),'row_transform':[[int(v) if np.isfinite(v) else None for v in row] for row in inter],'query_4_3_squared':int(d[3,4])},'one_d':{'finite':{'1':0,'4':20,'7':1,'10':0},'active':active,'starts':[str(x) if x is not None else None for x in starts],'output':out.astype(int).tolist()},'random_count':60,'random_pixels_checked':int(checked),'real':{'crop_xyxy':[22,215,290,263],'shape':list(ink.shape),'threshold':120,'seed_count':int(ink.sum()),'r2':int(np.sum(real<=4)),'r6':int(np.sum(real<=36)),'max_sq':int(real.max()),'sha256_squared_int64_le':hashlib.sha256(real.astype('<i8').tobytes()).hexdigest()},'counts':cases.tolist(),'boundary_angle_sq':int(ee[0,0])}
(base/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
