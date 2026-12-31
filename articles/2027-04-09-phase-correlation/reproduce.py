import numpy as np, json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from PIL import Image
from pathlib import Path
ROOT=Path(__file__).parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
title=font.copy();title.set_size(22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':18,'axes.unicode_minus':False})
B='#176a9b';O='#dd7737';P='#8055a2';D='#243749'
EPS=1e-12
def phase(f,g):
 F=np.fft.fft2(f);G=np.fft.fft2(g);cross=G*np.conj(F);mag=np.abs(cross)
 m=mag>EPS*mag.max()
 R=np.divide(cross,mag,out=np.zeros_like(cross),where=m)
 r=np.fft.ifft2(R).real
 return r,R,m
def peak(r):
 h,w=r.shape;y,x=np.unravel_index(np.argmax(r),r.shape)
 return [int((y+h//2)%h-h//2),int((x+w//2)%w-w//2)]
def stats(r,m):
 flat=np.sort(r.ravel())
 return dict(shift_yx=peak(r),peak=float(flat[-1]),second=float(flat[-2]),bins=int(m.sum()))
def move(a,dy,dx):return np.roll(a,(dy,dx),axis=(0,1))
f=np.asarray(Image.open(ROOT/'originals/photos/lunar-rover.jpg').convert('L').resize((144,96),Image.Resampling.LANCZOS),dtype=float)/255
dy,dx=-11,17;g=move(f,dy,dx);r,R,m=phase(f,g);primary=stats(r,m)
F=np.fft.fft2(f);G=np.fft.fft2(g)
alignment=move(g,-dy,-dx)
gain=.6*g+.18;rg,Rg,mg=phase(f,gain)
# finite translation with black fill
def finite_move(a,dy,dx):
 b=move(a,dy,dx)
 if dy>0:b[:dy]=0
 elif dy<0:b[dy:]=0
 if dx>0:b[:,:dx]=0
 elif dx<0:b[:,dx:]=0
 return b
finite=finite_move(f,dy,dx);rf,Rf,mf=phase(f,finite)
win=np.hanning(f.shape[0])[:,None]*np.hanning(f.shape[1])[None,:]
rw,Rw,mw=phase(f*win,finite*win)
# 1D hand example length 8, shifted by 2; normalized phases of delta
a=np.zeros((1,8));a[0,1]=1;b=move(a,0,2);rr,R1,m1=phase(a,b)
# ambiguity: repeated block, nonconstant and full 2D pattern repeated
rng=np.random.default_rng(449)
tile=rng.random((12,18));rep=np.tile(tile,(8,8));rep2=move(rep,dy,dx);rp,Rp,mp=phase(rep,rep2)
peaks=np.argwhere(np.abs(rp-rp.max())<1e-10).tolist()
const=np.ones_like(f)*.5;rc,Rc,mc=phase(const,const)
# non-pure shape modification: half is displaced differently, not globally translated
mix=g.copy();mix[:,72:]=move(f,3,-9)[:,72:];rm,Rm,mm=phase(f,mix)
# noise experiments use same unit noise scaling, no clipping
noise=rng.normal(size=f.shape);noiselevels=[0,.01,.03,.08,.15,.3,.6,1.2]
noise_stats=[]
for s in noiselevels:
 rn,_,mn=phase(f,g+s*noise);noise_stats.append(dict(sigma=s,**stats(rn,mn)))
# correlation surface without normalization, scale normalize max only for display
raw=np.fft.ifft2(G*np.conj(F)).real;raw=raw/raw.max()
# small direct DFT matrix check for random shifts
maxerr=0;trials=80
for j in range(trials):
 h=int(rng.integers(3,10));w=int(rng.integers(3,10));aa=rng.normal(size=(h,w));sy=int(rng.integers(-h,h));sx=int(rng.integers(-w,w));bb=move(aa,sy,sx)
 ax=np.exp(-2j*np.pi*np.outer(np.arange(w),np.arange(w))/w);ay=np.exp(-2j*np.pi*np.outer(np.arange(h),np.arange(h))/h)
 FA=ay@aa@ax.T;GB=ay@bb@ax.T;C=GB*np.conj(FA);mag=np.abs(C);Q=np.divide(C,mag,out=np.zeros_like(C),where=mag>EPS*mag.max());dr=(ay.conj().T@Q@ax.conj()/(h*w)).real
 ar,_,_=phase(aa,bb);maxerr=max(maxerr,np.max(np.abs(dr-ar)))
 assert peak(ar)==[(sy+h//2)%h-h//2,(sx+w//2)%w-w//2]
assert maxerr<1e-11
result=dict(primary=primary,shape=list(f.shape),requested_yx=[dy,dx],align_max=float(abs(alignment-f).max()),mag_max_error=float(abs(abs(F)-abs(G)).max()),gain=stats(rg,mg),finite=stats(rf,mf),window=stats(rw,mw),repeated=stats(rp,mp),repeated_peaks=peaks,constant=stats(rc,mc),mixed=stats(rm,mm),noise=noise_stats,hand_real=rr.flatten().tolist(),hand_phase=np.angle(R1).flatten().tolist(),direct_dft_trials=trials,direct_maxerr=float(maxerr),seed=449)
(ROOT/'results.json').write_text(json.dumps(result,indent=2))
meta=[]
def fig(t,s=(7.2,4.7)):
 f,a=plt.subplots(figsize=s,dpi=110,layout='constrained');a.set_title(t,fontproperties=title);return f,a
def save(fig,n,role):
 p=ROOT/'assets'/f'{n:02}.png';fig.savefig(p);plt.close(fig)
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path=f'assets/{n:02}.png',type='原创程序计算或示意',role=role,width=w,height=h,minimum_font_px=23))
def pair(t,aa,bb,l1,l2,vmin=0,vmax=1,cmap='gray'):
 fig,axes=plt.subplots(1,2,figsize=(7.2,4.7),dpi=110,layout='constrained');fig.suptitle(t,fontproperties=title)
 for a,img,l in zip(axes,[aa,bb],[l1,l2]):
  a.imshow(img,cmap=cmap,vmin=vmin,vmax=vmax,interpolation='nearest');a.set_title(l,fontproperties=font);a.axis('off')
 return fig
def surface(a,v):
 h,w=v.shape;a.imshow(np.fft.fftshift(v),cmap='magma',origin='upper',extent=(-w//2-.5,w//2-.5,h//2-.5,-h//2-.5),vmin=0,vmax=1,interpolation='nearest');a.set(xlabel='横向位移 dx',ylabel='纵向位移 dy')
 yy,xx=peak(v);a.scatter([xx],[yy],facecolors='none',edgecolors='#52c7f0',s=120,lw=2)
f1=pair('两张照片，第二张整体平移了多少？',f,g,'参考图','待对齐图');save(f1,1,'真实月球车照片与人工周期位移的首图现象')
# source photo metadata placed in order after first
with Image.open(ROOT/'originals/photos/lunar-rover.jpg') as im:w,h=im.size
meta.append(dict(path='originals/photos/lunar-rover.jpg',type='真实NASA公有领域原照',role='真实拍摄对象和实验灰度来源',width=w,height=h,minimum_font_px=None))
# 02 actual coordinate wrap
f2,a2=fig('循环移动：出右边的像素从左边回来')
q=np.arange(18).reshape(3,6)
a2.imshow(np.vstack([q,move(q,0,2)]),cmap='Blues',vmin=0,vmax=17,aspect='equal');a2.axhline(2.5,color='white',lw=4)
for y,row in enumerate(np.vstack([q,move(q,0,2)])):
 for x,z in enumerate(row):a2.text(x,y,str(z),ha='center',va='center',color='white' if z>9 else D)
a2.set(xticks=[],yticks=[1,4],yticklabels=['原图','右移2格']);save(f2,2,'周期边界的实际小矩阵移位')
f2=pair('对齐前后的逐像素绝对差',abs(f-g),abs(f-alignment),'未对齐','逆移后');save(f2,3,'按已知位移逆移后的真实误差图')
fa,aa=fig('逐频率比较：幅度没有变化')
aF=np.log1p(abs(np.fft.fftshift(F)));aG=np.log1p(abs(np.fft.fftshift(G)))
plt.close(fa);fa=pair('两帧频谱幅度几乎完全一样',aF,aG,'参考图','平移图',0,float(aF.max()),'magma');save(fa,4,'频谱幅度相同无法直接辨移位的实算对照')
fa,aa=fig('原始单位脉冲与右移2格')
aa.stem(range(8),a.flatten(),linefmt=B,markerfmt='bo',basefmt=' ');aa.stem(range(8),b.flatten(),linefmt=O,markerfmt='o',basefmt=' ');aa.set(xlabel='样本编号 n',ylabel='幅度',xticks=range(8),ylim=(0,1.15));aa.text(1,1.07,'原序列',ha='center',color=B);aa.text(3,1.04,'移位后',ha='center',color=O);save(fa,5,'八点周期序列原始和位移单位脉冲')
fa,aa=fig('一个频格的复数乘法抵消原相位')
t=np.linspace(0,2*np.pi,180);aa.plot(np.cos(t),np.sin(t),color='#bbb')
# k=1, F=e^-i*pi/4, G=e^-i*3pi/4, R=e^-i*pi/2
for v,c,l,off in [(np.exp(-1j*np.pi/4),B,'A',(.15,.1)),(np.exp(-3j*np.pi/4),O,'B',(-.2,.1)),(-1j,P,'B·共轭A',(.1,-.05))]:
 aa.arrow(0,0,v.real*.87,v.imag*.87,width=.012,head_width=.09,color=c,length_includes_head=True);aa.text(v.real+off[0],v.imag+off[1],l,color=c,ha='center')
aa.axhline(0,color='#aaa');aa.axvline(0,color='#aaa');aa.set(xlim=(-1.3,1.3),ylim=(-1.35,1.2),aspect='equal',xlabel='实部',ylabel='虚部');save(fa,6,'在k=1具体复相位中消除共同原相位')
fa,aa=fig('频格相位按固定斜率变化')
kk=np.arange(8);aa.plot(kk,-np.pi/2*kk,'-o',color=B);aa.scatter(kk,np.angle(R1).flatten(),color=O,s=55,label='主值相位');aa.set(xticks=kk,xlabel='频格 k',ylabel='角度（弧度）');aa.legend(loc='lower left');save(fa,7,'平移对应线性相位及主值折回')
fa,aa=fig('反变换后只剩位移位置上的峰')
aa.stem(kk,rr.flatten(),linefmt=B,markerfmt='bo',basefmt=' ');aa.set(xticks=kk,xlabel='候选位移',ylabel='相关值',ylim=(-.08,1.15));aa.annotate('右移2格',(2,1),(3,1.04),arrowprops=dict(arrowstyle='->'));save(fa,8,'八点例归一化交叉频谱逆变换的实际峰')
fa,aa=fig('普通相关：图像低频造成宽峰')
surface(aa,raw);save(fa,9,'未做相位归一化的真实宽相关结果')
fa,aa=fig('相位相关：峰定位在右17、上11')
surface(aa,r);aa.annotate('(17,-11)',(17,-11),(35,-24),color='white',arrowprops=dict(arrowstyle='->',color='white'));save(fa,10,'真实照片相位相关二维峰')
fa,aa=fig('沿峰所在行比较两种相关')
iy=(dy+f.shape[0]//2)%f.shape[0];u=np.arange(-72,72);aa.plot(u,np.fft.fftshift(raw)[iy],color=B,label='普通相关 / 峰值');aa.plot(u,np.fft.fftshift(r)[iy],color=O,label='相位相关（直接）');aa.set(xlabel='横向位移 dx',ylabel='相关值');aa.legend(loc='center left');save(fa,11,'固定dy=-11的宽峰与尖峰量化剖面')
fa=pair('亮度变了，也可能保留相位信息',f,gain,'参考图','0.6倍＋0.18');save(fa,12,'人工统一亮度与增益变换真实结果')
fa=pair('真实边缘并不会循环回来',g,finite,'循环移位','黑色填补');save(fa,13,'周期移位与非周期边缘填充的实际对照')
fa,aa=fig('非循环边界：相关峰不再理想')
im=aa.imshow(np.fft.fftshift(rf),cmap='RdBu_r',vmin=-.025,vmax=.025,extent=(-72.5,71.5,47.5,-48.5),interpolation='nearest');aa.set(xlabel='横向位移 dx',ylabel='纵向位移 dy');aa.scatter([dx],[dy],facecolors='none',edgecolors='black',s=100);fa.colorbar(im,ax=aa,label='相关值（截色）');save(fa,14,'黑填补移位下实算相位相关表面')
fa,aa=fig('矩形边界与渐变窗的实际峰值')
aa.barh([1,0],[stats(rf,mf)['peak'],stats(rw,mw)['peak']],color=[O,B]);aa.set(yticks=[1,0],yticklabels=['黑填补','两帧乘汉宁窗'],xlabel='相位相关峰值',xlim=(0,1))
for j,v in zip([1,0],[stats(rf,mf)['peak'],stats(rw,mw)['peak']]):aa.text(v+.02,j,f'{v:.3f}',va='center')
save(fa,15,'非周期例加窗的实际峰值对比')
fa=pair('周期重复的图案具有多解',rep,rp,'重复图案','相关表面（未移中）',0,1,'magma')
# surface peak only 1/64, separately rescale display for visible dots
plt.close(fa);fa,axs=plt.subplots(1,2,figsize=(7.2,4.7),dpi=110,layout='constrained');fa.suptitle('重复图案：有64个等高峰',fontproperties=title)
axs[0].imshow(rep,cmap='gray',vmin=0,vmax=1);axs[0].set_title('原图',fontproperties=font)
axs[1].imshow(np.fft.fftshift(rp),cmap='magma',vmin=0,vmax=rp.max(),interpolation='nearest');axs[1].set_title('相关表面',fontproperties=font)
for a in axs:a.axis('off')
save(fa,16,'实际重复纹理产生等高多峰')
fa,aa=fig('增加噪声，峰值逐渐下降')
aa.plot(noiselevels,[z['peak'] for z in noise_stats],'-o',color=O);aa.set(xlabel='噪声幅度参数 σ',ylabel='相关峰值',ylim=(0,1.05));aa.grid(alpha=.2);aa.annotate('σ=1.2：0.06502',(1.2,noise_stats[-1]['peak']),xytext=(.6,.3),arrowprops=dict(arrowstyle='->',color=O),color=O);aa.scatter([1.2],[noise_stats[-1]['second']],color=B,s=45);aa.annotate('次大值：0.03189',(1.2,noise_stats[-1]['second']),xytext=(.58,.18),arrowprops=dict(arrowstyle='->',color=B),color=B);save(fa,17,'相同随机噪声随幅度变化的实际峰值')
fa=pair('如果左右两边移动不同，不再是单一平移',f,mix,'参考图','拼接的不同位移');save(fa,18,'人工分区运动的明确反例')
(ROOT/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print(json.dumps(result,indent=2))
