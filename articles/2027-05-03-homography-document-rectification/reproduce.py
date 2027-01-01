"""Original synthetic document geometry, exact math validation, static figures only."""
from pathlib import Path
import math,json,os,random
from fractions import Fraction as F
from itertools import combinations
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=os.getenv('HOMOGRAPHY_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
def matrix(src,dst):
    rows=[];rhs=[]
    for (x,y),(u,v) in zip(src,dst):
        rows.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]);rhs.extend([u,v])
    return rows,rhs
def solve(src,dst):
    src=np.asarray(src,dtype=float);dst=np.asarray(dst,dtype=float)
    if src.shape!=(4,2) or dst.shape!=(4,2) or not np.isfinite(src).all() or not np.isfinite(dst).all():raise ValueError('four finite point pairs required')
    rows,rhs=matrix(src,dst);A=np.array(rows,dtype=float)
    if np.linalg.matrix_rank(A)!=8:raise ValueError('degenerate or unsupported scale')
    H=np.r_[np.linalg.solve(A,rhs),1.].reshape(3,3)
    if np.linalg.matrix_rank(H)!=3:raise ValueError('singular homography')
    return H,float(np.linalg.cond(A))
def project(H,p):
    a=np.asarray(p,dtype=float);flat=a.reshape(-1,2)
    if not np.isfinite(a).all() or not np.isfinite(H).all():raise ValueError('finite input required')
    q=np.c_[flat,np.ones(len(flat))]@H.T
    if np.any(np.abs(q[:,2])<1e-12):raise ValueError('W near zero')
    return (q[:,:2]/q[:,2:]).reshape(a.shape)
def exact(src,dst):
    rows,rhs=matrix(src,dst)
    z=[[F(v) for v in row]+[F(y)] for row,y in zip(rows,rhs)]
    for i in range(8):
        j=next((j for j in range(i,8) if z[j][i]),None)
        if j is None:raise ValueError('singular')
        z[i],z[j]=z[j],z[i];a=z[i][i];z[i]=[v/a for v in z[i]]
        for j in range(8):
            if i!=j:
                a=z[j][i];z[j]=[u-a*v for u,v in zip(z[j],z[i])]
    vals=[r[-1] for r in z]+[F(1)]
    return [vals[:3],vals[3:6],vals[6:]]
def fproject(H,p):
    x,y=map(F,p);z=[x*r[0]+y*r[1]+r[2] for r in H]
    return (z[0]/z[2],z[1]/z[2])
def normalized(p):
    p=np.asarray(p,float);c=p.mean(axis=0);dist=np.linalg.norm(p-c,axis=1).mean();s=math.sqrt(2)/dist
    T=np.array([[s,0,-s*c[0]],[0,s,-s*c[1]],[0,0,1.]])
    return project(T,p),T
def condition_norm(src,dst):
    a,Ta=normalized(src);b,Tb=normalized(dst);rows,_=matrix(a,b)
    return float(np.linalg.cond(np.array(rows)))
# bilinear in center-indexed coordinates; constant outside continuous source-center domain.
def sample(a,x,y,bg):
    h,w=a.shape[:2];ok=(x>=-1e-8)&(x<=w-1+1e-8)&(y>=-1e-8)&(y<=h-1+1e-8)&np.isfinite(x)&np.isfinite(y)
    x=np.clip(np.where(ok,x,0),0,w-1);y=np.clip(np.where(ok,y,0),0,h-1)
    i=np.floor(x).astype(int);j=np.floor(y).astype(int);i1=np.minimum(i+1,w-1);j1=np.minimum(j+1,h-1)
    u=(x-i)[...,None];v=(y-j)[...,None]
    out=(1-u)*(1-v)*a[j,i]+u*(1-v)*a[j,i1]+(1-u)*v*a[j1,i]+u*v*a[j1,i1]
    return np.where(ok[...,None],out,bg)
def warp(a,output_to_input,shape,bg=(48,55,68)):
    h,w=shape;y,x=np.mgrid[:h,:w];p=np.stack([x,y],axis=-1)
    q=project(output_to_input,p)
    return sample(a,q[...,0],q[...,1],np.array(bg))
