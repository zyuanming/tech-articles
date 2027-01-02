"""One-pole real allpass: synthetic discrete numerical signals, no audio or hardware."""
from pathlib import Path
import json, math, os, platform
import numpy as np
import scipy
from scipy import signal
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets'
OUT.mkdir(exist_ok=True)
A=0.8
FS=1000
rng=np.random.default_rng(20270102)
def ap(x,a=A,state=(0,0)):
    if not np.isscalar(a) or not np.isrealobj(a) or not np.isfinite(a) or abs(a)>=1:
        raise ValueError("require real finite |a|<1")
    x=np.asarray(x)
    y=np.empty(x.size,dtype=np.result_type(x,np.float64))
    xp,yp=state
    for n,v in enumerate(x):
        q=a*v+xp-a*yp
        y[n]=q
        xp,yp=v,q
    return y,(xp,yp)
def H(w,a=A):
    q=np.exp(-1j*w)
    return (a+q)/(1+a*q)
def tau(w,a=A):
    return (1-a*a)/(1+2*a*np.cos(w)+a*a)
def imp(n,a=A):
    h=np.zeros(n)
    h[0]=a
    h[1:]=(1-a*a)*(-a)**np.arange(n-1)
    return h
def energy(x):
    return float(np.sum(np.abs(x)**2))
def centroid(x):
    e=np.abs(x)**2
    return float(np.arange(len(x))@e/e.sum())
def delay(x,d):
    if d==0:return x.copy()
    return np.r_[np.zeros(d,dtype=x.dtype),x[:-d]]
N=1024
x=np.zeros(N);x[32:37]=1
y=ap(x)[0];yd=delay(x,4)
assert np.allclose(y,signal.lfilter([A,1],[1,A],x),rtol=0,atol=1e-15)
w=np.linspace(0,np.pi,1025)
theta=np.unwrap(np.angle(H(w)))
_,sg=signal.group_delay(([A,1],[1,A]),w=w)
assert np.max(np.abs(sg-tau(w)))<2e-12
h=imp(256)
assert np.allclose(h,ap(np.r_[1.,np.zeros(255)])[0],rtol=0,atol=2e-15)
wc=np.array([0,.25,.5,.75,1])*np.pi
# Two steady periodic tones: input is exactly periodic with period 64.
n=np.arange(64);k1,k2=4,28
w1,w2=2*np.pi*np.array([k1,k2])/64
t1=np.cos(w1*n);t2=.6*np.cos(w2*n)
mix=t1+t2
out=np.real(np.exp(1j*w1*n)*H(w1))+.6*np.real(np.exp(1j*w2*n)*H(w2))
assert np.allclose(np.abs(np.fft.rfft(mix)),np.abs(np.fft.rfft(out)),atol=1e-12)
settle_mix=ap(np.tile(mix,10))[0][-64:]
assert np.max(np.abs(settle_mix-out))<1e-12
# Comparison with a 4-sample pure delay; rectangle has zero spectral bins,
# so use an absolute magnitude error, not division by a spectral zero.
finite=[]
for L in [40,48,64,128,1024]:
    fmag=np.abs(np.fft.rfft(x[:L]));gmag=np.abs(np.fft.rfft(y[:L]))
    finite.append(dict(N=L,peak_abs_spectrum_error=float(np.max(np.abs(fmag-gmag))), energy_kept=energy(y[:L]),tail_energy=energy(y[L:])))
# Gaussian-modulated complex carriers; plot envelopes, energy centroids.
def packet(sigma,frac):
    n=np.arange(512);center=120
    env=np.exp(-.5*((n-center)/sigma)**2)
    inp=env*np.exp(1j*np.pi*frac*(n-center))
    op=ap(inp)[0]
    return inp,op,centroid(op)-centroid(inp),float(tau(np.pi*frac))
p_lo=packet(18,.12);p_hi=packet(18,.94)
packets=[]
for sigma in [6,12,18,28]:
    for frac in [.12,.94]:
        xx,yy,meas,pred=packet(sigma,frac)
        packets.append(dict(sigma=sigma,frequency_pi=frac,centroid_delay=meas,center_group_delay=pred,energy_relative_error=abs(energy(xx)-energy(yy))/energy(xx)))
