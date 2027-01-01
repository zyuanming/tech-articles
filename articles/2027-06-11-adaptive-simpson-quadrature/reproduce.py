"""Adaptive Simpson with explicit status, exact polynomial oracle, and missed-feature counterexample."""
from pathlib import Path
import os,math,json,platform
from fractions import Fraction
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('SIMPSON_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
def real(x,lo,hi,name):
    if isinstance(x,(bool,np.bool_)) or not isinstance(x,(int,float,np.integer,np.floating)):raise ValueError(name)
    if isinstance(x,np.integer):x=int(x)
    if x<lo or x>hi:raise ValueError(name)
    z=float(x)
    if not math.isfinite(z) or z<lo or z>hi:raise ValueError(name)
    return z
def integer(x,lo,hi,name):
    if isinstance(x,(bool,np.bool_)) or not isinstance(x,(int,np.integer)):raise ValueError(name)
    x=int(x)
    if not lo<=x<=hi:raise ValueError(name)
    return x
def simp(a,b,fa,fm,fb):return (b-a)/6*(fa+4*fm+fb)
def adaptive(f,a,b,tol=1e-7,max_depth=16):
    if not callable(f):raise ValueError('function')
    a=real(a,-1e6,1e6,'lower limit');b=real(b,-1e6,1e6,'upper limit');tol=real(tol,1e-15,1e6,'absolute tolerance');max_depth=integer(max_depth,0,16,'max_depth')
    if a==b:return {'value':0.,'estimated_error':0.,'criterion_met':True,'evaluations':0,'leaves':[],'sample_x':[]}
    sign=1 if b>a else -1
    if sign==-1:a,b=b,a
    leaves=[];sample_x=[]
    def ev(x):
        v=real(f(x),-1e100,1e100,'finite real integrand in range');sample_x.append(x);return v
    def record(l,r,eps,depth,value,estimate,state):
        leaves.append({'left':l,'right':r,'tol':eps,'depth':depth,'value':value,'estimated_error':estimate,'status':state})
    def rec(l,m,r,fl,fm,fr,S,eps,depth):
        lm=l+(m-l)/2;rm=m+(r-m)/2
        if not l<lm<m<rm<r:
            record(l,r,eps,depth,S,None,'resolution_limit');return
        flm=ev(lm);frm=ev(rm)
        sl=simp(l,m,fl,flm,fm);sr=simp(m,r,fm,frm,fr);S2=sl+sr;D=S2-S;err=abs(D)/15;corrected=S2+D/15
        if err<=eps:record(l,r,eps,depth,corrected,err,'criterion_met')
        elif depth>=max_depth:record(l,r,eps,depth,corrected,err,'depth_limit')
        else:
            rec(l,lm,m,fl,flm,fm,sl,eps/2,depth+1)
            rec(m,rm,r,fm,frm,fr,sr,eps/2,depth+1)
    m=a+(b-a)/2
    fl=ev(a);fr=ev(b)
    if not a<m<b:
        record(a,b,tol,0,(b-a)*(fl+fr)/2,None,'resolution_limit')
    else:
        fm=ev(m);rec(a,m,b,fl,fm,fr,simp(a,b,fl,fm,fr),tol,0)
    estim=[z['estimated_error'] for z in leaves]
    return {'value':sign*math.fsum(z['value'] for z in leaves),'estimated_error':None if None in estim else math.fsum(estim),'criterion_met':all(z['status']=='criterion_met' for z in leaves),'evaluations':len(sample_x),'leaves':leaves,'sample_x':sample_x}
def uniform(f,a,b,n):
    # n multiple of 4; same sampled values for coarse/fine rules.
    h=(b-a)/n;v=[f(a+h*i) for i in range(n+1)]
    def composite(v,h):return h/3*(v[0]+v[-1]+math.fsum((4 if i%2 else 2)*v[i] for i in range(1,len(v)-1)))
    fine=composite(v,h);coarse=composite(v[::2],2*h)
    return fine,fine+(fine-coarse)/15
f4=lambda x:x**4
gauss=lambda x:math.exp(-((x-.72)/.065)**2)
lorentz=lambda x:1/(1+100*(x-.73)**2)
kink=lambda x:abs(x-.37)
bump=lambda x:max(0.,1-abs(x-.61)/.006)
truth={'x4':.2,'gauss':.065*math.sqrt(math.pi)/2*(math.erf((1-.72)/.065)-math.erf((0-.72)/.065)),'lorentz':(math.atan(10*(1-.73))-math.atan(10*(0-.73)))/10,'kink':(.37**2+.63**2)/2}
fns={'x4':f4,'gauss':gauss,'lorentz':lorentz,'kink':kink}
# analytic reference for each; compare same number of uniform calls, save true errors and estimates.
experiments={}
for name,f in fns.items():
    out=adaptive(f,0,1,1e-7)
    n=out['evaluations']-1
    assert n%2==0 and out['evaluations']==4*len(out['leaves'])+1
    u,uc=uniform(f,0,1,n)
    experiments[name]={'truth':truth[name],'adaptive':out,'abs_error':abs(out['value']-truth[name]),'uniform_same_evals_value':u,'uniform_same_evals_error':abs(u-truth[name]),'uniform_corrected_value':uc,'uniform_corrected_error':abs(uc-truth[name])}
tols=[1e-3,1e-5,1e-7,1e-9,1e-11]
tolstats=[]
for tol in tols:
    out=adaptive(gauss,0,1,tol);tolstats.append({'tol':tol,'evaluations':out['evaluations'],'leaves':len(out['leaves']),'estimated_error':out['estimated_error'],'true_error':abs(out['value']-truth['gauss']),'criterion_met':out['criterion_met']})
# exact quarter-power algebra, rational values; composite levels.
frac=Fraction
S1=frac(5,24);S2=frac(77,384);exact=frac(1,5)
assert S2+(S2-S1)/15==exact
levels=[]
for n in [2,4,8,16,32]:
    h=frac(1,n);q=h/3*sum((1 if i==0 or i==n else 4 if i%2 else 2)*(i*h)**4 for i in range(n+1));levels.append({'n':n,'value':float(q),'error':float(q-exact),'exact_error':str(q-exact)})
miss=adaptive(bump,0,1,1e-7)
parts=[0,.604,.61,.616,1];partout=[adaptive(bump,l,r,1e-7/4) for l,r in zip(parts,parts[1:])]
assert miss['criterion_met'] and miss['value']==0
split={'value':math.fsum(o['value'] for o in partout),'evaluations':sum(o['evaluations'] for o in partout),'criterion_met':all(o['criterion_met'] for o in partout),'error':abs(math.fsum(o['value'] for o in partout)-.006)}
cap=adaptive(gauss,0,1,1e-12,0);assert not cap['criterion_met']
adj=adaptive(lambda x:1.,1.,math.nextafter(1.,2.),1e-12);assert not adj['criterion_met'] and adj['estimated_error'] is None
# exact polynomial integration by rational antiderivative, degree0..7, dyadic inputs and coefficients.
rng=np.random.default_rng(20270102);poly=0;maxerr=0.
for k in range(150):
    co=[frac(int(z),8) for z in rng.integers(-16,17,size=int(rng.integers(1,9)))]
    a=frac(int(rng.integers(-4,3)),4);b=frac(int(rng.integers(3,5)),4)
    def p(x):
      q=0.
      for z in reversed(co):q=q*x+float(z)
      return q
    true=float(sum((z*(b**(i+1)-a**(i+1))/(i+1) for i,z in enumerate(co)),frac(0)))
    exp=adaptive(p,float(a),float(b),1e-9);e=abs(exp['value']-true);maxerr=max(maxerr,e)
    assert exp['criterion_met'] and e<1e-9 and exp['evaluations']==4*len(exp['leaves'])+1
    assert all(exp['leaves'][j]['right']==exp['leaves'][j+1]['left'] for j in range(len(exp['leaves'])-1))
    assert exp['leaves'][0]['left']==float(a) and exp['leaves'][-1]['right']==float(b)
    assert len(set(exp['sample_x']))==exp['evaluations'];poly+=1
# boundary contract including reversed and empty interval, exact endpoint signed zeros.
pos=adaptive(f4,0,1,1e-7);neg=adaptive(f4,1,0,1e-7);assert neg['value']==-pos['value'] and neg['evaluations']==pos['evaluations']
zero=adaptive(lambda x:(_ for _ in ()).throw(AssertionError('zero should not evaluate')),2,2);assert zero['value']==0 and zero['evaluations']==0
bad=[lambda:adaptive(3,0,1),lambda:adaptive(f4,0,float('inf')),lambda:adaptive(f4,True,1),lambda:adaptive(f4,0,1,0),lambda:adaptive(f4,0,1,float('nan')),lambda:adaptive(f4,0,1,True),lambda:adaptive(f4,0,1,1e-20),lambda:adaptive(f4,0,1,1e-7,1.5),lambda:adaptive(f4,0,1,1e-7,True),lambda:adaptive(f4,0,1,1e-7,-1),lambda:adaptive(f4,0,1,1e-7,17),lambda:adaptive(lambda x:float('nan'),0,1),lambda:adaptive(lambda x:True,0,1),lambda:adaptive(lambda x:[1],0,1),lambda:adaptive(lambda x:1e101,0,1),lambda:adaptive(f4,0,10**400),lambda:adaptive(f4,0,1,1e-7,np.uint64(2**64-1))]
reject=0
for fn in bad:
 try:fn()
 except ValueError:reject+=1
 else:raise AssertionError('invalid accepted')
assert neg['leaves']==pos['leaves'] and neg['sample_x']==pos['sample_x'] and math.fsum(z['value'] for z in neg['leaves'])==-neg['value']
two_ulp=adaptive(lambda x:1.,1.,math.nextafter(math.nextafter(1.,2.),2.),1e-12)
assert not two_ulp['criterion_met'] and two_ulp['estimated_error'] is None and two_ulp['evaluations']==3 and two_ulp['value']==two_ulp['leaves'][0]['right']-1
longdouble_checks=0
if np.finfo(np.longdouble).nmant>np.finfo(np.float64).nmant:
    low=np.longdouble(1e-15);high=np.longdouble(1e6)
    for badtol in [np.nextafter(low,np.longdouble(0)),np.nextafter(high,np.longdouble(np.inf))]:
        try:adaptive(f4,0,1,badtol)
        except ValueError:longdouble_checks+=1
        else:raise AssertionError('extended tolerance outside bounds accepted')
    for goodtol in [low,high]:
        assert adaptive(lambda x:1.,0,1,goodtol)['criterion_met'];longdouble_checks+=1
    same=np.nextafter(np.longdouble(1),np.longdouble(2));assert same!=1 and float(same)==1.
    assert adaptive(lambda x:(_ for _ in ()).throw(AssertionError('rounded zero must not evaluate')),np.longdouble(1),same)['evaluations']==0;longdouble_checks+=1
assert adaptive(f4,np.int32(0),np.uint64(1),np.float64(1e-7),np.uint32(16))['value']==pos['value']
tail=experiments['gauss']['adaptive']['leaves'][0];tail_true=.065*math.sqrt(math.pi)/2*(math.erf((tail['right']-.72)/.065)-math.erf((tail['left']-.72)/.065))
r={'gauss_left_tail':{'leaf':tail,'true_integral':tail_true,'true_error':abs(tail_true-tail['value'])},'hand':{'S1':str(S1),'S2':str(S2),'exact':str(exact),'delta':str(S2-S1),'correction':str((S2-S1)/15),'levels':levels},'experiments':experiments,'tolerances':tolstats,'narrow_peak':{'center':.61,'half_width':.006,'true':.006,'miss':miss,'split':split},'cap':cap,'adjacent_float':adj,'oracle':{'random_polynomials':poly,'maximum_abs_error':maxerr,'invalid_rejected':reject,'zero_reverse_unsigned_passed':True,'reverse_leaf_orientation_passed':True,'two_ulp_resolution_passed':True,'extended_precision_boundary_checks':longdouble_checks}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,2400),BG);self.d=ImageDraw.Draw(self.im);self.box=[];self.sizes=[];self.text(title,44,26,46);self.y=100
    if sub:self.text(sub,44,self.y,34,GRAY);self.y+=72
 def text(self,s,x,y,size=36,c=INK):
    f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),str(s),font=f,anchor='lt');assert b[0]>=0 and b[2]<=W and b[1]>=0 and b[3]<2400,(s,b)
    assert all(b[2]<=a[0] or a[2]<=b[0] or b[3]<=a[1] or a[3]<=b[1] for a in self.box),(s,b)
    self.box.append(b);self.sizes.append(size);self.d.text((x,y),str(s),font=f,fill=c,anchor='lt')
 def line(self,p,c=INK,width=4):self.d.line(p,fill=c,width=width,joint='curve')
 def note(self,s,c=INK):self.text(s,44,self.y,34,c);self.y+=55
 def table(self,heads,rows,widths):
    xs=[40]
    for ww in widths:xs.append(xs[-1]+ww)
    yy=self.y
    for i,a in enumerate(heads):self.text(a,xs[i]+8,yy,34,BLUE)
    yy+=56
    for j,row in enumerate(rows):
      if j%2==0:self.d.rectangle((40,yy-8,920,yy+46),fill='#e8efee')
      for i,a in enumerate(row):self.text(str(a),xs[i]+8,yy,34)
      yy+=61
    self.y=yy+12
 def chart(self,series,ylim,yticks,ticks,xname,yname):
    self.text(yname,44,self.y,34);top=self.y+62;bot=top+430;left=145;right=900;lo,hi=ylim;n=len(series[0][0])
    P=lambda x,y:(int(left+(right-left)*x/(n-1)),int(bot-(bot-top)*(y-lo)/(hi-lo)))
    for a in yticks:
      _,b0=P(0,a);self.line([(left,b0),(right,b0)],PALE,2);self.text(f'{a:g}',30,b0-15,34,GRAY)
    for a in ticks:
      b0,_=P(a,lo);self.text(str(a),b0-15,bot+14,34,GRAY)
    self.line([(left,top),(left,bot),(right,bot)],INK,3)
    for yy,c,l in series:self.line([P(i,v) for i,v in enumerate(yy)],c,5)
    self.y=bot+70;self.text(xname,580,self.y,34);self.y+=56
    for yy,c,l in series:self.line([(44,self.y+17),(110,self.y+17)],c,6);self.text(l,130,self.y,34);self.y+=54
 def save(self,n,role):
    hh=int(self.y+32);assert max(b[3] for b in self.box)<hh
    for b in self.box:assert max(hi-lo for lo,hi in self.im.crop(b).getextrema())>15,(role,b)
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'原创自适应求积实算图','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
def plot(s,fn,lo=0,hi=1,ylo=0,yhi=1,pts=(),curves=(),leaves=None,xs=None,subtitle=None):
    left=135;right=900;top=s.y+55;bot=top+370
    def P(x,y):return (round(left+(right-left)*(x-lo)/(hi-lo)),round(bot-(bot-top)*(y-ylo)/(yhi-ylo)))
    s.text('f(x)',44,s.y,34)
    for v in ([ylo,0,yhi] if ylo<0 else [ylo,(ylo+yhi)/2,yhi]):
        _,yy=P(lo,v);s.line([(left,yy),(right,yy)],PALE,2);s.text(f'{v:g}',20,yy-15,34,GRAY)
    for v in [lo,(lo+hi)/2,hi]:
        xx,_=P(v,ylo);label=f'{v:g}';tw=ImageFont.truetype(FONT,34).getlength(label);s.text(label,round(xx-tw/2),bot+14,34,GRAY)
    s.line([(left,top),(left,bot),(right,bot)],INK,3)
    def line_fn(fn,col,x0,x1):s.line([P(float(x),fn(float(x))) for x in np.linspace(x0,x1,501)],col,5)
    line_fn(fn,BLUE,lo,hi)
    for q,col,a,b in curves:line_fn(q,col,a,b)
    for x in pts:
        px,py=P(x,fn(x));s.d.ellipse((px-8,py-8,px+8,py+8),fill=ORANGE,outline=INK,width=1)
    s.y=bot+75;s.text('x',880,s.y-17,34)
    if leaves is not None:
       y0=s.y+45
       for j,z in enumerate(leaves):
         x0,_=P(z['left'],ylo);x1,_=P(z['right'],ylo);s.d.rectangle((x0,y0,x1,y0+65),outline=GRAY,width=2,fill='#d9e6de' if j%2==0 else '#e7eee6')
       s.text('接受的区间',44,y0+82,34,BLUE);s.y=y0+145
    if xs is not None:
       y0=s.y+40;s.line([(left,y0),(right,y0)],GRAY,3)
       for x in xs:
          xx,_=P(x,ylo);s.line([(xx,y0-10),(xx,y0+12)],ORANGE,3)
       s.y=y0+45
