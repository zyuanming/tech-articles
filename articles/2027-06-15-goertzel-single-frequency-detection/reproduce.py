"""Original numerical Goertzel experiment. No audio is created or played."""
from pathlib import Path
import os,math,json,cmath
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next(f for f in [os.getenv('GOERTZEL_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file())
def integer(v,lo,hi):
    if isinstance(v,(bool,np.bool_)) or not isinstance(v,(int,np.integer)):raise ValueError('integer required')
    v=int(v)
    if not lo<=v<=hi:raise ValueError('integer bounds')
    return v
def real(v,lo,hi):
    if isinstance(v,(bool,np.bool_)) or not isinstance(v,(int,float,np.integer,np.floating)):raise ValueError('finite real scalar required')
    if isinstance(v,np.integer):v=int(v)
    if not lo<=v<=hi:raise ValueError('real bounds')
    v=float(v)
    if not math.isfinite(v) or not lo<=v<=hi:raise ValueError('finite real scalar required')
    return v
def goertzel(samples,fs,f):
    fs=integer(fs,1,10**6);f=real(f,0,fs/2)
    try:it=iter(samples)
    except TypeError as e:raise ValueError('iterable required') from e
    w=2*math.pi*(f/fs);coef=2*math.cos(w);s1=s2=0.;n=0
    edge=f==0 or f==fs/2
    for a in it:
        if n==65536:raise ValueError('too many samples')
        x=real(a,-1e6,1e6)
        if edge:
            # simple signed sum at DC/Nyquist, no second-order cancellation
            s1+=x if f==0 or n%2==0 else -x
        else:
            s=x+coef*s1-s2;s2,s1=s1,s
        n+=1
    if n==0:raise ValueError('empty samples')
    if edge:return complex(s1,0),n
    y=complex(s1-math.cos(w)*s2,math.sin(w)*s2)
    return y*cmath.exp(-1j*w*(n-1)),n
def direct(x,fs,f):
    # Separate direct complex Fourier sum, high-quality fsum on each real/imag component.
    if f==0:return complex(math.fsum(x),0)
    if f==fs/2:return complex(math.fsum(a if k%2==0 else -a for k,a in enumerate(x)),0)
    w=2*math.pi*(f/fs)
    return complex(math.fsum(a*math.cos(w*k) for k,a in enumerate(x)),math.fsum(-a*math.sin(w*k) for k,a in enumerate(x)))
def pair(z):return [float(z.real),float(z.imag)]
def amp(z,n,fs,f):return abs(z)/n*(1 if f==0 or f==fs/2 else 2)
def window_amp(a,weights,fs,f):
    sw=math.fsum(weights)
    if sw<=0:raise ValueError('window weight sum must be positive')
    z,n=goertzel(a*weights,fs,f)
    return abs(z)/sw*(1 if f==0 or f==fs/2 else 2)
assert np.array_equal(np.hanning(2),[0,0]) and np.array_equal(np.hanning(3),[0,1,0])
try:window_amp(np.ones(2),np.hanning(2),8,2)
except ValueError:pass
else:raise AssertionError('zero window sum accepted')
assert abs(window_amp(np.ones(3),np.hanning(3),8,2)-2)<1e-14
endpoint_cancel=[1e6,1e-12,-1e6]
endpoint_actual=goertzel(endpoint_cancel,8,0)[0].real;endpoint_ref=direct(endpoint_cancel,8,0).real
assert endpoint_actual==0 and endpoint_ref==1e-12
# Integer hand example, exact cosine values, ideal coefficient0.
x=[1,0,-1,0,1,0,-1,0];trace=[];s1=s2=0
for i,v in enumerate(x):
    t=v-s2;trace.append([i,v,t,s1]);s2,s1=s1,t
a,n=goertzel(iter(x),8,2);assert abs(a-4)<1e-12
sine=[0,1,0,-1,0,1,0,-1];b,_=goertzel(iter(sine),8,2);assert abs(b+4j)<1e-12
# Reference comparison: ordinary frequencies away from endpoints plus exact edge checks.
rng=np.random.default_rng(20270102);checks=0;maxerr=0.;fft_err=0.
for n in [1,2,7,8,31,64,127,256]:
 for trial in range(30):
    ar=rng.normal(0,1,n);fs=8000;f=float(rng.uniform(.03*fs,.47*fs))
    for hz in [f,0,fs/2,int(rng.integers(0,n//2+1))*fs/n]:
        z,_=goertzel((v for v in ar),fs,hz);q=direct(ar,fs,hz);e=abs(z-q);maxerr=max(maxerr,e);assert e<2e-9;checks+=1
    k=int(rng.integers(0,n//2+1));z,_=goertzel(ar,fs,k*fs/n);q=np.fft.fft(ar)[k];fft_err=max(fft_err,abs(z-q));assert abs(z-q)<2e-9
# Original numerical sensor signals. Off-grid finite projection vs FFT bins.
fs=8000;N=160;t=np.arange(N)/fs;f0=1230.;sig=.8*np.cos(2*np.pi*f0*t+.37)
grid=np.arange(1000,1451,5);vals=np.array([amp(goertzel(sig,fs,float(f))[0],N,fs,f) for f in grid])
bins=np.arange(20,30)*fs/N;binvals=np.array([amp(np.fft.fft(sig)[k],N,fs,k*fs/N) for k in range(20,30)])
exact=goertzel(sig,fs,f0)[0];direct_exact=direct(sig,fs,f0)
# Window and length: isolated sine 1250 Hz exact bin and off-grid; symmetric Hann.
window_results=[]
for nn in [64,160,640]:
 tt=np.arange(nn)/fs;xx=.8*np.cos(2*np.pi*f0*tt+.37);ww=np.hanning(nn)
 for kind,wv in [('rect',np.ones(nn)),('hann',ww)]:
    window_results.append({'N':nn,'window':kind,'estimate_at_1230':window_amp(xx,wv,fs,f0),'coherent_gain':float(wv.mean())})
nn=160;w=np.hanning(nn);freqs=np.arange(900,1561,5);rect=np.array([2*abs(goertzel(sig,fs,float(f))[0])/N for f in freqs]);hann=np.array([2*abs(goertzel(sig*w,fs,float(f))[0])/w.sum() for f in freqs])
# Numeric row/column frequency model: no generated audio file. Fixed numerical sequences.
low=[697,770,852,941];high=[1209,1336,1477,1633];targets=low+high
def scores(a):return [2*abs(goertzel(a,fs,f)[0])/len(a) for f in targets]
t=np.arange(320)/fs
test=.55*np.cos(2*np.pi*770*t+.3)+.45*np.cos(2*np.pi*1336*t-.4)
two=scores(test);one=scores(.55*np.cos(2*np.pi*770*t+.3));zero=scores(np.zeros_like(t))
noise_only=rng.normal(0,.35,len(t));noise=scores(noise_only)
# Winner-only rule; test numerical classifications, deliberately not a receiver.
classes=[]
for sigma in [0,.2,.5,1.,2.]:
    correct=0;trials=160
    for j in range(trials):
      lr=j%4;hc=(j//4)%4
      wave=.55*np.cos(2*np.pi*low[lr]*t+rng.uniform(-math.pi,math.pi))+.45*np.cos(2*np.pi*high[hc]*t+rng.uniform(-math.pi,math.pi))
      sc=scores(wave+rng.normal(0,sigma,len(t)));correct+=np.argmax(sc[:4])==lr and np.argmax(sc[4:])==hc
    classes.append({'noise_sigma':sigma,'correct':int(correct),'trials':trials})
# Endpoints/near-endpoint cancellation actual finite precision stress.
edge=[]
nn=65536;dc=np.ones(nn)
for f in [0,1e-7,1e-5,.001,.1,1.,4000.]:
    zz,_=goertzel(dc,fs,f);qq=direct(dc,fs,f);edge.append({'f':f,'abs_error':abs(zz-qq),'reference_magnitude':abs(qq)})
bad=[lambda:goertzel([],fs,1),lambda:goertzel([True],fs,1),lambda:goertzel([1j],fs,1),lambda:goertzel([[0]],fs,1),lambda:goertzel([float('nan')],fs,1),lambda:goertzel([1e7],fs,1),lambda:goertzel([0],False,0),lambda:goertzel([0],8000.5,0),lambda:goertzel([0],0,0),lambda:goertzel([0],fs,-1),lambda:goertzel([0],fs,4000.1),lambda:goertzel([0],fs,True),lambda:goertzel([0],fs,float('nan')),lambda:goertzel(1,fs,0),lambda:goertzel((0 for _ in range(65537)),fs,0)]
for fn in bad:
 try:fn()
 except ValueError:pass
 else:raise AssertionError('accepted invalid input')
ext=0
if np.finfo(np.longdouble).nmant>np.finfo(np.float64).nmant:
 for f in [np.nextafter(np.longdouble(0),np.longdouble(-1)),np.nextafter(np.longdouble(4000),np.longdouble(4001))]:
    try:goertzel([0],fs,f)
    except ValueError:ext+=1
    else:raise AssertionError('accepted extended out-of-range frequency')
assert goertzel([np.uint32(2)],np.uint64(8000),np.float64(0))==(2+0j,1)
r={'hand':{'x':x,'trace':trace,'cos_X':pair(a),'sin_X':pair(b)},'offgrid':{'N':N,'fs':fs,'f':f0,'goertzel_X':pair(exact),'direct_X':pair(direct_exact),'amp_at_f':amp(exact,N,fs,f0),'grid_peak_hz':float(grid[np.argmax(vals)]),'bin_peak_hz':float(bins[np.argmax(binvals)]),'bin_peak_amp':float(max(binvals))},'window':window_results,'two_frequency':{'low':low,'high':high,'two':two,'one':one,'zero':zero,'noise_only':noise,'classifications':classes},'edge':edge,'oracle':{'direct_checks':checks,'max_abs_error':maxerr,'fft_checks':240,'fft_max_abs_error':fft_err,'invalid':len(bad),'extended_invalid':ext,'hann_n2_rejected_n3_passed':True,'dc_sequential_cancellation':{'actual':endpoint_actual,'fsum':endpoint_ref}}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,1900),BG);self.d=ImageDraw.Draw(self.im);self.y=38;self.txt(40,self.y,title,43,INK);self.y+=74
    if sub:self.txt(40,self.y,sub,32,GRAY);self.y+=65
 def txt(self,x,y,t,size=36,color=INK,anchor=None):self.d.text((x,y),str(t),font=ImageFont.truetype(FONT,size),fill=color,anchor=anchor)
 def note(self,t,color=GRAY):self.txt(40,self.y,t,34,color);self.y+=58
 def line(self,xy,fill=GRAY,width=4):self.d.line(xy,fill=fill,width=width)
 def table(self,heads,rows,widths):
    for rowi,row in enumerate([heads]+rows):
      x=40
      if rowi%2:self.d.rectangle((40,self.y-4,920,self.y+53),fill=PALE)
      for val,w in zip(row,widths):self.txt(x+10,self.y,str(val),34,BLUE if not rowi else INK);x+=w
      self.y+=65
 def plot(self,x,series,xlabel,ylabel,ylim=None,marks=None,xticks=None):
    x=np.array(x);left,right,top,bot=120,910,self.y+60,self.y+435
    ymin,ymax=ylim or (min(float(np.min(v[0])) for v in series),max(float(np.max(v[0])) for v in series))
    if ymin==ymax:ymax=ymin+1
    X=lambda a:left+(a-x.min())/(x.max()-x.min())*(right-left)
    Y=lambda a:bot-(a-ymin)/(ymax-ymin)*(bot-top)
    for v in np.linspace(ymin,ymax,5):
      self.line([(left,Y(v)),(right,Y(v))],PALE,2);self.txt(left-10,Y(v),f'{v:.2g}',32,GRAY,'rm')
    for v in (np.linspace(x.min(),x.max(),5) if xticks is None else xticks):
      self.txt(X(v),bot+10,f'{v:.4g}',32,GRAY,'mt')
    self.line([(left,top),(left,bot),(right,bot)],GRAY,4);self.txt(left,top-45,ylabel,32,GRAY);self.txt(right,bot+56,xlabel,32,GRAY,'rt')
    for arr,color in series:self.line([(X(a),Y(b)) for a,b in zip(x,arr)],color,5)
    if marks:
      for xx,yy in marks:
        a,b=X(xx),Y(yy);self.d.ellipse((a-8,b-8,a+8,b+8),fill=ORANGE)
    self.y=bot+105
 def save(self,n,role):
    p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,self.y+28));im.save(HERE/p);meta.append({'path':p,'type':'原创数值信号与Goertzel实算图','role':role,'width':im.width,'height':im.height,'minimum_font_px':32})
s=Sheet('只想找一个频率，不必画整张频谱','人工1230 Hz数列；fs=8000 Hz。');s.plot(np.arange(56)/fs*1000,[(sig[:56],BLUE)],'时间 ms','数值',(-1,1));s.note('上图仅前56点；点间连线作示意。');s.plot(grid,[(vals,GREEN)],'检测频率 Hz','幅值估计',(0,.9));s.note('实际5 Hz检测网格的最高项在1230 Hz。');s.save(1,'人工输入以及实际局部频率投影')
s=Sheet('赫兹如何变为每步的转角','fs=8 Hz，f=2 Hz，ω=π/2 rad/采样。')
cx,cy=480,s.y+230;rad=160;s.d.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),outline=BLUE,width=4)
for j,(dx,dy) in enumerate([(1,0),(0,-1),(-1,0),(0,1)]):
 x0,y0=cx+rad*dx,cy+rad*dy;s.line([(cx,cy),(x0,y0)],GRAY,4);s.d.ellipse((x0-10,y0-10,x0+10,y0+10),fill=ORANGE);s.txt(x0+dx*46,y0+dy*38,str(j),38,ORANGE,'mm')
s.y+=455;s.note('每个采样转1/4圈；4个采样步构成周期。');s.save(2,'离散频率角度示意')
s=Sheet('8点手算：一个纯余弦数列','x=[1,0,−1,0,1,0,−1,0]');s.plot(np.arange(8),[(x,BLUE)],'采样下标 n','x[n]',(-1,1),list(enumerate(x)),xticks=range(8));s.note('恰好两个周期，目标DFT编号 k=2。');s.save(3,'八点手例曲线')
s=Sheet('直接傅里叶投影的八项','ω=π/2，分别乘 cos 与 −sin。');s.table(['n','x','实贡献','虚贡献'],[[i,v,int(round(v*math.cos(math.pi*i/2))),int(round(-v*math.sin(math.pi*i/2)))] for i,v in enumerate(x)],[170,180,250,250]);s.note('相加：X=4+0i。');s.save(4,'直接复数投影手算')
s=Sheet('从一次状态更新到下一次','二阶递推：每步只需前两项。');s.note('s = x + 2cos(ω)·s1 − s2',INK);s.table(['更新前','更新后'],[['s1 = s[n−1]','s1 = s[n]'],['s2 = s[n−2]','s2 = 原 s1']],[430,430]);s.note('初始 s1=s2=0；不能先覆盖旧 s1。');s.save(5,'流式状态更新')
s=Sheet('实际手算过程：系数为零','本例 2cos(π/2)=0，s[n]=x[n]−s[n−2]。');s.table(['n','x','新 s1','新 s2'],trace,[170,180,250,250]);s.note('最终 s1=0，s2=−4。');s.save(6,'八步递推手算')
s=Sheet('复数状态并不等于最终投影','Y=s1−exp(−iω)s2，X=exp(−iω(N−1))Y。');s.table(['量','手算结果'],[['Y','−4i'],['旋转因子','i'],['X','4']],[460,360]);s.note('若只求幅值，旋转不改变模长。');s.save(7,'最终复投影相位修正')
s=Sheet('余弦与正弦：模相同、相位不同','同一8点窗口与目标频率。');s.table(['数列','X','|X|'],[['余弦','4+0i','4'],['正弦','0−4i','4']],[280,290,270]);s.note('若只看平方模，两者都是16。');s.save(8,'实际相位区别')
s=Sheet('平方模不必保留完整复相位','|X|²=s1²+s2²−2cos(ω)s1s2。');s.table(['量','数值'],[['s1²',0],['s2²',16],['交叉项',0],['|X|²',16]],[440,400]);s.note('对于本例正频率，2|X|/N=1。');s.save(9,'功率表达式与手算归一')
s=Sheet('频率不必恰好是FFT格点','N=160，fs=8000 Hz，FFT间距50 Hz。');s.plot(grid,[(vals,BLUE)],'Hz','幅值估计',(0,.9),[(f,float(v)) for f,v in zip(bins,binvals) if grid.min()<=f<=grid.max()],xticks=[1000,1100,1200,1300,1400,1450]);s.note('蓝线：指定频率投影；橙点：FFT格点。');s.note('最高项分别为1230 Hz、1250 Hz。');s.save(10,'非格点真实投影及FFT采样')
s=Sheet('窗长与窗形改变附近频率的响应','同一1230 Hz余弦；N=160。');s.plot(freqs,[(rect,BLUE),(hann,ORANGE)],'检测频率 Hz','幅值估计',(0,.9));s.note('蓝：矩形窗；橙：对称 Hann 窗。');s.save(11,'窗函数实际旁瓣和主瓣')
s=Sheet('窗口变长，幅值估计怎样变化？','两种窗均除以其权重和，再乘2。');s.table(['N','窗','估计幅值'],[[z['N'],'矩形' if z['window']=='rect' else 'Hann',f"{z['estimate_at_1230']:.6f}"] for z in window_results],[220,300,330]);s.note('输入余弦幅值为0.8。');s.save(12,'不同窗长对应实际幅值')
s=Sheet('两个频率组：标准按键频率','Q.23 的名义频率，单位 Hz。');s.table(['低组','高组'],list(zip(low,high)),[440,420]);s.note('一个组合取低组一项和高组一项。');s.note('以下仅数值试验，不生成声音。');s.save(13,'标准两组频率数值')
s=Sheet('人工数列里确实有两种频率','770 Hz 与1336 Hz 数值余弦相加。');s.plot(np.arange(80)/fs*1000,[(test[:80],BLUE)],'时间 ms','数值',(-1.1,1.1));s.note('仅画前80个样本；点间连线作示意。');s.save(14,'双频人工数列')
s=Sheet('八个目标频率的实际投影','320样本；两组内分别取最大值。');s.table(['频率 Hz','双频幅值','单频幅值'],[[f,f'{a:.4f}',f'{b:.4f}'] for f,a,b in zip(targets,two,one)],[280,300,270]);s.note('单频也会在另一组得到最大项。');s.save(15,'两频与单频反例的完整八项数据')
s=Sheet('只选最大值，会把噪声也分类','一段人工独立高斯噪声与全零对照。');s.table(['频率 Hz','噪声幅值','全零'],[[f,f'{a:.4f}',f'{b:.1f}'] for f,a,b in zip(targets,noise,zero)],[280,300,270]);s.note('必须有独立的存在性/置信判据。');s.save(16,'噪声及零输入不能只取argmax')
s=Sheet('噪声增大，组合准确率会下降','每行160个原创数列；只取两组最大值。');s.table(['噪声σ','正确数','样本数'],[[a['noise_sigma'],a['correct'],a['trials']] for a in classes],[270,300,270]);s.note('不是电话接收器测试或标准合规证明。');s.save(17,'固定种子双频随机噪声实验')
s=Sheet('极靠近直流，二阶递推也会失准','65536个1；实际与直接复数参考比较。');s.table(['f (Hz)','参考模','绝对误差'],[[f"{a['f']:.1e}",f"{a['reference_magnitude']:.3e}",f"{a['abs_error']:.3e}"] for a in edge],[245,300,300]);s.note('DC与Nyquist本程序使用带符号求和。');s.save(18,'近端点浮点误差反例')
s=Sheet('独立复数求和与FFT核查','普通频率、整数格点、直流及Nyquist。');s.table(['验证','结果'],[['直接求和对照',checks],['最大绝对差',f'{maxerr:.2e}'],['FFT格点对照',240],['最大绝对差',f'{fft_err:.2e}'],['非法输入拒绝',len(bad)],['扩展精度越界拒绝',ext]],[550,300]);s.save(19,'独立参考及边界验证')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False))

