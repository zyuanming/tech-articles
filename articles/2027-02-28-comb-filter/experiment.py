import numpy as np,json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from pathlib import Path
from PIL import Image
font_manager.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc').get_name(),'font.size':19,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
P=Path(__file__).parent;out=P/'assets';out.mkdir(exist_ok=True);meta=[]
BLUE='#225c89';RED='#ba4548';GREEN='#248875'
def end(fig,n,role):
 fig.tight_layout(pad=1.2);p=out/f'{n:02d}.png';fig.savefig(p,dpi=140,facecolor='white');plt.close(fig)
 with Image.open(p) as im:meta.append({'path':f'assets/{p.name}','width':im.width,'height':im.height,'role':role,'minimum_font_px':25,'type':'原创计算图'})
f=np.linspace(0,4000,801)
def H(f,delay=.001,a=1):return abs(1+a*np.exp(-2j*np.pi*f*delay))
fig,ax=plt.subplots(figsize=(7,4.5));ax.plot(f,H(f),lw=3,c=BLUE);ax.scatter([500,1500,2500,3500],[0]*4,c=RED,s=90,zorder=4);ax.set(xlabel='频率（Hz）',ylabel='相对于一路的幅度',title='延迟1毫秒，幅频响应出现零点',ylim=(-.08,2.1));end(fig,1,'梳状频率响应')
fig,ax=plt.subplots(figsize=(6,4.3));ax.scatter([0,1,1.343],[0,0,0],s=[220,160,160],c=[RED,BLUE,GREEN]);ax.annotate('声源',(0,0),xytext=(0,.23),ha='center',arrowprops={'arrowstyle':'->'});ax.annotate('话筒A',(1,0),xytext=(.85,-.24),ha='center',arrowprops={'arrowstyle':'->'});ax.annotate('话筒B',(1.343,0),xytext=(1.5,.24),ha='center',arrowprops={'arrowstyle':'->'});ax.annotate('',xy=(1,-.34),xytext=(0,-.34),arrowprops={'arrowstyle':'<->','color':BLUE});ax.text(.5,-.43,'1.000 m',ha='center',color=BLUE,fontsize=16);ax.annotate('',xy=(1.343,.10),xytext=(0,.10),arrowprops={'arrowstyle':'<->','color':GREEN});ax.text(.67,.14,'1.343 m',ha='center',color=GREEN,fontsize=16);ax.set(xlim=(-.2,1.75),ylim=(-.55,.5),xlabel='距离（m）',yticks=[],title='同一声源、两条不同长度的传播路径');end(fig,2,'物理路径差')
t=np.linspace(0,.006,481)
fig,ax=plt.subplots(figsize=(7,4.2));ax.plot(t*1e3,np.sin(2*np.pi*500*t),label='A原始波',c=BLUE,lw=3);ax.plot(t*1e3,np.sin(2*np.pi*500*(t-.001)),label='B晚1ms',c=RED,lw=2);ax.set(xlabel='时间（ms）',ylabel='幅度',title='500Hz 的周期是2毫秒');ax.legend();end(fig,3,'半周期错位')
fig,ax=plt.subplots(figsize=(7,4.2));x=np.sin(2*np.pi*500*t);z=np.sin(2*np.pi*500*(t-.001));ax.plot(t*1e3,x+z,c=GREEN,lw=3,label='相加后的信号');ax.set(xlabel='时间（ms）',ylabel='幅度',ylim=(-2,2),title='500Hz：相反波形抵消');ax.legend();end(fig,4,'稳态相消')
fig,ax=plt.subplots(figsize=(7,4.2));x=np.sin(2*np.pi*1000*t);z=np.sin(2*np.pi*1000*(t-.001));ax.plot(t*1e3,x,c=BLUE,label='一路',lw=2.5);ax.plot(t*1e3,x+z,c=GREEN,label='两路相加',lw=3);ax.set(xlabel='时间（ms）',ylabel='幅度',title='1000Hz：延迟刚好一整个周期');ax.legend();end(fig,5,'稳态增强')
fig,ax=plt.subplots(figsize=(7,4.2));x=np.sin(2*np.pi*250*t);z=np.sin(2*np.pi*250*(t-.001));ax.plot(t*1e3,x,c=BLUE,label='一路',lw=2);ax.plot(t*1e3,z,c=RED,label='晚1ms',lw=2);ax.plot(t*1e3,x+z,c=GREEN,label='相加',lw=3);ax.set(xlabel='时间（ms）',ylabel='幅度',title='250Hz：错开四分之一周期');ax.legend(loc='lower left');end(fig,6,'部分增强')
fig,ax=plt.subplots(figsize=(7,4.5));theta=np.linspace(0,2*np.pi,361);ax.plot(theta/np.pi,2*abs(np.cos(theta/2)),lw=3,c=BLUE);ax.set(xticks=[0,.5,1,1.5,2],xlabel='相位差（π的倍数）',ylabel='两路合成幅度',title='相差半圈抵消，相差整圈增强');end(fig,7,'相位差与合成振幅')
fig,ax=plt.subplots(figsize=(6,5));a=np.pi/2;v=np.array([1.,0]);w=np.array([np.cos(a),np.sin(a)]);ax.quiver([0,1,0],[0,0,0],[1,w[0],1+w[0]],[0,w[1],w[1]],angles='xy',scale_units='xy',scale=1,color=[BLUE,RED,GREEN],width=.018);ax.text(.45,-.2,'A=1');ax.text(1.06,.45,'B=1');ax.text(.14,.65,'合成√2',color=GREEN);ax.set(xlim=(-.2,1.5),ylim=(-.35,1.4),aspect='equal',title='250Hz：两根等长相量相差90°');end(fig,8,'向量和的几何解释')
fig,ax=plt.subplots(figsize=(7,4));ax.stem([0,48],[1,1],basefmt=' ');ax.set(xlabel='样本编号（48kHz）',ylabel='脉冲响应',title='数字滤波器只需两个非零抽头',xlim=(-3,65),ylim=(0,1.2));end(fig,9,'48样本延迟FIR')
fs=48000;n=48000;freqs=[250,500,750,1000,1500,2000];tt=np.arange(n)/fs;x=sum(np.sin(2*np.pi*k*tt) for k in freqs)/6;y=x+np.roll(x,48)
# circular composition, all tones integer cycles
amps=lambda x:2*abs(np.fft.rfft(x))[freqs]/n
before=amps(x);after=amps(y)
fig,ax=plt.subplots(figsize=(7,4.5));p0=np.arange(len(freqs));ax.bar(p0-.18,before,.36,label='一路',color=BLUE);ax.bar(p0+.18,after,.36,label='两路和',color=GREEN);ax.set(xticks=p0,xticklabels=list(map(str,freqs)),xlabel='正弦成分（Hz）',ylabel='FFT单边幅度',title='同一组合信号实算：500、1500Hz消失');ax.legend();end(fig,10,'实际FFT验证')
fig,ax=plt.subplots(figsize=(7,4.5));ax.plot(f,H(f,.001),label='1ms',lw=3);ax.plot(f,H(f,.002),label='2ms',lw=2);ax.set(xlabel='频率（Hz）',ylabel='相对于一路的幅度',title='改变延迟，齿的间距也改变');ax.legend();end(fig,11,'两种延迟频响')
fig,ax=plt.subplots(figsize=(7,4.5));ax.plot(f,H(f,.001,1),label='B幅度=1',lw=3);ax.plot(f,H(f,.001,.5),label='B幅度=0.5',lw=2);ax.set(xlabel='频率（Hz）',ylabel='相对于A的幅度',title='两路强度不等时，谷底不再为零');ax.legend();end(fig,12,'幅度比反例')
fig,ax=plt.subplots(figsize=(7,4.5));ax.plot(f,H(f,.001,1),label='相加',lw=3);ax.plot(f,H(f,.001,-1),label='一路反号后相加',lw=2);ax.set(xlabel='频率（Hz）',ylabel='相对于一路的幅度',title='反转极性会交换峰谷，不会消除梳状');ax.legend();end(fig,13,'极性反转')
x0=np.zeros(3000);x0[100:220]=np.hanning(120);y0=x0.copy();y0[480:]+=x0[:-480]
fig,ax=plt.subplots(figsize=(7,4));ax.plot(np.arange(1000)/fs*1000,y0[:1000],c=GREEN,lw=2.5);ax.set(xlabel='时间（ms）',ylabel='幅度',title='短脉冲加10ms延迟：两个分开的响应');end(fig,14,'非稳态脉冲反例')
fig,ax=plt.subplots(figsize=(7,4.5));ax.plot(f,H(f,.001),label='未校齐',lw=3);ax.plot(f,H(f,0),label='理想完全校齐',ls='--',lw=3);ax.set(xlabel='频率（Hz）',ylabel='相对幅度',title='对齐后，幅频响应不再有周期谷');ax.legend();end(fig,15,'时间对齐控制')
data={'fs':fs,'delay_samples':48,'tones':freqs,'before':before.tolist(),'after':after.tolist(),'expected':(before*H(np.array(freqs))).tolist(),'max_diff':float(np.max(abs(after-before*H(np.array(freqs))))),'first_null_hz':500,'first_2ms_null_hz':250,'path_difference_m':.343}
(P/'results.json').write_text(json.dumps(data,indent=2));(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2));print(data)
