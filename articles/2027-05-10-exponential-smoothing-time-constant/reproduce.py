"""Scalar one-pole smoothing: deterministic educational experiments; no device measurements."""
from pathlib import Path
import os,math,json,decimal
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
def coefficient(dt,tau):
    if not (math.isfinite(dt) and math.isfinite(tau) and dt>=0 and tau>0):raise ValueError('finite dt>=0 and finite tau>0 required')
    return -math.expm1(-dt/tau)
def fixed(xs,a,y0=0.):
    if not math.isfinite(a) or not 0<=a<=1:raise ValueError('alpha')
    y=float(y0);ys=[y]
    for x in xs:
        y+=a*(float(x)-y);ys.append(y)
    return np.array(ys)
def variable(xs,dts,tau,y0=0.):
    if len(xs)!=len(dts):raise ValueError('length')
    coefficient(0.,tau)
    y=float(y0);ys=[y]
    for x,dt in zip(xs,dts):
        if not (math.isfinite(float(x)) and math.isfinite(y)):raise ValueError('finite values')
        a=coefficient(float(dt),tau);y+=a*(float(x)-y);ys.append(y)
    return np.array(ys)
def response(a,w):
    return a/(a+(1-a)*(2*np.sin(np.asarray(w)/2)**2+1j*np.sin(w)))
def cutoff(a,fs):
    if not (0<a<1) or a>2*(math.sqrt(2)-1):return None
    return fs/math.pi*math.asin(min(1.,a/(2*math.sqrt(1-a))))