def node_line(s,coords,known,new,desc):
    x0=100;x1=900;y=s.y+100
    for z in coords:
        x=x0+(x1-x0)*z;s.d.ellipse((x-11,y-11,x+11,y+11),fill=ORANGE if z in new else BLUE);s.text(f'{z:g}',round(x)-24,y+25,34,GRAY)
    s.line([(x0,y+17),(x1,y+17)],GRAY,2);s.y=y+105;s.note(desc)
g=experiments['gauss']['adaptive'];kg=experiments['kink']['adaptive']
s=Sheet('尖峰附近密采样，平缓处可更稀','真实人工高斯函数；局部誤差驱动二分'.replace('誤','误'))
plot(s,gauss,leaves=g['leaves']);s.note('绿色区间为程序真正接受的各个子区间。');s.save(1,'实际高斯峰与自适应接受区间分布')
s=Sheet('一段曲线的面积如何近似','f(x)=x的4次方；蓝曲线，橙二次插值')
q=lambda x:1.75*x*x-.75*x
plot(s,f4,ylo=-.15,yhi=1.0,pts=[0,.5,1],curves=[(q,ORANGE,0,1)]);s.note('橙曲线经过三个采样点，积分就是S1。');s.save(2,'一次Simpson二次插值与真实四次函数')
s=Sheet('一分为二，改用两段抛物线','同一f(x)=x的4次方')
def localpoly(a,b):
    m=(a+b)/2;xs=[a,m,b];ys=[f4(x) for x in xs]
    return lambda x:sum(ys[i]*math.prod((x-xs[j])/(xs[i]-xs[j]) for j in range(3) if i!=j) for i in range(3))
