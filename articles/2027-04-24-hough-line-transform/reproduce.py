from pathlib import Path
import hashlib,json,math,os,platform
import numpy as np
from scipy.ndimage import correlate,gaussian_filter
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=os.environ.get('HOUGH_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
font_manager.fontManager.addfont(FONT)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':17,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5','text.color':'#24354b','axes.labelcolor':'#24354b','axes.titlecolor':'#24354b'})
META=[]
def fig(rows=1,cols=1,h=4.7):return plt.subplots(rows,cols,figsize=(6.4,h),squeeze=False)
def done(f,n,role):
    f.tight_layout(pad=1.2);p=OUT/f'{n:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
    with Image.open(p) as im:w,h=im.size
    META.append(dict(path=f'assets/{n:02}.png',role=role,type='原创数值图或公版照片分析',width=w,height=h,minimum_font_px=33))
def points_axis(a,w=120,h=100):
    a.set(xlim=(-1,w),ylim=(h,-1),xlabel='x（像素）',ylabel='y（像素）',aspect='equal');a.grid(alpha=.16)
def angle_grid(step):
    assert np.isfinite(step) and step>0
    return np.arange(0.,180.,step)
def vote(points,w,h,step=1.,dr=1.):
    assert isinstance(w,(int,np.integer)) and isinstance(h,(int,np.integer)) and w>0 and h>0 and np.isfinite(dr) and dr>0
    points=np.asarray(points,dtype=float).reshape(-1,2)
    assert np.all(np.isfinite(points)) and np.all(points>=0) and np.all(points<=[w-1,h-1])
    th=angle_grid(step);rad=np.deg2rad(th);R=int(np.ceil(np.hypot(w-1,h-1)/dr));A=np.zeros((2*R+1,len(th)),np.int64)
    x,y=points.T
    for j,(c,s) in enumerate(zip(np.cos(rad),np.sin(rad))):
        idx=np.floor((x*c+y*s)/dr+.5).astype(int)+R
        assert ((idx>=0)&(idx<A.shape[0])).all()
        A[:,j]=np.bincount(idx,minlength=A.shape[0])
    return A,th,np.arange(-R,R+1)*dr
def peaks(A,th,rr,count=5,minvotes=1,ang=4.,dist=5.):
    assert isinstance(minvotes,(int,np.integer)) and minvotes>0 and count>=0
    a=A.copy();P=[]
    for _ in range(count):
        i,j=np.unravel_index(np.argmax(a),a.shape);v=int(a[i,j])
        if v<minvotes:break
        rho=float(rr[i]);theta=float(th[j]);P.append((rho,theta,v))
        delta=abs(th-theta);wrap=delta>90
        close=np.minimum(delta,180-delta)<=ang
        target=np.where(wrap,-rho,rho)
        a[(abs(rr[:,None]-target[None,:])<=dist)&close[None,:]]=0
    return P
def line(a,rho,theta,w,h,**kw):
    t=np.deg2rad(theta);c=np.cos(t);s=np.sin(t)
    q=rho*np.array([c,s]);d=np.array([-s,c]);t0=np.array([-2*np.hypot(w,h),2*np.hypot(w,h)])
    p=q+t0[:,None]*d;a.plot(p[:,0],p[:,1],**kw)
def scatter(a,p,**kw):a.scatter(p[:,0],p[:,1],s=18,**kw)
def accum(a,A,th,rr,title,lim=None):
    # x theta, y rho; extent gives bin centres in physical units.
    dt=th[1]-th[0] if len(th)>1 else 1;dr=rr[1]-rr[0]
    im=a.imshow(A,origin='lower',aspect='auto',extent=[th[0]-dt/2,th[-1]+dt/2,rr[0]-dr/2,rr[-1]+dr/2],cmap='magma',interpolation='nearest',vmin=0,vmax=lim)
    a.set(xlabel='法向角 θ（度）',ylabel='ρ（像素）',title=title)
    return im
