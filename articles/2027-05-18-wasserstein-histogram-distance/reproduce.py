"""One-dimensional Wasserstein-1 with discrete point masses; original teaching figures."""
from pathlib import Path
from fractions import Fraction
import json, math, itertools, hashlib
import numpy as np
from PIL import Image
from scipy.stats import wasserstein_distance,wasserstein_distance_nd
from scipy.optimize import linprog
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle,FancyArrowPatch
from matplotlib.colors import ListedColormap
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
def normal(x,w):
    x=np.asarray(x,float);w=np.ones_like(x) if w is None else np.asarray(w,float)
    if x.ndim!=1 or w.shape!=x.shape or x.size==0 or not np.all(np.isfinite(x)) or not np.all(np.isfinite(w)) or np.any(w<0):raise ValueError('finite nonempty 1D support and nonnegative weights')
    with np.errstate(over='ignore'):s=w.sum()
    if not np.isfinite(s) or s<=0:raise ValueError('positive finite total')
    return x,w/s
def on_grid(z,p,q):
    z=np.asarray(z,float);p=np.asarray(p,float);q=np.asarray(q,float)
    if z.ndim!=1 or z.size==0 or p.shape!=z.shape or q.shape!=z.shape or not np.all(np.isfinite(z)) or not np.all(np.isfinite(p)) or not np.all(np.isfinite(q)) or np.any(p<0) or np.any(q<0):raise ValueError('invalid common grid')
    with np.errstate(over='ignore'):dx=np.diff(z)
    if not np.all(np.isfinite(dx)) or np.any(dx<=0):raise ValueError('strict sorted finite gaps required')
    _,p=normal(z,p);_,q=normal(z,q)
    D=np.cumsum(p-q)
    with np.errstate(over='ignore',invalid='ignore'):v=np.dot(np.abs(D[:-1]),dx)
    if not np.isfinite(v):raise ValueError('distance outside finite float range')
    return float(v),D
def cdf_distance(x,w,y,v):
    x,w=normal(x,w);y,v=normal(y,v)
    z,inv=np.unique(np.r_[x,y],return_inverse=True);p=np.zeros(len(z));q=p.copy()
    np.add.at(p,inv[:len(x)],w);np.add.at(q,inv[len(x):],v)
    d,D=on_grid(z,p,q)
    return d,z,p,q,D
def exact_plan(x,wx,y,wy):
    """Ordered independent transport of rational masses; no prefix integration."""
    from collections import defaultdict
    a=defaultdict(int);b=defaultdict(int)
    for k,w in zip(x,wx):a[Fraction(k)]+=int(w)
    for k,w in zip(y,wy):b[Fraction(k)]+=int(w)
    sa=sum(a.values());sb=sum(b.values())
    pa=[[k,Fraction(w,sa)] for k,w in sorted(a.items()) if w];pb=[[k,Fraction(w,sb)] for k,w in sorted(b.items()) if w]
    i=j=0;cost=Fraction(0);plan=[]
    while i<len(pa) and j<len(pb):
        u,wa=pa[i];v,wb=pb[j];m=min(wa,wb)
        plan.append((u,v,m));cost+=m*abs(u-v)
        pa[i][1]-=m;pb[j][1]-=m
        if pa[i][1]==0:i+=1
        if pb[j][1]==0:j+=1
    assert i==len(pa) and j==len(pb)
    return cost,plan
def lp(x,w,y,v):
    x,w=normal(x,w);y,v=normal(y,v);a=len(x);b=len(y)
    A=np.zeros((a+b,a*b))
    for i in range(a):
        A[i,i*b:(i+1)*b]=1
    for j in range(b):
        A[a+j,j::b]=1
    r=linprog(np.abs(x[:,None]-y).ravel(),A_eq=A,b_eq=np.r_[w,v],bounds=(0,None),method='highs')
    assert r.success
    return r.fun
