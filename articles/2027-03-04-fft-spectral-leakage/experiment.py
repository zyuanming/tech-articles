"""Pure synthetic numerical sinusoids; no audio or external data."""
from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image
P=Path(__file__).resolve().parent
O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
assert Path(font).exists()
font_manager.fontManager.addfont(font)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
BLUE='#166a91';ORANGE='#b55b24';GREEN='#217d5c';GRAY='#657480';RED='#a33b46';PURPLE='#79569a'
fs=128.; f0=16.; L=128; N=132; Q=16*N; DENSE=8192
x=lambda n: np.cos(2*np.pi*f0*np.arange(n)/fs)
a=x(L);b=x(N);t=np.arange(N)/fs
rect=np.ones(N);hann=.5-.5*np.cos(2*np.pi*np.arange(N)/N) # periodic Hann
def fftamp(v,w,m):
 z=np.fft.rfft(v*w,n=m)
 A=2*np.abs(z)/w.sum();A[0]/=2
 if m%2==0:A[-1]/=2
 return np.fft.rfftfreq(m,1/fs),A,z
def dft(v,w,m):
 k=np.arange(m//2+1);n=np.arange(len(v))
 return np.exp(-2j*np.pi*np.outer(k,n)/m)@(v*w)
def kernel(delta,n):
 # direct normalized sum, independent of fft
 return np.exp(2j*np.pi*np.outer(delta,np.arange(n))/fs).sum(axis=1)/n
def db(s):return 20*np.log10(np.maximum(np.abs(s),1e-7))
F1,A1,Z1=fftamp(a,np.ones(L),L)
F2,A2,Z2=fftamp(b,rect,N)
Fh,Ah,Zh=fftamp(b,hann,N)
Fd,Ad,Zd=fftamp(b,rect,Q)
Fdh,Adh,Zdh=fftamp(b,hann,Q)
Fdense,Adense,Zdense=fftamp(b,rect,DENSE)
Fhdense,Ahdense,Zhdense=fftamp(b,hann,DENSE)
errors={}
for name,v,w,m,z in [('integer',a,np.ones(L),L,Z1),('fractional',b,rect,N,Z2),('hann',b,hann,N,Zh),('padding',b,rect,Q,Zd),('hann_padding',b,hann,Q,Zdh)]:
 errors[name]=float(np.max(np.abs(z-dft(v,w,m))))
 assert errors[name]<1e-9
assert np.max(np.abs(Ad[::16]-A2))<1e-12
assert np.max(np.abs(Adh[::16]-Ah))<1e-12
analytic=N/2*(kernel(f0-F2,N)+kernel(-f0-F2,N));analytic_error=float(np.max(np.abs(Z2-analytic)));assert analytic_error<1e-9
# Separate window frequency responses, coherent normalization by sample-weight sum.
df=fs/N; offsets=np.linspace(-8*df,8*df,1601)
ex=np.exp(-2j*np.pi*np.outer(offsets,np.arange(N))/fs)
Kr=np.abs(ex@rect/rect.sum());Kh=np.abs(ex@hann/hann.sum())
# True two-tone data: frequencies 16, 16.5 Hz, same phase at short-block center.
fsecond=16.5;phase=-2*np.pi*(fsecond-f0)*(N-1)/(2*fs)
def two(n):
 tt=np.arange(n)/fs
 return np.cos(2*np.pi*f0*tt)+np.cos(2*np.pi*fsecond*tt+phase)
short=two(N);long=two(512)
Fs,As,Zs=fftamp(short,np.ones(N),DENSE)
Fl,Al,Zl=fftamp(long,np.ones(512),DENSE)
Fsn,Asn,_=fftamp(short,np.ones(N),N)
def peaks(f,A,lo=15.7,hi=16.8):
 ix=np.flatnonzero((A[1:-1]>A[:-2])&(A[1:-1]>A[2:]))+1
 return [(float(f[i]),float(A[i])) for i in ix if lo<=f[i]<=hi]
def peak(f,A):
 j=int(np.argmax(A));return [float(f[j]),float(A[j])]
R={'numpy':np.__version__,'matplotlib':matplotlib.__version__,'fs':fs,'f0':f0,'lengths':[L,N],'durations':[L/fs,N/fs],'bin_spacing':[fs/L,df],'cycles':[L*f0/fs,N*f0/fs],'nearest_fractional_bins':[[float(F2[k]),float(A2[k])] for k in [15,16,17,18]],'integer_peak':peak(F1,A1),'integer_max_other':float(np.max(np.delete(A1,16))),'hann_sum':float(hann.sum()),'rect_sum':float(rect.sum()),'hann_peak':peak(Fh,Ah),'fractional_peak':peak(F2,A2),'padded_peak':peak(Fd,Ad),'dense_peak':peak(Fdense,Adense),'padded_M':Q,'padded_spacing':fs/Q,'window_nulls':{'rect':[-df,df],'hann':[-2*df,2*df]},'window_sidelobe_max_db':{'rect':float(db(Kr[np.abs(offsets)>df]).max()),'hann':float(db(Kh[np.abs(offsets)>2*df]).max())},'dft_max_complex_errors':errors,'analytical_geometric_error':analytic_error,'padding_original_bin_error':float(np.max(np.abs(Ad[::16]-A2))),'two_tone':{'frequencies':[f0,fsecond],'phase_second_rad':phase,'short_n':N,'long_n':512,'short_peaks':peaks(Fs,As),'long_peaks':peaks(Fl,Al),'short_bin_spacing':df,'long_bin_spacing':fs/512,'dense_spacing':fs/DENSE}}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(json.dumps(R,ensure_ascii=False,indent=2))
meta=[]
def fig(title,x='',y='',size=(6,4.1)):
 f,a=plt.subplots(figsize=size);a.set(title=title,xlabel=x,ylabel=y);a.grid(alpha=.17);return f,a
def end(f,i,role):
 f.tight_layout(pad=.85);p=O/f'{i:02}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
 with Image.open(p) as im:im.load();meta.append({'path':'assets/'+p.name,'width':im.width,'height':im.height,'role':role,'type':'原创 NumPy 合成数值实验图','minimum_font_px':33})
def stem(a,f,A,col=BLUE,label=None):
 a.vlines(f,0,A,color=col,lw=2);a.scatter(f,A,c=col,s=24,label=label,zorder=3)
def mark(a,v,c=GRAY):a.axvline(v,ls='--',c=c,lw=1.7)
def spec(a,lo=8,hi=25):a.set(xlim=(lo,hi),ylim=(0,1.12),ylabel='单边幅值')
# 01 same cosine, different observation lengths
f,axs=plt.subplots(2,1,figsize=(6,6.3),sharex=True)
for ax,ff,aa,title,col in zip(axs,[F1,F2],[A1,A2],['128 点：整数 16 周期','132 点：半个周期没有截齐'],[BLUE,ORANGE]):
 stem(ax,ff,aa,col);ax.set(title=title,xlim=(7,25),ylim=(0,1.12),ylabel='幅值');mark(ax,f0);ax.grid(alpha=.15)
axs[-1].set_xlabel('频率 (Hz)');end(f,1,'相同纯频率两种长度的真实离散频谱')
# 02 samples at end; same original wave, selected endpoints
f,ax=fig('仅把记录延长四个样本','时间 (s)','采样值')
tt=np.linspace(.91,1.08,500);ax.plot(tt,np.cos(2*np.pi*f0*tt),c=GRAY,lw=2);ix=np.arange(117,137);ax.scatter(ix/fs,np.cos(2*np.pi*f0*ix/fs),c=[BLUE if k<L else ORANGE if k<N else GRAY for k in ix],s=42,zorder=3);mark(ax,L/fs,BLUE);mark(ax,N/fs,ORANGE);ax.set(xlim=(.911,1.079),ylim=(-1.3,1.3));ax.set_xticks([.92,.96,1,1.04,1.08]);end(f,2,'相同时间序列末尾四个附加样本')
# 03 periodic continuation each actual samples, local around splice
f,axs=plt.subplots(2,1,figsize=(6,6),sharex=True,sharey=True)
for ax,n,v,col in [(axs[0],L,a,BLUE),(axs[1],N,b,ORANGE)]:
 j=np.arange(-8,9);rep=v[j%n];ax.plot(j,rep,'o-',c=col,lw=2);ax.plot(j,np.cos(2*np.pi*f0*(j+n)/fs),'--',c=GRAY);mark(ax,0);ax.set(title=f'{n} 点记录重复拼接',ylabel='值',xlim=(-8,8),ylim=(-1.25,1.25));ax.grid(alpha=.15)
axs[-1].set_xlabel('相对拼接点的样本序号');end(f,3,'DFT周期延拓的端点对齐与不对齐')
# 04 comparison of bin grid near f0
f,ax=fig('频率网格改变了','频率 (Hz)','',size=(6,3.5));ax.set(xlim=(13.4,18.6),ylim=(-.1,1.6),yticks=[.3,1.2],yticklabels=['132 点','128 点']);ax.scatter(F1,np.full_like(F1,1.2),c=BLUE,s=60);ax.scatter(F2,np.full_like(F2,.3),c=ORANGE,s=60);mark(ax,f0,RED);ax.text(16.07,.72,'真实 16 Hz',color=RED);ax.set_xticks([14,15,16,17,18]);end(f,4,'网格间距改变且真实频率落在两格之间')
# 05 phasor cumulative path with exact harmonic vs off harmonic positive complex branch
f,axs=plt.subplots(1,2,figsize=(6,4.8))
for ax,n,k,col in [(axs[0],L,16,BLUE),(axs[1],N,17,ORANGE)]:
 v=np.exp(2j*np.pi*(f0-k*fs/n)*np.arange(n)/fs);z=np.r_[0,np.cumsum(v)]/n;ax.plot(z.real,z.imag,c=col,lw=2.5);ax.scatter([0,z[-1].real],[0,z[-1].imag],c=[GRAY,col],s=45);ax.set(title=f'{n} 点 · k={k}',xlabel='实部',xlim=(-.1,1.05),ylim=(-.9,.15),aspect='equal');ax.grid(alpha=.2)
axs[0].set_ylabel('虚部');end(f,5,'正频复指数分支同向累加与旋转累加')
# 06 independent k residual contribution to distant bin (k13)
f,ax=fig('远处的格子也不一定为零','累加样本数','复和的模 / N')
for k,c in [(13,GREEN),(16,BLUE),(17,ORANGE)]:
 z=np.cumsum(b*np.exp(-2j*np.pi*k*np.arange(N)/N))/N;ax.plot(np.arange(1,N+1),np.abs(z),c=c,lw=2.4,label=f'k={k}')
ax.legend(fontsize=17,frameon=False);end(f,6,'真正实余弦的复DFT逐样本累加')
# 07 kernel standalone
f,ax=fig('矩形窗的频率响应','相对中心的频率偏移 (Hz)','归一化幅值');ax.plot(offsets,Kr,c=BLUE,lw=2.5);mark(ax,-df);mark(ax,df);ax.set(xlim=(-5,5),ylim=(0,1.08));end(f,7,'矩形窗独立频率响应的主瓣和旁瓣')
# 08 weight shape
f,ax=fig('让记录的两端渐渐变小','样本序号 n','权重');nn=np.arange(N);ax.plot(nn,rect,c=BLUE,lw=2.6,label='矩形');ax.plot(nn,hann,c=GREEN,lw=3,label='周期 Hann');ax.set(xlim=(0,N-1),ylim=(-.05,1.14));ax.legend(loc='lower center',fontsize=17,frameon=False);end(f,8,'矩形与周期Hann窗的逐样本权重')
# 09 zoom entire time to see taper shape
f,ax=fig('加窗后的记录：两端渐弱','时间 (s)','采样值');ax.plot(t,b,c='#a9b4b9',lw=1.4,label='原记录');ax.plot(t,b*hann,c=GREEN,lw=2.2,label='乘 Hann');ax.plot(t,hann,'--',c=GRAY,lw=1.5,label='±Hann 包络');ax.plot(t,-hann,'--',c=GRAY,lw=1.5);ax.set(ylim=(-1.2,1.2));ax.legend(loc='upper center',bbox_to_anchor=(.5,-.30),ncol=3,fontsize=16,frameon=False);end(f,9,'同一132点信号的时域包络变化')
# 10 real spectra near peak normalized same
f,ax=fig('幅值归一后，比较同一记录','频率 (Hz)','单边幅值')
ax.plot(Fdense,Adense,c=BLUE,lw=2,label='矩形');ax.plot(Fhdense,Ahdense,c=GREEN,lw=2.5,label='Hann');ax.scatter(F2,A2,c=BLUE,s=35);ax.scatter(Fh,Ah,c=GREEN,s=32);ax.set(xlim=(11,21),ylim=(0,1.12));mark(ax,f0);ax.legend(fontsize=17,frameon=False);end(f,10,'同一输入的两窗实际频谱及原FFT采样点')
# 11 standalone dB response: main width and sidelobes
f,ax=fig('旁瓣降下去，主瓣却变宽','相对中心的频率偏移 (Hz)','幅值 (dB)');ax.plot(offsets,db(Kr),c=BLUE,lw=2,label='矩形');ax.plot(offsets,db(Kh),c=GREEN,lw=2,label='Hann');ax.set(xlim=(-7,7),ylim=(-85,3));ax.legend(loc='upper center',bbox_to_anchor=(.5,-.30),ncol=2,fontsize=17,frameon=False);end(f,11,'窗口响应dB：主瓣宽度与远旁瓣的权衡')
# 12 zero pad time
f,ax=fig('补零没有增加观测样本','时间 (s)','值');ax.plot(t,b,c=BLUE,lw=1.8);ax.plot([N/fs,(Q-1)/fs],[0,0],c=ORANGE,lw=3);mark(ax,N/fs);ax.set(xlim=(0,Q/fs),ylim=(-1.2,1.2));ax.annotate('观测 1.03125 s',xy=(N/fs*.5,.85),xytext=(3,.85),color=BLUE,fontsize=17,arrowprops={'arrowstyle':'->','color':BLUE});ax.text(2,0.38,f'后面补 {Q-N} 个零',c=ORANGE,fontsize=18);end(f,12,'补零增加FFT输入长度但非观察数据')
# 13 grid densification exact matching
f,ax=fig('补零：只把原曲线采得更密','频率 (Hz)','单边幅值');ax.plot(Fdense,Adense,c=GRAY,lw=2,label='密集参考');ax.scatter(Fd,Ad,c=ORANGE,s=15,label=f'{Q} 点 FFT');ax.scatter(F2,A2,edgecolors=BLUE,s=76,marker='o',facecolors='none',linewidths=2,label=f'{N} 点 FFT');ax.set(xlim=(12,20),ylim=(0,1.1));ax.legend(fontsize=16,frameon=False,loc='upper right');end(f,13,'补零与原FFT频率格点逐点重合')
# 14 unresolved two-tone same data regardless dense sampling
f,ax=fig('短记录：双频附近只显一峰','频率 (Hz)','单边幅值');ax.plot(Fs,As,c=ORANGE,lw=2.5);ax.scatter(Fsn,Asn,c=BLUE,s=55);mark(ax,f0,GRAY);mark(ax,fsecond,GRAY);ax.set(xlim=(13.8,18.7),ylim=(0,2.2));ax.text(14.0,1.92,'虚线：真实频率',fontsize=17);end(f,14,'132个观测样本的两个近频信号即使密集补零仍混合')
# 15 long observed data same underlying two tone, actual longer aperture
f,ax=fig('真正观察 4 秒，两峰分开','频率 (Hz)','单边幅值');ax.plot(Fl,Al,c=GREEN,lw=2.5);mark(ax,f0);mark(ax,fsecond);ax.set(xlim=(14.9,17.6),ylim=(0,1.25));ax.text(15.02,1.14,'虚线：真实频率',fontsize=17);end(f,15,'相同双频信号长记录的可分辨峰')
# 16 peak sampling error vs real true single tone
f,ax=fig('单峰估计的读数可以更细','频率 (Hz)','单边幅值');ax.plot(Fdense,Adense,c=GRAY,lw=2,label='密集参考');ax.scatter(F2,A2,c=BLUE,s=74,label='原格点');ax.scatter(Fd,Ad,c=ORANGE,s=24,label='补零');mark(ax,f0,RED);ax.set(xlim=(15.3,16.7),ylim=(.55,1.05));ax.legend(loc='upper center',bbox_to_anchor=(.5,-.30),ncol=3,fontsize=16,frameon=False);end(f,16,'单峰估计网格误差改善不是双峰分辨率')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