rng=np.random.default_rng(612)
S=np.array([(x,40) for lo,hi in [(10,30),(50,70),(90,110)] for x in range(lo,hi+1)])
noise=rng.integers([0,0],[120,100],size=(70,2))
P=np.unique(np.concatenate([S,noise]),axis=0)
A,th,rr=vote(P,120,100);pk=peaks(A,th,rr,5,10)
results={'synthetic':{'true_points':len(S),'unique_points':len(P),'noise_draws':len(noise),'peaks':pk}}
# Real full USGS original, distinct full-frame multi-line detection from prior crop fit article.
source=HERE.parent/'2026-10-14-ransac-find-line/originals/usgs-bridges-DSCN0281.jpg'
assert hashlib.sha1(source.read_bytes()).hexdigest()=='a248553d0d1e1826d0d2ef7f7be1c8fee035d206'
im=Image.open(source).convert('RGB').resize((432,576),Image.Resampling.LANCZOS)
I=np.asarray(im.convert('L'),dtype=float)/255
H,W=I.shape;G=gaussian_filter(I,.8,mode='reflect',radius=3)
kx=np.array([[-1,0,1],[-2,0,2],[-1,0,1]])/8
gx=correlate(G,kx,mode='reflect');gy=correlate(G,kx.T,mode='reflect');mag=np.hypot(gx,gy)
threshold=float(np.quantile(mag,.95));mask=mag>threshold
yy,xx=np.where(mask);RP=np.stack([xx,yy],axis=1)
RA,rt,rs=vote(RP,W,H);rpk=peaks(RA,rt,rs,5,35)
results['photo']={'shape':[H,W],'threshold':threshold,'edge_points':len(RP),'peaks':rpk}
# Fig1 full photo and finite image view of infinite candidates.
f,ax=fig(1,2,5.8)
for a,title in zip(ax[0],['USGS 原照（缩小）','全图直线峰候选']):
    a.imshow(im);a.set_title(title);a.axis('off')
for (rho,t,v),color in zip(rpk,['#ffcc33','#32e9ff','#ff52a4','#b6ff43','#e6a2ff']):line(ax[0,1],rho,t,W,H,color=color,lw=2)
ax[0,1].set_xlim(0,W-1);ax[0,1].set_ylim(H-1,0)
done(f,1,'真实桥梁航拍及计算所得多条无限候选线')
f,ax=fig();a=ax[0,0];scatter(a,P,color='#355b77');points_axis(a);a.set_title(f'人工点图：{len(P)} 个不重复点')
done(f,2,'断裂共线点与随机干扰点的输入')
# slope singularity
f,ax=fig();a=ax[0,0];x=np.array([1.,6.])
a.plot(x,0.5*x+1,label='斜率 0.5');a.plot([4,4.5],[1,6],label='斜率 10');a.plot([6,6],[1,6],label='竖线：Δx=0');a.set(xlim=(0,8),ylim=(7,0),aspect='equal',xlabel='x',ylabel='y');a.legend(loc='lower left');a.grid(alpha=.2)
done(f,3,'斜率在趋近竖直时变大及竖线无有限斜率')
# normal construction
f,ax=fig(h=5.6);a=ax[0,0];line(a,5/np.sqrt(2),45,7,7,color='#3073ac',lw=2)
a.scatter([1,3,5],[4,2,0],color='#3073ac',s=55);a.scatter([2.5],[2.5],color='#df733b',s=50)
a.annotate('',(2.5,2.5),(0,0),arrowprops={'arrowstyle':'->','lw':2,'color':'#df733b'})
a.plot([0,2],[0,0],color='#999',ls='--');ang=np.linspace(0,np.pi/4,40);a.plot(.85*np.cos(ang),.85*np.sin(ang),color='#df733b');a.text(.92,.36,'45°',color='#df733b');a.text(.5,1.6,'ρ',color='#df733b');a.text(1.15,4.15,'A');a.text(3.15,2.15,'B');a.text(5.15,.15,'C')
a.text(2.6,2.8,'垂足');a.set(xlim=(-.6,7),ylim=(6,-.6),aspect='equal',xlabel='x（格）',ylabel='y（格）',title='法向角45°，直线 x+y=5');a.grid(alpha=.2)
done(f,4,'单位法向投影及真实垂足位置')
T=np.array([[1,4],[3,2],[5,0]])
# signed rho normal demonstration on x=-2 requires centered coordinates
f,ax=fig();a=ax[0,0]
for x,c,label in [(-2,'#d77642','ρ=-2'),(2,'#3073ac','ρ=2')]:
    a.axvline(x,color=c,lw=2);a.annotate('',(x,0),(0,0),arrowprops={'arrowstyle':'->','color':c,'lw':2});a.text(x,-3.2,label,ha='center',color=c)