plot(s,f4,ylo=-.15,pts=[0,.25,.5,.75,1],curves=[(localpoly(0,.5),ORANGE,0,.5),(localpoly(.5,1),ORANGE,.5,1)]);s.note('橙线是左半和右半的独立二次插值。');s.save(3,'两个半区间实际插值多项式与采样节点')
s=Sheet('同一段，三点与五点的结果','f(x)=x的4次方，积分区间[0,1]')
s.table(['近似','精确分数','十进制'],[['S1','5/24','0.20833333'],['S2','77/384','0.20052083'],['真积分','1/5','0.20000000']],[240,300,310]);s.note('S2−S1 = −1/128。');s.save(4,'x四次方手算S1、S2和精确积分')
s=Sheet('步长减半，误差缩到1/16','x的4次方；普通复合Simpson精确有理数')
s.table(['子步数n','误差分数','误差值'],[[z['n'],z['exact_error'],f"{z['error']:.3e}"] for z in levels],[230,320,290]);s.note('此例恰好符合16倍；一般光滑函数近似成立。');s.save(5,'实际四次函数步长减半误差比例')
s=Sheet('差值并不是精细结果的整个误差','此例S1高估，S2仍高估')
s.table(['量','值'],[['S1−I','1/120'],['S2−I','1/1920'],['S2−S1','−1/128'],['(S2−S1)/15','−1/1920']],[450,400]);s.note('把最后一项加给S2，恰好回到精确1/5。');s.save(6,'实际带符号误差与15分母修正关系')
s=Sheet('容差不是每一半都拿同一份','总绝对容差ε；左右各分一半')
y=s.y+30
for i,(txt,x,yy) in enumerate([('ε',360,y),('ε/2',130,y+170),('ε/2',590,y+170),('ε/4',44,y+350),('ε/4',300,y+350)]):
  s.d.rounded_rectangle((x,yy,x+210,yy+85),radius=10,fill=PALE);s.text(txt,x+45,yy+22,40)
