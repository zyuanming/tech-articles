from pathlib import Path
import json
from decimal import Decimal,localcontext
import numpy as np
import scipy
from scipy import signal as sg
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
base=Path(__file__).resolve().parent;assets=base/'assets';assets.mkdir(exist_ok=True)
N=10;W=.08;L=512
z,p,k=sg.butter(N,W,output='zpk');b,a=sg.zpk2tf(z,p,k);sos=sg.zpk2sos(z,p,k)
b32=b.astype(np.float32);a32=a.astype(np.float32);s32=sos.astype(np.float32)
x=np.zeros(L,np.float32);x[0]=1
yd=sg.lfilter(b32,a32,x);ys=sg.sosfilt(s32,x)
yd64=sg.lfilter(b,a,x.astype(float));ref=sg.sosfilt(sos,x.astype(float))
assert yd.dtype==ys.dtype==np.float32
def exact_filter(b,a,x):
 # Exact binary coefficient values, high-precision decimal arithmetic. Recurrence direct form I.
 bd=[Decimal.from_float(float(v)) for v in b];ad=[Decimal.from_float(float(v)) for v in a];y=[]
 for n in range(len(x)):
  v=sum((bd[i]*x[n-i] for i in range(min(n+1,len(bd)))),Decimal(0))
  v-=sum((ad[i]*y[n-i] for i in range(1,min(n+1,len(ad)))),Decimal(0))
  y.append(v/ad[0])
 return y
with localcontext() as ctx:
 ctx.prec=90;xd=[Decimal(int(v)) for v in x]
 de32=exact_filter(b32,a32,xd);de64=exact_filter(b,a,xd)
 ds64=xd
 for row in sos:ds64=exact_filter(row[:3],row[3:],ds64)
 ds32=xd
 for row in s32:ds32=exact_filter(row[:3],row[3:],ds32)
