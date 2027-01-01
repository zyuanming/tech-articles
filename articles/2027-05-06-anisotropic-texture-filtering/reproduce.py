"""Original CPU teaching model of anisotropic texture sampling; no GPU or game assets."""
from pathlib import Path
import numpy as np
import math,json,os
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Polygon,Ellipse,Circle,Rectangle
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=os.getenv('ANISO_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
T=512;H,W=144,224;Y,X=np.mgrid[:H,:W];X=X.astype(float);Y=Y.astype(float)
def texture(block):
    y,x=np.mgrid[:T,:T];return .12+.76*((x//block+y//block)%2)
def mips(a):
    levels=[a]
    while levels[-1].shape[0]>1:
        b=levels[-1];h,w=b.shape;levels.append(b.reshape(h//2,2,w//2,2).mean((1,3)))
    return levels
def bilinear(a,u,v,level=0):
    # base edge units; centers at i+.5. Repeat wrap independently at each mip.
    s=2**level;x=u/s-.5;y=v/s-.5;i=np.floor(x).astype(np.int64);j=np.floor(y).astype(np.int64)
    t=x-i;r=y-j;h,w=a.shape
    return (1-t)*(1-r)*a[j%h,i%w]+t*(1-r)*a[j%h,(i+1)%w]+(1-t)*r*a[(j+1)%h,i%w]+t*r*a[(j+1)%h,(i+1)%w]
def tri(levels,u,v,lod):
    lod=np.clip(lod,0,len(levels)-1);out=np.zeros_like(u,dtype=float)
    lo=np.floor(lod).astype(int);hi=np.minimum(lo+1,len(levels)-1);f=lod-lo
    for i,a in enumerate(levels):
        mask=lo==i
        if mask.any():out[mask]+=(1-f[mask])*bilinear(a,u[mask],v[mask],i)
        mask=hi==i
        if mask.any():out[mask]+=f[mask]*bilinear(a,u[mask],v[mask],i)
    return out
# perspective-like mapping from screen sample-center coordinates to base texture edge coordinates
def geom(x,y,angle=0.):
    z=y+18;dx=x-(W-1)/2;u=T/2+160*dx/z;v=22000/z
    J=np.empty(x.shape+(2,2));J[...,0,0]=160/z;J[...,0,1]=-160*dx/z**2;J[...,1,0]=0.;J[...,1,1]=-22000/z**2
    if angle:
        R=np.array([[math.cos(angle),-math.sin(angle)],[math.sin(angle),math.cos(angle)]])
        uv=np.stack([u-T/2,v-T/2],axis=-1)@R.T+T/2
        u,v=uv[...,0],uv[...,1];J=R@J
    return u,v,J
def filt(levels,u,v,J,cap):
    if not isinstance(cap,int) or cap<1:raise ValueError('positive integer cap')
    Q,l,_=np.linalg.svd(J);major=l[...,0];minor=l[...,1];axis=Q[..., :,0]
    # model: effective short scale, cap on number of equal weighted taps
    short=np.maximum(1,np.maximum(minor,major/cap));n=np.clip(np.ceil(major/short-1e-12).astype(int),1,cap)
    lod=np.log2(short);out=np.zeros_like(u)
    for k in range(cap):
        mask=k<n
        if mask.any():
            offset=((k+.5)/n[mask]-.5)*major[mask]
            out[mask]+=tri(levels,u[mask]+offset*axis[...,0][mask],v[mask]+offset*axis[...,1][mask],lod[mask])/n[mask]
    return out,major,minor,n,lod
def checker_continuous(u,v,block):
    # Independently reconstruct the separable periodic checker, no bilinear() call.
    def stripe(t):
        q=t-.5
        i=np.floor(q).astype(np.int64)
        f=q-i
        a=1-2*((i//block)%2)
        b=1-2*(((i+1)//block)%2)
        return a+(b-a)*f
    return .5-.38*stripe(u)*stripe(v)
def oracle(block,x,y,angle,n):
    # Independent coordinate map and separable checker reconstruction.
    # Midpoint dense quadrature across screen pixel square.
    total=np.zeros_like(x)
    for j in range(n):
        py=y+(j+.5)/n-.5
        for i in range(n):
            px=x+(i+.5)/n-.5;z=py+18
            u=256+160*(px-(W-1)/2)/z;v=22000/z
            if angle:
                c=math.cos(angle);s=math.sin(angle);u,v=256+c*(u-256)-s*(v-256),256+s*(u-256)+c*(v-256)
            total+=checker_continuous(u,v,block)
    return total/n**2
def rmse(a,b):return float(np.sqrt(np.mean((a-b)**2)))
def srgb(a):
    a=np.clip(a,0,1);return np.where(a<=.0031308,12.92*a,1.055*a**(1/2.4)-.055)
base=texture(8);levels=mips(base);u,v,J=geom(X,Y)
plain=bilinear(base,u,v);iso,major,minor,t1,lod1=filt(levels,u,v,J,1)
aniso,_,_,t8,lod8=filt(levels,u,v,J,8)
ref=oracle(8,X,Y,0.,32)
# denser independent quadrature on dense top subset/full sampling variations
top=(Y<32);mid=(Y>=32)&(Y<80);bottom=(Y>=80)
probe=(X%11==0)&(Y%7==0)
ref64=oracle(8,X[probe],Y[probe],0.,64)
oracle_delta=rmse(ref[probe],ref64)
m={'plain':rmse(plain,ref),'iso':rmse(iso,ref),'aniso8':rmse(aniso,ref)}
ranges={}
for name,p in [('top',top),('mid',mid),('bottom',bottom)]:
    ranges[name]={k:rmse(a[p],ref[p]) for k,a in [('plain',plain),('iso',iso),('aniso8',aniso)]}
caps=[1,2,4,8,16];ce=[];ims=[]
for c in caps:
    a,_,_,nt,ld=filt(levels,u,v,J,c);ims.append(a);ce.append({'cap':c,'rmse':rmse(a,ref),'mean_taps':float(nt.mean()),'max_taps':int(nt.max())})
angle=math.radians(37);ur,vr,Jr=geom(X,Y,angle);rotref=oracle(8,X,Y,angle,24);roti,*_=filt(levels,ur,vr,Jr,1);rota,*_=filt(levels,ur,vr,Jr,8)
high=texture(1);hl=mips(high);href=oracle(1,X,Y,0.,24);hi0=bilinear(high,u,v);hi1,*_=filt(hl,u,v,J,1);hi8,*_=filt(hl,u,v,J,8)
# independent finite-difference Jacobian and exact continuous stripe integral check.
pX=X[probe];pY=Y[probe];dx=.0001;un,vn,jj=geom(pX,pY)
ux1,vx1,_=geom(pX+dx,pY);ux0,vx0,_=geom(pX-dx,pY)
uy1,vy1,_=geom(pX,pY+dx);uy0,vy0,_=geom(pX,pY-dx)
fd=np.stack([np.stack([(ux1-ux0)/(2*dx),(uy1-uy0)/(2*dx)],axis=-1),np.stack([(vx1-vx0)/(2*dx),(vy1-vy0)/(2*dx)],axis=-1)],axis=-2)
jacerr=float(np.max(np.abs(fd-jj)));assert jacerr<1e-7
rng=np.random.default_rng(513);qerr=0.
r=(np.arange(128)+.5)/128-.5;sy,sx=np.meshgrid(r,r,indexing='ij')
for _ in range(40):
    j=rng.uniform(-15,15,(2,2));c=float(rng.uniform(-16,16));P=float(rng.uniform(4,16))
    exact=.5+.4*np.cos(2*np.pi*c/P)*np.sinc(j[0,0]/P)*np.sinc(j[0,1]/P)
    est=np.mean(.5+.4*np.cos(2*np.pi*(c+j[0,0]*sx+j[0,1]*sy)/P))
    qerr=max(qerr,abs(exact-est))
assert qerr<1e-4
# Deterministic hand-computable repeat seam, negative coordinates, LOD and final layer.
test=np.array([[0.,1.],[.25,.75]])
tm=mips(test);tx=np.array([0.,-.25,.5,1.5,2.]);ty=np.full(5,.5)
expected=np.array([.5,.75,0.,1.,.5])
assert np.allclose(bilinear(test,tx,ty),expected,rtol=0,atol=1e-15)
assert np.allclose(bilinear(tm[1],tx,ty,1),.5,rtol=0,atol=1e-15)
assert np.allclose(tri(tm,tx,ty,np.zeros(5)),expected,rtol=0,atol=1e-15)
assert np.allclose(tri(tm,tx,ty,np.full(5,.25)),.75*expected+.25*.5,rtol=0,atol=1e-15)
assert np.allclose(tri(tm,tx,ty,np.full(5,10.)),.5,rtol=0,atol=1e-15)
# Validate separable reconstruction against arbitrary wrapped coordinates.
check_u=rng.uniform(-1024,1024,1000);check_v=rng.uniform(-1024,1024,1000)
checker_error=max(float(np.max(np.abs(checker_continuous(check_u,check_v,b)-bilinear(texture(b),check_u,check_v)))) for b in (1,8))
assert checker_error<1e-14
# Verify constant preservation and cap=1.
const=[np.ones_like(a)*.35 for a in levels]
assert np.allclose(filt(const,u,v,J,8)[0],.35,atol=1e-15,rtol=0)
assert np.allclose(iso,tri(levels,u,v,np.log2(np.maximum(1,major))),atol=1e-15,rtol=0)
# Point values to ground the actual geometry.
coords=[(112,0),(112,16),(112,64),(112,143),(0,16)]
pc=[]
for x,y in coords:
    uu,vv,j=geom(np.array([float(x)]),np.array([float(y)]));s=np.linalg.svd(j,compute_uv=False)[0]
    pc.append({'x':x,'y':y,'uv':[float(uu[0]),float(vv[0])],'J':j[0].tolist(),'singular':s.tolist(),'tap8':int(t8[y,x]),'iso_lod':float(lod1[y,x]),'aniso_lod':float(lod8[y,x])})
res={'texture_size':T,'screen_size':[W,H],'rmse':m,'region_rmse':ranges,'cap':ce,'rotated_angle_deg':37,'rot_rmse':{'iso':rmse(roti,rotref),'aniso8':rmse(rota,rotref)},'high_frequency_rmse':{'plain':rmse(hi0,href),'iso':rmse(hi1,href),'aniso8':rmse(hi8,href)},'oracle':{'full_n':32,'probe_n':64,'probe_count':int(probe.sum()),'probe_rmse':oracle_delta,'rotated_n':24,'high_frequency_n':24,'jacobian_points':int(probe.sum()),'jacobian_max_error':jacerr,'analytic_stripe_cases':40,'quadrature_n':128,'max_stripe_mean_error':qerr,'checker_reconstruction_cases':2000,'checker_reconstruction_max_error':checker_error,'seam_tests':25},'points':pc}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
# figures
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
META=[]
def fig(rows=1,cols=1,h=4.7):return plt.subplots(rows,cols,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
    f.tight_layout(pad=.7);p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
    im=Image.open(p);META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创CPU数学纹理渲染与数值示意','width':im.width,'height':im.height,'minimum_font_px':33})
blue='#3075a6';orange='#c65a30';green='#348267';gray='#778597'
def im(a,v,t):a.imshow(srgb(v),cmap='gray',vmin=0,vmax=1,interpolation='nearest');a.set_title(t);a.axis('off')
def grid(a,title):
    a.set_aspect('equal');a.set_title(title);a.set_xlabel('u (texel)');a.set_ylabel('v (texel)');a.grid(alpha=.2)
def foot(a,J):
    P=np.array([[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]])
    p=P@J.T;a.add_patch(Polygon(p,fill=False,edgecolor=blue,lw=2.5))
    th=np.linspace(0,2*np.pi,300);Q=np.c_[.5*np.cos(th),.5*np.sin(th)]@J.T;a.plot(Q[:,0],Q[:,1],c=orange,lw=2)
f,ax=fig(2,2,5.4)
for a,v,t in zip(ax.flat,[plain,iso,aniso,ref],['双线性 L0','等向 Mip','各向异性8','密集积分参考']):im(a,v,t)
save(f,1,'同一原创透视纹理平面四种实际渲染')
f,ax=fig(1,3,3.7)
for a,j in zip(ax.flat,[0,2,4]):
 k=64//(2**j);im(a,levels[j][:k,:k],f'level {j}\n{k}×{k} texel')
save(f,2,'原棋盘纹理与实际逐层2×2均值')
f,ax=fig(h=4.5);a=ax[0,0];a.axis('off');a.set(xlim=(0,10),ylim=(0,5))
a.add_patch(Polygon([[.7,.7],[9.3,.7],[6.5,3.9],[3.5,3.9]],facecolor='#dcebf1',edgecolor=blue,lw=2))
for k in range(1,7):
 y=.7+k*.45;f0=(y-.7)/3.2;a.plot([.7+2.8*f0,9.3-2.8*f0],[y,y],c=gray,lw=.8)
a.add_patch(Polygon([[4.3,1.5],[4.7,1.5],[4.7,1.9],[4.3,1.9]],fill=False,edgecolor=orange,lw=3));a.add_patch(Polygon([[4.3,3],[4.7,3],[4.7,3.4],[4.3,3.4]],fill=False,edgecolor=orange,lw=3))
a.text(5,4.45,'屏幕上同样大的像素',ha='center');a.text(5,.28,'近处与远处覆盖不同纹理区域',ha='center')
save(f,3,'透视平面上固定屏幕像素的近远尺度不同')
f,ax=fig(1,2,4.2)
a=ax[0,0];a.add_patch(Rectangle((-.5,-.5),1,1,fill=False,edgecolor=blue,lw=3));a.add_patch(Circle((0,0),.5,fill=False,edgecolor=orange,lw=2));a.set(xlim=(-.75,.75),ylim=(-.75,.75),aspect='equal',xlabel='x (px)',ylabel='y (px)',title='屏幕像素')
a=ax[0,1];foot(a,np.diag([8,2]));grid(a,'J=diag(8,2)');a.set(xlim=(-4.6,4.6),ylim=(-2.5,2.5));save(f,4,'像素正方形及内切圆经Jacobian变为矩形及椭圆')
f,ax=fig(h=4.8);a=ax[0,0];j=np.array([[3,2],[1,4]]);foot(a,j)
for v,c,n in [(j[:,0],blue,'屏幕x列'),(j[:,1],green,'屏幕y列')]:a.arrow(0,0,*v,width=.035,color=c,length_includes_head=True);a.annotate(n,v,xytext=(5,3),textcoords='offset points',fontsize=16)
grid(a,'J两列对应两个屏幕方向');a.set(xlim=(-3.8,4.7),ylim=(-3,5))
save(f,5,'一般Jacobian两列与局部平行四边形')
f,ax=fig(h=4.8);a=ax[0,0];t=math.pi/6;R0=np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]]);j=R0@np.diag([8,2]);foot(a,j)
for v,c in [(4*R0[:,0],green),(1*R0[:,1],orange)]:a.plot([-v[0],v[0]],[-v[1],v[1]],c=c,lw=3)
grid(a,'旋转30°：主轴长度仍8与2');a.set(xlim=(-4.8,4.8),ylim=(-3.6,3.6))
save(f,6,'旋转矩阵与奇异值主轴方向的几何意义')
f,ax=fig(h=4.6);a=ax[0,0]
a.add_patch(Rectangle((-4,-4),8,8,fill=False,edgecolor=gray,lw=2,ls='--'));foot(a,np.diag([8,2]));grid(a,'长轴8：等向8×8范围');a.set(xlim=(-4.7,4.7),ylim=(-4.7,4.7))
save(f,7,'等向宽滤波过度覆盖短轴的对照')
f,ax=fig(h=4.6);a=ax[0,0];foot(a,np.diag([8,2]))
for x in [-3,-1,1,3]:a.add_patch(Circle((x,0),1,fill=False,edgecolor=green,lw=2));a.scatter([x],[0],c=green,s=55)
grid(a,'短尺度2，长方向4个中心');a.set(xlim=(-4.7,4.7),ylim=(-2.5,2.5))
save(f,8,'沿长轴的四次短尺度近似采样中心')
f,ax=fig(h=4.4);a=ax[0,0];foot(a,np.diag([8,2]))
for x in [-2,2]:a.add_patch(Circle((x,0),2,fill=False,edgecolor=green,lw=2));a.scatter([x],[0],c=green,s=55)
grid(a,'上限2：有效短尺度提高到4');a.set(xlim=(-4.7,4.7),ylim=(-2.8,2.8))
save(f,9,'各向异性上限导致更宽的短尺度与更少采样')
f,ax=fig(h=4.6);a=ax[0,0];j=np.arange(H);a.plot(j,major[:,112],label='长主轴',c=blue,lw=2);a.plot(j,minor[:,112],label='短主轴',c=orange,lw=2);a.set(xlabel='屏幕行 y（中心列112）',ylabel='主轴直径（texel）',title='实际透视映射的局部脚印尺度');a.legend();a.grid(alpha=.2)
save(f,10,'斜平面实际Jacobian的长短奇异值随行变化')
f,ax=fig(h=4.6);a=ax[0,0];a.plot(j,lod1[:,112],label='等向',c=blue,lw=2);a.plot(j,lod8[:,112],label='各向异性8',c=orange,lw=2);a.set(xlabel='屏幕行 y（中心列112）',ylabel='所选连续LOD',title='短轴策略实际选择更细的Mip');a.legend();a.grid(alpha=.2)
save(f,11,'实际透视斜面长轴LOD和短轴LOD')
f,ax=fig(h=4.6);a=ax[0,0];a.plot(j,t8[:,112],c=green,drawstyle='steps-mid');a.set(xlabel='屏幕行 y（中心列112）',ylabel='采样点数',title='随像素脚印实际动态选取中心数',ylim=(0,8.6));a.grid(alpha=.2)
save(f,12,'实际沿长轴采样数随投影尺度变化')
f,ax=fig(3,1,8.4)
for a,z,n in zip(ax.flat,[iso,aniso,ref],['等向','各向异性8','积分参考']):im(a,z[10:50,78:146],n)
save(f,13,'同一斜平面局部放大三种结果')
f,ax=fig(h=4.6);a=ax[0,0];x0=np.arange(W)
for v,n,c in [(ref,'积分参考',gray),(iso,'等向',blue),(aniso,'各向异性8',orange)]:a.plot(x0[70:154],v[20,70:154],label=n,c=c,lw=2)
a.set(xlabel='屏幕列x（y=20）',ylabel='线性灰度',title='横向图案对比：同一行实际采样');a.legend();a.grid(alpha=.2)
save(f,14,'同一行实际线性灰度与参考差别')
f,ax=fig(h=4.6);a=ax[0,0];z=np.arange(3)
for i,(k,n,c) in enumerate([('plain','L0',gray),('iso','等向',blue),('aniso8','各向异性8',orange)]):a.bar(z+(i-1)*.24,[ranges[s][k] for s in ['top','mid','bottom']],.24,label=n,color=c)
a.set(xticks=z,xticklabels=['上部','中部','下部'],ylabel='RMSE（线性灰度）',title='各区域实际参考误差');a.legend();a.grid(alpha=.2,axis='y')
save(f,15,'屏幕三个距离区域实际RMSE')
f,ax=fig(2,1,6.5)
for a,key,lbl in [(ax[0,0],'rmse','全图RMSE'),(ax[1,0],'mean_taps','平均采样点数')]:
 a.plot(caps,[z[key] for z in ce],'o-',c=blue,lw=2);a.set(xlabel='各向异性上限',ylabel=lbl,xticks=caps);a.grid(alpha=.2)
save(f,16,'不同采样上限的实际误差与中心数取舍')
f,ax=fig(3,1,10.3)
for a,z,n in zip(ax.flat,[roti,rota,rotref],['等向','各向异性8','积分参考']):im(a,z,n)
f.suptitle('纹理坐标再旋转37°',fontsize=18);save(f,17,'旋转后的实际纹理渲染与积分参考')
f,ax=fig(2,2,5.4)
for a,z,n in zip(ax.flat,[hi0,hi1,hi8,href],['双线性L0','等向','各向异性8','积分参考']):im(a,z,n)
f.suptitle('每格1 texel的超高频棋盘',fontsize=18);save(f,18,'极高频纹理采样局限与实际参考')
f,ax=fig(h=4.7);a=ax[0,0];a.axis('off');a.set(xlim=(0,10),ylim=(0,5))
for y,value,t in [(3.25,.73535698,'线性平均0.5 → sRGB 0.735'),(1.35,.5,'编码直接平均0.5')]:
 a.add_patch(Rectangle((.8,y),2.0,.85,facecolor=str(value),edgecolor=gray));a.text(3.05,y+.42,t,ha='left',va='center',fontsize=17)
a.text(5,4.65,'线性黑0、白1，各占一半',ha='center');a.text(5,.45,'编码0.5反解线性约0.214',ha='center')
save(f,19,'线性采样平均与sRGB编码的区别')
f,ax=fig(h=4.1);a=ax[0,0];a.axis('off')
for y,t in [(.88,'积分与导数的独立验证'),(.65,f'32×32全图；64×64抽取{probe.sum()}点'),(.46,f'两密度积分RMSE {oracle_delta:.3g}'),(.30,f'40组连续条纹积分误差 {qerr:.2e}'),(.14,f'数值Jacobian最大差 {jacerr:.2e}'),(.01,f'独立棋盘重建最大差 {checker_error:.2e}')]:a.text(.5,y,t,ha='center',fontsize=18)
save(f,20,'数值积分密度、解析条纹与有限差分验证')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
