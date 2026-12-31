from pathlib import Path
import json
import numpy as np
from scipy.signal import find_peaks
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
base=Path(__file__).resolve().parent;assets=base/'assets';assets.mkdir(exist_ok=True)
# Pure numerical teaching signals; no audio synthesis/file/playback.
fs=256;N=1024;n=np.arange(N);t=n/fs
A=np.where(n<512,np.cos(2*np.pi*32*t),np.cos(2*np.pi*96*t))
B=A[::-1].copy()
def win(L):return .5-.5*np.cos(2*np.pi*np.arange(L)/L)
def amp(spec,M,Lw):
 a=abs(spec)/Lw
 a[1:]*=2
 if M%2==0:a[-1]/=2
 return a
def stft(x,L,hop,M=None):
 if M is None:M=L
 assert M>=L
 w=win(L);starts=np.arange(0,len(x)-L+1,hop);centers=(starts+(L-1)/2)/fs
 S=np.stack([np.fft.rfft(x[i:i+L]*w,n=M) for i in starts],axis=1)
 Z=np.stack([amp(S[:,j],M,w.sum()) for j in range(len(starts))],axis=1)
 return dict(starts=starts,centers=centers,f=np.fft.rfftfreq(M,1/fs),S=S,A=Z,L=L,hop=hop,M=M)