X=[0,2,5];WX=[1,2,1];Y=[1,4,6];WY=[2,1,1]
d,z,p,q,D=cdf_distance(X,WX,Y,WY);ec,pl=exact_plan(X,WX,Y,WY)
assert abs(d-float(ec))<1e-12
res={'main':{'x':X,'weights_p':WX,'y':Y,'weights_q':WY,'support':z.tolist(),'p':p.tolist(),'q':q.tolist(),'cdf_diff':D.tolist(),'widths':np.diff(z).tolist(),'contribution':(np.abs(D[:-1])*np.diff(z)).tolist(),'distance':d,'plan':[[float(i),float(j),float(m)] for i,j,m in pl],'exact':str(ec)}}
rng=np.random.default_rng(529);err=es=el=0.;n=420;nlp=70
for k in range(n):
    m=int(rng.integers(1,14));l=int(rng.integers(1,14));xx=rng.integers(-15,16,m).tolist();yy=rng.integers(-15,16,l).tolist()
    wp=rng.integers(0,9,m).tolist();wq=rng.integers(0,9,l).tolist()
    if sum(wp)==0:wp[0]=1
    if sum(wq)==0:wq[0]=1
    dd,*_=cdf_distance(xx,wp,yy,wq);ex=float(exact_plan(xx,wp,yy,wq)[0])
    err=max(err,abs(dd-ex));es=max(es,abs(dd-wasserstein_distance(xx,yy,wp,wq)))
    if k<nlp:el=max(el,abs(dd-lp(xx,wp,yy,wq)))
    assert abs(dd-ex)<1e-10
assert max(err,es,el)<1e-10
edge=[([1],[1],[1],[3]),([1],[1],[5],[4]),([2,2,0],[1,3,0],[2],[8]),([-2,0],[0,1],[3],[4]),([0,1],[1,1],[0,1],[2,2]),([3,3],[1,0],[4,4],[0,2])]
for xx,wp,yy,wq in edge:
    dd,*_=cdf_distance(xx,wp,yy,wq);assert abs(dd-float(exact_plan(xx,wp,yy,wq)[0]))<1e-12
invalid=[([],[],[0],[1]),([0],[0],[1],[1]),([0],[-1],[1],[1]),([0],[np.inf],[1],[1]),([np.nan],[1],[1],[1]),([0,1],[1],[1],[1]),([0,1],[1e308,1e308],[0],[1]),([-1e308],[1],[1e308],[1])]
for args in invalid:
    try:cdf_distance(*args);raise AssertionError('invalid accepted')
    except ValueError:pass
for scale,shift in [(10,3),(.1,-2),(-2,5)]:
    dd,*_=cdf_distance(np.array(X)*scale+shift,WX,np.array(Y)*scale+shift,WY);assert abs(dd-abs(scale)*d)<1e-12
res['validation']={'seed':529,'random':n,'linprog_cases':nlp,'exact_greedy_max_error':err,'scipy_max_error':es,'linprog_max_error':el,'edge_cases':len(edge),'invalid_cases':len(invalid),'scale_cases':3}
# Actual archival NASA Moon photo. Existing rights-checked original, no network.
src=HERE.parent/'2027-02-23-counting-sort'/'originals'/'photos'/'moon.jpg'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='8a4994082cdffeb546cd03d7547ed44a4aadc1807359aabbbb70d04836e7750d'
crop=(1694,1694,2206,2206);im=np.array(Image.open(src).convert('L').crop(crop));assert im.shape==(512,512)
def hist(a):return np.bincount(a.ravel(),minlength=256)/a.size
def shift(a,s):return np.clip(a.astype(np.int16)+s,0,255).astype(np.uint8)
levels=np.arange(256);h=hist(im);offsets=[-64,-32,-16,-8,0,8,16,32,64];ss={k:shift(im,k) for k in offsets};mdata=[]
for k,im2 in ss.items():
    hh=hist(im2);w,_=on_grid(levels,h,hh);l1=float(np.abs(h-hh).sum());mae=float(np.abs(im.astype(float)-im2).mean());sp=wasserstein_distance(levels,levels,h,hh);assert abs(w-sp)<1e-10 and abs(w-mae)<1e-10
    mdata.append({'offset':k,'W1':w,'L1':l1,'pixel_MAE':mae,'mean':float(im2.mean()),'clipped_count':int(np.sum((im.astype(np.int16)+k<0)|(im.astype(np.int16)+k>255)))})
