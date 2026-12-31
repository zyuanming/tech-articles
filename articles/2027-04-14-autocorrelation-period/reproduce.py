import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
title=font.copy();title.set_size(22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':18,'axes.unicode_minus':False})
B='#176a9b';O='#dd7737';P='#8055a2';D='#243749';G='#8196a2'
def raw(x):
 x=np.asarray(x,float);assert x.ndim==1 and len(x)>0 and np.all(np.isfinite(x));return np.array([x[:len(x)-k]@x[k:] for k in range(len(x))])
def norm(x,center=True):
 y=np.asarray(x,float)
 assert y.ndim==1 and len(y)>0 and np.all(np.isfinite(y))
 if center and np.all(y==y[0]):return np.full(len(y),np.nan)
 y=y-y.mean() if center else y
 r=raw(y)
 return r/r[0] if r[0]>0 else np.full(len(y),np.nan)
def adjusted(x):
 r=norm(x);return r*len(x)/np.arange(len(x),0,-1)
def fft_raw(x):
 n=len(x);m=1<<(2*n-2).bit_length()
 S=np.fft.rfft(x,n=m);return np.fft.irfft(np.abs(S)**2,n=m)[:n]
def peak(r,low,high):
 assert 0<=low<=high<len(r)
 sl=r[low:high+1]
 if not np.all(np.isfinite(sl)):return None
 return int(low+np.argmax(sl))
def peaks(r,limit):return [j for j in range(1,min(limit+1,len(r)-1)) if r[j-1]<r[j] and r[j]>=r[j+1]]
fs=100;P0=60;N=480
# artificial mechanical sensor pulse shape (not audio)
t=np.arange(P0)
pattern=np.interp(t,[0,6,15,23,37,47,59],[0,.25,2.0,.4,-1.0,-.55,0])
pattern-=pattern.mean();clean=np.tile(pattern,8)
rng=np.random.default_rng(833);noise=rng.normal(size=N);noisy=5+clean+.65*noise
r=norm(noisy);r0=norm(clean);ra=adjusted(clean);dc=norm(noisy,False);khat=peak(r,45,75)
# simple exact integer example
toy=np.array([2,-1,-1,2,-1,-1,2,-1,-1],float);tr=raw(toy)
# finite support no wrap counterexample
tiny=np.array([1,2,3,4],float);linear=raw(tiny);cyclic=np.fft.irfft(abs(np.fft.rfft(tiny))**2,n=len(tiny))
# half cycle alias from two nearly equal pulses every 30
u=np.arange(60);double=np.exp(-((u-10)/3)**2)+.35*np.exp(-((u-40)/3)**2)
similar=np.exp(-((u-10)/3)**2)+.97*np.exp(-((u-40)/3)**2)
d1=np.tile(double,8);d2=np.tile(similar,8);dr1=norm(d1);dr2=norm(d2)
# exactly repeated pattern period30 (both identical)
equal=np.exp(-((np.arange(30)-10)/3)**2);eq=np.tile(equal,16);eqr=norm(eq)
# very short window and drift examples
short=noisy[:90];short_r=norm(short);long_r=r
drift=np.linspace(0,7,N)+clean+.65*noise;drift_r=norm(drift)
# local overlap normalized dot example over 2 samples; adjusted may exceed 1
edge=np.array([4,0,0,0,0,4],float);edge_r=norm(edge);edge_adj=adjusted(edge)
# fixed sample noise tests, 120 each, physically constrained lag
levels=[0,.25,.65,1.0,1.8,3.]
noise_test=[]
for sigma in levels:
 estimates=[];vals=[]
 for _ in range(120):
  z=clean+sigma*rng.normal(size=N);a=norm(z);k=peak(a,45,75);estimates.append(k);vals.append(a[k])
 noise_test.append(dict(sigma=sigma,exact60=estimates.count(60),within2=sum(abs(k-60)<=2 for k in estimates),median_peak=float(np.median(vals)),estimates=estimates))
# direct independent loop / FFT check all lags
maxerr=0;maxlooperr=0;cnt=0
for j in range(100):
 x=rng.integers(-10,11,int(rng.integers(1,90))).astype(float)
 a=raw(x);f=fft_raw(x);l=np.array([sum(x[i]*x[i+k] for i in range(len(x)-k)) for k in range(len(x))])
 maxerr=max(maxerr,float(np.max(abs(a-f))));maxlooperr=max(maxlooperr,float(np.max(abs(a-l))));cnt+=len(x)
assert maxerr<1e-9 and maxlooperr==0
constant_validation=[]
for v in [.1,.3,5,0]:
 z=np.full(N,v);a=norm(z);assert np.all(np.isnan(a)) and peak(a,45,75) is None
 constant_validation.append(dict(value=v,undefined=bool(np.all(np.isnan(a))),estimated_lag=peak(a,45,75)))
result=dict(constant_validation=constant_validation,fs=fs,N=N,period=P0,pattern=pattern.tolist(),noise_seed=833,noisy=noisy.tolist(),main=dict(k=khat,seconds=khat/fs,hz=fs/khat,peak=float(r[khat]),acf60=float(r[60]),acf120=float(r[120]),candidate_peaks=peaks(r,180)),clean_at_multiples=[float(r0[k]) for k in [0,60,120,180,240,300,360,420]],adjusted_at_multiples=[float(ra[k]) for k in [0,60,120,180,240,300,360,420]],raw_dc=[float(dc[k]) for k in [0,30,60]],centered=[float(r[k]) for k in [0,30,60]],toy=tr.tolist(),tiny_linear=linear.tolist(),tiny_cyclic=cyclic.tolist(),harmonic=dict(different30=float(dr1[30]),different60=float(dr1[60]),similar30=float(dr2[30]),similar60=float(dr2[60]),equal30=float(eqr[30]),equal60=float(eqr[60])),short_peak=peak(short_r,45,75),edge_adj=edge_adj.tolist(),noise_tests=noise_test,fft_trials=100,checked_lags=cnt,fft_maxerr=maxerr,loop_maxerr=maxlooperr)
(ROOT/'results.json').write_text(json.dumps(result,indent=2))
meta=[]
def fig(t,s=(7.2,4.7)):
 f,a=plt.subplots(figsize=s,dpi=110,layout='constrained');a.set_title(t,fontproperties=title);return f,a
def save(f,n,role):
 p=ROOT/'assets'/f'{n:02}.png';f.savefig(p);plt.close(f)
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path=f'assets/{n:02}.png',type='原创离散数值模型或示意',role=role,width=w,height=h,minimum_font_px=23))
def acfplot(a,arr,limit,**kw):a.plot(np.arange(limit+1),arr[:limit+1],**kw);a.set(xlabel='滞后（样本）',ylabel='自相关值');a.axhline(0,color='#aaa',lw=1)
f,a=fig('从起伏数据中寻找重复的一段')
a.plot(np.arange(N)/fs,noisy,color=G,lw=1.2,label='有噪声读数');a.plot(np.arange(N)/fs,5+clean,color=B,lw=2,label='无噪声参考');a.set(xlabel='时间（秒）',ylabel='模拟传感器读数',ylim=(1.7,9.5));a.legend(loc='upper center',ncol=2);save(f,1,'有噪声的人工周期记录与已知无噪声参考')
f,a=fig('相同记录错开60个样本')
j=np.arange(180);a.plot(j,noisy[:180]-noisy.mean(),color=B,label='原记录');a.plot(j,noisy[60:240]-noisy.mean(),color=O,alpha=.8,label='滞后60的配对值');a.set(xlabel='原数组索引',ylabel='去均值读数',ylim=(-2.8,4.3));a.legend(loc='upper center',ncol=2);save(f,2,'实际滞后60时配对的两段重叠序列')
f,a=fig('九个数字的自相关手算例')
a.stem(range(9),toy,linefmt=B,markerfmt='bo',basefmt=' ');a.set(xticks=range(9),xlabel='样本编号',ylabel='数值',ylim=(-1.5,2.5));save(f,3,'长度9整数重复序列的全部真实样本')
f,a=fig('错开3格：只相乘仍重叠的6项')
seq=[toy[:6],toy[3:]];prod=seq[0]*seq[1]
for row,vals in enumerate([*seq,prod]):
 for j,v in enumerate(vals):
  a.add_patch(plt.Rectangle((j,row),.88,.75,fc=['#d8e8f2','#fae0d0','#dbebd8'][row],ec=D));a.text(j+.44,row+.375,f'{v:g}',ha='center',va='center')
