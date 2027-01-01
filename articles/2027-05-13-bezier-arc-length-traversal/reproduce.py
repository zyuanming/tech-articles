"""Original Bézier arc-length traversal model, adaptive Simpson + bracketed inverse."""
from pathlib import Path
import os,math,json,bisect
import numpy as np
from scipy.integrate import quad
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
MAIN=np.array([[0.,0],[0,5],[1,-1],[6,0]])
LINE=np.array([[0.,0],[0,0],[0,0],[8,0]])
CUSP=np.array([[.25,-.125],[-1/12,.125],[-1/12,-.125],[.25,.125]])
ZERO=np.zeros((4,2))
def bez(P,t):
 t=np.asarray(t,float)[...,None];q=1-t
 return q**3*P[0]+3*q*q*t*P[1]+3*q*t*t*P[2]+t**3*P[3]
def deriv(P,t):
 t=np.asarray(t,float)[...,None];q=1-t;d=3*np.diff(P,axis=0)
 return q*q*d[0]+2*q*t*d[1]+t*t*d[2]
def speed(P,t):return float(np.linalg.norm(deriv(P,t)))
def integrate(P,a,b,tol=1e-10,depth=24):
 if not(0<=a<=b<=1 and tol>0 and math.isfinite(tol)):raise ValueError('interval/tolerance')
 if a==b:return 0.
 f=lambda t:speed(P,t)
 def simp(a,b,fa,fm,fb):return (b-a)*(fa+4*fm+fb)/6
 def rec(a,b,fa,fm,fb,old,atol,depth):
    m=(a+b)/2;l=(a+m)/2;r=(m+b)/2;fl=f(l);fr=f(r)
    sl=simp(a,m,fa,fl,fm);sr=simp(m,b,fm,fr,fb);delta=sl+sr-old
    if abs(delta)<=15*atol:return sl+sr+delta/15
    if depth<=0:raise RuntimeError('adaptive Simpson depth exhausted')
    return rec(a,m,fa,fl,fm,sl,atol/2,depth-1)+rec(m,b,fm,fr,fb,sr,atol/2,depth-1)
 fa=f(a);fb=f(b);fm=f((a+b)/2)
 return rec(a,b,fa,fm,fb,simp(a,b,fa,fm,fb),tol,depth)
class Table:
 def __init__(self,P,n=32,tol=1e-9):
    self.P=np.asarray(P,float)
    if self.P.shape!=(4,2) or not np.all(np.isfinite(self.P)) or n<1 or not isinstance(n,int) or tol<=0 or not math.isfinite(tol):raise ValueError('parameters')
    self.n=n;self.tol=tol;self.ts=np.linspace(0,1,n+1)
    self.ss=np.r_[0.,np.cumsum([integrate(self.P,a,b,tol/n) for a,b in zip(self.ts,self.ts[1:])])]
    self.total=float(self.ss[-1]);self.zero=bool(np.all(self.P==self.P[0]))
    if not self.zero and not np.all(np.diff(self.ss)>0):raise ValueError('insufficient numerical resolution')
 def inverse(self,s,refine=False):
    if not math.isfinite(s) or not 0<=s<=self.total:raise ValueError('distance outside path')
    if self.zero:return 0.
    if s==0:return 0.
    if s==self.total:return 1.
    i=bisect.bisect_right(self.ss,s)-1
    a,b=self.ts[i:i+2];base=self.ss[i];target=s-base
    fraction=target/(self.ss[i+1]-base);t=float(a+fraction*(b-a))
    if not refine:return t
    lo,hi=float(a),float(b)
    # Evaluate local arc with stricter tolerance than table; clamp Newton to bracket.
    for _ in range(64):
        val=integrate(self.P,float(a),t,self.tol/(16*self.n))-target
        if abs(val)<=self.tol:return t
        if val>0:hi=t
        else:lo=t
        v=speed(self.P,t);new=t-val/v if v>1e-12 else math.inf
        t=new if lo<new<hi else (lo+hi)/2
    raise RuntimeError('inverse failed')