def rgb(a):return np.clip(np.rint(a),0,255).astype(np.uint8)
def metrics(a,b,border=3):
    d=(a.astype(float)-b.astype(float))[border:a.shape[0]-border,border:a.shape[1]-border]
    m=float(np.mean(d*d));return {'mse':m,'rmse':math.sqrt(m),'psnr_db':None if m==0 else 10*math.log10(255**2/m)}
hand_src=[(0,0),(2,0),(0,2),(2,2)]
hand_dst=[(F(1),F(1)),(F(5,2),F(1,2)),(F(2,3),F(10,3)),(F(2),F(2))]
HF=exact(hand_src,hand_dst);assert HF==[[F(2),F(0),F(1)],[F(0),F(2),F(1)],[F(1,2),F(1,4),F(1)]]
Hh,_=solve(hand_src,hand_dst);assert np.allclose(Hh,np.array(HF,float))
# Synthetic author-drawn test page, not a camera photograph.
PW,PH=320,420;CW,CH=480,420
page=Image.new('RGB',(PW,PH),'#f8f5eb');d=ImageDraw.Draw(page)
def text(x,y,s,size,c='#27394e',anchor='lt'):d.text((x,y),s,font=ImageFont.truetype(FONT,size),fill=c,anchor=anchor)
d.rectangle((8,8,311,411),outline='#2a435a',width=3)
d.rectangle((16,18,303,57),fill='#2b658b');text(160,37,'原创几何测试页',24,'white','mm')
text(20,72,'平面网格 / 01',23);text(20,107,'直线应该仍是直线',17)
# true grid, 6x6 cells, constant positions
for y in [142,166,190,214,238,262,286]:d.line((25,y,295,y),fill='#57677b',width=2)
for x in [25,70,115,160,205,250,295]:d.line((x,142,x,286),fill='#57677b',width=2)
d.ellipse((94,179,226,249),outline='#b85637',width=4)
d.rectangle((25,309,115,352),fill='#275e86');d.rectangle((115,309,205,352),fill='#f5c87c');d.rectangle((205,309,295,352),fill='#487e69')
text(25,368,'A  B  C   01234',23);text(25,393,'仅为程序生成的测试图',13)
a=np.array(page)
src=np.array([[0,0],[PW-1,0],[PW-1,PH-1],[0,PH-1]],float)
dst=np.array([[90,38],[401,74],[439,361],[55,386]],float)
H,cond=solve(src,dst);Hp=exact(src.astype(int).tolist(),dst.astype(int).tolist());assert np.max(np.abs(H-np.array(Hp,float)))<1e-12
sim=rgb(warp(a,np.linalg.inv(H),(CH,CW)))
correct=rgb(warp(sim,H,(PH,PW),bg=(0,0,0)))
# Perturb the fourth corner by (+e,-e), solve an apparently exact corner fit.
errs=[];mis=[];grid=np.array([(x,y) for x in np.linspace(0,PW-1,11) for y in np.linspace(0,PH-1,11)])
true=project(H,grid)
for e in [0,1,2,4,8,16]:
    bad=dst.copy();bad[3]+=[e,-e];B,_=solve(src,bad)
    v=rgb(warp(sim,B,(PH,PW),bg=(0,0,0)))
    estimate=project(B,grid);de=np.linalg.norm(estimate-true,axis=1)
    errs.append({'corner_shift_axis_px':e,'rms_grid_px':float(np.sqrt(np.mean(de*de))),'max_grid_px':float(de.max()),'image':metrics(a,v)})
    mis.append((v,bad,B))