# Finite-block loss: zero-continuation versus transport of previous state.
block=40
split_good=np.r_[ap(x[:block])[0],ap(x[block:],state=ap(x[:block])[1])[0]]
split_bad=np.r_[ap(x[:block])[0],ap(x[block:])[0]]
assert np.array_equal(y,split_good)
# Inverse of real allpass is H(z^-1); stable anti-causal reverse filtering
# of padded finite observation data, recovering x up to edge/truncation loss.
def rev_inv(v,a=A):
    return ap(v[::-1],a)[0][::-1]
inv_short=rev_inv(y[:40]);inv_full=rev_inv(y)
def inverse_causal(v,a=A,first_previous=0):
    # x[n] = (y[n]+a*y[n-1]-x[n-1])/a.
    # Nonzero perturbation of initial x[-1] gives unstable recursion.
    if a==0:raise ValueError("pure delay has no causal inverse")
    yp=0.;xp=first_previous;r=[]
    for value in v:
        z=(value+a*yp-xp)/a
        r.append(z);xp,yp=z,value
    return np.array(r)
inv_bad=inverse_causal(y[:128],first_previous=1e-9)
err_growth=np.abs(inv_bad-x[:128])
# Numerical comparison with independent scipy lfilter on varied inputs.
# Frequency proof additionally tested on dense unit-circle points, including
# near-boundary coefficients with appropriate numerical tolerance.
audits=[]
for a in [0.,.2,-.2,.8,-.8,.99,-.99]:
    z=rng.normal(size=511)
    padded=np.r_[z,np.zeros(4096)]
    op=ap(padded,a)[0]
    ref=signal.lfilter([a,1],[1,a],padded)
    ww=np.linspace(0,np.pi,4097)
    _,gd=signal.group_delay(([a,1],[1,a]),w=ww)
    rt=rev_inv(op,a)
    row=dict(a=a,lfilter_max=float(np.max(np.abs(op-ref))),magnitude_max=float(np.max(np.abs(np.abs(H(ww,a))-1))),group_delay_max=float(np.max(np.abs(gd-tau(ww,a)))),energy_rel=float(abs(energy(op)-energy(padded))/energy(padded)),roundtrip_max=float(np.max(np.abs(rt-padded))))
    assert row["lfilter_max"]<1e-12 and row["magnitude_max"]<1e-12 and row["group_delay_max"]<1e-7 and row["energy_rel"]<1e-12 and row["roundtrip_max"]<1e-12,row
    audits.append(row)
# Verify the single-state energy identity at every sample independently.
state_err=[]
for a in [0.,.2,-.2,.8,-.8,.99,-.99]:
    v=rng.normal(size=511)+1j*rng.normal(size=511)
    old=0j
    maxerr=0.
    for t in v:
        op=a*t+old
        new=t-a*op
        left=abs(op)**2+abs(new)**2/(1-a*a)
        right=abs(t)**2+abs(old)**2/(1-a*a)
        maxerr=max(maxerr,abs(left-right))
        old=new
    assert maxerr<1e-10
    state_err.append(dict(a=a,max_step_error=maxerr))
xp,yp=ap(x[:40])[1]
tail_from_state=abs(xp-A*yp)**2/(1-A*A)
assert abs(tail_from_state-finite[0]['tail_energy'])<1e-14
# Tests for invalid a: boundary poles are excluded despite symbolic cancellation.
for invalid in [1,-1,1.1,float('nan'),float('inf'),0.5+0.1j]:
    try:ap([1],invalid)
    except ValueError:pass
    else:raise AssertionError(invalid)
