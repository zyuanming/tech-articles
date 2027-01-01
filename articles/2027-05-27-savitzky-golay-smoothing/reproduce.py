"""Reproduce all figures and numerical experiments: NumPy, SciPy, Pillow."""
from pathlib import Path
import os,json,math
import numpy as np
from scipy.signal import savgol_filter,savgol_coeffs
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent; OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('SG_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None)
assert FONT,'Chinese font required'
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PALE='#dce8eb';W=960;meta=[]
def weights(k,p,d=0,dt=1):
    A=np.vander(np.asarray(k,float),p+1,increasing=True)
    q=np.zeros(p+1);q[d]=math.factorial(d)/dt**d
    return np.linalg.lstsq(A.T,q,rcond=None)[0]
def fit(k,y,p):return np.linalg.lstsq(np.vander(np.asarray(k,float),p+1,increasing=True),y,rcond=None)[0]
k=np.arange(-2,3);w=weights(k,2);w1=weights(k,2,1);w2=weights(k,2,2)
toy=np.array([6,9,11,8,6.]);exact=10-k*k;coef=fit(k,toy,2)
dt=.025;t=np.arange(401)*dt;sig=0.8+2*np.exp(-.5*((t-3)/.23)**2)+1.25*np.exp(-.5*((t-7)/.65)**2)
ds=-2*(t-3)/.23**2*np.exp(-.5*((t-3)/.23)**2)-1.25*(t-7)/.65**2*np.exp(-.5*((t-7)/.65)**2)
rng=np.random.default_rng(20270102);noisy=sig+rng.normal(0,.20,len(t));mask=(np.arange(len(t))>=20)&(np.arange(len(t))<len(t)-20)
cases={}
def mse(a,b):return float(np.mean((a[mask]-b[mask])**2))
for n in [5,11,21,41]:
    for p in [0,2,4]:
        if p>=n:continue
        z=savgol_filter(noisy,n,p); clean=savgol_filter(sig,n,p)
        cases[f'{n}/{p}']={'mse':mse(z,sig),'peak_noisy':float(z[120]),'peak_clean':float(clean[120]),'noise_gain':float(np.sum(weights(np.arange(-(n//2),n//2+1),p)**2))}
sg=savgol_filter(noisy,21,2);ma=savgol_filter(noisy,21,0);der=savgol_filter(noisy,21,2,deriv=1,delta=dt);rawder=np.gradient(noisy,dt);mader=np.gradient(ma,dt)
imp=np.zeros(81);imp[40]=1;step=np.r_[np.zeros(40),np.ones(41)]
stepg=savgol_filter(step,21,2);stepm=savgol_filter(step,21,0)
edge=np.arange(9,dtype=float)**2;ei=savgol_filter(edge,5,2,mode='interp');em=savgol_filter(edge,5,2,mode='mirror')
ki=np.array([-2,-.7,0,1.3,2.7]);yi=10-ki*ki;wi=weights(ki,2)
oracle=np.random.default_rng(77);err=0.;ncheck=0;momenterr=0.
for n in [5,7,11,21]:
 for p in range(min(5,n)):
  kk=np.arange(-(n//2),n//2+1)
  for d in range(p+1):
   c=weights(kk,p,d,.25)
   q=savgol_coeffs(n,p,deriv=d,delta=.25,use='dot')
   err=max(err,float(np.max(abs(c-q))))
   for _ in range(25):
    yy=oracle.normal(size=n);expected=fit(kk,yy,p)[d]*math.factorial(d)/.25**d
    assert np.isclose(c@yy,expected,atol=1e-8,rtol=1e-8);ncheck+=1
   for r in range(p+1):
    expected=math.factorial(d)/.25**d if r==d else 0
    momenterr=max(momenterr,abs(float(c@kk.astype(float)**r)-expected))
assert err<1e-8 and momenterr<1e-8
r={'toy':{'k':k.tolist(),'y':toy.tolist(),'exact':exact.tolist(),'coef':coef.tolist(),'smooth':float(w@toy),'mean':float(toy.mean()),'w':w.tolist(),'w1':w1.tolist(),'w2':w2.tolist(),'moments':[float(w@k**j) for j in range(5)],'noise_gain_sg':float(w@w),'noise_gain_mean':.2},'experiment':{'dt':dt,'length':len(t),'seed':20270102,'sigma':.2,'mask':[20,381],'raw_mse':mse(noisy,sig),'cases':cases,'derivative_mse':{'raw':mse(rawder,ds),'ma':mse(mader,ds),'sg':mse(der,ds)},'true_peak':float(sig[120]),'step_min':float(stepg.min()),'step_max':float(stepg.max())},'edge':{'input':edge.tolist(),'interp':ei.tolist(),'mirror':em.tolist()},'irregular':{'k':ki.tolist(),'y':yi.tolist(),'weights':wi.tolist(),'correct':float(wi@yi),'wrong':float(w@yi)},'oracle':{'random_comparisons':ncheck,'max_coeff_error':err,'max_moment_error':momenterr}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,2200),BG);self.d=ImageDraw.Draw(self.im);self.box=[];self.sizes=[];self.text(title,44,26,46);self.y=100
    if sub:self.text(sub,44,self.y,34,GRAY);self.y+=74
 def text(self,s,x,y,size=35,c=INK):
    f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),str(s),font=f,anchor='lt')
    assert b[0]>=0 and b[2]<=W and b[1]>=0 and b[3]<2200,(s,b)
    assert all(b[2]<=a[0] or a[2]<=b[0] or b[3]<=a[1] or a[3]<=b[1] for a in self.box),(s,b)
    self.box.append(b);self.sizes.append(size);self.d.text((x,y),str(s),font=f,fill=c,anchor='lt')
 def line(self,pts,c=INK,width=4):self.d.line(pts,fill=c,width=width,joint='curve')
 def chart(self,x,series,ylim=None,xt=None,yt=None,xname='',yname='',h=440):
    x=np.asarray(x); left,right=145,915; top=self.y+75;bot=top+h
    lo,hi=ylim or (min(min(y) for y,c,l in series),max(max(y) for y,c,l in series)); xmin,xmax=float(x.min()),float(x.max())
    P=lambda xv,yv:(int(left+(right-left)*(xv-xmin)/(xmax-xmin)),int(bot-(bot-top)*(yv-lo)/(hi-lo)))
    self.text(yname,44,self.y,34)
    for a in (yt if yt is not None else np.linspace(lo,hi,5)):
      xx,yy=P(xmin,a);self.line([(left,yy),(right,yy)],PALE,2);self.text(f'{a:g}',30,yy-18,33,GRAY)
    for a in (xt if xt is not None else np.linspace(xmin,xmax,5)):
      xx,yy=P(a,lo);self.line([(xx,bot),(xx,bot+9)],INK,2); st=f'{a:g}'; self.text(st,xx-ImageFont.truetype(FONT,33).getlength(st)/2,bot+15,33,GRAY)
    self.line([(left,top),(left,bot),(right,bot)],INK,3)
    for yy,c,label in series:
      self.line([P(a,b) for a,b in zip(x,yy)],c,5)
    self.y=bot+68
    if xname:self.text(xname,630,self.y,34);self.y+=56
    for yy,c,l in series:
      self.line([(52,self.y+17),(115,self.y+17)],c,6);self.text(l,135,self.y,34);self.y+=56
 def table(self,heads,rows,widths):
    xs=np.r_[40,40+np.cumsum(widths)]; y=self.y
    for i,a in enumerate(heads):self.text(a,int(xs[i])+12,y,34,BLUE)
    y+=60
    for j,row in enumerate(rows):
      if j%2==0:self.d.rectangle((40,y-8,920,y+48),fill='#e8efee')
      for i,a in enumerate(row): self.text(a,int(xs[i])+12,y,34)
      y+=65
    self.y=y+12
 def note(self,s,c=INK):
    self.text(s,44,self.y,34,c);self.y+=55
 def bars(self,labels,vals,fmt,c=BLUE):
    top=self.y; xmax=max(vals)*1.05;left=290;right=720
    for i,(l,v) in enumerate(zip(labels,vals)):
      yy=top+i*82;self.text(l,44,yy+5,34);self.d.rounded_rectangle((left,yy,left+(right-left)*v/xmax,yy+46),radius=7,fill=c);self.text(fmt(v),740,yy+5,34)
    self.y=top+82*len(vals)+15
 def save(self,n,role):
    h=int(self.y+32);assert max(b[3] for b in self.box)<h
    for b in self.box:
      p=np.array(self.im.crop(b));assert np.ptp(p.astype(float),axis=(0,1)).max()>15,(role,b)
    self.im.crop((0,0,W,h)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'原创计算图','role':role,'width':W,'height':h,'minimum_font_px':min(self.sizes)})
def plot(n,title,sub,x,series,role,**kw):
 s=Sheet(title,sub);s.chart(x,series,**kw);s.save(n,role)
plot(1,'噪声下的两座峰','模拟测量，非仪器实测',t,[(noisy,GRAY,'带噪采样'),(sig,GREEN,'无噪真值')],'固定种子模拟测量的原始曲线',ylim=(0,3.5),yt=[0,1,2,3],xt=[0,2,4,6,8,10],xname='时间 / 秒',yname='信号 / V')
a=slice(90,151)
plot(2,'同一座峰，两种平滑','同一输入；均为21点窗口',t[a],[(sig[a],GREEN,'无噪真值'),(ma[a],ORANGE,'移动平均'),(sg[a],BLUE,'二阶局部拟合')],'实算峰顶变化对照',ylim=(.5,3.2),yt=[1,2,3],xt=[2.5,3,3.5],xname='时间 / 秒',yname='信号 / V')
s=Sheet('五点窗口：中心为0','样本间距先取一个采样步');s.table(['k','−2','−1','0','1','2'],[['真值','6','9','10','9','6'],['测量','6','9','11','8','6']],[175,140,140,140,140,140]);s.note('k 是相对中心的步数，不是秒。');s.save(3,'贯穿手算窗口的实际值和相对索引')
u=np.linspace(-2,2,161)
plot(4,'一条抛物线不必穿过每个点',f'实际中心值 a={coef[0]:.3f} V',u,[(coef[0]+coef[1]*u+coef[2]*u*u,BLUE,'最小平方拟合'),(np.interp(u,k,toy),ORANGE,'测量点之间的连线'),(10-u*u,GREEN,'无噪抛物线')],'最小二乘拟合曲线与测量及真值',ylim=(5,12),yt=[6,8,10,12],xt=[-2,-1,0,1,2],xname='相对步数 k',yname='信号 / V')
s=Sheet('把残差平方后相加','每格对应同一个测量点');p=coef[0]+coef[1]*k+coef[2]*k*k;s.table(['k','测量','拟合','残差','平方'],[[str(i),f'{y:g}',f'{a:.3f}',f'{y-a:.3f}',f'{(y-a)**2:.3f}'] for i,y,a in zip(k,toy,p)],[110,170,190,190,220]);s.note(f'平方和 = {sum((toy-p)**2):.6f} V²');s.save(5,'实际残差和拟合目标逐点分解')
s=Sheet('对称窗口的幂次求和','奇数次幂正负抵消');s.table(['k','k²','k³','k⁴'],[[str(i),str(i*i),str(i**3),str(i**4)] for i in k]+[['和','10','0','34']],[210,210,210,210]);s.save(6,'正规方程所需幂次和')
s=Sheet('五点二阶的平滑权重','按时间从过去到未来');s.table(['k','−2','−1','0','1','2'],[['分子','−3','12','17','12','−3'],['分母','35','35','35','35','35']],[175,140,140,140,140,140]);s.note('常量输入的总权重 = 1',GREEN);s.note('两端权重为负，因此可能过冲。',ORANGE);s.save(7,'实际平滑核的符号、次序及归一化')
s=Sheet('把带噪五点直接代入','不必在每个窗口重新求曲线');s.table(['k','测量','权重分子','乘积'],[[str(i),f'{y:g}',str(int(round(h*35))),str(int(round(h*35*y)))] for i,y,h in zip(k,toy,w)],[100,185,250,300]);s.note(f'加权和 / 35 = {w@toy:.6f} V');s.note(f'移动平均 = {toy.mean():.2f} V',ORANGE);s.save(8,'贯穿例直接点积计算')
s=Sheet('为何二次曲线能原样通过','矩 = 权重乘以坐标幂的和');s.table(['幂次','SG 矩','平均矩'],[[str(j),f'{(0. if abs(w@k**j)<1e-10 else w@k**j):.5f}',f'{np.mean(k**j):.5f}'] for j in range(5)],[170,330,330]);s.note('二阶拟合只保证 0、1、2 次。');s.note('对称性还使 3 次矩为零。');s.save(9,'实际矩条件与不保证四次再现')
s=Sheet('同一窗口还可以估计斜率','一阶核与二阶核作用不同');s.table(['k','−2','−1','0','1','2'],[['斜率×10','−2','−1','0','1','2'],['二阶×7','2','−1','−2','−1','2']],[195,135,135,135,135,135]);s.note(f'一步间隔时斜率 = {w1@toy:.3f} V/步');s.note(f'二阶导数 = {w2@toy:.3f} V/步²');s.save(10,'两个导数系数和符号方向')
plot(11,'同一信号的导数','正值上升，负值下降；真实模型导数',t[a],[(ds[a],GREEN,'真导数'),(der[a],BLUE,'SG 直接求导'),(mader[a],ORANGE,'平均后求差分')],'峰附近导数真实数值比较',ylim=(-7,7),yt=[-6,0,6],xt=[2.5,3,3.5],xname='时间 / 秒',yname='导数 / V每秒')
s=Sheet('同一测量的内部均方误差','只统计索引20至380');keys=['5/2','11/2','21/2','41/2','21/0','11/0','21/4','41/4'];s.bars(['原始']+keys,[r['experiment']['raw_mse']]+[cases[x]['mse'] for x in keys],lambda v:f'{v:.4f}');s.note('标签为 窗口长度 / 多项式次数。');s.note('均方误差（MSE）的单位为 V²。');s.save(12,'不同窗口及移动平均真实MSE')
s=Sheet('窗口加宽后的无噪峰高','只看 t=3 秒的同一位置');s.table(['长度/次数','输出 / V','真值 / V'],[[x,f"{cases[x]['peak_clean']:.4f}",f'{sig[120]:.4f}'] for x in ['5/2','11/2','21/2','41/2','21/0','21/4']],[260,300,300]);s.save(13,'无噪峰值偏差拆开噪声影响')
s=Sheet('噪声输出方差的比例','仅白噪声且方差相同，系数平方和');s.bars(['5点平均','5点二阶','21点平均','21点二阶','21点四阶'],[.2,float(w@w),cases['21/0']['noise_gain'],cases['21/2']['noise_gain'],cases['21/4']['noise_gain']],lambda v:f'{v:.3f}');s.save(14,'白噪方差增益对照')
a2=slice(27,55);xx=np.arange(81)[a2]-40
plot(15,'台阶不是光滑抛物线','单位阶跃；21点中心滑窗',xx,[(step[a2],GREEN,'原台阶'),(stepg[a2],BLUE,'二阶 SG'),(stepm[a2],ORANGE,'移动平均')],'实际阶跃过冲反例',ylim=(-.15,1.15),yt=[0,.5,1],xt=[-10,0,10],xname='相对步数',yname='信号 / V')
freq=np.linspace(0,.5,501)
def hmag(ww):return abs(np.exp(2j*np.pi*freq[:,None]*np.arange(-(len(ww)//2),len(ww)//2+1))@ww)
plot(16,'平滑并不等于理想低通','横轴0.5是每两个样本一周期',freq,[(hmag(w),BLUE,'5点二阶'),(hmag(np.ones(5)/5),ORANGE,'5点平均'),(hmag(weights(np.arange(-10,11),2)),GREEN,'21点二阶')],'频率响应通带与旁瓣差别',ylim=(0,1.05),yt=[0,.5,1],xt=[0,.1,.2,.3,.4,.5],xname='周期 / 样本',yname='幅值比例')
s=Sheet('边界处：同一列平方数','5点二阶；不同边界处理');s.table(['索引','原值','边缘拟合','镜像'],[[str(j),f'{edge[j]:.0f}',f'{ei[j]:.3f}',f'{(0. if abs(em[j])<1e-10 else em[j]):.3f}'] for j in range(9) if j in [0,1,2,6,7,8]],[110,180,300,260]);s.note('右端镜像会改变局部曲率。',ORANGE);s.save(17,'端点处理的实际差别')
s=Sheet('不等距：固定核不再适用','真值为 10−k²；中心 k=0');s.table(['k','测量','重新拟合权重'],[[f'{x:g}',f'{y:.2f}',f'{h:.4f}'] for x,y,h in zip(ki,yi,wi)],[180,245,430]);s.note(f'重新拟合 = {wi@yi:.5f} V',GREEN);s.note(f'误用等距核 = {w@yi:.5f} V',ORANGE);s.save(18,'不等距实际权重及数值误差')
s=Sheet('中心滤波的等待时间','21点窗口、间隔25毫秒');s.table(['窗口位置','时间相对中心'],[['过去10点','−250 至 −25 ms'],['中心点','0 ms'],['未来10点','+25 至 +250 ms']],[330,530]);s.note('在线输出中心值需等到未来第10点。');s.note('改成单边拟合后，要重新计算权重。');s.save(19,'中心离线滤波与在线等待的区别')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False,indent=2))