# independent derivative in power basis, QUADPACK
def oracle(P,t):
    p0,p1,p2,p3=P;A=-p0+3*p1-3*p2+p3;B=3*p0-6*p1+3*p2;C=3*(p1-p0)
    f=lambda u:math.hypot(*(3*A*u*u+2*B*u+C))
    return quad(f,0,t,epsabs=2e-12,epsrel=2e-12,limit=300)[0]
def ref_lengths(P,ts):return np.array([oracle(P,float(t)) for t in ts])
def chord(P,ts):return np.linalg.norm(np.diff(bez(P,ts),axis=0),axis=1)
def equally(tab,steps,refine):return np.array([tab.inverse(float(s),refine) for s in np.linspace(0,tab.total,steps+1)])
tab=Table(MAIN);N=12;tp=np.linspace(0,1,N+1);tl=equally(tab,N,False);tr=equally(tab,N,True)
sref=oracle(MAIN,1);steps_p=np.diff(ref_lengths(MAIN,tp));steps_l=np.diff(ref_lengths(MAIN,tl));steps_r=np.diff(ref_lengths(MAIN,tr));target=sref/N
sweep=[]
for m in [4,8,16,32,64,128]:
 t=Table(MAIN,m);q=equally(t,50,False);r=equally(t,50,True);wanted=np.linspace(0,sref,51)
 sweep.append({'cells':m,'total_error':abs(t.total-sref),'linear_max_distance_error':float(np.max(abs(ref_lengths(MAIN,q)-wanted))),'refined_max_distance_error':float(np.max(abs(ref_lengths(MAIN,r)-wanted)))})
# integrated examples and stationary points
lt=Table(LINE);ct=Table(CUSP);zt=Table(ZERO);assert zt.total==0 and zt.inverse(0)==0
assert abs(lt.total-8)<1e-12
line_t=equally(lt,8,True);line_err=float(np.max(abs(bez(LINE,line_t)[:,0]-np.arange(9))))
assert line_err<1e-8
assert speed(CUSP,.5)<1e-12
cusp_t=equally(ct,12,True);cusp_ref=oracle(CUSP,1)
# composite continuous path: zero middle segments ignored by cumulative distances
P2=np.array([[6.,0],[7,0],[9,4],[10,4]])
PZ=np.tile(MAIN[-1],(4,1))
def composite(curves,samples):
 samples=list(samples)
 if not curves:raise ValueError('need paths')
 for p,q in zip(curves,curves[1:]):
    if not np.array_equal(p[-1],q[0]):raise ValueError('disconnected paths')
 tables=[Table(p) for p in curves];nonzero=[(i,t) for i,t in enumerate(tables) if not t.zero]
 if not nonzero:
    if any(not math.isfinite(s) or s!=0 for s in samples):raise ValueError('zero path only supports distance 0')
    return [(0,0.,curves[0][0].tolist()) for _ in samples]
 prefix=np.r_[0.,np.cumsum([t.total for _,t in nonzero])]
 if not np.all(np.isfinite(prefix)) or not np.all(np.diff(prefix)>0):raise ValueError('insufficient cumulative distance resolution')
 out=[]
 for s in samples:
    if not math.isfinite(s) or not 0<=s<=prefix[-1]:raise ValueError('distance')
    j=min(bisect.bisect_right(prefix,s)-1,len(nonzero)-1);idx,t=nonzero[j]
    local=t.total if s==prefix[-1] else float(s-prefix[j])
    # clamp roundoff at joins/end
    u=t.inverse(min(max(local,0.),t.total),True);out.append((idx,u,bez(t.P,u).tolist()))
 return out