TAU=.25;FS=[30,60,120];A=.1
fixed_runs={};timed={};summary={}
for fs in FS:
    t=np.arange(fs+1)/fs;al=coefficient(1/fs,TAU)
    yf=fixed(np.ones(fs),A);yt=variable(np.ones(fs),np.full(fs,1/fs),TAU)
    fixed_runs[fs]=(t,yf);timed[fs]=(t,yt)
    summary[str(fs)]={'fixed_alpha':A,'fixed_tau_s':-1/fs/math.log1p(-A),'fixed_y_at_half':float(yf[fs//2]),'time_alpha':al,'time_y_at_half':float(yt[fs//2]),'time_cutoff_hz':cutoff(al,fs),'fixed_cutoff_hz':cutoff(A,fs),'max_step_error':float(np.max(abs(yt-(-np.expm1(-t/TAU)))))}
# irregular partition with exact common anchors 0.25,0.5,0.75,1
ticks=np.array([0,1,5,7,15,21,30,31,34,41,50,60,64,80,85,90,92,100,101,111,120])
ti=ticks/120;di=np.diff(ti);yi=variable(np.ones(len(di)),di,TAU);yif=fixed(np.ones(len(di)),A)
# input holds at left of each interval; multi-target path with segments at known anchors
targets=np.array([1. if t<.25 else -.5 if t<.5 else .75 if t<.75 else 0. for t in ti[:-1]])
ym=variable(targets,di,TAU)
def integrated_oracle(xs,dts,tau,y0):
    # Direct closed-form integral over every held interval. No recurrence.
    T=np.r_[0.,np.cumsum(dts)]
    out=[float(y0)]
    for n in range(1,len(T)):
        tn=T[n];v=y0*math.exp(-tn/tau)
        for j in range(n):
            v+=xs[j]*(math.exp(-(tn-T[j+1])/tau)-math.exp(-(tn-T[j])/tau))
        out.append(v)
    return np.array(out)
assert np.max(abs(ym-integrated_oracle(targets,di,TAU,0)))<1e-12
# steady-state sinusoid compare measured projection and analytic complex response
fs=60;a=coefficient(1/fs,TAU);sins=[]
for f in [0.5,1.,3.,10.,25.]:
    n=np.arange(1,fs*40+1);xs=np.cos(2*np.pi*f*n/fs)
    ys=fixed(xs,a)[1:];q=n>=fs*20+1;c=np.exp(-2j*np.pi*f*n[q]/fs)
    real=2*np.mean(ys[q]*c);expected=response(a,2*np.pi*f/fs)
    sins.append({'frequency_hz':f,'measured_gain':float(abs(real)),'expected_gain':float(abs(expected)),'measured_phase_rad':float(np.angle(real)),'expected_phase_rad':float(np.angle(expected)),'complex_error':float(abs(real-expected))})
# white noise: independent normal input, exclude burn-in; use model values not device
rng=np.random.default_rng(874);noise=rng.normal(0,1,200000);nar=[]
for al in [.02,.1,.3,.8]:
    z=fixed(noise,al)[1001:];nar.append({'alpha':al,'measured_variance':float(np.var(z)),'theoretical_variance':al/(2-al)})
# short visual noise trace, actual deterministic generated signal + noise
nt=np.arange(301)/60;nx=.6+.25*np.sin(2*np.pi*.4*nt)+.12*noise[:301]
ny=fixed(nx[1:],a,nx[0])
# ramp and step down comparison for quick response vs smoothed
rt=np.arange(241)/120;rx=np.minimum(rt,1.);ry=variable(rx[:-1],np.diff(rt),TAU)
# independent integrated solution for random piecewise-constant inputs incl zero-duration segments
rng2=np.random.default_rng(294);e=0.;total=0;cases=120
for i in range(cases):
    n=int(rng2.integers(1,81));d=rng2.uniform(0,.08,n);d[::11]=0.;x=rng2.normal(size=n);tau=float(rng2.uniform(.01,2));y0=float(rng2.normal())
    y=variable(x,d,tau,y0);o=integrated_oracle(x,d,tau,y0);e=max(e,float(np.max(abs(y-o))));total+=len(y)
assert e<1e-12
# uniform convolution oracle
cu=0;cc=0
for al in [0.,.03,.2,.99,1.]:
 for _ in range(10):
    x=rng2.normal(size=60);y0=float(rng2.normal());y=fixed(x,al,y0)
    z=[y0]+[(1-al)**n*y0+sum(al*(1-al)**(n-i-1)*x[i] for i in range(n)) for n in range(1,len(x)+1)]
    cu=max(cu,float(np.max(abs(y-z))));cc+=len(y)
assert cu<1e-12
# exact Decimal computation of tiny coefficient vs naive double expression
decimal.getcontext().prec=70;tiny=[]
for r in [1e-4,1e-8,1e-12,1e-16,1e-20,1e-30]:
    q=float(decimal.Decimal(1)-(-decimal.Decimal(str(r))).exp())
    naive=1-math.exp(-r);stable=-math.expm1(-r)
    tiny.append({'ratio':r,'decimal':q,'naive':naive,'stable':stable,'naive_relative_error':abs(naive-q)/q,'stable_relative_error':abs(stable-q)/q})
assert coefficient(0,TAU)==0 and coefficient(1000,TAU)==1
# Stable small-alpha response and cutoff; near DC the cos/acos form loses significant digits.
critical=2*(math.sqrt(2)-1)
cutoff_checks=[]
for aa in [1e-20,1e-10,1e-8,critical,critical+1e-8,1.0]:
    fc=cutoff(aa,60.);dc=complex(response(aa,0.))
    assert dc==1+0j
    if aa<1e-7:
        # asymptotic fc~fs*alpha/(2*pi) with known first relative correction ~alpha/2
        assert fc>0 and abs(fc/(60*aa/(2*math.pi))-1)<max(1e-15,aa)
    if aa==critical:assert abs(fc-30.)<1e-6
    if aa>critical:assert fc is None
    gain=None if fc is None else float(abs(response(aa,2*math.pi*fc/60)))
    if gain is not None:assert abs(gain-1/math.sqrt(2))<1e-12
    cutoff_checks.append({'alpha':aa,'cutoff_hz':fc,'dc_gain':abs(dc),'gain_at_cutoff':gain})
# Target arrives at t1; using it retroactively applies it to wrong interval.
time_marks=np.array([0.,.25,.5])
correct_timing=variable([0.,1.],np.diff(time_marks),TAU)
retro_timing=variable([1.,1.],np.diff(time_marks),TAU)
assert np.allclose(correct_timing,[0.,0.,-math.expm1(-1)],rtol=0,atol=1e-15)
assert np.allclose(retro_timing,[0.,-math.expm1(-1),-math.expm1(-2)],rtol=0,atol=1e-15)
for dt,tau in [(-.1,TAU),(float('nan'),TAU),(float('inf'),TAU),(1,0),(1,-1),(1,float('inf')),(1,float('nan'))]:
    try:coefficient(dt,tau)
    except ValueError:pass
    else:raise AssertionError('invalid interval')
res={'tau_s':TAU,'rates':summary,'irregular_ticks':ticks.tolist(),'irregular_y':yi.tolist(),'irregular_fixed':yif.tolist(),'irregular_step_max_error':float(np.max(abs(yi-(-np.expm1(-ti/TAU))))),'irregular_multiple_target':{'input':targets.tolist(),'output':ym.tolist()},'ramp':{'y_at_1s':float(ry[120]),'y_at_1_25s':float(ry[150]),'y_at_2s':float(ry[240])},'sinusoidal':sins,'noise':nar,'tiny':tiny,'cutoff_checks':cutoff_checks,'target_timing':{'times':time_marks.tolist(),'correct':correct_timing.tolist(),'retroactive':retro_timing.tolist()},'oracle':{'variable_cases':cases,'variable_values':total,'variable_max_error':e,'fixed_cases':50,'fixed_values':cc,'fixed_max_error':cu,'invalid_rejections':7,'cutoff_dc_cases':len(cutoff_checks),'timing_cases':2}}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
FONT=os.getenv('EMA_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':15,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
META=[];blue='#3478a8';orange='#ca603d';green='#42836f';gray='#78889b';cols=[blue,orange,green]
def fig(r=1,c=1,h=4.7):return plt.subplots(r,c,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
 f.tight_layout(pad=.7);p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
 with Image.open(p) as im:META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创数学信号及实际数值图','width':im.width,'height':im.height,'minimum_font_px':33})
def setup(a,t,x='真实时间（秒）',y='归一化输出'):
 a.set(title=t,xlabel=x,ylabel=y);a.grid(alpha=.2)
def runplot(a,runs):
 for fs,col in zip(FS,cols):
    t,y=runs[fs];a.plot(t,y,c=col,label=f'{fs} Hz',lw=2)
 a.legend()
f,ax=fig(2,1,7.4)
runplot(ax[0,0],fixed_runs);setup(ax[0,0],'同一 α=0.1：刷新频率改变响应')
runplot(ax[1,0],timed);setup(ax[1,0],'相同 τ=0.25秒：更新系数自适应')
save(f,1,'固定系数与按真实时间调整的三采样率实际阶跃')
f,ax=fig();a0=ax[0,0];y0=fixed(np.ones(8),.25)
a0.step(np.arange(9),np.ones(9),where='post',c=gray,label='目标');a0.plot(np.arange(9),y0,'o-',c=blue,label='输出 α=0.25')
setup(a0,'每次靠近目标剩余距离的四分之一','更新次数 n');a0.legend();save(f,2,'手算0.25系数的逐次接近')
f,ax=fig();a0=ax[0,0];offset=np.arange(9);a0.bar(offset,.25*.75**offset,color=blue);setup(a0,'越旧的输入，权重越小','距离当前的更新次数 k','权重 α(1−α)^k');save(f,3,'几何衰减的历史输入权重')
f,ax=fig();a0=ax[0,0];n=np.arange(15)
for al,c in zip([.1,.25,.6],cols):a0.plot(n,(1-al)**n,'o-',label=f'α={al}',c=c)
setup(a0,'初值贡献随更新次数衰减','更新次数 n','初值保留权重');a0.set_xticks(range(0,15,2));a0.legend();save(f,4,'初值随几何权重衰减')
f,ax=fig();a0=ax[0,0]
for fs,c in zip(FS,cols):
 t,y=fixed_runs[fs];a0.plot(t[:fs//2+1],y[:fs//2+1],c=c,label=f'{fs} Hz')
a0.axvline(.5,c=gray,ls='--');setup(a0,'同样半秒，更新次数不一样');a0.legend();save(f,5,'固定系数下真实半秒的三采样率差别')
f,ax=fig();a0=ax[0,0];t=np.linspace(0,1.25,400);z=-np.expm1(-t/TAU);a0.plot(t,z,c=blue,lw=2)
for i in [1,2,3]:a0.scatter([i*TAU],[-math.expm1(-i)],c=orange);a0.annotate(f'{100*(-math.expm1(-i)):.1f}%',(i*TAU,-math.expm1(-i)),xytext=(5,-20),textcoords='offset points')
setup(a0,'连续阶跃响应：每个τ都留下1/e的差距');save(f,6,'时间常数的63.2%、86.5%、95%物理意义')
f,ax=fig();a0=ax[0,0];dt=np.linspace(0,1,300);a0.plot(dt,-np.expm1(-dt/TAU),c=blue,label='精确系数');a0.plot(dt,dt/TAU,c=orange,ls='--',label='Euler近似 Δt/τ');a0.set_ylim(0,4.1);a0.axhline(1,c=gray,ls=':');setup(a0,'较大间隔不能简单使用线性近似','间隔 Δt（秒）','系数 α');a0.legend();save(f,7,'精确指数系数与Euler线性近似')
f,ax=fig();a0=ax[0,0]
for fs,c,marker,ms in zip(FS,cols,['s','o','.'],[10,7,3]):
    t,y=timed[fs];a0.plot(t[t<=.25],y[t<=.25],marker,markerfacecolor='none' if fs!=120 else c,markeredgewidth=1.5,c=c,label=f'{fs} Hz',ms=ms)
a0.axvline(.25,c=gray,ls='--');setup(a0,'不同采样点落在同一条连续指数曲线');a0.legend();save(f,8,'统一τ在不同均匀采样点上的实际结果')
f,ax=fig();a0=ax[0,0];freq=np.arange(1,241);a0.semilogx(freq,-np.expm1(-1/(TAU*freq)),c=blue);a0.scatter(FS,[coefficient(1/fs,TAU) for fs in FS],c=orange)
for fs in FS:a0.annotate(str(fs),(fs,coefficient(1/fs,TAU)),xytext=(0,10),textcoords='offset points',ha='center',fontsize=14)
setup(a0,'采样越快，每次更新所需 α 越小','采样频率（Hz）','系数 α');save(f,9,'固定时间常数时系数随采样率变化')
f,ax=fig(2,1,7.1);a0=ax[0,0];a0.bar(np.arange(len(di)),di*1000,color=blue);setup(a0,'不规则时间间隔','区间编号（0起）','间隔（毫秒）')
a0=ax[1,0];a0.bar(np.arange(len(di)),[-math.expm1(-d/TAU) for d in di],color=green);setup(a0,'每个区间使用自己的系数','区间编号（0起）','系数 α');save(f,10,'不规则间隔及相应指数系数')
f,ax=fig();a0=ax[0,0];a0.plot(t,-np.expm1(-t/TAU),c=gray,label='连续解析');a0.plot(ti,yi,'o-',c=blue,label='按Δt更新');a0.plot(ti,yif,'o-',c=orange,label='固定α');a0.set_xlim(0,1);setup(a0,'不规则采样下的实际阶跃对比');a0.legend();save(f,11,'不规则采样与连续解析结果一致')
f,ax=fig();a0=ax[0,0];a0.step(ti,np.r_[targets,targets[-1]],where='post',c=gray,label='区间输入');a0.plot(ti,ym,'o-',c=blue,label='实际输出');a0.plot(ti,integrated_oracle(targets,di,TAU,0),'x',c=orange,label='独立积分');setup(a0,'分段改变目标时，按保持区间积分');a0.legend();save(f,12,'非均匀且分段变化输入的直接积分对照')
f,ax=fig();a0=ax[0,0];w=np.linspace(0,np.pi,501)
for al,c in zip([.1,.3,.9],cols):a0.plot(w/np.pi,abs(response(al,w)),c=c,label=f'α={al}')
a0.axhline(1/np.sqrt(2),c=gray,ls='--',label='−3 dB');setup(a0,'某些α在Nyquist前没有−3dB交点','归一化角频率 ω/π','幅度增益');a0.legend();save(f,13,'离散频率响应及截止存在性')
f,ax=fig();a0=ax[0,0]
for fs,c in zip(FS,cols):
 ff=np.geomspace(.03,fs/2,300);a0.semilogx(ff,20*np.log10(abs(response(coefficient(1/fs,TAU),2*np.pi*ff/fs))),c=c,label=f'{fs} Hz')
ff=np.geomspace(.03,60,300);a0.semilogx(ff,-10*np.log10(1+(2*np.pi*ff*TAU)**2),ls='--',c=gray,label='连续一阶')
setup(a0,'按真实时间匹配低频响应','信号频率（Hz）','增益（dB）');a0.legend();save(f,14,'三采样率离散响应与连续低通曲线')
f,ax=fig(2,1,6.8)
for a0,me,ex,yl in [(ax[0,0],'measured_gain','expected_gain','幅度'),(ax[1,0],'measured_phase_rad','expected_phase_rad','相位（弧度）')]:
 ff=[s['frequency_hz'] for s in sins];a0.plot(ff,[s[ex] for s in sins],c=blue,marker='o',label='解析');a0.scatter(ff,[s[me] for s in sins],c=orange,marker='x',s=90,label='实际测量');setup(a0,'实际正弦实验','频率（Hz）',yl);a0.legend()
save(f,15,'五个数学正弦实际幅值相位与解析对照')
f,ax=fig();a0=ax[0,0];aa=np.linspace(.01,1,180);a0.plot(aa,aa/(2-aa),c=blue,label='理论方差');a0.scatter([q['alpha'] for q in nar],[q['measured_variance'] for q in nar],c=orange,s=70,label='实际随机序列')
setup(a0,'白噪声方差缩减','系数 α','输出方差（输入方差1）');a0.legend();save(f,16,'四种系数实际白噪声方差对照')
f,ax=fig();a0=ax[0,0];a0.plot(nt,nx,c=gray,alpha=.65,label='目标+人工噪声');a0.plot(nt,ny,c=blue,label='平滑结果');a0.plot(nt,.6+.25*np.sin(2*np.pi*.4*nt),c=orange,ls='--',label='无噪目标');setup(a0,'噪声变小，但追随速度变慢');a0.legend();save(f,17,'确定性正弦目标与随机扰动实际滤波')
f,ax=fig();a0=ax[0,0];a0.plot(rt,rx,c=gray,label='匀速目标→停止');a0.plot(rt,ry,c=blue,label='平滑输出');a0.axvline(1,c=orange,ls='--');setup(a0,'目标停止时，平滑值还在移动');a0.legend();save(f,18,'斜坡输入及停止后的滞后反例')
f,ax=fig();a0=ax[0,0];rr=[q['ratio'] for q in tiny];a0.loglog(rr,[max(1e-18,q['naive_relative_error']) for q in tiny],'o-',c=orange,label='1−exp(−r)');a0.loglog(rr,[max(1e-18,q['stable_relative_error']) for q in tiny],'x-',c=blue,label='−expm1(−r)');setup(a0,'极小间隔的数值消减误差','r=Δt/τ','相对误差（0按1e-18绘制）');a0.legend();save(f,19,'高精度十进制对照的实际浮点误差')
f,ax=fig(h=5.2);a0=ax[0,0]
a0.step(time_marks,[0,1,1],where='post',c=gray,label='目标（0.25秒才变为1）')
a0.plot(time_marks,correct_timing,'o-',c=blue,label='正确保持区间')
a0.plot(time_marks,retro_timing,'s--',c=orange,label='错误提前使用新值')
for tt,yy,text,col,offset in [(.25,correct_timing[1],'0',blue,(4,6)),(.25,retro_timing[1],'0.63212',orange,(4,5)),(.5,correct_timing[2],'0.63212',blue,(-50,-20)),(.5,retro_timing[2],'0.86466',orange,(-55,6))]:
 a0.annotate(text,(tt,yy),xytext=offset,textcoords='offset points',color=col,fontsize=15)
setup(a0,'目标在0.25秒到达，不能反用于旧区间');a0.set(xticks=time_marks,xlim=(-.01,.53),ylim=(-.05,1.08));a0.legend(loc='upper center',bbox_to_anchor=(.5,-.22),ncol=1)
save(f,20,'正确区间持有与把新值错误提前一帧的实际时序反例')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