# Permute pixel positions deterministically, preserving every bin.
perm=np.random.default_rng(530).permutation(im.size);shuf=im.ravel()[perm].reshape(im.shape);hh=hist(shuf);assert np.array_equal(h,hh)
shw,_=on_grid(levels,h,hh);shmae=float(np.abs(im.astype(float)-shuf).mean())
res['photo']={'crop':crop,'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'shape':list(im.shape),'range':[int(im.min()),int(im.max())],'original_mean':float(im.mean()),'shifts':mdata,'permutation':{'seed':530,'W1':shw,'L1':float(np.abs(h-hh).sum()),'pixel_MAE':shmae}}
AA=np.array([[0,0],[1,1]]);BB=np.array([[0,1],[1,0]])
nd=float(wasserstein_distance_nd(AA,BB));assert abs(nd-1)<1e-12
res['joint']={'p':AA.tolist(),'q':BB.tolist(),'marginal_W1':[0,0],'euclidean_W1':nd}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');print(json.dumps(res,ensure_ascii=False,indent=2))
# Original teaching figures; original Moon photograph used explicitly as PD-derived data.
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';font_manager.fontManager.addfont(font)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':17,'axes.titlesize':20,'axes.labelsize':17,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False})
blue='#286fa5';orange='#cf7339';green='#198b72';gray='#b6c1c8';purple='#7654a6'
meta=[]
def fig(h=4.5):return plt.subplots(figsize=(6.4,h),dpi=150)
def save(f,n,role,photo=False):
    f.tight_layout(pad=.8);a=OUT/f'{n:02d}.png';f.savefig(a,dpi=150,facecolor='white');plt.close(f);w,h=Image.open(a).size
    meta.append({'path':f'assets/{n:02d}.png','role':role,'type':'NASA公有领域月面照片派生与原创注释/统计' if photo else '原创概率/运输模型图','width':w,'height':h,'minimum_font_px':33})
def diag(h=4.5):
    f,a=fig(h);a.set_xlim(0,6);a.set_ylim(0,h);a.axis('off');return f,a
def stem(a,x,w,y=0,c=blue):
    for xx,ww in zip(x,w):
        if ww:a.plot([xx,xx],[y,y+ww],color=c,lw=5);a.scatter([xx],[y+ww],s=45,color=c)
# 1 two delta comparisons; true distances
f,ax=plt.subplots(2,1,figsize=(6.4,5.7),dpi=150)
for a,tgt in zip(ax,[2,5]):
    stem(a,[1],[1],c=blue);stem(a,[tgt],[1],c=orange)
    a.annotate('',(tgt,.5),(1,.5),arrowprops={'arrowstyle':'->','lw':2,'color':'#555'})
    a.set_ylim(0,1.18);a.set_xlim(.45,5.55);a.set_xticks(range(1,6));a.set_yticks([0,1]);a.set_title(f'L1=2，W1={abs(tgt-1)}');a.set_ylabel('概率质量')
ax[-1].set_xlabel('灰度坐标（蓝：源，橙：目标）');save(f,1,'同L1但不同移动距离的真实对照')
#2 image counts simple
f,a=diag(4.7);arr=np.array([[0,0,2,2],[0,2,2,2],[2,2,5,5],[5,5,5,5]])
# actual counts: 3,7,6
for i,row in enumerate(arr):
 for j,k in enumerate(row):
    cc={0:'#242b32',2:'#9aabb7',5:'#f1f4f6'}[int(k)];x=.55+j*.65;y=3.3-i*.66;a.add_patch(Rectangle((x,y),.62,.62,facecolor=cc,edgecolor='white'));a.text(x+.31,y+.31,str(k),ha='center',va='center',color='white' if k==0 else 'black')
cnt=np.unique(arr,return_counts=True);a.text(4.35,3.85,'灰度 / 次数',ha='center')
for i,(k,v) in enumerate(zip(*cnt)):
 a.text(4.35,3.15-.75*i,f'{k}    {v}',ha='center')