a.axhline(0,color='#999');a.set(xlim=(-4,4),ylim=(4,-4),aspect='equal',xlabel='x',ylabel='y',title='以向右为正法向（θ=0°）')
done(f,5,'同一法向下正负ρ表达原点两侧的线')
# Curves three points, exact crossing
f,ax=fig();a=ax[0,0];ts=np.arange(180)
for p,c,l in zip(T,['#3073ac','#dd743b','#5a9d58'],['A(1,4)','B(3,2)','C(5,0)']):
    a.plot(ts,p[0]*np.cos(np.deg2rad(ts))+p[1]*np.sin(np.deg2rad(ts)),label=l,color=c,lw=2)
a.scatter([45],[5/np.sqrt(2)],c='#23374c',s=70);a.axvline(45,color='#aaa',ls='--')
a.set(xlabel='θ（度）',ylabel='ρ（格）',title='三个点的投票轨迹在45°相交');a.legend();a.grid(alpha=.2)
done(f,6,'三个共线点对应的参数正弦轨迹相交')
TA,tt,tr=vote(T,7,7,45,1)
results['hand']={'points':T.tolist(),'angles':tt.tolist(),'rho_grid':tr.tolist(),'votes':TA.tolist()}
f,ax=fig(h=6.2);a=ax[0,0];sel=(tr>=-4)&(tr<=5)
D=TA[sel];a.imshow(D,origin='lower',vmin=0,vmax=3,cmap='Blues',aspect='auto',interpolation='nearest')
for i,j in np.ndindex(D.shape):a.text(j,i,str(D[i,j]),ha='center',va='center',color='white' if D[i,j]>=2 else '#24354b')
a.set(xticks=range(4),xticklabels=[str(int(x)) for x in tt],yticks=range(len(D)),yticklabels=[str(int(x)) for x in tr[sel]],xlabel='θ（度）',ylabel='ρ 档（格）',title='四个角度、整数ρ档的实际投票表')
done(f,7,'三点四角离散累加器逐格票数')
f,ax=fig(h=5);a=ax[0,0];z=accum(a,A,th,rr,'人工断线点图：累加器',lim=20);f.colorbar(z,ax=a,label='票数')
a.scatter([pk[0][1]],[pk[0][0]],edgecolors='#32e9ff',facecolors='none',s=110,lw=2)
done(f,8,'完整人工累加器中真实强峰位置')
# NMS local peak window around leading peak
r,t,v=pk[0];i=int(np.where(rr==r)[0][0]);j=int(np.where(th==t)[0][0]);sub=A[i-5:i+6,j-4:j+5]
f,ax=fig(h=6.3);a=ax[0,0];a.imshow(sub,cmap='Blues',origin='lower',interpolation='nearest',aspect='auto')
for y,x in np.ndindex(sub.shape):a.text(x,y,str(sub[y,x]),ha='center',va='center',fontsize=16,color='white' if sub[y,x]>.53*v else '#24354b')
a.set(xticks=[0,2,4,6,8],xticklabels=[f'{q:g}' for q in th[j-4:j+5:2]],yticks=range(0,11,2),yticklabels=[f'{q:g}' for q in rr[i-5:i+6:2]],xlabel='θ（度）',ylabel='ρ（像素）',title='主峰附近：同一条线的邻近票')
done(f,9,'非极大值抑制前的实际局部票数')
f,ax=fig();a=ax[0,0];scatter(a,P,color='#355b77');line(a,*pk[0][:2],120,100,color='#e06c35',lw=2);points_axis(a);a.set_title(f'最强候选：θ={pk[0][1]:g}°，ρ={pk[0][0]:g}')
done(f,10,'从主峰映射回图像的无限直线')
# finite segments from actual main line supports
theta=np.deg2rad(pk[0][1]);n=np.array([np.cos(theta),np.sin(theta)]);d=np.array([-np.sin(theta),np.cos(theta)])
sd=P@n-pk[0][0];support=P[(sd>=-.5)&(sd<.5)];proj=np.sort(support@d);groups=np.split(proj,np.where(np.diff(proj)>4)[0]+1);spans=[(float(g.min()),float(g.max()),len(g)) for g in groups if len(g)>=2]
results['synthetic']['support_count']=len(support);results['synthetic']['segments']=spans
f,ax=fig();a=ax[0,0];scatter(a,P,color='#9aa9b3')
scatter(a,support,color='#3073ac')
for lo,hi,num in spans:
    z=pk[0][0]*n+np.array([lo,hi])[:,None]*d;a.plot(z[:,0],z[:,1],color='#e06c35',lw=4)
