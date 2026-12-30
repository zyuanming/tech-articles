"""Pure numerical finite sequences. FFT overlap-add, independent direct sums."""
from pathlib import Path
import json,math,numpy as np,scipy
from scipy import signal
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
from PIL import Image
P=Path(__file__).resolve().parent;O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';assert Path(font).exists()
font_manager.fontManager.addfont(font);plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
BLUE='#176b91';ORANGE='#ad5b29';GREEN='#237b5b';RED='#a53c46';GRAY='#687480';PURPLE='#7b579b'
x=np.array([1,2,0,3,4,1,2,0,3,2],float);h=np.array([1,2,1],float);L=4;M=len(h);K=8
def direct(a,b):
 # Independent gather definition; no FFT, no block structure.
 return np.array([math.fsum(float(a[n-j])*float(b[j]) for j in range(len(b)) if 0<=n-j<len(a)) for n in range(len(a)+len(b)-1)])
def ola(a,b,L,K=None):
 if K is None:K=1<<(L+len(b)-2).bit_length()
 assert K>=L+len(b)-1
 H=np.fft.rfft(b,n=K);y=np.zeros(len(a)+len(b)-1);parts=[]
 for s in range(0,len(a),L):
  v=a[s:s+L];z=np.fft.irfft(np.fft.rfft(v,n=K)*H,n=K)[:len(v)+len(b)-1]
  y[s:s+len(z)]+=z;parts.append((s,z.copy()))
 return y,parts
y=direct(x,h);out,parts=ola(x,h,L,K);assert np.max(np.abs(out-y))<1e-12
# Broken versions; preserve final tail to isolate mid-block truncation.
wrong=np.zeros_like(y);wrong_cyclic=np.zeros_like(y)
for i,(s,z) in enumerate(parts):
 keep=len(z) if i==len(parts)-1 else L;wrong[s:s+keep]=z[:keep]
 v=x[s:s+L];cy=np.fft.irfft(np.fft.rfft(v,n=L)*np.fft.rfft(h,n=L),n=L)
 take=len(v)+M-1 if i==len(parts)-1 else L;wrong_cyclic[s:s+take]=cy[:take]
first=direct(x[:L],h);cyc=np.fft.irfft(np.fft.rfft(x[:L],n=L)*np.fft.rfft(h,n=L),n=L)
fold=np.zeros(L)
for k,v in enumerate(first):fold[k%L]+=v
assert np.allclose(cyc,fold)
minK=L+M-1;minout,_=ola(x,h,L,minK)
assert np.allclose(minout,y)
fullfft=np.fft.irfft(np.fft.rfft(x,n=len(y))*np.fft.rfft(h,n=len(y)),n=len(y))
assert np.allclose(fullfft,y)
# Longer filter than block: overlapping support can span several adjacent blocks.
xm=np.array([1,2,3,4,5,6],float);hm=np.array([1,1,1,1,1],float);om,mp=ola(xm,hm,2,8);ym=direct(xm,hm);assert np.allclose(om,ym)
contri4=[float(z[4-s]) for s,z in mp if s<=4<s+len(z)]
# Fixed random tests include short/tail, minimal and power-of-two FFT sizes, edge cases.
rng=np.random.default_rng(20261231)
cases=[(1,1,1),(1,5,4),(2,5,1),(7,9,2),(10,3,4),(13,1,5),(17,7,4),(64,9,16),(101,33,8),(128,17,32),(255,65,63),(513,13,128),(1024,129,64)]
checks=[];float_values=0
single_point_k5=None
for n,m,l in cases:
 a=rng.normal(size=n);b=rng.normal(size=m);r=direct(a,b)
 if (n,m,l)==(1,5,4):
  q,_=ola(a,b,1,5);single_point_k5={"actual_input_length":1,"M":5,"K":5,"max_abs_error":float(np.max(np.abs(q-r)))}
  assert single_point_k5["max_abs_error"]<1e-10
 for method,k in [('min',l+m-1),('pow2',1<<(l+m-2).bit_length())]:
  o,_=ola(a,b,l,k);ref=signal.oaconvolve(a,b,mode='full')
  error=float(np.max(np.abs(r-o)));other=float(np.max(np.abs(r-ref)))
  assert error<1e-10 and other<1e-10
  checks.append({'n':n,'m':m,'l':l,'K':k,'method':method,'max_abs_error':error,'scipy_max_error':other,'points':len(r)});float_values+=len(r)