a.text(3,.42,'16个像素；灰度值仅为手算类别',ha='center',fontsize=16);save(f,2,'空间像素到桶计数')
#3 normalized same hist sizes
f,a=fig();x=np.arange(3);a.bar(x-.18,np.array([1,2,1])/4,width=.35,color=blue,label='4样本');a.bar(x+.18,np.array([3,6,3])/12,width=.35,color=orange,label='12样本');a.set_xticks(x,['0','2','5']);a.set_ylim(0,.62);a.legend();a.set_ylabel('归一概率');a.set_xlabel('灰度坐标');a.set_title('样本量不同，分布可以完全相同');save(f,3,'总量归一化消除样本数')
#4 actual mass plan arrows across rows
f,a=fig(4.7);a.set_xlim(-.5,6.5);a.set_ylim(-.25,2.8);a.set_xticks(range(7));a.set_yticks([.55,2.1],['目标','源'])
for i,v in zip(X,WX):a.scatter(i,2.1,s=560*v,color=blue,alpha=.85);a.text(i,2.1,f'{v}/4',ha='center',va='center',color='white',fontsize=16)
for i,v in zip(Y,WY):a.scatter(i,.55,s=560*v,color=orange,alpha=.85);a.text(i,.55,f'{v}/4',ha='center',va='center',color='white',fontsize=16)
for u,v,m in pl:
 a.add_patch(FancyArrowPatch((float(u),1.82),(float(v),.85),arrowstyle='-|>',mutation_scale=15,lw=2,color='#596775'))
a.set_xlabel('位置坐标');a.set_title('每根箭头运送 1/4 总质量');save(f,4,'主例一维单调贪心运输计划')
#5 transportation matrix
f,a=fig(4.8);M=np.zeros((len(X),len(Y)))
for u,v,m in pl:M[X.index(int(u)),Y.index(int(v))]=float(m)
a.imshow(M,cmap=ListedColormap(['#eef2f4','#64a994']),vmin=0,vmax=.25)
for i in range(3):
 for j in range(3):a.text(j,i,'1/4' if M[i,j] else '0',ha='center',va='center',fontsize=20)
a.set_xticks(range(3),Y);a.set_yticks(range(3),X);a.set_xlabel('目标坐标');a.set_ylabel('源坐标');a.set_title('每行供给、每列需求必须守恒');save(f,5,'主例运输矩阵的非零项')
#6 cut flow at 1.5
f,a=fig(4.3);a.set_xlim(-.5,6.5);a.set_ylim(-.15,1.2);a.axvline(1.5,color='#666',ls='--',lw=2);stem(a,X,np.array(WX)/4,c=blue);stem(a,Y,np.array(WY)/4,c=orange)
a.annotate('净 1/4 向左',(1.1,.77),(3.45,.77),ha='center',arrowprops={'arrowstyle':'->','lw':2});a.text(1.5,1.04,'切口 1.5',ha='center');a.set_xticks(range(7));a.set_yticks([0,.25,.5]);a.set_ylabel('概率质量');a.set_xlabel('位置坐标');a.set_title('左侧源1/4，目标1/2，差额必须跨界');save(f,6,'切口守恒下界的具体方向')
#7 order crossing comparison
f,ax=plt.subplots(1,2,figsize=(6.4,4.4),dpi=150)
for a,pairs,lab in [(ax[0],[(0,4),(2,1)],'反序：5'),(ax[1],[(0,1),(2,4)],'顺序：3')]:
 a.set_xlim(-.4,4.4);a.set_ylim(0,1.8);a.set_xticks([0,1,2,4]);a.set_yticks([.38,1.42],['目标','源'])
 a.scatter([0,2],[1.42,1.42],s=100,c=blue);a.scatter([1,4],[.38,.38],s=100,c=orange)
 for x,y in pairs:a.add_patch(FancyArrowPatch((x,1.36),(y,.44),arrowstyle='-|>',mutation_scale=15,lw=2,color='#52636f'))
 a.set_title(lab);a.set_xlabel('坐标')