points_axis(a);a.set_title('投影后按4像素空隙切为有限段')
done(f,11,'实际主峰支持点及切分后的有限线段')
# Parallel and crossing examples
parallel=np.array([(x,y) for y in [25,65] for x in range(10,111)])
cross=np.unique(np.array([(x,50) for x in range(10,111)]+[(60,y) for y in range(5,95)]),axis=0)
for num,name,P0 in [(12,'parallel',parallel),(13,'cross',cross)]:
    A0,t0,r0=vote(P0,120,100);p0=peaks(A0,t0,r0,2)
    results[name]=p0
    f,ax=fig();a=ax[0,0];scatter(a,P0,color='#355b77')
    for (rho,t,v),c in zip(p0,['#db6f39','#489b6d']):line(a,rho,t,120,100,color=c,lw=2)
    points_axis(a);a.set_title('平行线：同θ，不同ρ' if name=='parallel' else '交叉线：两个不同法向角')
    done(f,num,'平行线分别形成同角不同距离峰' if name=='parallel' else '交叉线共享一点但形成方向不同的峰')
# Angular quantization same exact noninteger synthetic line.
xs=np.linspace(5,110,106);sl=np.stack([xs,.48*xs+13],axis=1)
res={}
f,ax=fig(2,1,7.5)
for a,step in zip(ax[:,0],[10.,1.]):
    v0,t0,r0=vote(sl,120,100,step,1);p0=peaks(v0,t0,r0,1)[0];res[str(step)]=p0
    scatter(a,sl,color='#355b77');line(a,*p0[:2],120,100,color='#db6f39',lw=2);points_axis(a);a.set_title(f'角间距{step:g}°：峰值{p0[2]}票')
done(f,14,'同一组斜线点在两种角度分辨率的实际映射')
results['angle_resolution']=res
# Rho quantization with perpendicular jitter around horizontal line.
jit=S.astype(float);jit[:,1]+=rng.normal(0,.65,len(S));rho_res={}
for dr in [.5,1.,4.]:
    v0,t0,r0=vote(jit,120,100,1,dr);rho_res[str(dr)]=peaks(v0,t0,r0,1)[0]