res=dict(scope='Synthetic discrete-time numerical signals, dimensionless amplitudes, illustrative fs=1000 Hz (not a device test). Real a=0.8 unless noted. Causal zero-state unless explicit periodic steady state or transported state.',versions=dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__),seed=20270102,a=A,fs=FS,rectangle=dict(start=32,end_inclusive=36,peak=float(np.max(y)),peak_index=int(np.argmax(y)),min=float(np.min(y)),energy_input=energy(x),energy_output=energy(y),y_32_43=y[32:44].tolist()),impulse=dict(first8=h[:8].tolist(),energy_256=energy(h),closed_tail_after_3=(1-A*A)*A**4),freq=dict(omega_pi=(wc/np.pi).tolist(),phase_pi=(np.unwrap(np.angle(H(wc)))/np.pi).tolist(),group=tau(wc).tolist(),magnitude_max_error=float(np.max(np.abs(np.abs(H(w))-1))),scipy_group_error=float(np.max(np.abs(sg-tau(w))))) ,two_tone=dict(k=[k1,k2],N=64,amplitudes=[1,.6],phase_pi=(np.angle(H(np.array([w1,w2])))/np.pi).tolist(),input_peak=float(np.max(np.abs(mix))),output_peak=float(np.max(np.abs(out))),input_energy=energy(mix),output_energy=energy(out),dft_abs_max_error=float(np.max(np.abs(np.abs(np.fft.rfft(mix))-np.abs(np.fft.rfft(out)))))),finite=finite,packets=packets,blocks=dict(split=block,good_error=float(np.max(np.abs(split_good-y))),bad_error=float(np.max(np.abs(split_bad-y)))),inverse=dict(short_max=float(np.max(np.abs(inv_short-x[:40]))),long_max=float(np.max(np.abs(inv_full-x))),causal_initial_error=1e-9,causal_error_127=float(err_growth[-1])),audits=audits,state_energy=dict(step_checks=7*511,max_step_errors=state_err,remaining_after_40=tail_from_state))
(HERE/'results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(res,indent=2,ensure_ascii=False))

# Raster figures. All plots are computed from the arrays above.
W=960
BG='#f8fafc'; INK='#172b42'; GRAY='#405771'; BLUE='#104a95'; ORANGE='#a93d08'; GREEN='#08684e'; PALE='#e7edf5'; GRID='#9aafc4'; PURPLE='#72398c'
FONT=next(p for p in [os.getenv('ALLPASS_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if p and Path(p).is_file())
INDEX=int(os.getenv('ALLPASS_FONT_INDEX','2'))
CMAP=TTFont(FONT,fontNumber=INDEX).getBestCmap()
def rgb(c):return tuple(int(c[i:i+2],16) for i in (1,3,5))
def lum(c):
    v=[x/255 for x in rgb(c)]
    return sum(w*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x,w in zip(v,[.2126,.7152,.0722]))
def contrast(a,b):
    q=sorted([lum(a),lum(b)])
    return (q[1]+.05)/(q[0]+.05)
meta=[]
class Sheet:
    def __init__(self,title,sub=None):
        self.im=Image.new('RGB',(W,3600),BG);self.d=ImageDraw.Draw(self.im);self.boxes=[];self.y=30
        self.txt(35,self.y,title,42);self.y+=72
        if sub:self.note(sub,GRAY)
    def txt(self,x,y,t,size=36,color=INK,anchor=None,back=BG,frame=None):
        t=str(t);assert size>=34 and all(ord(c) in CMAP or c.isspace() for c in t),(t,[c for c in t if ord(c) not in CMAP])
        font=ImageFont.truetype(FONT,size,index=INDEX);b=self.d.textbbox((x,y),t,font=font,anchor=anchor)
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=3600,(t,b)
        if frame:assert frame[0]+4<=b[0] and b[2]<=frame[2]-4 and frame[1]+4<=b[1] and b[3]<=frame[3]-4,(t,b,frame)
        for q in self.boxes:assert min(b[2],q[2])<=max(b[0],q[0]) or min(b[3],q[3])<=max(b[1],q[1]),(t,b,q)
        assert contrast(color,back)>=4.5,(color,back)
        before=self.im.crop(b).tobytes();self.d.text((x,y),t,fill=color,font=font,anchor=anchor)
        assert self.im.crop(b).tobytes()!=before,t
        self.boxes.append(b)
    def note(self,t,color=INK):
        self.txt(35,self.y,t,35,color);self.y+=56
    def line(self,xy,fill=GRID,width=4):
        self.d.line(xy,fill=fill,width=width)
    def box(self,b,fill=PALE,outline=GRID):
        self.d.rounded_rectangle(b,radius=12,fill=fill,outline=outline,width=3)
    def table(self,heads,rows,widths):
        for i,row in enumerate([heads]+rows):
            x=35;back=PALE if i%2 else BG
            if i%2:self.d.rectangle((35,self.y-3,925,self.y+52),fill=back)
            for t,ww in zip(row,widths):
                self.txt(x+8,self.y,t,34,BLUE if i==0 else INK,back=back,frame=(x,self.y-6,x+ww,self.y+55));x+=ww
            self.y+=64
    def block(self,t,sub=None):
        hh=120 if sub else 76;b=(45,self.y,915,self.y+hh)
        self.box(b);self.txt(480,self.y+12,t,38,BLUE,'mt',PALE,b)
        if sub:self.txt(480,self.y+65,sub,35,INK,'mt',PALE,b)
        self.y+=hh+20
    def key(self,label,color):
        self.line([(40,self.y+22),(105,self.y+22)],color,7)
        self.txt(125,self.y,label,35,color);self.y+=56
    def plot(self,series,xlim,ylim,xticks,yticks,xlabel,ylabel,height=305,stem=False):
        # Labels are outside the plotted data rectangle.
        self.note(ylabel,GRAY)
        L,R=145,915;T,B=self.y+20,self.y+height
        lo,hi=xlim;bottom,top=ylim
        xx=lambda x:L+(x-lo)/(hi-lo)*(R-L)
        yy=lambda y:B-(y-bottom)/(top-bottom)*(B-T)
        for v,s in yticks:
            y=yy(v);self.line([(L,y),(R,y)],GRID,2);self.txt(L-13,y,s,34,GRAY,'rm')
        for v,s in xticks:
            u=xx(v);self.line([(u,T),(u,B)],GRID,2);self.txt(u,B+14,s,34,GRAY,'mt')
        self.line([(L,T),(L,B),(R,B)],INK,3)
        for arrx,arry,color in series:
            x=np.asarray(arrx);y=np.asarray(arry)
            assert np.all(np.isfinite(y)) and np.min(y)>=bottom-1e-9 and np.max(y)<=top+1e-9
            assert np.min(x)>=lo-1e-9 and np.max(x)<=hi+1e-9
            pts=[(xx(v),yy(q)) for v,q in zip(x,y)]
            if stem:
                for px,py in pts:
                    self.line([(px,yy(0)),(px,py)],color,5)
                    self.d.ellipse((px-6,py-6,px+6,py+6),fill=color)
            else:self.line(pts,color,5)
        self.y=B+70;self.txt(530,self.y,xlabel,35,GRAY,'mt');self.y+=62
    def save(self,n,role):
        hh=self.y+22;assert max(b[3] for b in self.boxes)<hh<=3600
        p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,hh));im.save(HERE/p)
        meta.append(dict(path=p,type='原创数字信号模型与计算结果',role=role,width=W,height=hh,minimum_font_px=34))
def tick(values):return [(v,str(v)) for v in values]
xt=tick([28,36,44,52,60])
sl=slice(28,61);nx=np.arange(28,61)
# 1: Same input, two operations, directly visible before math.
f=Sheet('同一段短脉冲，三种波形','竖轴：数值幅度；横轴：采样编号')
for lab,v,c in [('输入：5 个连续的 1',x,BLUE),('纯延迟：整体后移 4 格',yd,GREEN),('全通滤波：a = 0.8',y,ORANGE)]:
    f.key(lab,c);f.plot([(nx,v[sl],c)],(28,60),(-.6,1.5),xt,tick([-.5,0,1]),'采样编号', '幅度',height=225)
f.save(1,'首屏真实短脉冲、纯延迟与全通输出')
# 2: equal-magnitude complex vectors at two phases.
f=Sheet('转动复数箭头，不改变长度','示意：乘一个模为 1 的复数')
cx,cy,r=480,f.y+290,218
f.d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=GRID,width=4);f.line([(cx-r-15,cy),(cx+r+15,cy)],GRID,3);f.line([(cx,cy-r-15),(cx,cy+r+15)],GRID,3)
for theta0,c in [(0,BLUE),(-math.pi/3,ORANGE)]:
    end=(cx+r*math.cos(theta0),cy-r*math.sin(theta0));f.line([(cx,cy),end],c,8);f.d.ellipse((end[0]-9,end[1]-9,end[0]+9,end[1]+9),fill=c)
f.y=cy+r+34;f.key('原箭头：幅度 1，相位 0',BLUE);f.key('转动后：幅度 1，相位 -π/3',ORANGE);f.save(2,'复数旋转与幅度相位的区别')
# 3: two tones unchanged DFT magnitudes
f=Sheet('分量的幅度不变，合成峰形变了','64 点周期稳态：两条余弦的相加')
f.key('原合成信号',BLUE);f.key('全通后的合成信号',ORANGE)
f.plot([(n,mix,BLUE),(n,out,ORANGE)],(0,63),(-1.7,1.7),tick([0,16,32,48,63]),tick([-1,0,1]),'周期内采样编号','幅度',height=350)
f.table(['频率编号','输入幅度','输出幅度'],[[str(k1),'1.0','1.0'],[str(k2),'0.6','0.6']],[290,300,300]);f.save(3,'两频率稳态合成对照及幅度保留')
# 4: recurrence actual arithmetic table
f=Sheet('第一个 1 到来，反馈怎样工作？','从编号 32 开始，前一输入和输出均为 0')
rows=[]
for i in range(32,39):
    rows.append([str(i),f'{x[i]:.0f}',f'{x[i-1]:.0f}',f'{y[i-1]:.4f}',f'{y[i]:.4f}'])
f.table(['编号','本输入','前输入','前输出','本输出'],rows,[130,170,170,210,210]);f.note('本输出 = 0.8 本输入 + 前输入');f.note('再减 0.8 前输出');f.save(4,'差分递推逐采样手算步骤')
# 5: impulse
f=Sheet('单点输入留下衰减尾巴','因果零状态；输入在编号 0 等于 1')
f.plot([(np.arange(12),h[:12],ORANGE)],(0,11),(-.45,.9),tick([0,3,6,9,11]),tick([-.4,0,.4,.8]),'采样编号','脉冲响应',stem=True)
f.note(f'首项 {h[0]:.2f}，次项 {h[1]:.2f}，再下一项 {h[2]:.3f}')
f.note('后续每项乘 -0.8，正负交替');f.save(5,'真实脉冲响应的首项、尾巴与衰减')
# 6: pole zero locations
f=Sheet('一个极点，一个互为倒数的零点','z 平面：本例 a = 0.8')
cx,cy,S=480,f.y+315,205
f.d.ellipse((cx-S,cy-S,cx+S,cy+S),outline=GRID,width=4)
f.line([(cx-305,cy),(cx+305,cy)],GRAY,3);f.line([(cx,cy-240),(cx,cy+240)],GRAY,3)
p=cx-A*S;z=cx-S/A
f.line([(p-10,cy-10),(p+10,cy+10)],ORANGE,7);f.line([(p-10,cy+10),(p+10,cy-10)],ORANGE,7)
f.d.ellipse((z-12,cy-12,z+12,cy+12),outline=BLUE,width=6)
f.txt(cx,cy-250,'虚轴',35,GRAY,'mt');f.txt(cx+290,cy+20,'实轴',35,GRAY,'mt')
f.y=cy+S+38
f.note('橙叉极点 -0.8：单位圆内',ORANGE);f.note('蓝圈零点 -1.25：单位圆外',BLUE)
f.note('倒数配对；稳定逆不一定因果');f.save(6,'z平面极零倒数关系与单位圆')
# 7: magnitude proof via squared magnitudes
f=Sheet('分子与分母的模平方完全相等','相同角频率，实系数 a = 0.8')
f.block('分子：a + exp(-jω)','实部 a + cosω；虚部 -sinω')
f.block('分母：1 + a exp(-jω)','实部 1 + a cosω；虚部 -a sinω')
f.block('平方和：1 + 2a cosω + a²','分子、分母都得到同一个正数')
f.note('相除后模为 1，与 ω 无关',GREEN);f.save(7,'逐项展开复数模平方的代数机制')
# 8: magnitudes 3 methods
f=Sheet('全通、纯延迟、平均滤波的区别','频率轴用 ω/π；纵轴为幅度倍率')
f.key('全通与纯延迟：两线重合为 1',BLUE);f.key('二点平均：高频衰减',ORANGE)
f.plot([(w/np.pi,np.abs(H(w)),BLUE),(w/np.pi,np.abs((1+np.exp(-1j*w))/2),ORANGE)],(0,1),(0,1.1),tick([0,.25,.5,.75,1]),tick([0,.5,1]),'ω/π','幅度倍率',height=350)
f.save(8,'滤波器幅频响应实际对照')
# 9 phase unwrap
f=Sheet('相位的跳跃，不是物理上突然逆行','完整单位圆频率 0 至 2π')
ww=np.linspace(0,2*np.pi,2049);phase=np.angle(H(ww))/np.pi;unw=np.unwrap(np.angle(H(ww)))/np.pi
f.key('主值相位',GRAY);f.key('连续展开相位',BLUE)
f.plot([(ww[:1025]/np.pi,phase[:1025],GRAY),(ww[1025:]/np.pi,phase[1025:],GRAY),(ww/np.pi,unw,BLUE)],(0,2),(-2.1,1.1),tick([0,.5,1,1.5,2]),tick([-2,-1,0,1]),'ω/π','相位 / π',height=350)
f.note('主值跳边界；展开线连续下降');f.save(9,'实际相位展开及主值分支跳跃')
# 10 slope and group delay demonstration
f=Sheet('相位斜率越陡，群延迟越大','同一条全通相位曲线，标出两处切线')
loci=[.25,.9];cols=[GREEN,ORANGE];series=[(w/np.pi,theta/np.pi,BLUE)]
for q,c in zip(loci,cols):
    v=np.linspace(q-.07,q+.07,50);ang=np.interp(q*np.pi,w,theta)/np.pi
    series.append((v,ang-tau(q*np.pi)*(v-q),c))
f.key('展开相位',BLUE);f.key('低频切线',GREEN);f.key('高频切线',ORANGE)
f.plot(series,(0,1),(-1.2,.1),tick([0,.25,.5,.75,1]),tick([-1,-.5,0]),'ω/π','相位 / π',height=360)
f.note(f'两处群延迟：{tau(.25*np.pi):.3f} 与 {tau(.9*np.pi):.3f} 个采样')
f.save(10,'相位导数与两频率局部斜率的量级')
# 11 group delay curves
f=Sheet('改变系数，延迟分布随之改变','a = 0 是 1 个采样的纯延迟')
for lab,c in [('a = 0',GRAY),('a = 0.5',GREEN),('a = 0.8',ORANGE),('a = -0.8',PURPLE)]:f.key(lab,c)
f.plot([(w/np.pi,tau(w,a),c) for a,c in [(0,GRAY),(.5,GREEN),(.8,ORANGE),(-.8,PURPLE)]],(0,1),(0,9.5),tick([0,.25,.5,.75,1]),tick([0,3,6,9]),'ω/π','群延迟 / 采样',height=380)
f.save(11,'系数正负与群延迟分布')
# 12 phase delay versus group
f=Sheet('单频相位延迟，不等于包络延迟','同一全通器，a = 0.8')
wp=w[1:];dp=-theta[1:]/wp
f.key('相位延迟 = -相位 / ω',BLUE);f.key('群延迟 = -相位导数',ORANGE)
f.plot([(wp/np.pi,dp,BLUE),(w/np.pi,tau(w),ORANGE)],(0,1),(0,9.5),tick([0,.25,.5,.75,1]),tick([0,3,6,9]),'ω/π','延迟 / 采样',height=360)
f.note(f'ω=π：相位延迟 {dp[-1]:.0f}，群延迟 {tau(np.pi):.0f}')
f.save(12,'相位延迟与群延迟真实对比')
# 13 low/high packet
f=Sheet('窄带包络经过全通后移动','高斯包络宽度参数 18 个采样；复数载波')
sn=np.arange(58,193);sl2=slice(58,193)
for label,p in [('低频：0.12π',p_lo),('高频：0.94π',p_hi)]:
    f.note(label);f.key('输入包络',BLUE);f.key('输出包络',ORANGE)
    f.plot([(sn,np.abs(p[0][sl2]),BLUE),(sn,np.abs(p[1][sl2]),ORANGE)],(58,192),(0,1.1),tick([60,100,140,180]),tick([0,.5,1]),'采样编号','复序列的模',height=235)
    f.note(f'能量重心移动 {p[2]:.3f} 个采样')
f.save(13,'两个载频的窄带复数包络实算')
# 14 packet approximation convergence
f=Sheet('频带越窄，中心群延迟越有代表性','载频固定 0.94π，逐渐加宽时间包络')
rr=[v for v in packets if v['frequency_pi']==.94]
f.key('实际能量重心位移',ORANGE);f.key('中心频率群延迟',BLUE)
sig=[r['sigma'] for r in rr];me=[r['centroid_delay'] for r in rr]
f.plot([(sig,me,ORANGE),(sig,[rr[0]['center_group_delay']]*4,BLUE)],(6,28),(0,8),tick([6,12,18,28]),tick([0,2,4,6,8]),'高斯宽度参数 / 采样','延迟 / 采样',height=330)
f.table(['宽度','实算位移','中心预测'],[[str(r['sigma']),f"{r['centroid_delay']:.3f}",f"{r['center_group_delay']:.3f}"] for r in rr],[220,335,335]);f.save(14,'窄带假设收敛的实际量化对照')
# 15 energy and impulse tail
f=Sheet('能量没有消失，只是尚未算进窗口','单位脉冲的累计平方和')
i=np.arange(21);e=np.cumsum(h[:21]**2)
f.plot([(i,e,GREEN)],(0,20),(0,1.05),tick([0,5,10,15,20]),tick([0,.5,1]),'最后纳入的采样编号','累计能量',height=345)
f.note(f'只纳入首项能量：{h[0]**2:.2f}')
f.note(f'纳入到编号 2：{np.sum(h[:3]**2):.6f}')
f.note('无限长累计能量趋于 1');f.save(15,'脉冲累计能量、有限窗口与无限极限')
# 16 finite DFT error and tail
f=Sheet('只截一段，DFT 就不再严格同幅','输入仍是编号 32 至 36 的 5 点短脉冲')
f.table(['窗口长度','窗内输出能量','最大幅谱差'],[[str(r['N']),f"{r['energy_kept']:.6f}",f"{r['peak_abs_spectrum_error']:.2e}"] for r in finite],[230,340,320])
f.note('幅谱差指同长度 DFT 的绝对差');f.note('窗口继续加长，才能纳入衰减尾巴');f.save(16,'实际短记录DFT与遗漏尾巴的数值')
# 17 block state
f=Sheet('分块处理时，别把旧状态扔掉','在编号 40 之前切块，输入随后是零')
f.key('连续运行 / 传递状态（重合）',BLUE);f.key('新块错误地从零状态开始',ORANGE)
nn=np.arange(32,61)
f.plot([(nn,y[32:61],BLUE),(nn,split_bad[32:61],ORANGE)],(32,60),(-.6,1.5),tick([32,40,48,56,60]),tick([-.5,0,1]),'采样编号','幅度',height=350)
f.note(f'保留状态：最大误差 {res["blocks"]["good_error"]:.0f}')
f.note(f'重置状态：最大误差 {res["blocks"]["bad_error"]:.4f}')
f.save(17,'流式分块状态正确与断尾反例')
# 18 unstable causal inverse
f=Sheet('逆运算可以写出，却可能放大误差','因果逆初值偏差 10^-9；本例 a = 0.8')
ix=np.arange(128);analytic=1e-9*(1/A)**(ix+1)
log_e=np.log10(np.maximum(err_growth,1e-30));log_model=np.log10(analytic)
f.key('实算的绝对恢复误差',ORANGE);f.key('理论递推误差增长',BLUE)
f.plot([(ix,log_e,ORANGE),(ix,log_model,BLUE)],(0,127),(-9.5,4.5),tick([0,32,64,96,127]),tick([-9,-6,-3,0,3]),'采样编号','误差的十进对数',height=340)
f.note(f'到编号 127，误差达 {err_growth[-1]:.3e}')
f.save(18,'非最小相位因果逆不稳定的数值反例')
# 19 offline reverse inverse
f=Sheet('离线把整段反转，再用同一全通器','恢复后把结果反转回来；不是实时因果逆')
f.block('原输出 y[n]','完整或足够长的保存记录')
f.block('时间反转之后做同一递推','反向处理，用零边界近似')
f.block('再次时间反转','近似恢复原始输入')
f.table(['记录长度','恢复最大误差'],[['40',f'{res["inverse"]["short_max"]:.3e}'],['1024',f'{res["inverse"]["long_max"]:.3e}']],[325,565])
f.save(19,'稳定反因果逆的有限记录边界与流程')
assert len(meta)==19
(HERE/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
for m in meta:
    with Image.open(HERE/m['path']) as im:
        assert im.size==(m['width'],m['height'])