for a,b in [((465,y+85),(235,y+170)),((465,y+85),(695,y+170)),((235,y+255),(149,y+350)),((235,y+255),(405,y+350))]:s.line([a,b],BLUE,4)
s.y=y+470;s.note('停止叶：ε/4 + ε/4 + ε/2 = ε。');s.save(7,'真实递归预算的局部分配')
s=Sheet('继续二分，不必重复算老采样点','先算两端与中点，再加1/4、3/4')
node_line(s,[0,.5,1],{0,.5,1},set(),'蓝点：第一次三次求值。');node_line(s,[0,.25,.5,.75,1],{0,.5,1},{.25,.75},'橙点：比较两半，只增加两次。');s.note('子区间继承自己的两端和中点值。');s.save(8,'区间分裂中函数值复用的具体节点')
s=Sheet('实际细分，峰附近明显更密','高斯函数，ε=1e−7；纵轴为区间深度')
# use ruler for interval depth rather than another repeated whole figure
left=110;right=900;top=s.y+70;bot=top+400;deps=[z['depth'] for z in g['leaves']];maxd=max(deps)
for d in range(0,maxd+1,2):
 yy=bot-(bot-top)*d/maxd;s.line([(left,yy),(right,yy)],PALE,2);s.text(str(d),44,round(yy)-14,34,GRAY)