results['rho_resolution']=rho_res
f,ax=fig();a=ax[0,0];vals=[x[2] for x in rho_res.values()]
a.bar(['0.5','1','4'],vals,color=['#89b1ce','#679d7d','#e6aa68'])
for j,v in enumerate(vals):a.text(j,v+1,str(v),ha='center')
a.set(xlabel='ρ 档宽（像素）',ylabel='最大票数',title='相同抖动点：不同ρ档宽');a.set_ylim(0,max(vals)*1.23)
done(f,15,'ρ档宽改变同一批带抖动点的票数集中度')
# noise and curve: independent tests can create false lines
np0=np.unique(rng.integers([0,0],[120,100],size=(150,2)),axis=0)
results['noise_only_points']=len(np0)
circle=np.stack([60+35*np.cos(np.linspace(0,2*np.pi,180,endpoint=False)),50+35*np.sin(np.linspace(0,2*np.pi,180,endpoint=False))],axis=1)
for num,name,P0 in [(16,'noise_only',np0),(17,'circle',circle)]:
    A0,t0,r0=vote(P0,120,100);p0=peaks(A0,t0,r0,1)[0];results[name]=p0
    f,ax=fig();a=ax[0,0];scatter(a,P0,color='#355b77');line(a,*p0[:2],120,100,color='#db6f39',lw=2);points_axis(a);a.set_title(('纯随机点' if name=='noise_only' else '圆周点')+f'：最大峰{p0[2]}票')
    done(f,num,'纯随机点偶然共线也产生峰' if name=='noise_only' else '曲线局部近似直线导致多个方向支持')
# real photo edge image and accumulator
f,ax=fig(2,1,10)
ax[0,0].imshow(mag,cmap='magma');ax[0,0].set_title('真实照片 Sobel 梯度大小');ax[0,0].axis('off')
ax[1,0].imshow(mask,cmap='gray',vmin=0,vmax=1);ax[1,0].set_title(f'超过95百分位：{len(RP)}个点');ax[1,0].axis('off')
done(f,18,'实照梯度到二值候选点的实际过程')
f,ax=fig(2,1,9)
for a,title in zip(ax[:,0],['全幅照片的参数域累加器','局部放大：候选峰编号']):
    z=accum(a,RA,rt,rs,title)
    for r,t,v in rpk:a.scatter(t,r,s=65,facecolors='none',edgecolors='#32e9ff',lw=1.7)
    f.colorbar(z,ax=a,label='票数')
a=ax[1,0];a.set(xlim=(78,103),ylim=(180,415))
for index,((r,t,v),(dx,dy)) in enumerate(zip(rpk,[(-27,-23),(25,-12),(22,-4),(25,0),(-24,21)]),1):
    a.annotate(str(index),(t,r),xytext=(dx,dy),textcoords='offset points',color='#ffffff',fontsize=17,weight='bold',arrowprops={'color':'#ffffff','arrowstyle':'-','lw':1.1})
done(f,19,'真实照片的全部参数票数与五个候选峰')
# detail for strongest actual line: display actual supporter near line rather than repeat full overlay.
r,t,v=rpk[0];n0=np.array([np.cos(np.deg2rad(t)),np.sin(np.deg2rad(t))])
sd=RP@n0-r;supp=RP[(sd>=-.5)&(sd<.5)]
results['photo']['first_support_count']=len(supp)
results['photo']['accumulator_bytes']=RA.nbytes
f,ax=fig(h=2.3);a=ax[0,0];a.imshow(im);line(a,r,t,W,H,color='#32e9ff',lw=1.0);a.scatter(supp[:,0],supp[:,1],s=7,c='#ffdd32',edgecolors='none',zorder=4)
a.set(xlim=(0,W-1),ylim=(420,335),title=f'第一峰局部：θ={t:g}°，ρ={r:g}，{v}票');a.axis('off')
done(f,20,'真实最强无限线与满足量化距离的支持像素')
# Independent scalar oracle for random small arrays, integer bins, and per-column conservation.
rng2=np.random.default_rng(991);numcases=totalbins=totalvotes=0
for k in range(40):
    w=int(rng2.integers(7,23));h=int(rng2.integers(7,23));p=rng2.integers([0,0],[w,h],size=(int(rng2.integers(1,40)),2))
    a,t,r=vote(p,w,h,7,1.3);b=np.zeros_like(a)
    for j,angle in enumerate(t):
        c=math.cos(math.radians(angle));s=math.sin(math.radians(angle))
        for x,y in p:
            z=(int(x)*c+int(y)*s)/1.3
            # independently locate the interval by its edges, not floor-based bin arithmetic
            i=next(i for i,binr in enumerate(r) if binr/1.3-.5<=z<binr/1.3+.5)
            b[i,j]+=1
    assert np.array_equal(a,b);assert np.all(a.sum(axis=0)==len(p))
    numcases+=1;totalbins+=a.size;totalvotes+=int(a.sum())
