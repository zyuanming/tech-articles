from pathlib import Path
import json
import numpy as np
import scipy
from scipy import signal
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from PIL import Image
base=Path(__file__).resolve().parent
dest=base/'assets'
dest.mkdir(exist_ok=True)
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
titlefont=FontProperties(fname=font.get_file(),size=21)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','text.color':'#243241','axes.labelcolor':'#243241','xtick.color':'#243241','ytick.color':'#243241'})
blue='#18689b'; orange='#ce622d'; green='#197f75'; gray='#a2abb2'
meta=[]
def fig(title,xlab='',ylab='',height=4.8):
    f,a=plt.subplots(figsize=(7.2,height),layout='constrained')
    a.set_title(title,fontproperties=titlefont,pad=12)
    a.set_xlabel(xlab,fontproperties=font);a.set_ylabel(ylab,fontproperties=font)
    a.grid(alpha=.15)
    return f,a
def save(f,name,role):
    p=dest/(name+'.png');f.savefig(p,dpi=100);plt.close(f)
    with Image.open(p) as im:
        im.verify()
    with Image.open(p) as im:
        w,h=im.size
    meta.append(dict(path='assets/'+p.name,width=w,height=h,minimum_font_px=23,type='原创数值计算图',role=role))
def stem(a,k,v,color=blue):
    a.vlines(k,0,v,color=color,lw=2.5)
    a.scatter(k,v,color=color,s=42,zorder=3)