# Frequency multiplication witness at k=1; complex numbers retained.
X=np.fft.rfft(x[:L],n=K);H=np.fft.rfft(h,n=K);Z=X*H
def cq(z):return [float(z.real),float(z.imag)]
work=[]
for l in [64,128,256,512,1024]:
 k=1<<(l+65-2).bit_length();b=math.ceil(4096/l);work.append({'L':l,'K':k,'blocks':b,'transform_proxy':int((2*b+1)*k*math.log2(k))})
R={'x':x.tolist(),'h':h.tolist(),'L':L,'M':M,'K':K,'direct':y.tolist(),'ola':out.tolist(),'parts':[{'offset':s,'values':z.tolist()} for s,z in parts],'wrong_truncated':wrong.tolist(),'wrong_cyclic':wrong_cyclic.tolist(),'error_convention':'direct_minus_incorrect','truncation_error':(y-wrong).tolist(),'cyclic_error':(y-wrong_cyclic).tolist(),'single_point_actual_K5':single_point_k5,'first_linear':first.tolist(),'first_cyclic':cyc.tolist(),'first_fold':fold.tolist(),'min_K_error':float(np.max(np.abs(y-minout))),'main_ola_error':float(np.max(np.abs(y-out))),'full_fft_error':float(np.max(np.abs(y-fullfft))),'frequency_bin_1':{'X':cq(X[1]),'H':cq(H[1]),'Y':cq(Z[1])},'multi_overlap':{'x':xm.tolist(),'h':hm.tolist(),'parts':[{'offset':s,'values':z.tolist()} for s,z in mp],'y':ym.tolist(),'n4_contributions':contri4},'random':{'seed':20261231,'cases':checks,'total_values':float_values,'max_abs_error':max(t['max_abs_error'] for t in checks),'scipy_max_error':max(t['scipy_max_error'] for t in checks)},'work_proxy':work,'versions':{'numpy':np.__version__,'scipy':scipy.__version__,'matplotlib':matplotlib.__version__}}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in R.items() if k!='random'},ensure_ascii=False,indent=2));print({k:v for k,v in R['random'].items() if k!='cases'})
meta=[]
def fig(title,x='',y='',size=(6,4.0)):
 f,a=plt.subplots(figsize=size);a.set(xlabel=x,ylabel=y);a.set_title(title,pad=12);a.grid(alpha=.14);return f,a
def blank(title,size=(6,3.6)):
 f,a=fig(title,size=size);a.set(xlim=(0,1),ylim=(0,1));a.axis('off');return f,a
def end(f,i,role):
 f.tight_layout(pad=.8);p=O/f'{i:02}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
 with Image.open(p) as im:im.load();meta.append({'path':'assets/'+p.name,'width':im.width,'height':im.height,'role':role,'type':'原创有限离散序列的真实数值实验图','minimum_font_px':33})
def stem(a,n,v,col=BLUE,label=None):
 a.vlines(n,0,v,color=col,lw=2.4);a.scatter(n,v,s=38,c=col,label=label)
