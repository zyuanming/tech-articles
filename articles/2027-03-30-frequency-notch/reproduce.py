from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
base=Path(__file__).resolve().parent;assets=base/'assets';assets.mkdir(exist_ok=True)
photo=base/'originals/photos/lunar-rover.jpg';assert hashlib.sha1(photo.read_bytes()).hexdigest()=='737074750c4df164d4d71129c966b7ceef8a0618'
W,H=256,170;N=W*H
I=.2+.6*np.asarray(Image.open(photo).convert('L').resize((W,H),Image.Resampling.LANCZOS),dtype=float)/255
Y,X=np.indices((H,W));u,v=17,9;A=.15;phase=.4
noise=A*np.cos(2*np.pi*(u*X/W+v*Y/H)+phase);J=I+noise;assert J.min()>=0 and J.max()<=1
G=np.fft.fft2(I);F=np.fft.fft2(J);Q=np.fft.fft2(noise)
p=(v,u);q=(-v%H,-u%W)
def dist_to(ky,kx):
 # toroidal bin distance, so sign-reflected masks are symmetric including wraparound
 dy=(Y-ky+H//2)%H-H//2;dx=(X-kx+W//2)%W-W//2
 return np.hypot(dy,dx)
D1=dist_to(*p);D2=dist_to(*q)
M=(D1!=0)&(D2!=0);wide=(D1>3)&(D2>3);soft=(1-np.exp(-D1**2/(2*2**2)))*(1-np.exp(-D2**2/(2*2**2)))
low=dist_to(0,0)<=12;one=D1!=0
mirror=lambda m:m[np.ix_((-np.arange(H))%H,(-np.arange(W))%W)]
for m in [M,wide,soft,low]:assert np.max(abs(m.astype(float)-mirror(m).astype(float)))<1e-15
def inv(f,mask):return np.fft.ifft2(f*mask)
out={k:inv(F,m) for k,m in [('pair',M),('wide',wide),('soft',soft),('low',low),('one',one)]}
for k in ['pair','wide','soft','low']:assert max(abs(out[k].imag.ravel()))<1e-12
# direct projection independent of FFT for the noise bins and original coefficients
def direct(a,ky,kx):return np.sum(a*np.exp(-2j*np.pi*(ky*Y/H+kx*X/W)))
dp=direct(noise,v,u);dq=direct(noise,-v,-u);assert abs(dp-Q[p])<1e-9*N and abs(dq-Q[q])<1e-9*N
assert abs(Q[p]-N*A/2*np.exp(1j*phase))<1e-9*N
power=np.abs(Q)**2;assert abs(power.sum()/N**2-np.mean(noise**2))<1e-14
# Off-bin case: same mask centers retained intentionally, not a search.
off=A*np.cos(2*np.pi*(17.35*X/W+9.2*Y/H)+phase);Joff=I+off;assert Joff.min()>=0 and Joff.max()<=1
Foff=np.fft.fft2(Joff);Qoff=np.fft.fft2(off);offout={k:inv(Foff,m).real for k,m in [('pair',M),('wide',wide),('soft',soft)]}
# counterexample: a desired real sinusoidal texture shares exactly the noise bins.
T=.10*np.cos(2*np.pi*(u*X/W+v*Y/H)-.8)
legit=.5+T;noisy_legit=legit+noise;filtered_legit=inv(np.fft.fft2(noisy_legit),M).real
def rmse(a,b):return float(np.sqrt(np.mean(abs(a-b)**2)))
metrics={k:rmse(z.real,I) for k,z in out.items()};metrics['noisy']=rmse(J,I);offmetrics={k:rmse(z,I) for k,z in offout.items()};offmetrics['noisy']=rmse(Joff,I)
# Distinguish noise residual and real-image loss via orthogonal projections.
decomp={}
for k,m in [('pair',M),('wide',wide),('soft',soft),('low',low)]:
 residual=np.fft.ifft2(Q*m).real;loss=np.fft.ifft2(G*(m-1)).real
 # mask booleans cast safely; check sum equals result error
 assert np.max(abs(out[k].real-I-residual-loss))<1e-12
 decomp[k]={'noise_rmse':rmse(residual,0),'signal_loss_rmse':rmse(loss,0)}
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);tf=FontProperties(fname=font.get_file(),size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#367b9f';green='#259887';orange='#ce6a31';gray='#dce3e6';purple='#8764a1'
meta=[]
def fg(title,sz=(7.2,4.9)):
 f,a=plt.subplots(figsize=sz,layout='constrained');a.set_title(title,fontproperties=tf,pad=12);return f,a
def save(f,num,role):
 path=assets/f'{num:02}.png';f.savefig(path,dpi=110);plt.close(f)
 with Image.open(path) as im:im.verify()
 with Image.open(path) as im:w,h=im.size
 meta.append(dict(path='assets/'+path.name,type='原创计算/教学图',role=role,width=w,height=h,minimum_font_px=23))
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def pic(a,img,vmin=0,vmax=1,cmap='gray'):
 a.imshow(img,cmap=cmap,vmin=vmin,vmax=vmax,interpolation='nearest');a.axis('off')
def single(title,img,num,role):
 f,a=fg(title);pic(a,img);save(f,num,role)
def spectrum(a,f,extent=40,scale=None):
 amp=abs(np.fft.fftshift(f))/N;im=a.imshow(np.log10(np.maximum(amp,1e-7)),extent=(-W//2-.5,W//2-.5,-H//2-.5,H//2-.5),origin='lower',cmap='magma',vmin=-5,vmax=-.8)
 a.set_xlim(-extent,extent);a.set_ylim(-extent,extent);a.set_xlabel('u（横向频格）');a.set_ylabel('v（纵向频格）');return im
def mark(a):
 a.scatter([u,-u],[v,-v],s=150,facecolor='none',edgecolor='cyan',lw=2)
f,a=plt.subplots(1,2,figsize=(7.2,3.6),layout='constrained')
for ax,z,t in [(a[0],J,'加入条纹'),(a[1],out['pair'].real,'只去除一对频格')]:pic(ax,z);ax.set_title(t,fontproperties=font)
save(f,1,'NASA月球车人工注入周期条纹与只去两格的结果')
with Image.open(photo) as im:w,h=im.size
meta.append(dict(path='originals/photos/lunar-rover.jpg',width=w,height=h,type='NASA公版Commons当前版本（未本地修改）',role='1971 Apollo 15 月球车真实照片AS15-88-11901',minimum_font_px=None))
single('缩放后的灰度实验基准',I,3,'原照灰度、Lanczos缩放至256×170，数值压至.2-.8')
f,a=fg('周期噪声恰好跨17个横向、9个纵向周期');pic(a,.5+noise);save(f,4,'单独显示已知二维正弦噪声，灰度0.5为零噪声')
f,a=fg('一条横截线上的噪声');a.plot(X[0,:],noise[0,:],c=blue,lw=2);a.set_xlim(0,80);a.set_xlabel('横坐标 x（像素）');a.set_ylabel('噪声值');save(f,5,'真实y=0截面前80像素上的17周期横向成分')
f,a=fg('单一余弦：频谱中两个亮点',(7.2,5.8));spectrum(a,Q);mark(a);save(f,6,'纯噪声二维频谱，理论±(17,9)的两点')
f,a=fg('原照片也有自己的频率成分',(7.2,5.8));spectrum(a,G);mark(a);save(f,7,'基准图频谱同一对位置标记，显示噪声频格原有真实信息')
f,a=fg('注入条纹后，一对峰值明显增强',(7.2,5.8));spectrum(a,F);mark(a);save(f,8,'实际人工污染照片频谱与已知噪声频格')
f,a=fg('频域掩码：只清除一对频格',(7.2,5.8))
shift=np.fft.fftshift(M);a.imshow(shift,cmap='gray',origin='lower',extent=(-W//2-.5,W//2-.5,-H//2-.5,H//2-.5),vmin=0,vmax=1,interpolation='nearest');a.set_xlim(-25,25);a.set_ylim(-23,23);mark(a);a.set_xlabel('u');a.set_ylabel('v');save(f,9,'实际共轭配对硬陷波掩码，白保留黑清除')
f,a=fg('只删一边：反变换出现虚部');im=a.imshow(out['one'].imag,cmap='coolwarm',vmin=-.085,vmax=.085);a.axis('off');f.colorbar(im,ax=a,shrink=.78);save(f,10,'非对称单侧删除导致逆变换实际虚部，色条为有符号强度')
single('成对删除后的真实实验结果',out['pair'].real,11,'噪声频格成对清除后重建的整张灰图')
f,a=plt.subplots(1,2,figsize=(7.2,4.2),layout='constrained')
for ax,z,t in [(a[0],out['pair'].real-I,'仅删两格'),(a[1],out['wide'].real-I,'半径3硬掩码')]:
 im=ax.imshow(z,cmap='coolwarm',vmin=-.065,vmax=.065);ax.axis('off');ax.set_title(t,fontproperties=font)
f.colorbar(im,ax=a,orientation='horizontal',shrink=.75,label='输出减基准');save(f,12,'两种掩码实际有符号重建误差场，统一色阶')
f,a=plt.subplots(1,2,figsize=(7.2,4.1),layout='constrained')
for ax,z,t in [(a[0],out['pair'].real,'双点陷波'),(a[1],out['low'].real,'低通半径12')]:pic(ax,z[65:125,90:175]);ax.set_title(t,fontproperties=font)
save(f,13,'同一月球车局部，窄陷波和低通结果的真实细节对比')
f,a=fg('已知基准时，能直接衡量误差');keys=['noisy','pair','wide','soft','low'];vals=[metrics[k] for k in keys];a.bar(range(5),vals,color=[orange,green,blue,purple,gray]);a.set_xticks(range(5),['带噪','双点','宽硬','软陷波','低通'],fontproperties=font);a.set_ylabel('RMSE');a.set_ylim(0,max(vals)*1.25)
for i,z in enumerate(vals):text(a,i,z+.003,f'{z:.4f}',ha='center')
save(f,14,'真实整数频格实验五种恢复方式RMSE')
f,a=fg('非整数频率：峰值向相邻频格扩散',(7.2,5.8));spectrum(a,Qoff);mark(a);save(f,15,'仅非整数频率噪声的频谱；圈为原整数频格')
f,a=plt.subplots(1,2,figsize=(7.2,3.8),layout='constrained')
for ax,z,t in [(a[0],offout['pair'],'只删除两格'),(a[1],offout['wide'],'扩大到半径3')]:pic(ax,z);ax.set_title(t,fontproperties=font)
save(f,16,'偏离整数频格的人工噪声，窄与宽陷波真实图片对比')
f,a=fg('软、硬陷波的频域权重截线');r=np.arange(-8,9);a.plot(r,wide[v,u+r].astype(float),'-o',label='半径3硬掩码',color=orange);a.plot(r,soft[v,u+r],'-o',label='高斯形软陷波',color=green);a.set_xlabel('相对峰中心u的偏移（频格）');a.set_ylabel('保留权重');a.legend(prop=font);save(f,17,'实际硬半径3与软sigma2掩码穿峰截线')
f,a=plt.subplots(1,3,figsize=(7.2,3.4),layout='constrained')
for ax,z,t in [(a[0],legit,'原有条纹'),(a[1],noisy_legit,'再加同频干扰'),(a[2],filtered_legit,'陷波后')]:pic(ax,z);ax.set_title(t,fontproperties=FontProperties(fname=font.get_file(),size=16))
save(f,18,'反例：真实希望保留的同频结构也被双点陷波清除')
res={'numpy':np.__version__,'shape':[H,W],'noise':{'u':u,'v':v,'amplitude':A,'phase':phase,'min':float(noise.min()),'max':float(noise.max()),'rmse':metrics['noisy'],'peak':[[float(Q[p].real),float(Q[p].imag)],[float(Q[q].real),float(Q[q].imag)]],'direct':[[float(dp.real),float(dp.imag)],[float(dq.real),float(dq.imag)]],'energy_total':float(power.sum()),'outside_pair_fraction':float((power.sum()-power[p]-power[q])/power.sum())},'image_range':[float(I.min()),float(I.max())],'noisy_range':[float(J.min()),float(J.max())],'original_coeff':[[float(G[p].real),float(G[p].imag)],[float(G[q].real),float(G[q].imag)]],'rmse':metrics,'decomposition':decomp,'max_imag':{k:float(np.max(abs(z.imag))) for k,z in out.items()},'mask_removed_bins':{'pair':int((~M).sum()),'wide':int((~wide).sum()),'low':int((~low).sum())},'off_grid':{'u':17.35,'v':9.2,'rmse':offmetrics,'noise_fraction_at_pair':float((abs(Qoff[p])**2+abs(Qoff[q])**2)/(abs(Qoff)**2).sum())},'legit_rmse_after_filter':rmse(filtered_legit,legit),'legit_range_after_filter':[float(filtered_legit.min()),float(filtered_legit.max())]}
(base/'results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print(res)