def lbl(a,x,y,s,**kw): a.text(x,y,s,fontproperties=font,**kw)
x=np.array([2,1,3,4]);h=np.array([1,2,3,4,5,4,3,2,1]);L=3;M=2
u=np.zeros((len(x)-1)*L+1,dtype=int);u[::L]=x
v=np.convolve(u,h);y=v[::M]
def sparse(x,h,L,M):
    size=((len(x)-1)*L+len(h)-1)//M+1
    y=[];counts=[]
    for m in range(size):
        t=m*M
        lo=max(0,(t-len(h)+L)//L);hi=min(len(x)-1,t//L)
        j=np.arange(lo,hi+1,dtype=int)
        y.append(np.dot(x[j],h[t-L*j]))
        counts.append(len(j))
    return np.array(y),np.array(counts)
z,counts=sparse(x,h,L,M);assert np.array_equal(y,z)
# 1: exact actual high-rate conversion with windowed FIR and zero-boundary convolution
Lr=147;Mr=160;fs=48000;newfs=44100;fmid=fs*Lr
N=4800;n=np.arange(N);xs=np.cos(2*np.pi*1000*n/fs)+.5*np.cos(2*np.pi*23000*n/fs)
hr=Lr*signal.firwin(32001,21500,fs=fmid,window=('kaiser',8.0))
ur=np.zeros((N-1)*Lr+1);ur[::Lr]=xs
dense=signal.fftconvolve(ur,hr)[::Mr]
sparse_y,rcount=sparse(xs,hr,Lr,Mr)
lib=signal.upfirdn(hr,xs,Lr,Mr)
err=float(np.max(np.abs(dense-sparse_y)));err2=float(np.max(np.abs(lib-sparse_y)))
assert err<1e-10 and err2<1e-10
d0=hr.size//2
times=(np.arange(len(lib))*Mr-d0)/fmid
ii=np.arange(150,180)
f,a=fig('两条计算路线，结果重合','输出编号','样值')
a.plot(ii,dense[ii],color=orange,lw=4,label='插零＋卷积');a.plot(ii,sparse_y[ii],color=blue,ls='--',lw=2.5,label='多相点积')
a.legend(prop=FontProperties(fname=font.get_file(),size=18));save(f,'01','实算两个48→44.1 kHz输出重合')
# 2 timelines
f,a=fig('共同刻度：旧每3格，新每2格','共同时间刻度')
a.scatter(np.arange(0,13,3),np.ones(5),s=100,color=orange);a.scatter(np.arange(0,13,2),np.zeros(7),s=100,color=blue)
for k in range(13): a.axvline(k,color=gray,lw=.7,alpha=.55)
a.set_yticks([0,1],['新','旧'],fontproperties=font);a.set_xticks(np.arange(0,13,2));a.set_ylim(-.5,1.5);save(f,'02','3/2重采样的双时基对齐')
f,a=fig('把四个输入放在共同刻度上','共同刻度','输入值');stem(a,np.arange(len(u)),u);a.set_xticks(np.arange(0,len(u),3));save(f,'03','插零并非物理新采样')
f,a=fig('教学用九个滤波权重','权重编号 k','权重');stem(a,np.arange(9),h,green);a.set_xticks(np.arange(0,9,2));save(f,'04','有限长教学卷积核')
f,a=fig('每个输入在卷积中铺开九格','共同刻度','贡献值')
for j,c in enumerate([blue,orange,green,'#81569b']):
    temp=np.zeros_like(v);temp[3*j:3*j+len(h)]=x[j]*h;a.plot(np.arange(len(v)),temp,lw=2.4,color=c,label='x'+str(j))
a.legend(ncol=2,prop=FontProperties(fname=font.get_file(),size=17));a.set_xticks([0,4,8,12,16]);save(f,'05','叠加四个输入的平移核贡献')
f,a=fig('隔一格取一个输出','共同刻度','卷积和');stem(a,np.arange(len(v)),v,gray);a.scatter(np.arange(0,len(v),2),y,s=90,facecolors='none',edgecolors=blue,lw=2.5);a.set_xticks([0,4,8,12,16]);save(f,'06','高采样率的完整卷积与保留格')
f,a=fig('计算第4个输出：共同刻度6','权重编号 k','乘积')
k=np.array([6,3,0]);j=np.array([0,1,2]);p=x[j]*h[k]
stem(a,np.arange(9),np.zeros(9),gray);stem(a,k,p,blue)
for kk,pp in zip(k,p): lbl(a,kk,pp+.65,str(pp),ha='center')
a.set_ylim(0,max(p)+3);save(f,'07','只取非零输入对应的权重乘积')
f,a=fig('权重按编号除以3的余数分组','组内位置','权重')
for r,c in enumerate([blue,orange,green]): a.plot(np.arange(len(h[r::3])),h[r::3],marker='o',lw=2.7,color=c,label='r='+str(r))
a.set_xticks([0,1,2]);a.legend(prop=FontProperties(fname=font.get_file(),size=17));save(f,'08','三相系数排列')
f,a=fig('输出时钟决定该用哪一组','输出编号 m','余数 r');m=np.arange(len(y));a.step(m,(m*M)%L,where='mid',color=blue,lw=3);a.scatter(m,(m*M)%L,color=blue,s=45);a.set_yticks([0,1,2]);save(f,'09','相位索引2m mod3周期')
f,a=fig('零边界让靠两端的求和变短','输出编号','实际乘积数');a.bar(m,counts,color=green);a.set_yticks([0,1,2,3]);save(f,'10','输入范围检查而非越界或环绕')
f,a=fig('每秒的三个时钟','采样率（kHz）',height=4.4)
a.barh([0,1,2],np.array([48,44.1,7056])-25,left=25,color=[orange,blue,gray]);a.set_xscale('log');a.set_yticks([0,1,2],['输入','输出','中间'],fontproperties=font)
for j,val in enumerate([48,44.1,7056]): lbl(a,val*1.075,j,str(val),va='center')
a.set_xlim(25,22000);save(f,'11','真实采样率比与中间理论时钟，对数轴')
f,a=fig('实验低通响应','频率（kHz）','增益（dB）')
freq,H=signal.freqz(hr/Lr,worN=262144,fs=fmid);mask=freq<=30000
a.plot(freq[mask]/1000,20*np.log10(np.maximum(np.abs(H[mask]),1e-8)),lw=2.5,color=blue);a.axvline(22.05,ls='--',color=orange);a.set_ylim(-125,6);a.set_xticks([0,10,20,30]);save(f,'12','展示实际滤波器响应和新Nyquist边界')
# measure frequency amplitude via least squares interior, discard 10ms at ends
mask=(times>=.01)&(times<.09);tt=times[mask];good=lib[mask]
bad=np.interp(tt,n/fs,xs) # direct linear interpolation, not a formal lowpass
def amps(t,v):
    A=np.column_stack([np.cos(2*np.pi*1000*t),np.sin(2*np.pi*1000*t),np.cos(2*np.pi*21100*t),np.sin(2*np.pi*21100*t)])
    coeff=np.linalg.lstsq(A,v,rcond=None)[0];return [float(np.hypot(*coeff[:2])),float(np.hypot(*coeff[2:]))]
aa=amps(tt,good);ab=amps(tt,bad)
f,a=fig('低通与直接线性插值的差别','拟合频率','幅度')
r=np.arange(2);a.bar(r-.18,ab,.36,color=orange,label='线性插值');a.bar(r+.18,aa,.36,color=blue,label='低通再取样');a.set_xticks(r,['1 kHz','21.1 kHz'])
a.legend(prop=FontProperties(fname=font.get_file(),size=17),loc='upper right');a.annotate(f'{aa[1]:.8f}',xy=(1.18,aa[1]),xytext=(1.28,.35),ha='center',fontproperties=font,arrowprops=dict(arrowstyle='->',color=blue),color=blue);a.set_xlim(-.5,1.75);save(f,'13','用真实输出的最小二乘拟合检验混叠分量')
f,a=fig('两种实现的误差只在浮点尾数','输出编号','差值 × 1e15')
a.plot((dense-sparse_y)*1e15,color=green,lw=1.2);save(f,'14','逐点差验证而非只比绘图')
f,a=fig('每个输出要用多少次乘积？','乘积项数（对数轴）',height=4.3)
theory=[len(hr)*Mr,len(hr),int(max(rcount))]
a.barh([0,1,2],np.array(theory)-70,left=70,color=[gray,orange,blue]);a.set_xscale('log');a.set_yticks([0,1,2],['全速卷积','只算输出','再跳过零'],fontproperties=font)
for j,val in enumerate(theory): lbl(a,val*1.12,j,str(val),va='center')
a.set_xlim(70,5e7);save(f,'15','内部满窗乘积计数，不是时钟性能')
f,a=fig('147组系数各有多少项','组编号','权重数')
phase_count=np.array([len(hr[r::Lr]) for r in range(Lr)])
a.step(np.arange(Lr),phase_count,where='mid',lw=3,color=blue);a.set_yticks([217,218]);a.set_ylim(216.5,218.5);save(f,'16','真实系数不必各相完全等长')
results={'versions':{'numpy':np.__version__,'scipy':scipy.__version__},'toy':{'x':x.tolist(),'h':h.tolist(),'u':u.tolist(),'v':v.tolist(),'y':y.tolist(),'counts':counts.tolist(),'phase':((m*M)%L).tolist(),'m3_products':p.tolist()},'converter':{'L':Lr,'M':Mr,'input_count':N,'mid_rate':fmid,'output_count':len(lib),'filter_length':len(hr),'group_delay_seconds':d0/fmid,'max_reference_error':err,'max_library_error':err2,'good_amplitudes':aa,'linear_amplitudes':ab,'fit_count':int(mask.sum()),'full_window_counts':theory,'phase_counts':phase_count.tolist()}}
(base/'results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
(base/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