# Edge cases: half-open bin ties, and mirrored-rho NMS across angular seam.
ta,_,tr=vote(np.array([[.5,0.],[1.5,0.]]),4,4,90,1)
assert ta[np.where(tr==1)[0][0],0]==1 and ta[np.where(tr==2)[0][0],0]==1
testA=np.zeros((41,180),dtype=int);tr=np.arange(-20,21);tt=np.arange(180)
testA[30,0]=10;testA[10,179]=9;testA[10,0]=8
assert peaks(testA,tt,tr,2)==[(10.,0.,10),(-10.,0.,8)]
results['independent']={'cases':numcases,'bins':totalbins,'votes':totalvotes,'all_equal':True,'half_open_tie_test':True,'mirrored_nms_test':True}
# Additional independent full-frame filter, accumulator and peak readback.
empty,et,er=vote([],7,7)
assert empty.sum()==0 and peaks(empty,et,er,5,1)==[]
weights=np.exp(-np.arange(-3,4)**2/(2*.8**2));weights/=weights.sum()
pad=np.pad(I,((3,3),(0,0)),mode='symmetric')
vert=sum(w*pad[j:j+H] for j,w in enumerate(weights))
pad=np.pad(vert,((0,0),(3,3)),mode='symmetric')
g2=sum(w*pad[:,j:j+W] for j,w in enumerate(weights))
pad=np.pad(g2,1,mode='symmetric')
x2=sum(kx[i,j]*pad[i:i+H,j:j+W] for i,j in np.ndindex(kx.shape))
y2=sum(kx.T[i,j]*pad[i:i+H,j:j+W] for i,j in np.ndindex(kx.shape))
mag2=np.hypot(x2,y2);mask2=mag2>np.quantile(mag2,.95)
assert np.array_equal(mask2,mask)
b=np.zeros_like(RA)
ys,xs=np.where(mask2)
for j,t in enumerate(rt):
    z=(xs*math.cos(math.radians(t))+ys*math.sin(math.radians(t)))
    # Search physical bin edges independently of original floor/bincount.
    inds=np.searchsorted(np.r_[rs-.5,rs[-1]+.5],z,side='right')-1
    np.add.at(b[:,j],inds,1)
assert np.array_equal(b,RA)
# Independent sorted candidate rejection, rather than destructive masking.
order=np.argsort(-b.ravel(),kind='stable');chosen=[]
for k in order:
    i,j=np.unravel_index(k,b.shape);v=int(b[i,j])
    if v<35 or len(chosen)==5:break
    r,t=float(rs[i]),float(rt[j])
    if any(min(abs(t-t0),180-abs(t-t0))<=4 and abs(r-(-r0 if abs(t-t0)>90 else r0))<=5 for r0,t0,_ in chosen):continue
    chosen.append((r,t,v))
assert chosen==rpk
results['independent']['real_filter_max_error']=float(abs(mag-mag2).max())
results['independent']['real_mask_accumulator_peaks_equal']=True
results['independent']['empty_test']=True
(HERE/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(results,ensure_ascii=False))