save(f,7,'单位质量两配对的交叉运输成本')
#8 CDF staircase
f,a=fig();zz=np.r_[-.5,z,6.5];cp=np.r_[0,np.cumsum(p),1];cq=np.r_[0,np.cumsum(q),1]
a.step(zz,cp,where='post',lw=2.5,color=blue,label='源CDF');a.step(zz,cq,where='post',lw=2.5,color=orange,label='目标CDF');a.set_xticks(range(7));a.set_ylim(-.04,1.12);a.set_ylabel('累计概率');a.set_xlabel('坐标');a.legend(loc='lower right');a.set_title('同一运输例的累计分布阶梯');save(f,8,'累计分布实际阶梯')
#9 area
f,a=fig();area=np.abs(D[:-1])*np.diff(z)
for i,g in enumerate(np.diff(z)):
 a.bar(z[i],abs(D[i]),width=g,align='edge',color=green if D[i]>=0 else purple,edgecolor='white')
 if abs(D[i])>0:a.text(z[i]+g/2,abs(D[i])*.5,f'{area[i]:.2f}',ha='center',va='center',color='white',fontsize=16)
a.set_xticks(z);a.set_ylim(0,.39);a.set_ylabel('|CDF差|');a.set_xlabel('坐标');a.set_title('矩形内数字是面积（各段成本）');save(f,9,'累计差面积逐段贡献')
#10 prefix row
f,a=diag(5.4);cols=z.tolist()
for i,k in enumerate(cols):
 xx=1.18+i*.73;a.text(xx+.32,5.05,f'{k:.0f}',ha='center')
 for y,v,cc in [(4.03,p[i],blue),(2.94,q[i],orange),(1.85,D[i],green if D[i]>=0 else purple)]:
    a.add_patch(Rectangle((xx,y),.66,.66,facecolor=cc if v else '#ebeff1',edgecolor='white'));a.text(xx+.33,y+.33,f'{v:g}',ha='center',va='center',fontsize=15,color='white' if v else '#26333f')
for yy,label in [(4.36,'p'),(3.27,'q'),(2.18,'D')]:a.text(.46,yy,label,va='center')
a.text(3,.8,'D：从左到右累加 p−q；终点为0',ha='center',fontsize=16);save(f,10,'实际前缀差表')
#11 widths compare
f,a=fig();dx=np.diff(z);bb=a.bar(range(len(dx)),area,color=green);a.bar_label(bb,fmt='%.2f',padding=3);a.set_xticks(range(5),[f'{int(z[i])}→{int(z[i+1])}' for i in range(5)]);a.set_ylabel('运输成本');a.set_xlabel('区间');a.set_ylim(0,.62);a.set_title('2→4宽度2，因此贡献为0.5');save(f,11,'主例不等宽区间的运输贡献')
#12 rescaling
f,a=fig();xs=[.1,1,2,10];vs=[cdf_distance(np.array(X)*t,WX,np.array(Y)*t,WY)[0] for t in xs];bb=a.bar([str(t) for t in xs],vs,color=blue);a.bar_label(bb,fmt='%.3g',padding=3);a.set_ylim(0,max(vs)*1.2);a.set_xlabel('所有坐标倍率');a.set_ylabel('W1（相应坐标单位）');a.set_title('统一缩放坐标，距离随之缩放');save(f,12,'坐标单位与距离尺度')
#13 real archival photo (fixed encoding grayscale)
f,a=fig(5.8);a.imshow(im,cmap='gray',vmin=0,vmax=255);a.axis('off');a.set_title('NASA Apollo 11 月面原照中央裁片');save(f,13,'真实NASA月面原照512×512灰度裁剪',True)
#14 brightness shifts
f,ax=plt.subplots(3,1,figsize=(6.4,16.1),dpi=150)
for a,k in zip(ax,[0,8,32]):a.imshow(ss[k],cmap='gray',vmin=0,vmax=255);a.axis('off');a.set_title(f'灰度偏置 {k:+d}',fontsize=18)
f.suptitle('同一照片加不同灰度偏置',fontsize=20);save(f,14,'同源月面真实灰度变换图',True)
#15 actual hist
f,a=fig(4.8)
for k,c in [(0,blue),(8,green),(32,orange)]:a.plot(levels,hist(ss[k]),color=c,label=f'{k:+d}',lw=1.8)
a.set_xlabel('灰度编码');a.set_ylabel('概率质量');a.legend();a.set_title('偏置后直方图沿亮度轴改变');save(f,15,'月照三个实际灰度分布',True)
#16 W1 shift
f,ax=plt.subplots(2,1,figsize=(6.4,7.2),dpi=150,sharex=True);a=ax[0];a.plot(offsets,[abs(k) for k in offsets],ls='--',color='#888',label='理想未截断 |偏置|');a.plot(offsets,[m['W1'] for m in mdata],'-o',color=green,label='实际W1');a.set_ylabel('灰度距离');a.legend(loc='upper center');a.set_title('裁剪到0–255会改变运输距离');a=ax[1];residual=np.array([abs(k)-m['W1'] for k,m in zip(offsets,mdata)]);a.plot(offsets,residual,'-o',color=purple);a.set_ylabel('|偏置| − W1');a.set_xlabel('人工灰度偏置');a.set_ylim(-.004,.041);a.set_xlim(-75,75);a.set_xticks([-64,-32,-16,0,16,32,64]);a.set_title('下图放大非零残差');
for k,rv in zip(offsets,residual):
    if rv>1e-9:a.annotate(f'{rv:.6f}',(k,rv),xytext=(18 if k==32 else k+(-3 if k==64 else 3),.008 if k==32 else rv+(.0035 if k!=64 else .0012)),ha='right' if k==64 else 'center' if k==32 else 'left',fontsize=15,arrowprops={'arrowstyle':'-','color':'#666'})