def cells(a,values,yy=.5,x0=.06,w=.88,h=.16,label_indices=None,colors=None):
 step=w/len(values)
 for i,v in enumerate(values):
  x1=x0+i*step;col=colors[i] if colors else BLUE
  a.add_patch(Rectangle((x1,yy-h/2),step-.006,h,facecolor='#edf3f5' if col!=GRAY else '#f6f6f6',edgecolor=col,lw=1.6))
  a.text(x1+(step-.006)/2,yy,f'{v:g}' if isinstance(v,(int,float,np.floating)) else v,ha='center',va='center',fontsize=20,color=col)
  if label_indices is not None:a.text(x1+(step-.006)/2,yy+h/2+.06,str(label_indices[i]),ha='center',color=GRAY,fontsize=17)
 return [x0+i*step+(step-.006)/2 for i in range(len(values))]
# 01 actual result vs no overlap, immediately visible
f,a=fig('同一输入：切缝处少了贡献','输出序号 n','输出值');a.plot(y,'o-',c=BLUE,lw=2.4,label='正确卷积');a.plot(wrong,'s--',c=ORANGE,lw=2.1,label='分块后截尾');a.axvline(4,c=GRAY,ls=':');a.axvline(8,c=GRAY,ls=':');a.set(xticks=range(len(y)),ylim=(-.2,13.3));a.legend(fontsize=17,frameon=False);end(f,1,'同一信号正确结果与丢掉块尾错误输出')
# 02 actual values source and filter
f,axs=plt.subplots(2,1,figsize=(6,5.1));stem(axs[0],range(len(x)),x);axs[0].set(title='输入 x：10 项',ylabel='数值',xticks=range(len(x)),ylim=(0,4.6));stem(axs[1],range(M),h,GREEN);axs[1].set(title='滤波器 h：3 个系数',ylabel='系数',xlabel='序号',xticks=range(M),ylim=(0,2.4));end(f,2,'贯穿示例输入和FIR系数')
# 03 one input sample contribution
f,a=fig('x[3]=3 的贡献延续至 n=5','输出序号 n','贡献值');stem(a,[3,4,5],3*h,ORANGE);a.set(xlim=(0,8),xticks=range(9),ylim=(0,7));[a.text(i,v+.25,f'{v:g}',ha='center') for i,v in zip([3,4,5],3*h)];end(f,3,'单输入样本缩放平移有限脉冲响应')
# 04 hand compute n4
f,a=blank('输出 y[4] 由三个位置共同决定')
cells(a,[0,3,4],yy=.76,w=.65,x0=.18,label_indices=[2,3,4]);cells(a,[1,2,1],yy=.41,w=.65,x0=.18,colors=[GREEN]*3)
a.text(.05,.76,'x',fontsize=20,va='center');a.text(.05,.41,'h',fontsize=20,va='center')
a.text(.5,.12,'0×1 + 3×2 + 4×1 = 10',ha='center',color=ORANGE,fontsize=21);end(f,4,'直接卷积手算跨块输出n4')
# 05 true split
f,a=blank('输入分块：4、4、2 项',size=(6,3.0));cells(a,x,yy=.50,label_indices=list(range(len(x))),colors=[BLUE]*4+[GREEN]*4+[ORANGE]*2);a.text(.24,.22,'块 0',ha='center',color=BLUE);a.text(.59,.22,'块 1',ha='center',color=GREEN);a.text(.86,.22,'块 2',ha='center',color=ORANGE);end(f,5,'原始输入不重叠分成三块')
# 06 actual local convolution lengths
f,a=blank('各块卷积结果，比输入块长',size=(6,4.3))
for yy,(s,z),c in zip([.76,.46,.16],parts,[BLUE,GREEN,ORANGE]):
 a.text(.04,yy,f'块 {s//L}',va='center',color=c,fontsize=17);cells(a,np.rint(z).astype(int),yy=yy,x0=.23,w=.68*len(z)/6,colors=[c]*len(z),h=.16)
