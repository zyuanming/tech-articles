"""Mathematical phase-vocoder experiments; only numerical arrays, JSON and static figures.
No audio files, recordings or music are created or used.
"""
from pathlib import Path
import math, json, os
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
fs=8000;N=512;Ha=128;Hs=192;L=8192;M=12288
def window(n):return .5-.5*np.cos(2*np.pi*np.arange(n)/n)
def wrap(x):return (x+np.pi)%(2*np.pi)-np.pi
def analysis(x,n,h):
    x=np.asarray(x)
    if (not isinstance(n,int) or not isinstance(h,int) or n<4 or n%2 or not 1<=h<n or x.ndim!=1 or not len(x) or not np.isrealobj(x) or not np.isfinite(x).all()):raise ValueError('model expects finite real 1D input, even N and overlapping integer hop')
    frames=(len(x)-1+h-1)//h+1
    padded=np.zeros((frames-1)*h+n)
    padded[n//2:n//2+len(x)]=x
    w=window(n)
    return np.array([np.fft.rfft(padded[t*h:t*h+n]*w) for t in range(frames)])
def synthesis(A,n,h,length):
    if not isinstance(h,int) or not 1<=h<n or not isinstance(length,int) or length<1:raise ValueError('invalid hop or target length')
    w=window(n);out=np.zeros((len(A)-1)*h+n);den=np.zeros_like(out)
    for i,row in enumerate(A):
        start=i*h;out[start:start+n]+=np.fft.irfft(row,n=n)*w;den[start:start+n]+=w*w
    sl=slice(n//2,n//2+length)
    if n//2+length>len(out) or np.min(den[sl])<1e-12:raise ValueError('uncovered output')
    return out[sl]/den[sl],den[sl]
def phase_vocoder(A,n,ha,hs):
    phase=np.angle(A);mag=np.abs(A);omega=2*np.pi*np.arange(n//2+1)/n
    inst=omega+wrap(phase[1:]-phase[:-1]-ha*omega)/ha
    theta=np.empty_like(phase);theta[0]=phase[0]
    for j in range(1,len(A)):theta[j]=theta[j-1]+hs*inst[j-1]
    B=mag*np.exp(1j*theta)
    # enforce DC and Nyquist real by projection (not general phase tracking for these special bins)
    B[:,0]=B[:,0].real;B[:,-1]=B[:,-1].real
    return B,inst,theta
def stretch(x,n=N,ha=Ha,hs=Hs):
    A=analysis(x,n,ha)
    if not isinstance(hs,int) or not 1<=hs<n:raise ValueError('invalid synthesis hop')
    B,inst,theta=phase_vocoder(A,n,ha,hs)
    m=(len(x)*hs+ha//2)//ha
    if m<1:raise ValueError('target length rounds to zero')
    y,den=synthesis(B,n,hs,m)
    return y,A,B,inst,theta,den
def simple(x,m,r):
    # resized array at same output sample rate, linearly interpolated, endpoint held
    return np.interp(np.arange(m)/r,np.arange(len(x)),x)
def crossfreq(x,start,stop):
    z=x[start:stop];j=np.flatnonzero((z[:-1]<=0)&(z[1:]>0))
    crossings=j-z[j]/(z[j+1]-z[j]);return float(fs*(len(crossings)-1)/(crossings[-1]-crossings[0]))
def fftpeak(x,start,stop,lo,hi):
    z=x[start:stop];nf=65536;m=np.abs(np.fft.rfft(z*window(len(z)),nf));f=np.arange(len(m))*fs/nf
    k=int(np.argmax(np.where((f>=lo)&(f<=hi),m,-1)))
    l,c,r=np.log(np.maximum(m[k-1:k+2],1e-300));p=.5*(l-r)/(l-2*c+r)
    return float((k+p)*fs/nf),f,m
t=np.arange(L)/fs;x=np.sin(2*np.pi*440*t)
y,A,B,inst,theta,den=stretch(x)
assert len(y)==M
s=simple(x,M,Hs/Ha)
bad,_=synthesis(A,N,Hs,M)
identity,d0=synthesis(A,N,Ha,L)
y1,_,_,_,_,_=stretch(x,N,Ha,Ha)
freq=[]
for v,expected in [(x,440),(s,440/1.5),(y,440),(bad,440)]:
    st=len(v)//4;en=3*len(v)//4
    peak,_,_=fftpeak(v,st,en,expected-100,expected+100)
    freq.append({'zero_cross_hz':crossfreq(v,st,en),'fft_peak_hz':peak})
# Two mathematical frequencies, no music.
x2=.62*np.sin(2*np.pi*440*t)+.38*np.sin(2*np.pi*1030*t+.7)
y2,A2,B2,inst2,theta2,den2=stretch(x2);s2=simple(x2,M,1.5)
dual=[]
for v,ex in [(x2,[440,1030]),(s2,[440/1.5,1030/1.5]),(y2,[440,1030])]:
    st=len(v)//4;en=3*len(v)//4
    dual.append([fftpeak(v,st,en,f-60,f+60)[0] for f in ex])
# isolated impulse, starts centered at sample 4000, ideal stretched location 6000
pulse=np.zeros(L);pulse[4000]=1
py,PA,PB,pinst,ptheta,pden=stretch(pulse)
def support_energy(a):
    p=np.abs(a)**2;peak=int(np.argmax(p));cs=np.cumsum(p)/np.sum(p)
    l=int(np.searchsorted(cs,.05));r=int(np.searchsorted(cs,.95))
    return {'peak_sample':peak,'peak_abs':float(np.max(np.abs(a))),'energy':float(p.sum()),'q05_sample':l,'q95_sample':r,'q90_width_samples':r-l}
pulse_stats={'input':support_energy(pulse),'pv':support_energy(py),'scaled_input_index':6000}
# phase oracle: independent DFT of complex exponential, selected bin (no real conjugate image).
rng=np.random.default_rng(113);perr=0;count=0
for _ in range(240):
    n=int(rng.choice([16,32,64]));h=int(rng.integers(1,n//2+1));k=int(rng.integers(1,n//2))
    lim=min(.92*np.pi/h,1.5*np.pi/n);d=float(rng.uniform(-lim,lim))
    om=2*np.pi*k/n+d;phase0=float(rng.uniform(-np.pi,np.pi))
    idx=np.arange(n);weights=window(n)*np.exp(-2j*np.pi*k*idx/n)
    z0=np.sum(np.exp(1j*(om*idx+phase0))*weights)
    z1=np.sum(np.exp(1j*(om*(idx+h)+phase0))*weights)
    if min(abs(z0),abs(z1))<1e-8:continue
    # independent unwrap nearest expected using candidate phase advance via complex ratio
    arg=math.atan2((z1*z0.conjugate()).imag,(z1*z0.conjugate()).real)
    expected=2*np.pi*k*h/n
    candidate=arg+2*np.pi*round((expected-arg)/(2*np.pi))
    om2=(expected+float(wrap(np.angle(z1)-np.angle(z0)-expected)))/h
    assert abs(om2-om)<1e-12 and abs(candidate/h-om2)<1e-12;perr=max(perr,abs(om2-om));count+=1
# Identity reconstruction with arbitrary lengths including boundaries.
rng=np.random.default_rng(114);ierr=0.;pts=0;icases=0;pv_id_error=0.
for n in (32,64,128):
    for ha in (n//4,n//2):
        for length in (1,2,n//2-1,n//2,n//2+1,n,2*n+7):
            z=rng.normal(size=length);a=analysis(z,n,ha);r,dd=synthesis(a,n,ha,length)
            zz,*_=stretch(z,n,ha,ha);ierr=max(ierr,float(np.max(np.abs(z-r))));pv_id_error=max(pv_id_error,float(np.max(np.abs(z-zz))));pts+=length;icases+=1
assert ierr<1e-12 and pv_id_error<1e-10
invalid=0
for zz,nn,hh,sh in [(np.array([1.,np.nan]),32,8,8),(np.array([1j]),32,8,8),(np.ones((2,2)),32,8,8),(np.ones(3),31,8,8),(np.ones(3),32,0,8),(np.ones(3),32,8,32),(np.ones(1),32,8,1),(np.ones(3),32,8,0)]:
    try:stretch(zz,nn,hh,sh)
    except ValueError:invalid+=1
assert invalid==8
fbin=28;nominal=fbin*fs/N
estimate=inst[:,fbin]*fs/(2*np.pi)
res={'fs':fs,'N':N,'Ha':Ha,'Hs':Hs,'input_samples':L,'output_samples':M,'frames':len(A),'frequencies':freq,'dual_hz':dual,'bin28_nominal_hz':nominal,'bin28_estimate_interior_mean_hz':float(estimate[4:-4].mean()),'bin28_estimate_interior_max_error_hz':float(np.max(np.abs(estimate[4:-4]-440))),'identity_max_error':float(np.max(np.abs(x-identity))),'pv_identity_max_error':float(np.max(np.abs(x-y1))),'den_Ha':[float(d0.min()),float(d0.max())],'den_Hs':[float(den.min()),float(den.max())],'pulse':pulse_stats,'oracle':{'phase_cases':count,'phase_max_rad_per_sample_error':perr,'identity_cases':icases,'identity_samples':pts,'identity_max_abs_error':ierr,'pv_identity_max_abs_error':pv_id_error,'invalid_rejected':invalid}}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
# static teaching diagrams
FONT=os.getenv('PV_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
META=[]
def fig(rows=1,cols=1,h=4.7):return plt.subplots(rows,cols,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
    f.tight_layout(pad=.7);p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
    im=Image.open(p);META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创数学数值与静态示意','width':im.width,'height':im.height,'minimum_font_px':33})
blue='#3075a6';orange='#c65a30';green='#348267';gray='#778597'
def line(a,x,y,**kw):a.plot(x,y,**kw);a.grid(alpha=.2)
f,ax=fig(3,1,7.4)
for a,v,n,c in zip(ax.flat,[x,s,y],['原始440 Hz，1.024秒','线性重采样，1.536秒','相位声码器，1.536秒'],[blue,gray,orange]):
    j=int(.35*fs);q=np.arange(j,j+120);line(a,(q-j)*1000/fs,v[q],c=c,lw=2);a.set(title=n,ylim=(-1.25,1.25),yticks=[-1,0,1])
ax[-1,0].set_xlabel('局部时间（毫秒）');save(f,1,'同一数学正弦的时长改变和局部周期对照')
f,ax=fig(h=3.5);a=ax[0,0];bars=a.barh(['原始','重采样','相位声码器'],[L/fs,M/fs,M/fs],color=[blue,gray,orange]);a.bar_label(bars,fmt='%.3f',padding=4,fontsize=16);a.set(xlabel='时长（秒）',title='采样率保持8000点/秒');a.invert_yaxis();a.set_xlim(0,1.92)
save(f,2,'采样率相同而采样点数和总时长增加')
f,ax=fig(h=5.7);a=ax[0,0];j=np.arange(160);line(a,j/fs*1000,np.sin(2*np.pi*440*j/fs),c=blue,label='原始');line(a,j/fs*1000,np.sin(2*np.pi*440*j/fs/1.5),c=gray,label='理想时间坐标拉伸');a.set(xlabel='时间（毫秒）',ylabel='数值幅度',title='直接将时间轴拉长也会拉长周期');a.legend(ncol=1,loc='upper center',bbox_to_anchor=(.5,-.28))
save(f,3,'数学时间缩放导致周期同比增加')
f,ax=fig(h=5.7);a=ax[0,0]
for i,c in enumerate([blue,orange,green]):line(a,np.arange(N)+i*Ha,window(N),label=f'帧{i}',c=c,lw=2)
a.set(xlabel='延拓后的样本下标',ylabel='Hann权重',title='分析：N=512，Ha=128');a.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.28))
save(f,4,'相邻分析窗相互重叠并移动128点')
f,ax=fig(h=4.8);a=ax[0,0];a.set_aspect('equal');q=np.linspace(0,2*np.pi,361);a.plot(np.cos(q),np.sin(q),c=gray)
for th,c,lab in [(0,blue,'首帧'),(1.7*np.pi,orange,'下一帧')]:
    a.arrow(0,0,np.cos(th)*.91,np.sin(th)*.91,width=.025,color=c,length_includes_head=True,label=lab)
a.axhline(0,c=gray,lw=.7);a.axvline(0,c=gray,lw=.7);a.set(xlim=(-1.25,1.25),ylim=(-1.25,1.25),xlabel='实部',ylabel='虚部',title='复系数相位：1.7π与−0.3π同方向');a.legend(loc='upper left')
save(f,5,'相位模2π的复平面几何意义')
f,ax=fig(h=4.4);a=ax[0,0];p=np.linspace(-3,3,1501);v=wrap(p*np.pi)/np.pi;v[np.r_[False,np.diff(v)<-1]]=np.nan;line(a,p,v,c=blue,lw=2);a.axhline(1,c=gray,ls='--');a.axhline(-1,c=gray,ls='--');a.set(xlabel='原角度 / π',ylabel='主值 / π',title='wrap：折回到[-π,π)')
save(f,6,'主值包装的折线与歧义')
f,ax=fig(h=4.5);a=ax[0,0];labels=['名义推进','实际推进','名义残差'];v=[1.5,1.7,.2];b=a.bar(labels,v,color=[blue,orange,green]);a.bar_label(b,fmt='%.1fπ',padding=3,fontsize=16);a.set(ylabel='角度 / π',ylim=(0,2.1),title='N=16，Ha=4，k=3的手算')
save(f,7,'单bin预期推进、真实推进与剩余相位')
f,ax=fig(h=4.3);a=ax[0,0];d=np.linspace(-1.8,1.8,1201);v=wrap(d*np.pi)/np.pi;v[np.r_[False,np.diff(v)<-1]]=np.nan;line(a,d,v,c=blue);a.axvspan(-1,1,color=green,alpha=.12);a.set(xlabel='真实残差 / π',ylabel='可观测残差 / π',title='只有主值区间内可无歧义恢复')
save(f,8,'相位差频率歧义与可恢复范围')
f,ax=fig(h=4.3);a=ax[0,0];j=np.arange(4,len(estimate)-4);line(a,j*Ha/fs,estimate[j],c=orange,label='相位推算');a.axhline(440,c=blue,ls='--',label='真实440 Hz');a.axhline(nominal,c=gray,ls=':',label='bin中心437.5');a.set(xlabel='间隔起始帧中心（秒）',ylabel='频率（Hz）',ylim=(436.5,441),title='实际第28个bin的局部频率估计');a.legend(loc='center right')
save(f,9,'真实440Hz非bin中心的相位差频率估计')
f,ax=fig(h=4.5);a=ax[0,0];m=np.arange(5);line(a,m*4,m*1.7,marker='o',c=blue,label='分析：4点一帧');line(a,m*6,m*2.55,marker='o',c=orange,label='合成：6点一帧');a.set(xlabel='样本时间下标（手算例）',ylabel='累计相位 / π',title='合成Hop改变，但相位斜率保持');a.legend()
save(f,10,'固定频率的相位随样本时间而非帧序号推进')
f,ax=fig(2,1,5.8)
j=np.arange(2800,3040)
for a,v,n,c in zip(ax.flat,[bad,y],['仅移动原始帧，不修相位','修正相位再叠加'],[gray,orange]):
 line(a,(j-j[0])/fs*1000,v[j],c=c,lw=2);a.set(title=n,ylim=(-1.3,1.3),ylabel='幅度')
ax[-1,0].set_xlabel('局部时间（毫秒）');save(f,11,'直接移动分析帧的相位干涉实际反例')
f,ax=fig(2,1,6.7)
for a,dd,hop,c in [(ax[0,0],d0,Ha,blue),(ax[1,0],den,Hs,orange)]:
 line(a,np.arange(800),dd[:800],c=c,lw=2);a.set(xlabel='输出样本下标',ylabel='窗平方和',title=f'H={hop}：边界及内部归一化因子',ylim=(0,1.7))
save(f,12,'实际窗平方和并非总为常量，但目标范围均为正')
f,ax=fig(h=4.4);a=ax[0,0];j=np.arange(L)
line(a,j,np.abs(x-identity)*1e15,c=blue,lw=1);a.set(xlabel='原始样本下标',ylabel='绝对误差 ×10^-15',title='未修改STFT的往返重建误差')
save(f,13,'标准重叠相加复原原数组的逐样本舍入误差')
def spectrum(v):
    z=v[len(v)//4:3*len(v)//4];nf=65536;a=np.abs(np.fft.rfft(z*window(len(z)),nf));return np.arange(len(a))*fs/nf,a/max(a)
f,ax=fig(h=4.5);a=ax[0,0]
for v,n,c,ls in [(x,'原始',blue,'-'),(s,'简单重采样',gray,'-'),(y,'相位声码器',orange,'--')]:
 z,m=spectrum(v);sel=(z>=200)&(z<=550);line(a,z[sel],m[sel],label=n,c=c,lw=2,ls=ls)
a.set(xlabel='频率（Hz）',ylabel='相对峰值幅度',title='独立频谱：重采样使频率下降');a.legend()
save(f,14,'实际中部片段频谱及峰位置的独立核对')
f,ax=fig(3,1,7.8)
for a,v,n,c in zip(ax.flat,[x2,s2,y2],['双频原始','双频重采样','双频相位声码器'],[blue,gray,orange]):
 z,m=spectrum(v);sel=(z>=100)&(z<=1200);line(a,z[sel],m[sel],c=c,lw=1.5);a.set(title=n,ylabel='相对峰值',ylim=(0,1.05))
ax[-1,0].set_xlabel('频率（Hz）');save(f,15,'实际双频信号保留两处峰值的对照')
f,ax=fig(h=4.4);a=ax[0,0];def_rms=[]
for v,n,c in [(bad,'仅移动帧',gray),(y,'相位修正',orange)]:
 centers=np.arange(256,len(v)-256,64);rms=np.array([np.sqrt(np.mean(v[j-128:j+128]**2)) for j in centers]);line(a,centers/fs,rms,c=c,label=n,lw=2)
a.axhline(1/np.sqrt(2),c=blue,ls='--',label='原正弦理论RMS');a.set(xlabel='时间（秒）',ylabel='256点局部RMS',title='相位不连续会造成实际振幅起伏');a.legend()
save(f,16,'局部RMS比较直接移动与相位累积的幅度稳定性')
f,ax=fig(2,1,6.4)
for a,v,k,n,c in [(ax[0,0],pulse,4000,'原人工脉冲：相对4000点',blue),(ax[1,0],py,6000,'输出：相对理想6000点',orange)]:
 j=np.arange(k-350,k+351);line(a,(j-k)/fs*1000,v[j],c=c,lw=1.6);a.set(title=n,ylabel='幅度');a.axvline(0,c=gray,ls=':')
ax[-1,0].set_xlabel('相对各自参考位置（毫秒）');save(f,17,'单样本脉冲的时间扩展反例')
f,ax=fig(h=4.4);a=ax[0,0];j=np.arange(5600,6400);e=np.cumsum(py**2)/np.sum(py**2)
line(a,(j-6000)/fs*1000,e[j],c=orange,lw=2);a.axhline(.05,c=gray,ls='--');a.axhline(.95,c=gray,ls='--');a.axvline((pulse_stats['pv']['q05_sample']-6000)/fs*1000,c=green,ls=':');a.axvline((pulse_stats['pv']['q95_sample']-6000)/fs*1000,c=green,ls=':');a.set(xlabel='距理论事件时间（毫秒）',ylabel='累计能量比例',title='脉冲输出的5%至95%能量跨度')
save(f,18,'瞬态能量分散的实际累计能量')
f,ax=fig(h=4.2);a=ax[0,0];a.axis('off');a.set(xlim=(0,10),ylim=(0,4))
from matplotlib.patches import Rectangle
for y,left,wid,label,c in [(2.7,.5,1.2,'左补零',gray),(2.7,1.7,6.7,'输入8192点',blue),(2.7,8.4,1.1,'右补零',gray),(1.2,.5,1.2,'裁掉',gray),(1.2,1.7,6.7,'输出12288点',orange),(1.2,8.4,1.1,'裁掉',gray)]:
 a.add_patch(Rectangle((left,y-.32),wid,.64,facecolor=c,alpha=.85));a.text(left+wid/2,y,label,ha='center',va='center',color='white' if wid>2 else 'black',fontsize=16)
a.text(5,3.65,'65帧；分析中心间128点',ha='center');a.text(5,.35,'65帧；合成中心间192点（示意）',ha='center')
save(f,19,'中心窗补边、固定帧数与明确输出长度')
f,ax=fig(h=3.9);a=ax[0,0];a.axis('off')
for yy,txt in [(0.88,'独立数学验证'),(.65,f'{count}次复指数相位差'),(.46,f'最大频率差 {perr:.2e} rad/点'),(.25,f'{icases}组任意长度，{pts}个样本'),(.04,f'重建最大误差 {ierr:.2e}')]:a.text(.5,yy,txt,ha='center',fontsize=18)
save(f,20,'独立复指数直接DFT和任意长度往返实验结果')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
