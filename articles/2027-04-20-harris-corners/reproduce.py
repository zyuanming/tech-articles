from pathlib import Path
import hashlib,json,os
import numpy as np
from scipy.ndimage import correlate, gaussian_filter, maximum_filter, rotate
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets'
OUT.mkdir(exist_ok=True)
FONT=os.environ.get('HARRIS_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
font_manager.fontManager.addfont(FONT)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':16,'xtick.labelsize':14,'ytick.labelsize':14,'legend.fontsize':14,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5','text.color':'#24354b','axes.labelcolor':'#24354b','axes.titlecolor':'#24354b'})
meta=[]
def done(fig,n,role):
    p=OUT/f'{n:02}.png'
    fig.tight_layout(pad=1.3)
    fig.savefig(p,dpi=150,facecolor=fig.get_facecolor())
    plt.close(fig)
    with Image.open(p) as im: w,h=im.size
    meta.append(dict(path=f'assets/{n:02}.png',type='原创数值图或原照处理结果',role=role,width=w,height=h,minimum_font_px=29))
def panel(ax,im,title,cmap='gray',**kwargs):
    ax.imshow(im,cmap=cmap,interpolation='nearest',**kwargs);ax.set_title(title);ax.set_xticks([]);ax.set_yticks([])
def getfig(rows=1,cols=1,height=5):return plt.subplots(rows,cols,figsize=(6.4,height),squeeze=False)
kx=np.array([[-1,0,1],[-2,0,2],[-1,0,1]])/8
def structure(I,sigma=1.5,k=.04):
    x=correlate(I,kx,mode='reflect');y=correlate(I,kx.T,mode='reflect')
    A=gaussian_filter(x*x,sigma,mode='reflect')
    B=gaussian_filter(x*y,sigma,mode='reflect')
    C=gaussian_filter(y*y,sigma,mode='reflect')
    d=np.sqrt((A-C)**2+4*B*B)
    l1=(A+C+d)/2;l2=(A+C-d)/2
    R=A*C-B*B-k*(A+C)**2
    return x,y,A,B,C,l1,l2,R
def peaks(R,t=.01,size=7):
    if R.max()<=0:return np.zeros(R.shape,bool)
    return (R==maximum_filter(R,size=size,mode='nearest'))&(R>t*R.max())
def overlay(ax,I,mask,title):
    panel(ax,I,title,vmin=0,vmax=1)
    y,x=np.where(mask);ax.scatter(x,y,s=(8 if I.shape[0]>100 else 26),facecolors='none',edgecolors='#ff6030',linewidths=1.2)
source=HERE.parent/'2027-03-09-sobel-scharr/originals/photos/jones-point.jpg'
assert hashlib.sha1(source.read_bytes()).hexdigest()=='c7392271a3d198a7fbf5f428ac310adb322b1a93'
I=np.asarray(Image.open(source).convert('L'),dtype=float)/255
P=structure(I);R=P[-1];mask=peaks(R)
results={'source_shape':list(I.shape),'real_count':int(mask.sum()),'real_max':float(R.max())}
fig,ax=getfig(2,1,10)
panel(ax[0,0],I,'1961 年灯塔原照',vmin=0,vmax=1)
overlay(ax[1,0],I,mask,f'检测到 {mask.sum()} 个局部峰')
done(fig,1,'真实照片及角点筛选结果')
# Three explicit 13x13 binary patches; central 7x7 and shifted compare.
Y,X=np.indices((13,13))
patches=[np.zeros_like(X,dtype=float)+.3,(X>=6).astype(float),((X>=6)&(Y>=6)).astype(float)]
ssd=[]
for n,(name,p) in enumerate(zip(['平坦处','竖直边','直角附近'],patches),2):
    c=p[3:10,3:10]; h=p[3:10,4:11];v=p[4:11,3:10]
    vals=[float(np.square(c-h).sum()),float(np.square(c-v).sum())];ssd.append(vals)
    fig,ax=getfig(1,3,3.3)
    for a,z,l in zip(ax[0],[c,h,v],['原窗',f'右移：{vals[0]:g}',f'下移：{vals[1]:g}']):
        panel(a,z,l,vmin=0,vmax=1)
        for t in np.arange(-.5,7,1):
            a.axhline(t,color='#a9a9a9',linewidth=.45);a.axvline(t,color='#a9a9a9',linewidth=.45)
    fig.suptitle(name+'：灰度差平方和')
    done(fig,n,name+'实际窗口的逐像素比较')