globA=amp(np.fft.rfft(A),N,N);globB=amp(np.fft.rfft(B),N,N);globf=np.fft.rfftfreq(N,1/fs)
assert np.max(abs(globA-globB))<1e-14
SA=stft(A,64,16);SB=stft(B,64,16)
# test known pure and transition frame amplitude maxima
i0=0;imid=int(np.argmin(abs(SA['centers']-2)));i1=len(SA['starts'])-1
def at(s,fr,i):return float(s['A'][int(np.argmin(abs(s['f']-fr))),i])
assert at(SA,32,i0)>0.99 and at(SA,96,i1)>0.99
# exact independent direct DFT matrix for every STFT entry in selected configurations
chirp=np.cos(2*np.pi*(20*t+7.5*t*t))+.6*np.cos(2*np.pi*48*t)*((t>=1)&(t<3))
cs=stft(chirp,64,16,256);cl=stft(chirp,256,16,256);cskip=stft(chirp,64,64,256)
checks=[];maxerr=0
for label,x,s in [('A',A,SA),('B',B,SB),('chirp_short',chirp,cs),('chirp_long',chirp,cl),('chirp_hop64',chirp,cskip)]:
 L=s['L'];M=s['M'];w=win(L);mat=np.exp(-2j*np.pi*np.arange(M//2+1)[:,None]*np.arange(L)[None,:]/M)
 Y=np.stack([x[i:i+L]*w for i in s['starts']],axis=1);r=mat@Y
 e=float(np.max(abs(r-s['S'])));assert e<1e-10
 maxerr=max(maxerr,e);checks.append(dict(label=label,frames=len(s['starts']),complex_coefficients=int(r.size),max_abs_error=e))
# Two stationary synthetic numerical sinusoids: same starting phase, short versus long.
def twotone(L,M):
 tt=np.arange(L)/fs;xx=np.cos(2*np.pi*40*tt)+np.cos(2*np.pi*44*tt);w=win(L)
 return np.fft.rfftfreq(M,1/fs),amp(np.fft.rfft(xx*w,n=M),M,w.sum())
f32,v32=twotone(32,32);f32p,v32p=twotone(32,4096);f256,v256=twotone(256,4096)
def peaks(f,a,lo=36,hi=48):
 ids=find_peaks(a)[0];return [[float(f[i]),float(a[i])] for i in ids if lo<=f[i]<=hi and a[i]>.1]
shortpeak=peaks(f32p,v32p);longpeak=peaks(f256,v256);assert len(shortpeak)==1 and len(longpeak)==2
# Hann window response on signed frequency offsets (complex exponential projection, not audio).
offset=np.linspace(-24,24,961)
def winresp(L):
 w=win(L);return abs(np.exp(-2j*np.pi*offset[:,None]*np.arange(L)[None,:]/fs)@w)/w.sum()
r32,r256=winresp(32),winresp(256)
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);tf=FontProperties(fname=font.get_file(),size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#367b9f';green='#259887';orange='#ce6a31';gray='#dce3e6';purple='#8764a1';dark='#263c49'
meta=[]
def fg(title,sz=(7.2,4.7)):
 f,a=plt.subplots(figsize=sz,layout='constrained');a.set_title(title,fontproperties=tf,pad=12);return f,a
def save(f,num,role):
 path=assets/f'{num:02}.png';f.savefig(path,dpi=110);plt.close(f)
 with Image.open(path) as im:im.verify()
 with Image.open(path) as im:w,h=im.size
 meta.append(dict(path='assets/'+path.name,type='原创数值信号实验/教学图',role=role,width=w,height=h,minimum_font_px=23))
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def spec(ax,S):
 dt=S['hop']/fs;df=fs/S['M'];f=S['f'];tm=S['centers'];z=20*np.log10(np.maximum(S['A'],1e-4))
 im=ax.imshow(z,origin='lower',aspect='auto',interpolation='nearest',extent=(tm[0]-dt/2,tm[-1]+dt/2,f[0]-df/2,f[-1]+df/2),cmap='magma',vmin=-50,vmax=0)
 ax.set_xlim(0,4);ax.set_ylim(0,128);ax.set_xlabel('时间 (s)');ax.set_ylabel('频率 (Hz)');return im
f,a=plt.subplots(1,2,figsize=(7.2,4.1),layout='constrained')
for ax,S,ti in [(a[0],SA,'A：先低后高'),(a[1],SB,'B：先高后低')]:im=spec(ax,S);ax.set_title(ti,fontproperties=font)
f.colorbar(im,ax=a,orientation='horizontal',shrink=.8,label='单边幅度 (dB)');save(f,1,'全局傅里叶幅度相同的两条数值序列，实际短时频谱显示不同时间顺序')
f,a=fg('同一数值信号的前后频率顺序');a.step([0,2,4],[32,96,96],where='post',c=blue,lw=3,label='A');a.step([0,2,4],[96,32,32],where='post',c=orange,lw=3,label='B反转');a.set_xlim(0,4);a.set_ylim(0,128);a.set_xlabel('时间 (s)');a.set_ylabel('构造频率 (Hz)');a.legend(prop=font);save(f,2,'构造A的32/96频段及时间反转后的频段顺序')
f,a=fg('整段FFT的幅度，两条曲线重合');a.plot(globf,globA,c=blue,lw=3,label='A');a.plot(globf,globB,c=orange,ls='--',lw=2,label='B');a.set_xlabel('频率 (Hz)');a.set_ylabel('单边幅度');a.legend(prop=font);save(f,3,'全局FFT单边幅度逐格一致，无法仅由幅度识别顺序')
f,a=fg('把长序列切成重叠的短窗口',(7.2,3.7));a.axis('off');a.set_xlim(-.05,1.05);a.set_ylim(-.8,3.1)
for i,start in enumerate([0,.0625,.125,.1875]):
 a.add_patch(Rectangle((start,2.45-i*.55),.25,.32,fc=[blue,green,orange,purple][i],alpha=.8));text(a,start+.125,2.61-i*.55,str(i),ha='center',color='white')
a.plot([0,1],[.1,.1],c=dark,lw=2)
for x in np.arange(0,1.01,.25):text(a,x,-.03,f'{x:g}',ha='center',va='top')
text(a,.5,-.58,'时间 (s)',ha='center');save(f,4,'L64 hop16：每窗0.25秒、相邻开始相差0.0625秒')
f,a=fg('Hann窗给中间样本更大权重');w=win(64);a.plot(np.arange(64),w,c=green,lw=3);a.plot(np.arange(64),np.ones(64),c=gray,ls='--',label='矩形权重');a.set_xlabel('窗内样本编号');a.set_ylabel('权重');a.legend(prop=font);save(f,5,'实际周期型Hann权重64点，左端0，中部1，右端非严格0')
f,a=fg('第一个窗口里：32 Hz成为主峰');a.stem(SA['f'],SA['A'][:,i0],linefmt=blue,markerfmt='o',basefmt=' ');a.set_xlabel('频率 (Hz)');a.set_ylabel('单边幅度');a.set_xlim(0,128);save(f,6,'A第一帧0..63样本Hann加窗FFT计算32Hz峰')
f,a=fg('窗跨越切换点：同一帧含两段数据');a.plot(SA['f'],SA['A'][:,imid],'-o',c=orange);a.set_xlabel('频率 (Hz)');a.set_ylabel('单边幅度');a.set_xlim(0,128);save(f,7,'A中心最接近2秒的真实混合帧频谱')
f,a=fg('一列一列拼起A的时频图',(7.2,5.2));im=spec(a,SA);f.colorbar(im,ax=a,shrink=.8,label='单边幅度 (dB)');save(f,8,'A在64窗16hop无边界延拓的实际STFT')
f,a=fg('时间反转后，亮带的顺序也反过来',(7.2,5.2));im=spec(a,SB);f.colorbar(im,ax=a,shrink=.8,label='单边幅度 (dB)');save(f,9,'B完整逆序样本实际STFT')
f,a=fg('新的构造：变化频率穿过固定48Hz');a.plot(t,20+15*t,c=blue,lw=3,label='变化分量');a.plot([1,3],[48,48],c=orange,lw=3,label='仅1至3秒的固定分量');a.set_xlim(0,4);a.set_ylim(0,90);a.set_xlabel('时间 (s)');a.set_ylabel('构造瞬时频率 (Hz)');a.legend(prop=font);save(f,10,'已知合成chirp及有时间门控的固定分量真值')
f,a=fg('短窗0.25秒：较及时跟随变化',(7.2,5.2));im=spec(a,cs);f.colorbar(im,ax=a,shrink=.8,label='单边幅度 (dB)');save(f,11,'真实chirp短窗64/FFT256/hop16时频图')
f,a=fg('长窗1秒：把更多变化混进一帧',(7.2,5.2));im=spec(a,cl);f.colorbar(im,ax=a,shrink=.8,label='单边幅度 (dB)');save(f,12,'同一chirp长窗256/FFT256/hop16时频图，共同色阶')
f,a=fg('短窗补零：曲线密了，两个峰仍未分开');a.plot(f32p,v32p,c=blue,lw=3,label='补零到4096');a.scatter(f32,v32,c=orange,s=70,zorder=5,label='32点FFT原频格');a.axvline(40,c=gray,ls='--');a.axvline(44,c=gray,ls='--');a.set_xlim(24,60);a.set_ylim(0,1.65);a.set_xlabel('频率 (Hz)');a.set_ylabel('单边幅度');a.legend(prop=FontProperties(fname=font.get_file(),size=16),loc='upper center',bbox_to_anchor=(.5,-.22),ncol=2);save(f,13,'32样本两频率40/44的短窗频谱，补零密采样仍单峰42Hz')
f,a=fg('真有256个样本：两个峰清楚分开');a.plot(f256,v256,c=green,lw=3);a.axvline(40,c=gray,ls='--');a.axvline(44,c=gray,ls='--');a.set_xlim(32,52);a.set_ylim(0,1.18);a.set_xlabel('频率 (Hz)');a.set_ylabel('单边幅度');save(f,14,'长窗256点加同样4096 FFT的两个真实峰40和44')
f,a=fg('窗函数本身决定主瓣宽度');a.plot(offset,r32,c=orange,lw=3,label='32点Hann');a.plot(offset,r256,c=green,lw=3,label='256点Hann');a.axvline(-16,c=gray,ls='--');a.axvline(16,c=gray,ls='--');a.axvline(-2,c=green,ls=':',lw=1.8);a.axvline(2,c=green,ls=':',lw=1.8);a.scatter([-2,2],[0,0],c=green,s=65,zorder=6);text(a,-2,.10,'-2',ha='right',color=green);text(a,2,.10,'+2',ha='left',color=green);a.set_xlabel('相对频率偏移 (Hz)');a.set_ylabel('归一化窗幅度');a.legend(prop=font);save(f,15,'实际窗的连续频率响应；短窗第一零点±16Hz，长窗±2Hz')
f,a=plt.subplots(1,2,figsize=(7.2,4.2),layout='constrained')
for ax,S,ti in [(a[0],cs,'hop=16'),(a[1],cskip,'hop=64')]:im=spec(ax,S);ax.set_title(ti,fontproperties=font)
f.colorbar(im,ax=a,orientation='horizontal',shrink=.8,label='单边幅度 (dB)');save(f,16,'固定窗64/FFT256，仅改变实际hop的时频列采样密度')
f,a=fg('无边界补齐：只保留完整窗口',(7.2,3.8));a.axis('off');a.set_xlim(-.15,4.15);a.set_ylim(0,3)
for start,y,label in [(0,2.1,'第一窗'),(3.75,.9,'最后窗')]:
 a.add_patch(Rectangle((start,y),.25,.44,fc=blue));text(a,start+.125,y+.63,label,ha='center');a.scatter(start+63/(2*fs),y+.22,c=orange,s=60,zorder=5)
a.plot([0,4],[.2,.2],color=dark,lw=2);text(a,0,-.02,'0',ha='center');text(a,4,-.02,'4秒（记录区间）',ha='right');save(f,17,'首末完整窗口、橙点表示实际记录的算术中心时间')
f,a=fg('五种设置，复数系数逐个验证');v=[c['complex_coefficients'] for c in checks];a.bar(range(5),v,color=[blue,blue,green,orange,purple]);a.set_xticks(range(5),['A','B','短窗','长窗','大步长'],fontproperties=font);a.set_ylabel('直接DFT核对系数数');a.set_ylim(0,max(v)*1.2)
for i,x in enumerate(v):text(a,i,x+max(v)*.03,str(x),ha='center')
save(f,18,'全部5组FFT与直接复指数矩阵的真实复系数验证计数')
res={'fs':fs,'N':N,'numpy':np.__version__,'global_amp_max_difference':float(np.max(abs(globA-globB))),'main':{'L':64,'hop':16,'M':64,'starts':SA['starts'].tolist(),'centers':SA['centers'].tolist(),'first_32':at(SA,32,i0),'first_96':at(SA,96,i0),'middle_idx':imid,'middle_start':int(SA['starts'][imid]),'middle_center':float(SA['centers'][imid]),'middle_32':at(SA,32,imid),'middle_96':at(SA,96,imid),'last_32':at(SA,32,i1),'last_96':at(SA,96,i1)},'chirp':{'short':dict(L=64,M=256,hop=16,frames=len(cs['starts'])),'long':dict(L=256,M=256,hop=16,frames=len(cl['starts'])),'hop64':dict(L=64,M=256,hop=64,frames=len(cskip['starts']))},'two_tone':{'short_padded_peaks':shortpeak,'long_padded_peaks':longpeak,'first_nulls_32':[float(r32[np.argmin(abs(offset-i))]) for i in [-16,16]],'first_nulls_256':[float(r256[np.argmin(abs(offset-i))]) for i in [-2,2]]},'checks':checks,'total_checked':sum(c['complex_coefficients'] for c in checks),'max_complex_error':maxerr}
(base/'results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print(res)