df32=np.array([float(v) for v in de32]);df64=np.array([float(v) for v in de64]);ds64f=np.array([float(v) for v in ds64]);ds32f=np.array([float(v) for v in ds32])
p32=np.roots(a32.astype(float));p64=np.roots(a)
section_poles=np.array([np.roots(r[3:].astype(float)) for r in s32])
w=np.linspace(0,np.pi,2049);_,h=sg.sosfreqz(sos,worN=w);_,h32=sg.sosfreqz(s32.astype(float),worN=w)
_,hb=sg.freqz(b32.astype(float),a32.astype(float),worN=w)
# frequency algebra evaluated on unit circle, not physical steady-state for unstable transfer function.
sweeps=[]
for nn in [4,6,8,10,12]:
 for ww in [.04,.08,.12,.2]:
  zz,pp,kk=sg.butter(nn,ww,output='zpk');bb,aa=sg.zpk2tf(zz,pp,kk);ss=sg.zpk2sos(zz,pp,kk).astype(np.float32)
  r=max(abs(np.roots(aa.astype(np.float32).astype(float))));rs=max(abs(v) for row in ss for v in np.roots(row[3:].astype(float)))
  sweeps.append(dict(order=nn,Wn=ww,direct_r=float(r),sos_r=float(rs)))
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);tf=FontProperties(fname=font.get_file(),size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#367b9f';green='#259887';orange='#ce6a31';gray='#dce3e6';purple='#8764a1'
meta=[]
def fg(title,sz=(7.2,4.5)):
 f,a=plt.subplots(figsize=sz,layout='constrained');a.set_title(title,fontproperties=tf,pad=12);return f,a
def save(f,num,role):
 path=assets/f'{num:02}.png';f.savefig(path,dpi=110);plt.close(f)
 with Image.open(path) as im:im.verify()
 with Image.open(path) as im:ww,hh=im.size
 meta.append(dict(path='assets/'+path.name,type='原创数值实验/教学图',role=role,width=ww,height=hh,minimum_font_px=23))
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def ablog(a,y,label,c):a.semilogy(np.maximum(np.abs(y),1e-16),label=label,color=c,lw=2)
def poleplot(a,pp,title=None):
 th=np.linspace(0,2*np.pi,361);a.plot(np.cos(th),np.sin(th),'--',color='#778794',lw=1.5);a.axhline(0,color=gray);a.axvline(0,color=gray)
 a.scatter(np.real(pp),np.imag(pp),color=blue,marker='x',s=90,lw=2);a.set_aspect('equal');a.set_xlim(-1.22,1.22);a.set_ylim(-1.22,1.22);a.set_xlabel('实部');a.set_ylabel('虚部')
def db(y):return 20*np.log10(np.maximum(abs(y),1e-12))
f,a0=fg('同一个设计，两个实际输出');ablog(a0,yd,'单段 float32',orange);ablog(a0,ys,'五节 float32',blue);a0.set_xlabel('样本序号');a0.set_ylabel('输出绝对值（对数）');a0.legend(prop=font);save(f,1,'同设计同输入实际512点输出绝对值，直接形式失稳和SOS衰减')
f,a0=fg('设计目标：低通且在0.08处约-3 dB');a0.plot(w/np.pi,db(h),color=blue,lw=3);a0.axvline(W,color=orange,ls='--');a0.scatter(W,-10*np.log10(2),color=orange,s=75);a0.set_xlim(0,.3);a0.set_ylim(-95,5);a0.set_xlabel('频率 / 奈奎斯特频率');a0.set_ylabel('幅度 (dB)');save(f,2,'原始SOS64频响，单独标设计截止点')
f,a0=fg('输入只有第0个样本为1');a0.stem(np.arange(16),x[:16],basefmt=' ',linefmt=blue,markerfmt='o');a0.set_xlabel('样本序号（前16点）');a0.set_ylabel('输入值');save(f,3,'512点单位冲激，前16样本展示')
f,a0=fg('一次反馈：0.8衰减，1.02增长');n=np.arange(100);a0.plot(.8**n,color=blue,label='p=0.8',lw=3);a0.plot(1.02**n,color=orange,label='p=1.02',lw=3);a0.set_xlabel('样本序号');a0.set_ylabel('输出');a0.legend(prop=font);save(f,4,'一阶单位冲激响应的精确数学模型')
f,a0=fg('设计极点均位于单位圆内',(7.2,5.8));poleplot(a0,p);save(f,5,'原始Butterworth设计复平面极点')
f,a0=fg('10阶分母11个系数的数量级');a0.semilogy(np.arange(11),abs(a),'-o',color=blue);a0.set_xlabel('系数下标 i');a0.set_ylabel('|a[i]|（对数）');a0.set_xticks(range(11));save(f,6,'直接形式分母展开系数绝对值')
f,a0=fg('float32只改动了分母系数末尾');err=abs(a32.astype(float)-a);a0.bar(np.arange(11),err,color=orange);a0.set_xlabel('系数下标 i');a0.set_ylabel('绝对误差');a0.set_xticks(range(11));save(f,7,'直接分母系数逐项舍入实际绝对误差')
f,a0=fg('舍入后：有极点已越过圆周',(7.2,5.8));poleplot(a0,p32);save(f,8,'float32量化分母作为精确系数求根')
f,a0=fg('极点半径改变：不只是最后一位');u=np.arange(10);a0.plot(u,np.sort(abs(p)),'-o',label='设计',color=blue);a0.plot(u,np.sort(abs(p32)),'-o',label='float32 展开分母',color=orange);a0.axhline(1,ls='--',c='#555555');a0.set_xlabel('按半径排序的极点序号');a0.set_ylabel('半径');a0.legend(prop=font,loc='upper left');save(f,9,'两个极点集分别按半径排序，超过1不稳定')
f,a0=fg('量化系数不变：90位运算也增长');ablog(a0,df32,'量化系数，90位十进制',purple);ablog(a0,yd,'float32 实际滤波',orange);a0.set_xlabel('样本序号');a0.set_ylabel('输出绝对值（对数）');a0.legend(prop=font,loc='upper left');save(f,10,'量化系数在90位十进制直接递推的冲激响应与float32运行')
f,a0=fg('64位单段实现：与SOS64的绝对误差');ablog(a0,yd64-ref,'直接形式64',orange);ablog(a0,ds64f-ref,'90位SOS64系数算术',blue);a0.set_xlabel('样本序号');a0.set_ylabel('绝对误差（对数）');a0.legend(prop=font,loc='upper right');save(f,11,'float64直接实现及高精度SOS与SOS64参考差异')
f,a0=fg('同一系统拆成五个二阶节',(7.2,3.4));a0.set_xlim(-.5,9.5);a0.set_ylim(0,2);a0.axis('off')
for i in range(5):
 X=0.2+i*1.85;a0.add_patch(Rectangle((X,.75),1.4,.65,fc=blue));text(a0,X+.7,1.075,f'H{i+1}',color='white',ha='center',va='center');text(a0,X+.7,.49,'2阶',ha='center')
 if i<4:a0.annotate('',(X+1.8,1.07),(X+1.43,1.07),arrowprops=dict(arrowstyle='->',color=orange,lw=2))
save(f,12,'5个实际二阶节串联代替10阶整段')
f,a0=fg('每个二阶节的两个极点',(7.2,6.2));th=np.linspace(0,2*np.pi,361);a0.plot(np.cos(th),np.sin(th),'--',color='#778794')
cols=[blue,orange,green,purple,'#a38730']
for i,(pp,c) in enumerate(zip(section_poles,cols)):a0.scatter(pp.real,pp.imag,marker='x',s=90,color=c,label=f'节{i+1}')
a0.set_xlim(.60,1.06);a0.set_ylim(-.3,.3);a0.set_aspect('equal');a0.set_xlabel('实部（局部放大）');a0.set_ylabel('虚部');a0.legend(prop=FontProperties(fname=font.get_file(),size=15),loc='upper center',bbox_to_anchor=(.5,-.17),ncol=5);save(f,13,'每节float32精确系数求根以及单位圆局部')
f,a0=fg('逐节舍入：最大极点半径仍小于1');radii=np.max(np.abs(section_poles),axis=1);a0.bar(np.arange(1,6),radii,color=cols);a0.axhline(1,ls='--',c='#555555');a0.set_ylim(.70,1.035);a0.set_xticks(range(1,6));a0.set_xlabel('节编号');a0.set_ylabel('最大极点半径')
for i,r in enumerate(radii):text(a0,i+1,r+.007,f'{r:.3f}',ha='center')
save(f,14,'五个二阶节最大极点半径，纵轴截断突出稳定裕度')
f,a0=fg('五节 float32冲激响应几乎重合');a0.plot(ys[:100],color=orange,lw=4,label='SOS32');a0.plot(ref[:100],color=blue,ls='--',lw=2,label='SOS64');a0.set_xlabel('前100个样本');a0.set_ylabel('输出');a0.legend(prop=font);save(f,15,'两个实际SOS实现前100样本的有符号响应')
f,a0=fg('本实验的两类二阶节误差');ablog(a0,ys-ref,'SOS32运行 vs SOS64',orange);ablog(a0,ds32f-ds64f,'仅系数舍入（90位）',blue);a0.set_xlabel('样本序号');a0.set_ylabel('绝对误差（对数）');a0.legend(prop=font,loc='upper right');save(f,16,'同一512点实验中SOS运行总差异与系数量化差异')
f,a0=fg('不同设计：单段float32的最大极点半径',(7.2,5.4));orders=[4,6,8,10,12];freqs=[.04,.08,.12,.2];mat=np.array([[next(s['direct_r'] for s in sweeps if s['order']==nn and s['Wn']==ww) for ww in freqs] for nn in orders]);a0.imshow(mat>1,cmap=matplotlib.colors.ListedColormap(['#91c5c2','#e6a47a']),vmin=0,vmax=1,aspect='auto')
for i in range(len(orders)):
 for j in range(len(freqs)):text(a0,j,i,f'{mat[i,j]:.3f}',ha='center',va='center')
a0.set_xticks(range(4),[str(v) for v in freqs]);a0.set_yticks(range(5),orders);a0.set_xlabel('归一化截止频率 Wn');a0.set_ylabel('阶数');save(f,17,'20组实际分母float32根半径，橙表示越1、绿小于1')
def complex_list(arr):return [[float(v.real),float(v.imag)] for v in np.ravel(arr)]
res={'scipy':scipy.__version__,'numpy':np.__version__,'N':N,'Wn':W,'samples':L,'a64':a.tolist(),'b64':b.tolist(),'a32':a32.tolist(),'b32':b32.tolist(),'sos64':sos.tolist(),'sos32':s32.tolist(),'design_poles':complex_list(p),'a32_poles':complex_list(p32),'a64_poles':complex_list(p64),'sos32_poles':complex_list(section_poles),'max_radii':{'design':float(max(abs(p))),'direct32':float(max(abs(p32))),'direct64':float(max(abs(p64))),'sos32':float(max(radii))},'direct32_outside':int((abs(p32)>1).sum()),'max_abs':{'direct32':float(max(abs(yd))),'decimal_direct32':float(max(abs(df32))),'sos32':float(max(abs(ys)))},'max_errors':{'direct64_vs_sos64':float(max(abs(yd64-ref))),'sos32_vs_sos64':float(max(abs(ys-ref))),'decimal_sos64_vs_sos64':float(max(abs(ds64f-ref))),'decimal_sos32_vs_decimal_sos64':float(max(abs(ds32f-ds64f)))},'sweeps':sweeps,'impulses':{k:v.tolist() for k,v in dict(direct32=yd,sos32=ys,direct64=yd64,sos64=ref,decimal_direct32=df32,decimal_direct64=df64,decimal_sos32=ds32f,decimal_sos64=ds64f).items()}}
(base/'results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print(res['max_radii'],res['direct32_outside'],res['max_abs'],res['max_errors'],sum(r['direct_r']>1 for r in sweeps),sum(r['sos_r']>1 for r in sweeps))