save(f,16,'照片偏置与W1的真实对照',True)
#17 L1 vs offset
f,a=fig();a.plot(offsets,[m['L1'] for m in mdata],'-o',color=orange);a.set_xlabel('人工灰度偏置');a.set_ylabel('概率L1');a.set_ylim(0,2.05);a.set_title('L1只比较同一灰度桶的质量');save(f,17,'月照偏置L1曲线',True)
#18 shuffle
f,ax=plt.subplots(1,2,figsize=(6.4,3.9),dpi=150)
for a,k,lab in zip(ax,[im,shuf],['原裁片','打乱像素位置']):a.imshow(k,cmap='gray',vmin=0,vmax=255);a.axis('off');a.set_title(lab)
f.suptitle('两图的灰度直方图完全相同',fontsize=20);save(f,18,'照片像素位置打乱的实际反例',True)
#19 spatial MAE vs W1 with same units
f,a=fig();v=[shw,shmae];bb=a.bar(['直方图W1','逐像素MAE'],v,color=[green,orange]);a.bar_label(bb,fmt='%.2f',padding=3);a.set_ylim(0,max(v)*1.2);a.set_ylabel('灰度单位');a.set_title('打乱顺序后：分布相同，空间误差大');save(f,19,'实际空间误差和直方图距离',True)
#20 joint marginal issue
f,a=fig(5.2);a.set_xlim(-.2,1.2);a.set_ylim(-.25,1.25);a.set_aspect('equal');a.set_xticks([0,1]);a.set_yticks([0,1]);a.scatter(AA[:,0],AA[:,1],s=150,c=blue,label='P: 每点1/2');a.scatter(BB[:,0],BB[:,1],s=150,c=orange,label='Q: 每点1/2')
for u,v in zip(AA,BB):a.add_patch(FancyArrowPatch(u,v,arrowstyle='-|>',mutation_scale=18,color='#68757c',lw=1.7,shrinkA=10,shrinkB=10))
a.set_xlabel('第一维');a.set_ylabel('第二维');a.set_title('两维边缘分布相同，联合分布不同');a.legend(loc='upper center',bbox_to_anchor=(.5,-.17),ncol=2,fontsize=15);save(f,20,'二维联合分布边缘相同的实际反例')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