results['ssd']=ssd
# plot directional energy from literal sample gradient vectors
theta=np.linspace(0,2*np.pi,361)
Ms=[np.zeros((2,2)),np.diag([7.,0]),np.diag([4.,4.])]
fig,ax=getfig(1,1,4.4);a=ax[0,0]
for name,m,col in zip(['平坦','边','角'],Ms,['#999999','#3073ac','#e36b31']):
    u=np.stack([np.cos(theta),np.sin(theta)],axis=1)
    a.plot(theta*180/np.pi,np.einsum('ni,ij,nj->n',u,m,u),label=name,color=col,lw=2)
a.set(xlim=(0,360),xlabel='位移方向（度）',ylabel='二次近似代价');a.legend(loc='upper right');a.grid(alpha=.2)
done(fig,5,'三种梯度矩阵对不同位移方向的代价')
# numerical first-order vs exact for a smooth quadratic
x=np.linspace(-2,2,201);y=.3*x*x+.5*x
fig,ax=getfig(1,1,4.2);a=ax[0,0]
a.plot(x,y,label='原函数',lw=2);a.plot(x,.5*x,'--',label='在原点的一阶近似')
a.axvline(.2,color='#aaa');a.scatter([0,.2],[0,.5*.2+.3*.2**2],c='#e36b31')
a.set(xlabel='位移（像素单位）',ylabel='局部灰度函数（示意）');a.legend();a.grid(alpha=.2)
done(fig,6,'局部一阶近似与误差')
# exact hand gradients
g=np.array([[2,0],[0,2],[1,1],[1,-1]])
M=g.T@g
fig,ax=getfig(1,1,4.5);a=ax[0,0]
for u,v in g:a.arrow(0,0,u,v,width=.035,head_width=.18,length_includes_head=True,color='#3073ac')
a.set(xlim=(-2.5,2.5),ylim=(-2.5,2.5),aspect='equal',xlabel='Ix',ylabel='Iy');a.axhline(0,color='#aaa');a.axvline(0,color='#aaa');a.grid(alpha=.2);a.set_title('四个梯度样本（等权）')
done(fig,7,'人工四梯度样本用于手算M')
results['hand_M']=M.tolist()
# rotated matrix eigen direction contours
Q=np.array([[np.cos(np.pi/6),-np.sin(np.pi/6)],[np.sin(np.pi/6),np.cos(np.pi/6)]])
T=Q@np.diag([9.,1.])@Q.T
u=np.linspace(-2,2,201);U,V=np.meshgrid(u,u)
Z=T[0,0]*U*U+2*T[0,1]*U*V+T[1,1]*V*V
fig,ax=getfig(1,1,4.7);a=ax[0,0];cs=a.contour(U,V,Z,levels=[1,4],colors=['#3073ac','#e36b31']);a.clabel(cs,fmt={1:'E=1',4:'E=4'},fontsize=14)
for col,ev,c in [(Q[:,0],9,'#3073ac'),(Q[:,1],1,'#e36b31')]:
    a.arrow(0,0,*col,width=.02,head_width=.13,color=c,length_includes_head=True)