comptotal=tab.total+Table(P2).total;cs=np.linspace(0,comptotal,17);co=composite([MAIN,PZ,P2],cs)
assert all(z[0]!=1 for z in co) and co[-1][1]==1
assert composite([MAIN,PZ,P2],[tab.total])[0][0:2]==(2,0.)
assert composite([ZERO,ZERO],[0])[0]==(0,0.,[0.,0.])
assert len(composite([ZERO,ZERO],(s for s in [0.,0.])))==2
try:composite([LINE-np.array([8.,0.]),LINE*1e-17],[0.])
except ValueError as e:assert 'cumulative' in str(e)
else:raise AssertionError('unrepresentable positive prefix increment')
# Non-node cusp: polynomial ((t-c)^2,(t-c)^3) with c=.43.
c=.43;p0=np.array([c*c,-c**3]);p3=np.array([(1-c)**2,(1-c)**3])
p1=p0+np.array([-2*c,3*c*c])/3;p2=p3-np.array([2*(1-c),3*(1-c)**2])/3
nonnode=np.array([p0,p1,p2,p3]);nt=Table(nonnode);exact_at_c=((4+9*c*c)**1.5-8)/27
assert not np.any(nt.ts==c) and speed(nonnode,c)<1e-12
nu=nt.inverse(exact_at_c,True);nonnode_distance_error=abs(oracle(nonnode,nu)-exact_at_c)
assert nonnode_distance_error<2e-9
assert abs(cusp_ref-61/108)<1e-12
# random paths; compare independently integrated length and inverse distance
rng=np.random.default_rng(818);case_total=0.;inv_max=0.;sample_count=0;case_list=[]
for _ in range(48):
 P=rng.uniform(-4,4,(4,2));t=Table(P,24);true=oracle(P,1);e=abs(t.total-true);case_total=max(e,case_total)
 u=equally(t,16,True);d=float(np.max(abs(ref_lengths(P,u)-np.linspace(0,true,17))));inv_max=max(inv_max,d);sample_count+=len(u);case_list.append({'total_error':e,'inverse_error':d})
assert case_total<1e-7 and inv_max<1e-7
# independent chord/control-polygon bounds via midpoint de Casteljau subdivision
def halves(p):
 a=(p[:-1]+p[1:])/2;b=(a[:-1]+a[1:])/2;c=(b[0]+b[1])/2
 return np.array([p[0],a[0],b[0],c]),np.array([c,b[1],a[2],p[3]])
bound=[]
for depth in range(9):
 parts=[MAIN]
 for _ in range(depth):parts=[p for x in parts for p in halves(x)]
 lower=sum(float(np.linalg.norm(p[-1]-p[0])) for p in parts);upper=sum(float(np.linalg.norm(np.diff(p,axis=0),axis=1).sum()) for p in parts)
 assert lower-1e-12<=sref<=upper+1e-12
 bound.append({'depth':depth,'lower':lower,'upper':upper})
