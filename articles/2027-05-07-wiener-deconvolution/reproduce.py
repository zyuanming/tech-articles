"""Original image restoration teaching experiment, known PSF; no AI inference."""
from pathlib import Path
import hashlib,json,os
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
SRC=HERE/'../2027-04-03-histogram-equalization/originals/photos/canyon-trail.jpg'
assert hashlib.sha1(SRC.read_bytes()).hexdigest()=='715af180dffeca5a9bff1b53e7acf0364c3c8468'
x=np.asarray(Image.open(SRC).convert('L'),float)[88:344,34:290]/255
def psf(shape,kernel):
    # kernel center at floor(size/2); place lag modulo image dimensions.
    h=np.zeros(shape)
    a,b=kernel.shape
    if a>shape[0] or b>shape[1]:raise ValueError('kernel larger than image')
    for j in range(a):
        for i in range(b):
            h[(j-a//2)%shape[0],(i-b//2)%shape[1]]+=kernel[j,i]
    return h
def spatial(x,k):
    out=np.zeros_like(x,float);a,b=k.shape
    for j in range(a):
        for i in range(b):
            out+=k[j,i]*np.roll(x,(j-a//2,i-b//2),axis=(0,1))
    return out
def restore(y,h,K):
    if not np.isfinite(K) or K<=0:raise ValueError('positive finite regularizer')
    return np.fft.ifft2(np.conj(h)*np.fft.fft2(y)/(np.abs(h)**2+K)).real
def inverse(y,h):
    z=np.zeros_like(h)
    np.divide(np.fft.fft2(y),h,out=z,where=np.abs(h)>1e-12)
    return np.fft.ifft2(z).real
def rmse(a,b):return float(np.sqrt(np.mean((a-b)**2)))
def psnr(a,b):
    e=rmse(a,b)
    return float("inf") if e==0 else float(-20*np.log10(e))
def metrics(a):return {'rmse':rmse(a,x),'psnr':psnr(a,x),'min':float(a.min()),'max':float(a.max())}
k=np.ones((1,9))/9;h=psf(x.shape,k);H=np.fft.fft2(h)
blur=spatial(x,k);fft_blur=np.fft.ifft2(np.fft.fft2(x)*H).real
err=float(np.max(np.abs(fft_blur-blur)));assert err<1e-12
rng=np.random.default_rng(918);noise=rng.normal(0,.012,x.shape);y=blur+noise
inv=inverse(y,H);cleaninv=inverse(blur,H)
K=.03;w=restore(y,H,K)
ks=np.array([1e-7,1e-6,1e-5,1e-4,.0003,.001,.003,.01,.03,.1,.3])
ws=[restore(y,H,float(t)) for t in ks];sweep=[{'K':float(t),**metrics(a)} for t,a in zip(ks,ws)]
wrong=restore(y,np.fft.fft2(psf(x.shape,np.ones((1,7))/7)),K)
shifted=restore(y,np.fft.fft2(np.roll(h,1,axis=1)),K)
# stronger noise draws separately from same seeded generator
noise2=rng.normal(0,.04,x.shape);y2=blur+noise2;w2=restore(y2,H,.003);w2b=restore(y2,H,.03)
# explicit zero padding (nonperiodic model) and restoration using intentionally wrong periodic boundary
zp=np.pad(x,((0,0),(4,4)),mode='constant')
zblur=sum(zp[:,i:i+x.shape[1]]/9 for i in range(9))
zy=zblur+noise;zw=restore(zy,H,K)
# Separate small oracle: construct full linear operator by lag directly, solve normal equations.
rng2=np.random.default_rng(197);ne=0.;de=0.;cases=0
for hh,ww in [(3,4),(4,4),(5,7)]:
 for _ in range(20):
    kk=rng2.uniform(-.2,1,(3,3));kk/=kk.sum();obs=rng2.normal(size=(hh,ww));r=float(rng2.uniform(.001,.1))
    A=np.zeros((hh*ww,hh*ww))
    for j in range(hh):
        for i in range(ww):
            for a in range(3):
                for b in range(3):
                    A[j*ww+i,((j-(a-1))%hh)*ww+(i-(b-1))%ww]+=kk[a,b]
    target=np.linalg.solve(A.T@A+r*np.eye(hh*ww),A.T@obs.ravel()).reshape(hh,ww)
    fft=restore(obs,np.fft.fft2(psf((hh,ww),kk)),r)
    ne=max(ne,float(np.max(abs(target-fft))))
    # independent direct DFT: matrix products, not FFT
    Ey=np.exp(-2j*np.pi*np.outer(np.arange(hh),np.arange(hh))/hh)
    Ex=np.exp(-2j*np.pi*np.outer(np.arange(ww),np.arange(ww))/ww)
    hd=Ey@psf((hh,ww),kk)@Ex.T;yd=Ey@obs@Ex.T
    est=(Ey.conj().T@(hd.conj()*yd/(abs(hd)**2+r))@Ex.conj()).real/(hh*ww)
    de=max(de,float(np.max(abs(est-fft))));cases+=1
assert ne<1e-10 and de<1e-10
small=np.array([1.,0,0,0]);smallh=np.array([.5,.25,0,.25]);smally=np.fft.ifft(np.fft.fft(small)*np.fft.fft(smallh)).real
assert np.allclose(smally,[.5,.25,0,.25])
alt=np.array([1.,-1.,1.,-1.]);assert np.allclose(np.fft.ifft(np.fft.fft(alt)*np.fft.fft(smallh)),0)
valid_a=np.full((1,4),.5);valid_b=(.5+.2*alt)[None,:]
valid_k=np.array([[.25,.5,.25]])
assert np.allclose(spatial(valid_a,valid_k),spatial(valid_b,valid_k),atol=1e-15,rtol=0)
assert np.allclose(spatial(valid_b,valid_k),.5,atol=1e-15,rtol=0)
assert np.array_equal(restore(np.ones((3,4)),np.zeros((3,4),complex),.03),np.zeros((3,4)))
assert psnr(valid_a,valid_a)==float("inf")
for invalid in [0.,-.1,float('nan'),float('inf'),-float('inf')]:
    try:restore(valid_a,np.ones_like(valid_a),invalid)
    except ValueError:pass
    else:raise AssertionError('invalid K accepted')
# real-photo restoration metrics computed before display clipping
res={'image_shape':list(x.shape),'crop_xywh':[34,88,256,256],'noise_seed':918,'noise_sigma':.012,'noise_actual_std':float(noise.std()),'K':K,'metrics':{n:metrics(a) for n,a in [('blur',blur),('noisy',y),('inverse',inv),('clean_inverse',cleaninv),('wiener',w),('wrong_psf',wrong),('shifted_psf',shifted),('strong_noise',y2),('strong_K003',w2),('strong_K03',w2b),('zero_boundary_restored',zw)]},'sweep':sweep,'oracle':{'spatial_fft_max_error':err,'normal_equations_cases':cases,'normal_equations_max_error':ne,'direct_dft_max_error':de,'bounded_signals_same_observation':True,'zero_transfer_restores_zero':True,'invalid_K_rejections':5,'identical_image_psnr_infinite':True},'H_min':float(abs(H).min()),'zero_boundary_edge_rmse':rmse(zw[:,np.r_[0:8,248:256]],x[:,np.r_[0:8,248:256]])}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
FONT=os.getenv('WIENER_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
META=[];blue='#3478a8';orange='#ca603d';green='#42836f';gray='#78889b'
def fig(r=1,c=1,h=4.6):return plt.subplots(r,c,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
    f.tight_layout(pad=.7);p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
    with Image.open(p) as im:META.append({'path':f'assets/{i:02}.png','role':role,'type':'基于公版照片的实际实验或原创数值图','width':im.width,'height':im.height,'minimum_font_px':33})
def img(a,z,t):
    a.imshow(np.clip(z,0,1),cmap='gray',vmin=0,vmax=1,interpolation='nearest');a.axis('off');a.set_title(t)
def stem(a,z,t=None):
    a.stem(np.arange(len(z)),z,linefmt=blue,markerfmt='o',basefmt=' ');a.set_xticks(np.arange(len(z)));a.grid(alpha=.2)
    a.set_xlabel('频点 k' if t and '频谱' in t else '像素索引 i');a.set_ylabel('幅度' if t and '频谱' in t else '数值')
    if t:a.set_title(t)
f,ax=fig(2,2,6.5)
for a,z,t in zip(ax.flat,[x,y,inv,w],['原照灰度裁片','人工模糊 + 噪声','直接逆滤波','Wiener：K=0.03']):img(a,z,t)
save(f,1,'公版照片人工模糊加噪与两种实际恢复')
f,ax=fig(2,1,6.1)
stem(ax[0,0],np.array([0,0,1,0,0]),'单个亮点');stem(ax[1,0],[0,.25,.5,.25,0],'模糊后：点扩散函数')
save(f,2,'单点被三点核扩散')
f,ax=fig(2,1,6.3)
stem(ax[0,0],small,'原始长度4');stem(ax[1,0],smally,'周期卷积结果')
save(f,3,'贯穿四格卷积手算的跨界贡献')
f,ax=fig(2,1,6.2)
stem(ax[0,0],abs(np.fft.fft(small)),'原信号频谱幅度');stem(ax[1,0],abs(np.fft.fft(smally)),'模糊后频谱幅度')
save(f,4,'四格手算DFT分量乘以模糊响应')
f,ax=fig(2,1,6.2)
stem(ax[0,0],small,'信号 A');stem(ax[1,0],small+.2*alt,'信号 B：添加交替项')
save(f,5,'两种不同原信号产生同一模糊观测')
f,ax=fig();a=ax[0,0];freq=np.linspace(0,.5,2001)
hf=np.abs(sum(np.exp(-2j*np.pi*freq*j) for j in range(-4,5))/9)
a.plot(freq,hf,c=blue);a.set(xlabel='空间频率（周期/像素）',ylabel='|H(f)|',title='九点水平平均的频率响应');a.grid(alpha=.2)
save(f,6,'九点PSF响应的多个零点')
f,ax=fig();a=ax[0,0];hh=np.geomspace(.001,1,500);a.loglog(hh,1/hh,c=orange);a.scatter([.02],[50],c=blue,s=60);a.annotate('0.02 → 50倍',(.02,50),xytext=(7,8),textcoords='offset points');a.set(xlabel='模糊响应幅度 |H|',ylabel='逆滤波增益',title='被模糊压低的频率，噪声也被放大');a.grid(alpha=.2)
save(f,7,'逆滤波随模糊响应趋零而爆炸')
f,ax=fig();a=ax[0,0]

for i,(p,q,col,t) in enumerate([(.02,.01,blue,'真实残余0.02'),(.03,.01,orange,'含噪观测0.03')]):
 a.scatter([p],[i+1],c=col,s=100);a.barh(i+1,p,color=col,height=.35);a.text(p+.004,i+1,t,va='center')
a.set(xlim=(0,.085),ylim=(.5,2.5),yticks=[],xlabel='该频点的实数值',title='H=0.02，原分量1，噪声0.01')
save(f,8,'微小观测噪声的手算例')
f,ax=fig();a=ax[0,0];a.plot(hh,1/hh,label='直接逆',c=orange);a.plot(hh,hh/(hh**2+.01),label='K=0.01',c=blue);a.set(xscale='log',yscale='log',xlabel='|H|',ylabel='增益幅度',title='Wiener抑制极小响应的频点');a.legend();a.grid(alpha=.2)
save(f,9,'正则化增益与逆滤波增益的实际曲线')
f,ax=fig(h=5.8);a=ax[0,0];z=np.linspace(0,.25,400);data=(.02*z-.03)**2;pen=.01*z*z
a.plot(z,data,label='观测残差平方',c=blue);a.plot(z,pen,label='惩罚',c=orange);a.plot(z,data+pen,label='总目标',c=green);a.scatter([.0006/.0104],[(.02*(.0006/.0104)-.03)**2+.01*(.0006/.0104)**2],c=green,s=55);a.annotate('最小点 0.05769',(.0006/.0104,.0008653846),xytext=(.105,.00039),textcoords='data',fontsize=16,arrowprops={'arrowstyle':'->','color':green});a.set(xlabel='候选原分量 z（局部放大）',ylabel='目标值',title='同一频点的正则最小二乘',ylim=(0,.00145));a.legend(loc='upper center',bbox_to_anchor=(.5,-.27),ncol=1,fontsize=15);a.grid(alpha=.2)
save(f,10,'实数频点目标函数显示折中')
f,ax=fig();a=ax[0,0]
for t,c in zip([.0001,.003,.03],[orange,green,blue]):a.plot(hh,hh**2/(hh**2+t),label=f'K={t:g}',c=c)
a.set(xscale='log',xlabel='|H|',ylabel='真实分量保留比例',title='正则化降低噪声，也让细节衰减');a.legend();a.grid(alpha=.2)
save(f,11,'不同正则项导致真实频率分量保留比例')
f,ax=fig(2,1,5.6)
for a,zz,t in zip(ax.flat,[np.arange(-4,5),np.r_[0:5,252:256]],['PSF原有滞后坐标','放入256列FFT数组的索引']):
 a.scatter(zz,np.ones(9)/9,c=blue,s=55);a.set(title=t,ylim=(0,.16),ylabel='权重');a.grid(alpha=.2)
 if a is ax[1,0]:
    a.annotate('0…4',(2,1/9),xytext=(8,8),textcoords='offset points',fontsize=16);a.annotate('252…255',(253,1/9),xytext=(-55,8),textcoords='offset points',fontsize=16)
save(f,12,'核中心移至FFT原点并按周期安放')
f,ax=fig(2,1,6.3)
for a,z,t in zip(ax.flat,[np.fft.fftshift(abs(H)),np.fft.fftshift(abs(H)/(abs(H)**2+K))],['|H|：暗条接近零','|W|：近零处不再强行放大']):
 im0=a.imshow(z,cmap='viridis',aspect='auto',extent=(-128.5,127.5,127.5,-128.5),vmin=0);a.set_title(t);a.set(xlabel='水平频点 k（中心化）',ylabel='竖直频点');f.colorbar(im0,ax=a,pad=.02)
save(f,13,'照片尺寸下二维传递函数及Wiener增益')
f,ax=fig(2,2,6.4)
for a,z,t in zip(ax.flat,[x,y,inv,w],['原裁片局部','模糊加噪局部','直接逆局部','Wiener局部']):img(a,z[90:166,90:166],t)
save(f,14,'实际同一岩石局部恢复对比')
f,ax=fig(2,1,8.0)
for a,z1,z2,t in [(ax[0,0],y,w,'恢复后与真实灰度对照'),(ax[1,0],inv,w,'直接逆滤波的实际幅度')]:
 for zz,n,c in [(x,'原照',gray),(z1,'模糊加噪' if a is ax[0,0] else '直接逆',orange),(z2,'Wiener',blue)]:a.plot(np.arange(90,166),zz[128,90:166],label=n,c=c)
 a.set(title=t,xlabel='列（行128）',ylabel='灰度');a.legend(loc='upper center',bbox_to_anchor=(.5,-.31),ncol=3,fontsize=14);a.grid(alpha=.2)
save(f,15,'实测恢复与原照同一行灰度，未经裁剪')
f,ax=fig();a=ax[0,0];a.semilogx(ks,[r['rmse'] for r in sweep],marker='o',c=blue);a.axhline(rmse(y,x),ls='--',c=gray,label='模糊加噪');a.set(xlabel='K',ylabel='全图RMSE',title='同一带噪输入的参数扫描');a.legend();a.grid(alpha=.2)
save(f,16,'十一种K的实际误差扫描')
f,ax=fig(2,2,6.2)
for a,z,t in zip(ax.flat,[x,ws[1],w,ws[-1]],['原照','K=0.000001','K=0.03','K=0.3']):img(a,z[90:166,90:166],t)
save(f,17,'不同正则强度实际视觉差别')
f,ax=fig(2,2,6.2)
for a,z,t in zip(ax.flat,[x,w,wrong,shifted],['原照','已知正确核','误用7点核','核偏移1像素']):img(a,z[90:166,90:166],t)
save(f,18,'真实数值反例：错误核长度或中心')
f,ax=fig(2,2,6.2)
for a,z,t in zip(ax.flat,[y2,w2,w2b,zw],['较强噪声输入','K=0.003','K=0.03','错用周期边界']):img(a,z,t)
save(f,19,'强噪声与边界错误的实际恢复')
f,ax=fig();a=ax[0,0];a.axis('off')
for yy,t in [(.90,'独立数值核验'),(.66,f'直接空间卷积 / FFT：{err:.2e}'),(.41,f'60组正规方程 / FFT：{ne:.2e}'),(.16,f'60组直接DFT / FFT：{de:.2e}')]:a.text(.5,yy,t,ha='center',fontsize=18)
save(f,20,'直接卷积、正规方程和直接DFT oracle')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
