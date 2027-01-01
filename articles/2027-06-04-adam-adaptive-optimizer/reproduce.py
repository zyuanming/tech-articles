"""Adam Algorithm 1 (epsilon outside sqrt after bias correction), numerical teaching tests."""
from pathlib import Path
import os,math,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('ADAM_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
def scalar(x,name,lo,hi,openlo=False,openhi=False):
    a=np.asarray(x)
    if a.ndim!=0 or not (np.issubdtype(a.dtype,np.integer) or np.issubdtype(a.dtype,np.floating)):raise ValueError(name)
    z=float(a)
    if not math.isfinite(z) or (z<=lo if openlo else z<lo) or (z>=hi if openhi else z>hi):raise ValueError(name)
    return z
def vector(x):
    a=np.asarray(x)
    if a.ndim!=1 or a.size<1 or not (np.issubdtype(a.dtype,np.integer) or np.issubdtype(a.dtype,np.floating)):raise ValueError('real numeric vector')
    try:
      with np.errstate(over='raise',under='raise',invalid='raise'):
        a=a.astype(float)
    except FloatingPointError as ex:raise ValueError('unsafe vector conversion') from ex
    if not np.all(np.isfinite(a)) or max(abs(a))>1e100:raise ValueError('finite vector within magnitude 1e100')
    return a
class Adam:
 def __init__(self,theta,lr=.001,b1=.9,b2=.999,eps=1e-8):
    self.theta=vector(theta);self.lr=scalar(lr,'learning rate',0,1e100,True);self.b1=scalar(b1,'beta1',0,1,openhi=True);self.b2=scalar(b2,'beta2',0,1,openhi=True);self.eps=scalar(eps,'epsilon',0,1e100,True)
    self.m=np.zeros_like(self.theta);self.v=np.zeros_like(self.theta);self.t=0
 def step(self,g):
    g=vector(g)
    if g.shape!=self.theta.shape:raise ValueError('gradient shape')
    t=self.t+1;b1,b2=self.b1,self.b2
    try:
      with np.errstate(over='raise',under='raise',invalid='raise',divide='raise'):
        m=b1*self.m+(1-b1)*g;v=b2*self.v+(1-b2)*g*g
        mh=m/(1-b1**t);vh=v/(1-b2**t);delta=-self.lr*(mh/(np.sqrt(vh)+self.eps));theta=self.theta+delta
    except FloatingPointError as ex:raise ValueError('unsafe calculation (including underflow)') from ex
    if not all(np.all(np.isfinite(a)) for a in [m,v,mh,vh,delta,theta]) or max(abs(theta))>1e100:raise ValueError('unsafe calculated state')
    self.m=m;self.v=v;self.t=t;self.theta=theta
    return {'t':t,'g':g.tolist(),'m':m.tolist(),'v':v.tolist(),'mh':mh.tolist(),'vh':vh.tolist(),'delta':delta.tolist(),'theta':theta.tolist()}
handgs=[4,2,-3,0];o=Adam([2.],.1,.8,.9,.01);hand=[o.step([g]) for g in handgs]
def historical(G,b,t,power):
    weights=np.array([b**(t-1-i) for i in range(t)],float);data=np.array(G[:t],float)
    if power==2:data=data*data
    return (weights[:,None]*data).sum(axis=0)/weights.sum()
rng=np.random.default_rng(20270102);oracle=0;maxerr=0.
for _ in range(80):
    n=int(rng.integers(1,7));length=int(rng.integers(1,41));G=rng.normal(0,3,(length,n));b1=float(rng.choice([0,.5,.8,.9,.99,.999]));b2=float(rng.choice([0,.5,.8,.9,.99,.999]));lr=.03;eps=.0001;theta=rng.normal(size=n);ad=Adam(theta,lr,b1,b2,eps);ref=theta.copy()
    for t,g in enumerate(G,1):
      q=ad.step(g);mh=historical(G,b1,t,1);vh=historical(G,b2,t,2);ref-=lr*mh/(np.sqrt(vh)+eps)
      maxerr=max(maxerr,float(np.max(abs(np.array(q['mh'])-mh))),float(np.max(abs(np.array(q['vh'])-vh))),float(np.max(abs(np.array(q['theta'])-ref))))
      assert np.allclose(q['mh'],mh,atol=1e-10,rtol=1e-10) and np.allclose(q['vh'],vh,atol=1e-10,rtol=1e-10) and np.allclose(q['theta'],ref,atol=1e-10,rtol=1e-10);oracle+=1
invalid=[lambda:Adam([]),lambda:Adam([float('nan')]),lambda:Adam([[1]]),lambda:Adam([1+2j]),lambda:Adam([1],lr=0),lambda:Adam([1],b1=1),lambda:Adam([1],b2=-.1),lambda:Adam([1],eps=0),lambda:Adam([1],lr=float('inf')),lambda:Adam([1],b1=True),lambda:Adam([1]).step([1,2]),lambda:Adam([1]).step([float('inf')]),lambda:Adam([1]).step([1e200])]
rejected=0
for fn in invalid:
    try:fn()
    except ValueError:rejected+=1
    else:raise AssertionError('invalid input')
# Underflow regressions: reject a lost square, not an enormous spurious update.
underflow_checks=[]
for gradient,eps,initial_step in [(1e-200,1e-300,False),(1e-180,1e-200,False),(1e-200,1e-300,True)]:
    a=Adam([0.],.1,0,0,eps)
    if initial_step: a.step([1.])
    saved=(a.t,a.m.copy(),a.v.copy(),a.theta.copy())
    mathematical_delta=-.1*(gradient/(gradient+eps))
    try:a.step([gradient])
    except ValueError:pass
    else:raise AssertionError('unsafe underflow accepted')
    assert a.t==saved[0] and np.array_equal(a.m,saved[1]) and np.array_equal(a.v,saved[2]) and np.array_equal(a.theta,saved[3])
    safe=a.step([1e-100])
    expected=-.1*(1e-100/(1e-100+eps))
    assert math.isclose(safe['delta'][0],expected,rel_tol=1e-14)
    underflow_checks.append({'gradient':gradient,'epsilon':eps,'prior_step':initial_step,'mathematical_delta':mathematical_delta,'rejected':True,'unchanged_state':True,'safe_retry_delta':safe['delta'][0]})
# first-step epsilon and scaling
scales=[1e-12,1e-8,1e-4,1,1e4];eps_examples=[]
for g in scales:eps_examples.append([g,-Adam([0.],.1,.9,.999,1e-8).step([g])['delta'][0]])
scale_g=np.array([[.4,-.2],[-.1,.5],[.3,-.4],[.2,.1]]);scale_1=Adam([0.,0.],.1,.9,.999,1e-8);scale_2=Adam([0.,0.],.1,.9,.999,1e-8)
scale_hist=[(scale_1.step(g)['delta'],scale_2.step(g*np.array([100.,.01]))['delta']) for g in scale_g]
# noisy fixed gradient sequence, not training; beta1 .9 vs .5
nr=np.random.default_rng(31);noisy=.45+nr.normal(0,.9,40);noise=[]
for b1 in [.5,.9]:
 a=Adam([0.],.03,b1,.99,1e-8);noise.append([a.step([g]) for g in noisy])
# convex quadratic 0.5*(20*x^2 + .2*y^2)
H=np.array([20.,.2]);initial=np.array([3.,3.]);loss=lambda x:float(.5*np.sum(H*x*x))
def trail(which,lr=.09,steps=120):
    th=initial.copy();m=np.zeros(2);v=np.zeros(2);a=Adam(th,lr,.9,.99,1e-8);pts=[th.copy()];losses=[loss(th)]
    for t in range(1,steps+1):
      g=H*th
      if which=='GD':th=th-lr*g
      elif which=='Momentum':m=.9*m+.1*g;th=th-lr*m
      elif which=='RMSProp':v=.99*v+.01*g*g;th=th-lr*g/(np.sqrt(v)+1e-8)
      elif which=='Adam':a.step(g);th=a.theta.copy()
      pts.append(th.copy());losses.append(loss(th))
    return np.array(pts),np.array(losses)
trails={n:trail(n) for n in ['GD','Momentum','RMSProp','Adam']}
fastgd=trail('GD',.11,25);badadam=trail('Adam',.6,120)
r={'hand':{'gradients':handgs,'b1':.8,'b2':.9,'lr':.1,'eps':.01,'steps':hand},'epsilon_examples':eps_examples,'scale_history':scale_hist,'noise':{'g':noisy.tolist(),'mhat_beta05':[s['mh'][0] for s in noise[0]],'mhat_beta09':[s['mh'][0] for s in noise[1]]},'quadratic':{'H':H.tolist(),'initial':initial.tolist(),'lr':.09,'beta1':.9,'beta2':.99,'steps':120,'trails':{n:{'points':p.tolist(),'losses':l.tolist(),'loss_10':float(l[10]),'loss_40':float(l[40]),'loss_120':float(l[120])} for n,(p,l) in trails.items()},'GD_lr_011_25':float(fastgd[1][-1]),'Adam_lr_06_120':float(badadam[1][-1])},'oracle':{'random_steps':oracle,'maximum_abs_difference':maxerr,'invalid_rejected':rejected,'underflow_regressions':underflow_checks}}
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
    self.y=bot+70;self.text(xname,680,self.y,34);self.y+=56
    for yy,c,l in series:self.line([(44,self.y+17),(110,self.y+17)],c,6);self.text(l,130,self.y,34);self.y+=54
 def contour(self,series,xlim=(-3.2,3.2),ylim=(-.5,3.3)):
    self.text('y 参数',44,self.y,34);top=self.y+62;bot=top+500;left=145;right=900
    P=lambda x,y:(int(left+(right-left)*(x-xlim[0])/(xlim[1]-xlim[0])),int(bot-(bot-top)*(y-ylim[0])/(ylim[1]-ylim[0])))
    # analytic contour ellipse segments; clip to plot range
    for z in [.1,.5,1,4,10,40,90]:
      a=np.linspace(0,2*np.pi,1001);xx=np.sqrt(2*z/20)*np.cos(a);yy=np.sqrt(2*z/.2)*np.sin(a)
      prev=None
      for x,y in zip(xx,yy):
        if xlim[0]<=x<=xlim[1] and ylim[0]<=y<=ylim[1]:
          q=P(x,y)
          if prev is not None:self.line([prev,q],PALE,3)
          prev=q
        else:prev=None
    for x in [-3,0,3]:
      b,_=P(x,ylim[0]);self.text(str(x),b-15,bot+14,34,GRAY)
    for y in [0,1,2,3]:
      _,b=P(xlim[0],y);self.text(str(y),70,b-14,34,GRAY)
    self.line([(left,top),(left,bot),(right,bot)],INK,3)
    for p,c,l in series:
      self.line([P(x,y) for x,y in p],c,5)
      for x,y in p[:8]:
        a,b=P(x,y);self.d.ellipse((a-5,b-5,a+5,b+5),fill=c)
    self.y=bot+66;self.text('x 参数',760,self.y,34);self.y+=55
    for p,c,l in series:self.line([(44,self.y+17),(110,self.y+17)],c,6);self.text(l,130,self.y,34);self.y+=54
 def save(self,n,role):
    hh=int(self.y+32);assert max(b[3] for b in self.box)<hh
    for b in self.box:assert max(hi-lo for lo,hi in self.im.crop(b).getextrema())>15,(role,b)
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'原创数学及实际优化数值图','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
s=Sheet('同一个损失谷，两条走法','凸二次函数；起点(3,3)，学习率0.09');s.contour([(trails['GD'][0][:31],ORANGE,'GD 前30步'),(trails['Adam'][0][:31],BLUE,'Adam 前30步')]);s.note('浅线是等损失曲线；小圆点为前8次位置。');s.save(1,'实际病态二次函数初始两优化器路径')
s=Sheet('同一位置，不同方向陡缓','L=10x²+0.1y²；梯度=(20x,0.2y)');s.table(['参数','初始值','梯度'],[['x','3','60'],['y','3','0.6']],[250,280,310]);s.note('初始梯度相差100倍。');s.save(2,'病态损失两个坐标实际梯度')
s=Sheet('一个学习率，两种步长','GD θ←θ−αg；α=0.09');s.table(['坐标','第一步变化','新位置'],[['x','−5.4','−2.4'],['y','−0.054','2.946']],[230,330,290]);s.note('x跨过谷底；y只走一小步。');s.save(3,'真实GD首步在陡缓轴不同')
s=Sheet('一阶原始矩：记住梯度方向','手算β1=0.8，m初值0');s.table(['t','梯度g','m新值'],[[q['t'],q['g'][0],f'{q["m"][0]:.4f}'] for q in hand],[170,300,380]);s.note('m = 0.8×上次m + 0.2×g。');s.save(4,'实际手算梯度一阶EMA')
s=Sheet('旧梯度权重指数衰减','t=4；β1=0.8，未经偏差修正');s.table(['历史项','系数'],[[f'g{i+1}',f'{.2*.8**(3-i):.4f}'] for i in range(4)]+[['权重和',f'{1-.8**4:.4f}']],[440,400]);s.note('不是四项等权平均。');s.save(5,'实际历史权重及不足1的初始化效应')
s=Sheet('二阶原始矩：记住梯度尺度','手算β2=0.9，v初值0');s.table(['t','g²','v新值'],[[q['t'],f'{q["g"][0]**2:g}',f'{q["v"][0]:.4f}'] for q in hand],[170,300,380]);s.note('v = 0.9×上次v + 0.1×g²。');s.save(6,'实际手算平方梯度EMA')
s=Sheet('二阶原始矩不是方差','暂用等权统计的两组梯度');s.table(['样本','一阶矩','二阶矩','方差'],[['4,4','4','16','0'],['4,−4','0','16','16']],[230,210,220,190]);s.note('相同均值或方差不能替代原始二阶矩。');s.save(7,'原始二阶矩与中心方差教学反例')
s=Sheet('修正零初始化损失掉的权重','实际常见β1=0.9，β2=0.999');s.table(['步t','1−0.9^t','1−0.999^t'],[[t,f'{1-.9**t:.6f}',f'{1-.999**t:.6f}'] for t in [1,2,10,100,1000]],[190,330,330]);s.note('越接近1的β，早期偏差修正越明显。');s.save(8,'两种真实指数权重和随迭代变化')
s=Sheet('手算修正后的两个矩','β1=0.8、β2=0.9，与前面四步一致');s.table(['t','m帽','v帽'],[[q['t'],f'{q["mh"][0]:.5f}',f'{q["vh"][0]:.5f}'] for q in hand],[170,330,340]);s.note('第一步 m帽=g，v帽=g²。');s.save(9,'手算实际偏差修正矩')
s=Sheet('把两个矩送进Adam更新式','α=0.1，ε=0.01，θ初值2');s.table(['t','参数变化','新θ'],[[q['t'],f'{q["delta"][0]:+.6f}',f'{q["theta"][0]:.6f}'] for q in hand],[150,350,350]);s.note('第三步梯度为负，更新仍可能为负。');s.save(10,'手算实际参数更新与符号')
s=Sheet('当梯度反向或归零','第3步g=−3，第4步g=0');s.table(['t','当前g','m帽','参数变化'],[[q['t'],q['g'][0],f'{q["mh"][0]:.4f}',f'{q["delta"][0]:+.5f}'] for q in hand[2:]],[110,210,240,290]);s.note('历史状态不立即消失。');s.save(11,'实际反向/零梯度时仍有历史更新')
s=Sheet('ε何时不能忽略','首次正梯度：α=0.1，ε=1e−8');s.table(['g','步长绝对值'],[[f'{g:.0e}',f'{d:.8f}'] for g,d in eps_examples],[370,480]);s.note('当梯度很小，ε限制分母不过小。');s.save(12,'实际epsilon尺度边界')
s=Sheet('梯度按坐标缩放后的更新','x梯度乘100，y梯度乘0.01');s.table(['步','原x更新','缩放x','原y更新','缩放y'],[[str(i+1),f'{a[0]:.5f}',f'{b[0]:.5f}',f'{a[1]:.5f}',f'{b[1]:.5f}'] for i,(a,b) in enumerate(scale_hist)],[110,185,185,185,185]);s.note(f'未舍入的最大步长差 {np.max(abs(np.array(scale_hist)[:,0,:]-np.array(scale_hist)[:,1,:])):.2e}。');s.note('ε使尺度抵消并非严格恒等。');s.save(13,'实际逐坐标尺度变化的更新对照')
s=Sheet('单一学习率与动量','同一起点与α，动量采用EMA版本');s.contour([(trails['GD'][0][:31],ORANGE,'GD 前30步'),(trails['Momentum'][0][:31],PURPLE,'Momentum 前30步')]);s.save(14,'同一二次函数GD/EMA动量实际路径')
s=Sheet('RMSProp与Adam的推进速度','同一目标，前30步x坐标实际变化');s.chart([(trails['RMSProp'][0][:31,0],GREEN,'RMSProp x'),(trails['Adam'][0][:31,0],BLUE,'Adam x')],(-.2,3.2),[0,1,2,3],[0,10,20,30],'更新步数','x 参数');s.save(15,'同一目标RMSProp/Adam同坐标实际时序变化')
s=Sheet('别只看轨迹，比较损失','同一α=0.09及120次梯度；log10损失');colors=[ORANGE,PURPLE,GREEN,BLUE];series=[(np.log10(np.maximum(trails[n][1],1e-15)),colors[i],n) for i,n in enumerate(trails)];mins=min(float(np.min(a)) for a,c,l in series);maxs=max(float(np.max(a)) for a,c,l in series);lo=math.floor(mins);hi=math.ceil(maxs);s.chart(series,(lo,hi),list(range(lo,hi+1,max(1,(hi-lo)//4))),[0,30,60,90,120],'更新步数','log10(损失)');s.note('仅显示：损失低于1e−15时截到−15。');s.save(16,'四优化器实际损失历史对数绘图')
s=Sheet('固定步数的实际损失','同一初值、目标及名义学习率');s.table(['方法','第10步','第40步','第120步'],[[n,f'{v["loss_10"]:.4g}',f'{v["loss_40"]:.4g}',f'{v["loss_120"]:.4g}'] for n,v in r['quadratic']['trails'].items()],[240,200,200,210]);s.note('只是本二次函数与所选参数的比较。');s.save(17,'实际四种优化器端点数值')
s=Sheet('梯度有噪声：记忆长度的区别','固定外部梯度序列；非真实训练数据');s.chart([(noisy,GRAY,'当前梯度'),(np.array(r['noise']['mhat_beta05']),ORANGE,'校正一阶矩 β1=0.5'),(np.array(r['noise']['mhat_beta09']),BLUE,'校正一阶矩 β1=0.9')],(-2.5,3.5),[-2,0,2],[0,10,20,30,39],'样本索引（从0）','梯度值');s.save(18,'实际噪声梯度和不同记忆长度')
s=Sheet('学习率仍然需要选择','同一二次函数；只改变α');s.table(['方法','α','终点损失'],[['GD 25步','0.09',f'{trails["GD"][1][25]:.4g}'],['GD 25步','0.11',f'{fastgd[1][-1]:.4g}'],['Adam 120步','0.09',f'{trails["Adam"][1][-1]:.4g}'],['Adam 120步','0.6',f'{badadam[1][-1]:.4g}']],[280,210,350]);s.note('步数和方法不同，非统一排行榜。');s.save(19,'调整学习率的实际反例及条件')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in r.items() if k!='quadratic'},ensure_ascii=False,indent=2))