end(f,6,'每块实际卷积6、6、4项的局部排列')
# 07 support by global coordinates
f,a=fig('把各块放回原来的时间位置','全局输出序号','',size=(6,3.5));a.set(xlim=(-.4,11.4),ylim=(-.4,2.5),yticks=[0,1,2],yticklabels=['块 2','块 1','块 0'],xticks=range(12))
for j,(s,z) in enumerate(parts):
 pos=np.arange(s,s+len(z));a.plot(pos,np.full_like(pos,2-j),color=[BLUE,GREEN,ORANGE][j],lw=4,marker='o')
a.axvspan(3.8,5.2,color=PURPLE,alpha=.12);a.axvspan(7.8,9.2,color=PURPLE,alpha=.12);end(f,7,'真实各块输出全局支持范围与两段相交')
# 08 overlap numeric
f,a=blank('两个块在 n=4、5 的贡献相加',size=(6,4.0));rows=[('块0',parts[0][1][4:6],BLUE),('块1',parts[1][1][:2],GREEN),('合计',y[4:6],ORANGE)]
for yy,(lab,z,col) in zip([.78,.47,.16],rows):
 a.text(.06,yy,lab,va='center',color=col);cells(a,np.rint(z),yy=yy,x0=.36,w=.52,colors=[col]*2,label_indices=[4,5] if yy>.7 else None)
end(f,8,'实际重叠项6+4=10、3+9=12')
# 09 correct output vs direct at all bins
f,a=fig('重叠相加，与整段直接卷积一致','输出序号 n','输出值');stem(a,np.arange(len(y)),y,BLUE,label='直接卷积');a.scatter(np.arange(len(y)),out,facecolors='none',edgecolors=ORANGE,s=90,linewidths=2,label='OLA');a.set(xticks=range(len(y)),ylim=(0,13.3));a.legend(fontsize=17,frameon=False);end(f,9,'全12项实际OLA与独立直接序列匹配')
# 10 error of truncation
f,a=fig('不相加，只在切缝附近付出代价','输出序号 n','正确值 − 错误值');stem(a,np.arange(len(y)),y-wrong,RED);a.set(xticks=range(len(y)),ylim=(-.2,7));end(f,10,'截掉前中块尾部的正确值减错误值')
# 11 circular fold first
f,a=blank('FFT长度仅4：尾部绕回开头',size=(6,4.2));vals=np.rint(first);cells(a,vals,yy=.72,label_indices=list(range(6)),colors=[BLUE]*4+[ORANGE]*2)
cells(a,np.rint(cyc),yy=.23,x0=.06,w=.88*4/6,colors=[RED,RED,BLUE,BLUE]);a.annotate('',xy=(.135,.36),xytext=(.72,.60),arrowprops={'arrowstyle':'->','lw':2,'color':ORANGE,'connectionstyle':'arc3,rad=-.20'});a.annotate('',xy=(.282,.36),xytext=(.86,.60),arrowprops={'arrowstyle':'->','lw':2,'color':ORANGE,'connectionstyle':'arc3,rad=-.20'});end(f,11,'线性块尾6和3绕回前两格形成循环卷积')
# 12 cyclic whole mistaken vs correct
f,a=fig('循环折回后，错误跑到了块的开头','输出序号 n','正确值 − 错误值');stem(a,np.arange(len(y)),y-wrong_cyclic,ORANGE);a.axhline(0,c=GRAY);a.set(xticks=range(len(y)),ylim=(-7,7));end(f,12,'错误FFT长度4在分块输出全局的正确值减错误值')
# 13 padding
f,a=blank('补零到FFT长度8，足够容纳6项结果',size=(6,4.0))
for yy,lab,v,c in [(.73,'输入',np.r_[x[:4],np.zeros(4)],BLUE),(.29,'滤波器',np.r_[h,np.zeros(5)],GREEN)]:
 a.text(.06,yy+.21,lab,color=c,fontsize=18);cells(a,v,yy=yy,colors=[c]*(4 if yy>.5 else 3)+[GRAY]*(4 if yy>.5 else 5))