a.set(xlabel='水平位移 u',ylabel='垂直位移 v',aspect='equal',title='特征值 9 与 1：等代价椭圆');a.grid(alpha=.2)
done(fig,8,'旋转矩阵的特征方向与等代价椭圆')
# Harris sign map
z=np.linspace(0,10,201);L1,L2=np.meshgrid(z,z);RR=L1*L2-.04*(L1+L2)**2
fig,ax=getfig(1,1,4.5);a=ax[0,0]
a.contourf(L1,L2,RR,levels=[-20,0,100],colors=['#a7cfe3','#f2c49e'])
a.contour(L1,L2,RR,levels=[0],colors=['#24354b'])
a.scatter([7,6,0],[0,6,0],c=['#3073ac','#e36b31','#333333'])
a.set(xlabel='特征值 1',ylabel='特征值 2',title='k=0.04，橙色 R>0；蓝色 R<0')
done(fig,9,'Harris分数符号区域')
# synthetic step scene
S=np.zeros((80,100))+.15;S[15:58,24:68]=.85
G=structure(S)
fig,ax=getfig(2,1,7)
panel(ax[0,0],S,'人工矩形输入',vmin=0,vmax=1)
panel(ax[1,0],np.hypot(*G[:2]),'梯度大小：整条边都亮',cmap='magma')
done(fig,10,'人工矩形的梯度边缘')
fig,ax=getfig(2,1,7)
panel(ax[0,0],G[5],'较大特征值',cmap='magma')
panel(ax[1,0],G[6],'较小特征值',cmap='magma')
done(fig,11,'同一矩形的两个特征值空间分布')
fig,ax=getfig(2,1,7)
r=G[-1];m=peaks(r)
panel(ax[0,0],r,'Harris分数（蓝负，红正）',cmap='coolwarm',vmin=-abs(r).max(),vmax=abs(r).max())
overlay(ax[1,0],S,m,f'最终保留 {m.sum()} 个峰')
done(fig,12,'正负响应图及非极大值抑制')
results['synthetic_count']=int(m.sum())
# real photo gradient and lambda2 crop actual full
sl=(slice(170,485),slice(160,760))
fig,ax=getfig(2,1,7)
z1=np.hypot(*P[:2])[sl];z2=P[6][sl]
panel(ax[0,0],z1,'照片局部的梯度',cmap='magma',vmin=0,vmax=np.quantile(z1,.98))
panel(ax[1,0],z2,'同一局部的较小特征值',cmap='magma',vmin=0,vmax=np.quantile(z2,.98))
done(fig,13,'同一真实照片局部梯度与小特征值')
fig,ax=getfig(3,1,15)
counts={}
for a,t in zip(ax[:,0],[.002,.01,.05]):
    ma=peaks(R,t);counts[str(t)]=int(ma.sum())
    overlay(a,I,ma,f'门槛 {t*100:g}%：{ma.sum()} 个峰')
done(fig,14,'真实照片相对门槛对比')
results['threshold_counts']=counts
fig,ax=getfig(3,1,15)
sc={}
for a,sg in zip(ax[:,0],[.8,1.5,3.]):
    rr=structure(I,sigma=sg)[-1];mm=peaks(rr)
    sc[str(sg)]=int(mm.sum());overlay(a,I,mm,f'窗口尺度 σ={sg:g}：{mm.sum()} 个峰')
done(fig,15,'真实照片不同高斯窗口尺度对比')
results['scale_counts']=sc
# noise counterexample and periodic texture ambiguity
rng=np.random.default_rng(41)
N=np.clip(.4+rng.normal(0,.05,(80,100)),0,1)
Nr=structure(N)[-1];nm=peaks(Nr)
fig,ax=getfig(2,1,7)
panel(ax[0,0],N,'人工平坦背景加噪声',vmin=0,vmax=1)
overlay(ax[1,0],N,nm,f'相对门槛仍找到 {nm.sum()} 个峰')
done(fig,16,'纯噪声也可产生相对峰的反例')
results['noise_count']=int(nm.sum())
results['rotation_det_error']=float(abs(np.linalg.det(T)-9))
results['rotation_response_error']=float(abs(np.linalg.det(T)-.04*np.trace(T)**2-(9-.04*10**2)))
# exact rotation response of gradient matrix and brightness scale
fig,ax=getfig(1,1,4.2);a=ax[0,0];factors=np.array([.25,.5,1,1.5,2])
a.plot(factors,factors**4,'o-',color='#e36b31',lw=2)
a.set(xlabel='灰度乘数 a',ylabel='R 的比例 a⁴',title='对比度缩放：理想分数变化');a.grid(alpha=.25)
done(fig,17,'灰度乘数和Harris分数的四次方关系')
# independent direct sum convolution check on 29x31 synthetic crop across grid and gaussian window (same scipy truncate=4 radius6)
rng=np.random.default_rng(1);J=rng.random((29,31));x,y,A,B,C,l1,l2,rr=structure(J)
err=0
for yy in range(7,22):
    for xx in range(7,24):
        w=np.exp(-(np.arange(-6,7)**2)/(2*1.5**2));w=w/w.sum();W=w[:,None]*w[None,:]
        gx=np.empty((13,13));gy=gx.copy()
        for j in range(13):
            for i in range(13):
                patch=J[yy+j-7:yy+j-4,xx+i-7:xx+i-4]
                gx[j,i]=np.sum(patch*kx);gy[j,i]=np.sum(patch*kx.T)
        V=[np.sum(W*gx*gx),np.sum(W*gx*gy),np.sum(W*gy*gy)]
        err=max(err,max(abs(V[0]-A[yy,xx]),abs(V[1]-B[yy,xx]),abs(V[2]-C[yy,xx])))
assert err<1e-12
results['independent_max_error']=err
results['independent_windows']=15*17
(HERE/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(results,ensure_ascii=False))