# Nonprojective deformation: source-center horizontal sinusoidal warp with boundary fixed.
yy,xx=np.mgrid[:PH,:PW];dx=18*np.sin(np.pi*xx/(PW-1))*np.sin(np.pi*yy/(PH-1))
bow=rgb(sample(a,xx+dx,yy,np.array([248,245,235])));curved=rgb(warp(bow,np.linalg.inv(H),(CH,CW)))
curved_rec=rgb(warp(curved,H,(PH,PW),bg=(0,0,0)))
# Near-collinear quadrangles with fixed four corner labels; amplification of +0.001 perturbation.
deg=[]
quad=np.array([[0,0],[2,0],[2,2],[0,2]],float)
for height in [2.,1.,.2,.05,.01]:
    d0=np.array([[0,0],[2,0],[2,height],[0,height]])
    Q,c=solve(quad,d0);d1=d0.copy();d1[2,1]+=.001;Q1,_=solve(quad,d1)
    q=np.array([[1.,1.]])
    # compare rectified position of same fixed physical target center
    r0=project(np.linalg.inv(Q),project(Q,q))[0]
    r1=project(np.linalg.inv(Q1),project(Q,q))[0]
    deg.append({'height':height,'condition':c,'rectified_error':float(np.linalg.norm(r1-r0))})
# independent exact Gaussian elimination plus rational projective point check
rng=random.Random(715);ncase=0;err=0.;npoints=0
for j in range(60):
    w=rng.randrange(10,40);h=rng.randrange(12,40)
    p=[(0,0),(w,0),(w,h),(0,h)]
    q=[(rng.randrange(0,3),rng.randrange(0,3)),(w+rng.randrange(-2,3),rng.randrange(-2,3)),(w+rng.randrange(-2,3),h+rng.randrange(-2,3)),(rng.randrange(-2,3),h+rng.randrange(-2,3))]
    he=exact(p,q);hn,_=solve(p,q)
    for pt in [(F(x*w,4),F(y*h,4)) for x,y in [(0,0),(4,0),(4,4),(0,4),(1,1),(2,2),(3,1),(1,3),(3,3)]]:
        ef=fproject(he,pt);fl=project(hn,[pt])[0];err=max(err,float(np.linalg.norm(fl-np.array(ef,float))));npoints+=1
    ncase+=1
assert err<1e-9
# exact four-point fit, interior inverse roundtrip and independent scalar sampler oracle
roundtrip=float(np.max(np.linalg.norm(project(np.linalg.inv(H),true)-grid,axis=1)))
reproj=float(np.max(np.linalg.norm(project(H,src)-dst,axis=1)))
def scalar_sample(a,x,y):
    h,w=a.shape[:2]
    if not (0<=x<=w-1 and 0<=y<=h-1):return np.array([48,55,68],float)
    i=math.floor(x);j=math.floor(y);u=x-i;v=y-j
    return (1-v)*((1-u)*a[j,i]+u*a[j,min(i+1,w-1)])+v*((1-u)*a[min(j+1,h-1),i]+u*a[min(j+1,h-1),min(i+1,w-1)])
berr=0.
for _ in range(100):
    x=rng.uniform(-2,PW+1);y=rng.uniform(-2,PH+1)
    q=sample(a,np.array([x]),np.array([y]),np.array([48,55,68]))[0]
    berr=max(berr,float(np.max(np.abs(q-scalar_sample(a,x,y)))))
assert berr<1e-10
# Deterministic boundary tests, independent expected colors; tolerance clips tiny overshoot.
patch=np.array([[[20,30,40],[60,70,80]],[[100,110,120],[140,150,160]]]);bg=np.array([48,55,68])
edgecases=[(patch,0,0,patch[0,0]),(patch,1,1,patch[1,1]),(patch,-5e-9,0,patch[0,0]),(patch,1+5e-9,1,patch[1,1]),(patch,-2e-8,0,bg),(patch,1+2e-8,1,bg),(patch,0,-5e-9,patch[0,0]),(patch,0,1+2e-8,bg),(patch[:,:1],0,.5,np.array([60,70,80])),(patch[:1],.5,0,np.array([40,50,60]))]
for arr,x,y,expected in edgecases:
    assert np.allclose(sample(arr,np.array([x]),np.array([y]),bg)[0],expected,atol=1e-12,rtol=0)
rejected=0
for badp,badq in [([(0,0),(1,0),(2,0),(3,0)],hand_dst),(hand_src,[(0,0)]*4)]:
    try:solve(badp,badq)
    except ValueError:rejected+=1