a.set(xlim=(-1.4,6.1),ylim=(2.95,-.2),xticks=[],yticks=[]);a.axis('off')
for row,l in enumerate(['前段','后段','乘积']):a.text(-.1,row+.375,l,ha='right',va='center')
save(f,4,'实际滞后3逐项乘积1或4与求和')
f,a=fig('0滞后一定是最大或并列最大')
a.stem(range(9),tr/tr[0],linefmt=B,markerfmt='bo',basefmt=' ');a.set(xticks=range(9),xlabel='滞后（样本）',ylabel='归一化自相关',ylim=(-.65,1.15));save(f,5,'九点例全部非负滞后归一化自相关')
f,a=fig('本例直流偏置抬高相关曲线')
acfplot(a,dc,180,color=O,label='不去均值');acfplot(a,r,180,color=B,label='去均值');a.legend(loc='lower left');save(f,6,'相同有噪声序列去均值前后自相关')
f,a=fig('非零峰附近才有周期线索')
acfplot(a,r,180,color=B);a.axvspan(45,75,color=O,alpha=.13);a.scatter([khat],[r[khat]],c=O,s=70,zorder=3);a.annotate(f'{khat}格，{khat/fs:.2f}秒',(khat,r[khat]),(80,.8),arrowprops=dict(arrowstyle='->'));save(f,7,'主记录已知搜索区间内的实际估计峰')
f,a=fig('重叠样本变少，峰值逐级下降')
acfplot(a,r0,420,color=B);kk=np.arange(0,421,60);a.plot(kk,r0[kk],'-o',color=O);a.set(ylabel='归一化自相关');save(f,8,'干净周期序列整数周期处峰值衰减')
f,a=fig('完整周期记录：整周期倍数处回到1')
acfplot(a,ra,420,color=O);a.scatter(kk,ra[kk],color=B,s=25);save(f,9,'依重叠长度修正的干净周期序列实际峰')
f,a=fig('长滞后修正并不保证值≤1')
a.plot(range(len(edge_adj)),edge_adj,'-o',color=O,label='重叠数修正');a.plot(range(len(edge_r)),edge_r,'-o',color=B,label='固定能量归一化');a.set(xlabel='滞后',ylabel='计算值');a.legend();save(f,10,'有限六点反例修正自相关末端超过1')
f,a=fig('FFT不补零，会把尾端绕回开头')
a.bar(np.arange(4)-.18,linear,width=.36,color=B,label='线性相关');a.bar(np.arange(4)+.18,cyclic,width=.36,color=O,label='循环相关');a.set(xticks=range(4),xlabel='滞后（样本）',ylabel='乘积和',ylim=(0,37));a.legend(loc='upper center',ncol=2);save(f,11,'4点例精确线性与循环相关差别')
f,a=fig('不等高的双脉冲：60格才重复')
a.plot(u,double,color=B,label='两峰差异明显');a.plot(u,similar,color=O,label='两峰近等高');a.set(xlabel='一个60格记录内的编号',ylabel='模拟脉冲读数',ylim=(0,1.35));a.legend(loc='upper center',ncol=2);save(f,12,'双脉冲每周期内存在半周期相似性的两种人工波形')
f,a=fig('近似重复会给出半周期候选')
acfplot(a,dr1,120,color=B,label='两峰差异明显');acfplot(a,dr2,120,color=O,label='两峰近等高');a.axvline(30,color=G,ls='--');a.axvline(60,color=G,ls='--');a.legend(loc='lower right');save(f,13,'同一60格周期中半周与整周相关峰的实际反例')
f,a=fig('完全相同的两次脉冲：30格已是真周期')
acfplot(a,eqr,120,color=P);a.scatter([30,60],[eqr[30],eqr[60]],c=O,s=55);save(f,14,'等形脉冲真实最短周期30，不能只凭信号推断机械整转')
f,a=fig('窗口太短，只留下很少配对样本')
acfplot(a,short_r,80,color=O,label='90点窗口');acfplot(a,long_r,80,color=B,label='480点窗口');a.axvline(60,ls='--',color=G);a.legend(loc='lower left');save(f,15,'同一有噪声序列短截取与全记录自相关')
f,a=fig('慢漂移不是一个固定的均值')
acfplot(a,drift_r,180,color=O,label='加入慢漂移');acfplot(a,r,180,color=B,label='无慢漂移');a.legend(loc='lower left');save(f,16,'在单一均值消除后慢趋势仍改变相关')
f,a=fig('噪声变强，估计周期开始变得不稳')
a.plot(levels,[z['exact60']/120 for z in noise_test],'-o',color=O,label='恰好60');a.plot(levels,[z['within2']/120 for z in noise_test],'-o',color=B,label='60±2');a.set(xlabel='噪声幅度参数 σ',ylabel='120次中的比例',ylim=(0,1.08));a.legend(loc='lower left');save(f,17,'固定滞后搜索区间下多次噪声试验的实算准确比')
f,a=fig('噪声越强，典型相关峰越低')
a.plot(levels,[z['median_peak'] for z in noise_test],'-o',color=P);a.set(xlabel='噪声幅度参数 σ',ylabel='120次所选峰值中位数',ylim=(0,1));a.grid(alpha=.2);save(f,18,'各噪声幅度下实际峰值中位数')
(ROOT/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in result.items() if k not in ['pattern','noisy','noise_tests']},indent=2))
print([(x['sigma'],x['exact60'],x['within2'],x['median_peak']) for x in noise_test])