res={'main':{'control_points':MAIN.tolist(),'estimated_length':tab.total,'oracle_length':sref,'target_arc_step':target,'t_uniform':tp.tolist(),'t_linear':tl.tolist(),'t_refined':tr.tolist(),'uniform_arc_steps':steps_p.tolist(),'linear_arc_steps':steps_l.tolist(),'refined_arc_steps':steps_r.tolist(),'uniform_chords':chord(MAIN,tp).tolist(),'refined_chords':chord(MAIN,tr).tolist(),'linear_max_step_error':float(np.max(abs(steps_l-target))),'refined_max_step_error':float(np.max(abs(steps_r-target)))},'sweep':sweep,'line':{'total':lt.total,'refined_t':line_t.tolist(),'max_distance_error':line_err},'cusp':{'control_points':CUSP.tolist(),'length':ct.total,'oracle_length':cusp_ref,'speed_at_half':speed(CUSP,.5),'refined_t':cusp_t.tolist(),'analytic_length':61/108,'nonnode_cusp':{'c':c,'target_arc_length':exact_at_c,'inverse_t':nu,'t_error':abs(nu-c),'oracle_distance_error':nonnode_distance_error}},'composite':{'total':comptotal,'samples':[{'distance':float(s),'segment':i,'t':t,'point':p} for s,(i,t,p) in zip(cs,co)]},'oracle':{'random_cases':48,'inverse_samples':sample_count,'max_total_difference':case_total,'max_inverse_distance_error':inv_max,'random_detail':case_list,'bounds':bound,'zero_length_checked':True,'zero_length_generator_checked':True,'unrepresentable_prefix_rejected':True}}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
FONT=os.getenv('ARC_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':15,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
META=[];blue='#3478a8';orange='#ca603d';green='#42836f';gray='#78889b'
def fig(r=1,c=1,h=4.7):return plt.subplots(r,c,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
 f.tight_layout(pad=.7);p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
 with Image.open(p) as im:META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创Bezier几何及真实数值积分图','width':im.width,'height':im.height,'minimum_font_px':33})
tt=np.linspace(0,1,501)
def curve(a,P,ts=None,title='',control=False):
 p=bez(P,tt);a.plot(p[:,0],p[:,1],c=blue,lw=2)
 if control:a.plot(P[:,0],P[:,1],'o--',c=gray,alpha=.8)
 if ts is not None:
    q=bez(P,ts);a.scatter(q[:,0],q[:,1],c=orange,s=40,zorder=5)
 a.set(title=title,aspect='equal',xlabel='x',ylabel='y');a.grid(alpha=.2)
f,ax=fig(2,1,7.0);curve(ax[0,0],MAIN,tp,'固定步长t：同一路径12段');curve(ax[1,0],MAIN,tr,'弧长等分：同一路径12段');save(f,1,'同一条Bezier路径等参数与等弧长位置')
f,ax=fig();a=ax[0,0];x=bez(LINE,np.linspace(0,1,9))[:,0];a.scatter(x,np.ones(9),c=orange,s=60);a.scatter(np.arange(9),np.zeros(9),c=green,s=60)
for xx,y in [(x,1),(np.arange(9),0)]:a.plot([0,8],[y,y],c=gray,zorder=0)
a.set(xlim=(-.4,8.4),ylim=(-.6,1.6),yticks=[0,1],yticklabels=['等弧长','等 t'],xlabel='x（长度单位）',title='直线也可能有不均匀参数');a.grid(axis='x',alpha=.2);save(f,2,'x=8t³的等参数与等距离点')
f,ax=fig();a=ax[0,0];a.plot(tt,8*tt**3,c=blue,label='位置 8t³');a.plot(tt,24*tt**2,c=orange,label='参数速度 24t²');a.set(title='直线位置与变化率',xlabel='t',ylabel='数值（各自单位）');a.legend();a.grid(alpha=.2);save(f,3,'直线参数速度非恒定的解析曲线')
f,ax=fig();a=ax[0,0];curve(a,MAIN,None,'主实验：四控制点与切向',True)
for j,t in enumerate([0,.25,.5,.75,1]):
 p=bez(MAIN,t);d=deriv(MAIN,t);d=.65*d/np.linalg.norm(d);a.arrow(*p,*d,color=orange,width=.025,length_includes_head=True);a.text(p[0]+.08,p[1]+.18,f'{t:g}',fontsize=15)
save(f,4,'三次曲线的控制点、位置及局部切向方向')
f,ax=fig();a=ax[0,0];v=np.linalg.norm(deriv(MAIN,tt),axis=1);a.plot(tt,v,c=blue);a.set(title='同一三次曲线的参数速度',xlabel='t',ylabel='|B′(t)|（长度/参数）');a.grid(alpha=.2);save(f,5,'主曲线真实参数速度随t变化')
f,ax=fig();a=ax[0,0];z=np.linspace(0,np.pi/2,300);a.plot(np.cos(z),np.sin(z),c=blue);a.plot([1,0],[0,1],c=orange,label='弦长 √2');a.set(aspect='equal',title='弦长与沿曲线的弧长不同',xlabel='x',ylabel='y');a.legend();a.grid(alpha=.2);save(f,6,'几何弧长和弦长的区别示意')
f,ax=fig();a=ax[0,0];a.plot(tt,v,c=blue);m=(tt>=.2)&(tt<=.7);a.fill_between(tt[m],0,v[m],color=green,alpha=.35);a.set(title='速度曲线下的面积就是路程',xlabel='t',ylabel='|B′(t)|');a.grid(alpha=.2);save(f,7,'速度积分等于弧长')
f,ax=fig();a=ax[0,0];arc=ref_lengths(MAIN,np.linspace(0,1,101));a.plot(np.linspace(0,1,101),arc,c=blue,label='累计弧长');a.plot([0,1],[0,sref],c=gray,ls='--',label='若参数与弧长成正比');a.set(title='主曲线累计里程不是直线',xlabel='t',ylabel='s(t)');a.legend();a.grid(alpha=.2);save(f,8,'累计弧长单调而非线性')
f,ax=fig();a=ax[0,0];tab4=Table(MAIN,4);a.plot(np.linspace(0,1,101),arc,c=blue,label='高精度参考');a.plot(tab4.ts,tab4.ss,'o--',c=orange,label='四区间查表');a.set(title='积分查表：记录t和累计s',xlabel='t',ylabel='s(t)');a.legend();a.grid(alpha=.2);save(f,9,'粗查表节点及连续弧长关系')
f,ax=fig();a=ax[0,0];i=1;wanted=(tab4.ss[i]+tab4.ss[i+1])/2;guess=tab4.inverse(wanted);fine=tab4.inverse(wanted,True);q=np.linspace(tab4.ts[i],tab4.ts[i+1],101)
a.plot(q,ref_lengths(MAIN,q),c=blue,label='真实弧长参考');a.plot(tab4.ts[i:i+2],tab4.ss[i:i+2],'o--',c=gray,label='局部线性表');a.axhline(wanted,c=orange,ls='--');a.scatter([guess,fine],[wanted,wanted],c=[orange,green],s=65);a.annotate(f'线性 t={guess:.3f}',(guess,wanted),xytext=(-58,25),textcoords='offset points',fontsize=15,color=orange,arrowprops={'arrowstyle':'->','color':orange});a.annotate(f'修正 t={fine:.3f}',(fine,wanted),xytext=(15,-35),textcoords='offset points',fontsize=15,color=green,arrowprops={'arrowstyle':'->','color':green});a.set(title='同一目标里程的区间线性反解与修正',xlabel='t',ylabel='s(t)');a.legend();a.grid(alpha=.2);save(f,10,'查表给初值后实际迭代修正的局部差别')
f,ax=fig();a=ax[0,0];a.plot(range(1,13),steps_p,'o-',label='等t',c=orange);a.plot(range(1,13),steps_l,'x-',label='线性查表',c=gray);a.plot(range(1,13),steps_r,'o-',label='积分修正',c=green);a.set(title='12段每步实际弧长',xlabel='步号',ylabel='弧长');a.legend();a.grid(alpha=.2);save(f,11,'主曲线等t/查表/修正的每段独立真实弧长')
f,ax=fig();a=ax[0,0];a.plot(range(1,13),steps_r,'o-',c=blue,label='弧长');a.plot(range(1,13),chord(MAIN,tr),'x-',c=orange,label='端点弦长');a.set(title='弧长近似相等，弦长却仍有变化',xlabel='步号',ylabel='长度');a.legend();a.grid(alpha=.2);save(f,12,'等弧长不等于端点欧氏距离相同')
f,ax=fig();a=ax[0,0];a.loglog([r['cells'] for r in sweep],[r['linear_max_distance_error'] for r in sweep],'o-',c=orange,label='线性反解');a.loglog([r['cells'] for r in sweep],[r['refined_max_distance_error'] for r in sweep],'o-',c=green,label='积分修正');a.set(title='表分辨率与实际累计里程误差',xlabel='表区间数',ylabel='最大绝对误差（长度）');a.legend();a.grid(alpha=.2);save(f,13,'六种表大小的实际误差比较')
f,ax=fig();a=ax[0,0];a.plot([r['depth'] for r in bound],[r['lower'] for r in bound],'o-',label='弦长下界',c=blue);a.plot([r['depth'] for r in bound],[r['upper'] for r in bound],'o-',label='控制多边形上界',c=orange);a.axhline(sref,c=gray,ls='--',label='QUADPACK');a.set(title='中点细分得到更紧的弧长范围',xlabel='细分层数',ylabel='长度');a.legend();a.grid(alpha=.2);save(f,14,'独立弧长上下界随细分层数收紧')
f,ax=fig(2,1,6.7);curve(ax[0,0],CUSP,cusp_t,'尖点处B′(0.5)=0');a=ax[1,0];a.plot(tt,np.linalg.norm(deriv(CUSP,tt),axis=1),c=blue);a.scatter([.5],[0],c=orange);a.set(xlabel='t',ylabel='参数速度',title='尖点时逆导数不能直接相除');a.grid(alpha=.2);save(f,15,'实际尖点曲线及速度为零的反例')
f,ax=fig();a=ax[0,0];curve(a,MAIN,None,'复合路径：先1段再第3段');curve(a,P2,None,'复合路径中零长度段被跳过');q=np.array([p for _,_,p in co]);a.scatter(q[:,0],q[:,1],c=orange,s=40);a.scatter([6],[0],c=green,s=75);a.annotate('零长度段（接点）',[6,0],xytext=(-35,36),textcoords='offset points',arrowprops={'arrowstyle':'->','color':green},fontsize=15);save(f,16,'复合路径两段真实曲线及零长接点的等路程标点')
f,ax=fig();a=ax[0,0]
for i in [0,2]:
 sel=np.array([k==i for k,_,_ in co]);a.plot(cs[sel],np.array([t for _,t,_ in co])[sel],'o-',c=blue if i==0 else green,label=f'第{i+1}段')
a.scatter([tab.total,tab.total],[1,0],c=[blue,green],s=40);a.legend();a.axvline(tab.total,c=orange,ls='--');a.set(title='累计全局里程映射为各段局部t',xlabel='全局路程',ylabel='当前曲线的局部t');a.grid(alpha=.2);save(f,17,'分段路径全局弧长与局部参数的切换')
f,ax=fig();a=ax[0,0];a.loglog(np.arange(1,49),[max(1e-16,x['inverse_error']) for x in case_list],'o',c=blue);a.set(title='48条随机三次曲线的实际逆解误差',xlabel='试验编号',ylabel='最大累计路程误差');a.grid(alpha=.2);save(f,18,'随机曲线独立积分验证的误差散点')
f,ax=fig();a=ax[0,0];u=np.linspace(0,1,301)
for p,col,l in [(MAIN,blue,'主曲线'),(CUSP,orange,'尖点曲线'),(LINE,green,'直线非线性参数')]:
 t=Table(p);q=np.array([t.inverse(float(s),True) for s in np.linspace(0,t.total,101)]);a.plot(np.linspace(0,1,101),q,label=l,c=col)
a.set(title='不同几何需要不同的路程反解',xlabel='归一化路程 s/L',ylabel='反解 t');a.legend();a.grid(alpha=.2);save(f,19,'三种路径的归一化里程到参数映射')
f,ax=fig(2,1,6.8);a=ax[0,0];ss=np.arange(9);exact=np.cbrt(ss/8)
a.plot(ss,exact,'o-',c=blue,label='精确立方根');a.scatter(ss,line_t,c=orange,marker='x',s=80,label='数值反解');a.set(title='直线 x=8t³：解析与数值独立比较',xlabel='目标路程',ylabel='t');a.legend();a.grid(alpha=.2)
a=ax[1,0];err=abs(bez(LINE,line_t)[:,0]-ss);a.plot(ss,err,'o-',c=green);a.set(xlabel='目标路程',ylabel='位置绝对误差',title='反解后的实际位置误差');a.grid(alpha=.2);save(f,20,'解析直线独立反解校验及每个位置误差')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in res.items() if k!='oracle'}|{'oracle':{k:v for k,v in res['oracle'].items() if k!='random_detail'}},ensure_ascii=False))