try:project(np.array([[1,0,0],[0,1,0],[1,0,1]],float),[[-1,0]])
except ValueError:rejected+=1
assert rejected==3
res={'hand_H':[[str(x) for x in r] for r in HF],'hand_dst':[[str(x) for x in p] for p in hand_dst],'page_size':[PW,PH],'sim_size':[CW,CH],'src':src.tolist(),'dst':dst.tolist(),'H':H.tolist(),'H_exact':[[str(x) for x in r] for r in Hp],'raw_condition':cond,'normalized_condition_demo':condition_norm(src,dst),'reprojection_max_px':reproj,'roundtrip_max_px':roundtrip,'correct':metrics(a,correct),'perturb':errs,'bow_metric':metrics(a,curved_rec),'near_degenerate':deg,'oracle':{'seed':715,'cases':ncase,'points':npoints,'max_px':err,'bilinear_samples':100,'boundary_cases':len(edgecases),'bilinear_max_channel_error':berr,'reject_cases':rejected}}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
# Figures, original page and static model.
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
META=[]
def fig(rows=1,cols=1,h=4.7):return plt.subplots(rows,cols,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
    f.tight_layout(pad=.7);p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
    im=Image.open(p);META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创测试页、人工投影模拟及数值图','width':im.width,'height':im.height,'minimum_font_px':33})
blue='#3075a6';orange='#c65a30';green='#348267';gray='#778597'
def im(ax,v,ttl):ax.imshow(v,interpolation='nearest');ax.set_title(ttl);ax.axis('off')
def poly(ax,p,c=blue):
    p=np.asarray(p,float);q=np.vstack([p,p[0]]);ax.plot(q[:,0],q[:,1],'-o',c=c,lw=2,ms=7)
def geom(ax,title,xlabel='x',ylabel='y'):
    ax.set_title(title);ax.set_xlabel(xlabel);ax.set_ylabel(ylabel);ax.set_aspect('equal');ax.grid(alpha=.2)
f,ax=fig(1,2,4.9);im(ax[0,0],sim,'人工斜拍模拟');im(ax[0,1],correct,'四点矫正输出');save(f,1,'原创合成文档斜拍和实际校正结果')
f,ax=fig(h=5.5);im(ax[0,0],a,'原创320×420参考页');save(f,2,'真实实验使用的原创测试页、格线和色块')
f,ax=fig(h=4.1);z=ax[0,0];z.axis('off');z.set(xlim=(-.3,5.4),ylim=(-.3,4.5));z.plot([0,.85],[0,4],c=orange,lw=3);z.scatter([4],[2],c=blue,s=85)
for y in (.3,2,3.7):
 x=.85*y/4;z.plot([x,4],[y,2],c=gray,lw=2);z.scatter([x],[y],c=orange,s=35);z.scatter([2],[2+(y-2)*2/(4-x)],c=green,s=40)
z.plot([2,2],[.85,3.2],c=green,lw=3);z.text(.8,4.25,'倾斜页平面',ha='center');z.text(2.15,3.55,'虚拟像平面',ha='center');z.text(4,2.4,'投影中心',ha='center');z.text(2,0.2,'中心投影：同一条光线相交',ha='center')
save(f,3,'中心投影平面几何示意')
f,ax=fig(1,2,4.2)
q=np.array(hand_src)[[0,1,3,2]];r=project(Hh,q)
for z,p,t in [(ax[0,0],q,'原方形'),(ax[0,1],r,'单应映射后')]:
 poly(z,p);geom(z,t);z.set(xlim=(-.3,3.2),ylim=(3.7,-.3))
 for i,(x,y) in enumerate(p):z.annotate(['A','B','D','C'][i],(x,y),xytext=(6,-8),textcoords='offset points',color=orange,fontsize=17)
save(f,4,'精确手算四点的原方形与目标四边形')
f,ax=fig(h=4.7);z=ax[0,0]
for y in np.linspace(0,2,5):
 r=project(Hh,np.c_[np.linspace(0,2,100),np.full(100,y)]);z.plot(r[:,0],r[:,1],c=blue,lw=2)
for x in np.linspace(0,2,5):
 r=project(Hh,np.c_[np.full(100,x),np.linspace(0,2,100)]);z.plot(r[:,0],r[:,1],c=orange,lw=2)
geom(z,'直线仍为直线，平行间距改变');z.invert_yaxis();save(f,5,'手算单应映射等距直网格后的透视关系')
f,ax=fig(h=4.5);z=ax[0,0];x=np.linspace(0,2,201)
z.plot(x,1+.5*x,c=green,lw=2,label='W=1+0.5x');z.plot(x,(2*x+1)/(1+.5*x),c=orange,lw=2,label='u=(2x+1)/W');z.plot(x,2*x+1,c=gray,ls='--',label='分子2x+1')
z.set(xlabel='原页 y=0 的 x',ylabel='数值',title='除以位置相关W，不再是线性等距');z.legend();z.grid(alpha=.2)
save(f,6,'手算例投影分母和分子随位置变化')
f,ax=fig(h=3.9);z=ax[0,0];z.axis('off')
for y,s in [(.86,'H 与 λH 表示同一点映射'),(.65,'[X,Y,W] → (X/W,Y/W)'),(.43,'九个矩阵元素 − 一个整体尺度'),(.21,'一般单应矩阵：8个自由度')]:z.text(.5,y,s,ha='center',fontsize=19)
save(f,7,'齐次比例等价及8自由度解释')
f,ax=fig(h=4.6);z=ax[0,0];z.axis('off')
for y,s in [(.85,'一对已知点 (x,y) → (u,v)'),(.62,'x a+y b+c−ux g−uy h = u'),(.42,'x d+y e+f−vx g−vy h = v'),(.2,'四对点 → 八个线性方程'),(.03,'这里设H33=1')]:z.text(.5,y,s,ha='center',fontsize=18)
save(f,8,'从投影公式交叉相乘构造两条线性方程')
f,ax=fig(h=4.5);z=ax[0,0];z.axis('off')
for y,s in [(.89,'A(0,0) → (1,1)：c=f=1'),(.7,'B：a=2.5g+0.75'),(.53,'B：d=0.5g−0.25'),(.36,'C：b=(2/3)h−1/6'),(.19,'C：e=(10/3)h+7/6')]:z.text(.5,y,s,ha='center',fontsize=18)
save(f,9,'手算前三个点消去六个未知量')
f,ax=fig(h=4.7);z=ax[0,0];z.axis('off')
for y,s in [(.9,'D(2,2) → (2,2)'),(.7,'g−(8/3)h+1/6=0'),(.52,'−3g+(8/3)h+5/6=0'),(.34,'两式相加：−2g+1=0'),(.16,'g=1/2，h=1/4，再回代')]:z.text(.5,y,s,ha='center',fontsize=19)
save(f,10,'第四点的两条方程求剩余分母系数')
f,ax=fig(1,2,4.9)
for z,v,pts,ttl in [(ax[0,0],a,src,'输出坐标矩形'),(ax[0,1],sim,dst,'斜图对应四角')]:
 z.imshow(v);poly(z,pts,orange);z.set_title(ttl);z.axis('off')
 for i,(x,y) in enumerate(pts):
    z.annotate(str(i+1),(x,y),xytext=(7 if i in [0,3] else -13,9 if i in [0,1] else -13),textcoords='offset points',color=orange,fontsize=18,bbox=dict(facecolor='white',alpha=.85,pad=1))
save(f,11,'实验实际四对应角点顺序与坐标')
f,ax=fig(h=4.2);z=ax[0,0];z.axis('off');z.set(xlim=(0,10),ylim=(0,4))
from matplotlib.patches import Rectangle
z.add_patch(Rectangle((1,1),3,2,facecolor=blue,alpha=.2,edgecolor=blue,lw=2));z.text(2.5,2.3,'输出矩形',ha='center')
from matplotlib.patches import Polygon
z.add_patch(Rectangle((6,.7),3,2.5,facecolor='none',edgecolor=gray,lw=1.5))
z.add_patch(Polygon([[6.5,1],[8.85,1.25],[8.6,2.8],[6.2,2.95]],facecolor=orange,alpha=.2,edgecolor=orange,lw=2));z.text(7.5,2.3,'输入斜图',ha='center')
z.scatter([2.2,7.45],[1.6,1.7],s=90,c=[blue,orange]);z.annotate('',xy=(7.45,1.7),xytext=(2.2,1.6),arrowprops=dict(arrowstyle='->',color=green,lw=3));z.text(5,3.5,'逐个输出像素，用H找输入坐标',ha='center')
save(f,12,'反向采样的输出驱动关系')
f,ax=fig(h=4.4);z=ax[0,0];geom(z,'双线性插值：像素中心之间取样');z.set(xlim=(-.4,1.4),ylim=(1.45,-.4),xticks=[0,1],yticks=[0,1])
for x,y,v in [(0,0,20),(1,0,60),(0,1,100),(1,1,140)]:z.scatter(x,y,c=blue,s=70);z.annotate(str(v),(x,y),xytext=(8,-12),textcoords='offset points',fontsize=20)
z.scatter(.25,.5,c=orange,s=90);z.annotate('(0.25,0.5)\n→70',(.25,.5),xytext=(14,4),textcoords='offset points',fontsize=18)
save(f,13,'四邻点与分数采样位置的手算')
f,ax=fig(h=4.4);z=ax[0,0];geom(z,'像素中心编号与外部边界');z.set(xlim=(-.8,3.8),ylim=(2.8,-.8),xticks=[-.5,0,1,2,3,3.5],yticks=[-.5,0,1,2,2.5])
for x in np.arange(-.5,4,.999999):z.axvline(x,c=gray,lw=1)
for y in np.arange(-.5,3,.999999):z.axhline(y,c=gray,lw=1)
for y in range(3):
 for x in range(4):z.scatter(x,y,c=blue,s=45)
z.add_patch(Rectangle((-.5,-.5),4,3,fill=False,edgecolor=orange,lw=3))
save(f,14,'整数像素中心和半整数外边界是不同坐标约定')
f,ax=fig(1,2,3.8)
for z,v,ttl in [(ax[0,0],a,'参考局部'),(ax[0,1],correct,'矫正局部')]:im(z,v[130:230,25:125],ttl)
save(f,15,'真实两次重采样后的局部清晰度差异')
f,ax=fig(h=4.4);z=ax[0,0];z.plot([r['corner_shift_axis_px'] for r in errs],[r['rms_grid_px'] for r in errs],'o-',c=blue);z.plot([r['corner_shift_axis_px'] for r in errs],[r['max_grid_px'] for r in errs],'s-',c=orange,label='最大误差');z.lines[0].set_label('RMS误差');z.set(xlabel='第四角每轴偏移（px）',ylabel='121格点位置误差（px）',title='四点拟合精确不代表内部位置精确');z.legend();z.grid(alpha=.2)
save(f,16,'第四角扰动与真实内部格点位置误差')
f,ax=fig(1,2,5.7);im(ax[0,0],correct,'正确四角');im(ax[0,1],mis[4][0],'第四角(+8,−8)');save(f,17,'四角误选的实际矫正图像变形')
f,ax=fig(2,1,6.7)
for z,key,lab in [(ax[0,0],'condition','原坐标方程条件数'),(ax[1,0],'rectified_error','校正中心误差（单位）')]:
 z.semilogx([r['height'] for r in deg],[r[key] for r in deg],'o-',c=orange);z.invert_xaxis();z.set(xlabel='目标四边形高度（单位）',ylabel=lab);z.grid(alpha=.2)
save(f,18,'近共线薄四边形的病态与固定微扰放大')
f,ax=fig(1,2,5.6);im(ax[0,0],curved,'非单应形变模拟');im(ax[0,1],curved_rec,'仍按四角矫正');save(f,19,'内部非单应位移而四角不变的反例')
f,ax=fig(h=3.9);z=ax[0,0];z.axis('off')
for y,s in [(.88,'独立有理数线性方程验证'),(.66,f'{ncase}组四点，{npoints}个检查点'),(.46,f'最大位置差 {err:.2e}'),(.26,f'100个双线性样本，差 {berr:.2e}'),(.07,'10边界检查；3无效输入拒绝')]:z.text(.5,y,s,ha='center',fontsize=18)
save(f,20,'精确Fraction与独立插值oracle验证覆盖')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