for q in g['leaves']:
 x0=left+(right-left)*q['left'];x1=left+(right-left)*q['right'];yy=bot-(bot-top)*q['depth']/maxd;s.d.rectangle((round(x0),round(yy),max(round(x0)+1,round(x1)-1),bot),fill=GREEN)
for k in [0,.5,1]:s.text(f'{k:g}',round(left+(right-left)*k)-20,bot+14,34,GRAY)
s.y=bot+70;s.note('纵轴为叶区间深度，横轴为x。');s.note(f"实际{len(g['leaves'])}个叶区间、{g['evaluations']}次求值。");s.save(9,'实际细分深度和空间分配')
s=Sheet('缩小容差，真实调用数怎样增加？','高斯峰；实际求值次数')
s.table(['绝对容差','函数调用','叶数'],[[f"{z['tol']:.0e}",z['evaluations'],z['leaves']] for z in tolstats],[290,280,280]);s.note('不是按统一固定网格加密。');s.save(10,'实际容差与求值/叶区间数量')
s=Sheet('估计误差与真正误差并不相等','高斯峰；真值由解析erf公式求得')
s.table(['容差','估计误差和','真误差'],[[f"{z['tol']:.0e}",f"{z['estimated_error']:.2e}",f"{z['true_error']:.2e}"] for z in tolstats],[250,310,290]);s.note('估计针对未修正S2的误差尺度。');s.note(f"ε=1e−7时左半真误差{r['gauss_left_tail']['true_error']:.2e}。");s.save(11,'实际误差估计与解析参考误差')
s=Sheet('同样调用次数，均匀与自适应对照','各函数ε=1e−7；两边均作15分母修正')
s.table(['函数','调用','自适应误差','均匀误差'],[[name,z['adaptive']['evaluations'],f"{z['abs_error']:.2e}",f"{z['uniform_corrected_error']:.2e}"] for name,z in experiments.items()],[190,150,260,250]);s.note('均匀网格复用粗细节点；实际误差非估计。');s.save(12,'不同函数同调用预算的实际误差')
s=Sheet('求值点数为什么是4L+1？','L为最终叶区间数；完整二叉树')
s.table(['叶数L','检查节点','函数调用'],[[z['leaves'],2*z['leaves']-1,z['evaluations']] for z in tolstats[:3]],[250,300,300]);s.note('先3次；每检查一节点新增两次。');s.note('所以 3+2×(2L−1)=4L+1。');s.save(13,'实际树节点和复用求值计数')
s=Sheet('不光滑的尖角，误差规律会改变','f(x)=|x−0.37|；ε=1e−7')
plot(s,kink,yhi=.7,leaves=kg['leaves']);s.note('尖角附近反复细分，直线部分无需继续。');s.save(14,'真实绝对值函数折点局部自适应')
s=Sheet('到了深度上限，不代表已达到容差','高斯，目标1e−12，max_depth=0')
s.table(['实际字段','值'],[['估计误差',f"{cap['estimated_error']:.3e}"],['实际误差',f"{abs(cap['value']-truth['gauss']):.3e}"],['状态','depth_limit'],['求值次数',cap['evaluations']]],[480,370]);s.note('返回有近似值，同时明确未满足检查。');s.save(15,'真实深度限制失败的结果和状态')
s=Sheet('最危险的是一次尖峰都没看到','窄三角峰，中心0.61，半宽0.006')
plot(s,bump,pts=miss['sample_x']);s.note('5个初次观测都为0，S1和S2同为0。');s.note('真实面积0.006，却报告估计误差0。');s.save(16,'实际窄峰未命中的反例')
s=Sheet('知道峰的位置，可预先划分区间','窄峰局部放大[0.604,0.616]；两段直线')
plot(s,bump,lo=.604,hi=.616,pts=[.604,.61,.616]);s.note(f"用峰两端与峰顶作断点，结果{split['value']:.6f}。");s.note(f"四段各分ε/4，总调用{split['evaluations']}次。");s.save(17,'实际已知窄峰位置的预分段恢复')
s=Sheet('浮点数极限：中间可能没有可表示值','float64，从1到nextafter(1,+∞)')
s.table(['量','实际结果'],[['左端','1'],['右端','1.0000000000000002'],['尝试中点','1（舍入）'],['状态','resolution_limit']],[350,500]);s.note('无法再细分；不能报满足容差。');s.save(18,'实际相邻浮点端点中点坍缩的边界')
s=Sheet('精确多项式参考检验实际算法','独立有理数反导函数；种子20270102')
s.table(['验证','结果'],[['随机多项式样本',poly],['最大绝对误差',f'{maxerr:.2e}'],['非法输入拒绝',reject],['顺逆/零长度/整数','通过']],[530,320]);s.note('同时核对叶区间覆盖、无重复求值。');s.save(19,'实际独立多项式解析参考与合法边界验证')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n');print(json.dumps(r,ensure_ascii=False))