end(f,13,'同长度8的实际输入及滤波器补零示意')
# 14 frequency product witness
f,a=blank('频率格 k=1：乘的是完整复数',size=(6,4.3))
def zstr(z):return f'{z.real:+.3f} {z.imag:+.3f}i'
for yy,lab,z,col in [(.81,'X[1]',X[1],BLUE),(.51,'H[1]',H[1],GREEN),(.18,'Y[1]',Z[1],ORANGE)]:
 a.text(.10,yy,lab,color=col,va='center',fontsize=20);a.text(.58,yy,zstr(z),color=col,ha='center',va='center',fontsize=22)
a.text(.47,.66,'×',ha='center',color=GRAY,fontsize=22);a.text(.47,.35,'=',ha='center',color=GRAY,fontsize=22);end(f,14,'一次真实复数FFT频率格乘积')
# 15 last block tail
f,a=fig('最后一块只有两项，仍有两项滤波尾部','全局输出序号 n','该块贡献');s,z=parts[-1];stem(a,np.arange(s,s+len(z)),z,ORANGE);a.axvspan(9.5,11.5,color=PURPLE,alpha=.13);a.set(xlim=(7.5,11.5),xticks=[8,9,10,11],ylim=(0,9));[a.text(i,v+.3,f'{v:g}',ha='center') for i,v in zip(range(s,s+len(z)),z)];end(f,15,'末块短输入2项与完整4项输出')
# 16 streaming release timeline main
f,a=fig('每得到一块，已确定的部分就可输出','全局输出序号 n','',size=(6,3.7));a.set(xlim=(-.4,11.5),ylim=(-.5,2.6),yticks=[0,1,2],yticklabels=['EOF','块1后','块0后'],xticks=range(12))
for row,ready,last in [(2,4,6),(1,8,10),(0,12,12)]:
 a.plot(range(ready),[row]*ready,'o-',c=GREEN,lw=3)
 if last>ready:a.plot(range(ready,last),[row]*(last-ready),'o-',c=ORANGE,lw=3)
a.text(7.2,2.3,'橙：待后块',fontsize=17,color=ORANGE);a.text(6.5,.45,'绿：可输出',fontsize=17,color=GREEN);end(f,16,'主例分块完成后可输出范围与暂存尾项')
# 17 multiple overlaps actual
f,a=fig('滤波器长于块：一个位置可叠三块','全局输出序号','',size=(6,3.8));a.set(xlim=(-.4,9.4),ylim=(-.5,2.5),yticks=[0,1,2],yticklabels=['块2','块1','块0'],xticks=range(10));a.axvline(4,c=RED,ls='--')
for j,(s,z) in enumerate(mp):
 idx=np.arange(s,s+len(z));a.plot(idx,np.full_like(idx,2-j),'o-',c=[BLUE,GREEN,ORANGE][j],lw=2.5)
 a.text(4.30,2-j+.22,f'{float(z[4-s]):g}',c=[BLUE,GREEN,ORANGE][j],fontsize=19)
end(f,17,'另一例L2 M5在n4实际三块贡献')
# 18 independent validation across case groups
f,a=fig('26组 FFT 实验与直接卷积的误差','测试编号','最大绝对误差');errs=[t['max_abs_error'] for t in checks];floor=1e-16;a.semilogy(range(1,len(errs)+1),np.maximum(errs,floor),'o-',c=GREEN,lw=1.7);a.axhline(floor,c=GRAY,ls=':');a.set(xticks=[1,5,10,15,20,26]);end(f,18,'13组固定随机长度各两种K的实际最大误差')
# 19 theoretical work proxy
f,a=fig('块长改变，变换长度和次数一起变','输入块长 L','FFT工作量代理');ls=[d['L'] for d in work];vals=[d['transform_proxy'] for d in work];a.plot(ls,vals,'o-',c=BLUE,lw=2.5);a.set(xscale='log',xticks=ls,xticklabels=list(map(str,ls)));end(f,19,'4096项与65系数下基于Klog2K的非计时模型')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
