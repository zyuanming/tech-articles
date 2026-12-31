import numpy as np,json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
title=font.copy();title.set_size(22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':18,'axes.unicode_minus':False})
B='#176a9b';O='#dd7737';P='#8055a2';D='#243749';G='#728794'
R=10000.;V=4.
def network(n,branch=None,links=None,term=None,load=np.inf):
 branch=np.full(n,2*R) if branch is None else np.asarray(branch,float)
 links=np.full(n-1,R) if links is None else np.asarray(links,float)
 term=2*R if term is None else term
 A=np.diag(1/branch)
 for j,r in enumerate(links):
  A[j,j]+=1/r;A[j+1,j+1]+=1/r;A[j,j+1]-=1/r;A[j+1,j]-=1/r
 A[-1,-1]+=1/term
 if np.isfinite(load):A[0,0]+=1/load
 return A,branch
def solve(n,branch=None,links=None,term=None,load=np.inf):
 A,br=network(n,branch,links,term,load)
 codes=np.arange(2**n);bits=(codes[:,None]>>np.arange(n-1,-1,-1))&1
 rhs=V*bits/br;nodes=np.linalg.solve(A,rhs.T).T
 # output resistance with source set to zero: inject 1 A at output
 src=np.zeros(n);src[0]=1
 return nodes[:,0],nodes,np.linalg.solve(A,src)[0]
def thevenin(bits,br,links,term,load=np.inf):
 # right-to-left equivalent sources (in volts and ohms)
 vt=0.;rt=term
 for j in range(len(bits)-1,-1,-1):
  rt+=links[j] if j<len(bits)-1 else 0
  gb=1/br[j];gr=1/rt
  vt=(V*bits[j]*gb+vt*gr)/(gb+gr);rt=1/(gb+gr)
 return vt if np.isinf(load) else vt*load/(rt+load)
ideal,nodes,rout=solve(4)
badbr=np.array([2.4*R,2*R,2*R,2*R]);bad,bnodes,brout=solve(4,branch=badbr)
weights=[float(ideal[1<<i]) for i in [3,2,1,0]]
loads=[1000,10000,100000,1000000,np.inf]
load_results=[]
for l in loads:
 z,_,rr=solve(4,load=l);load_results.append(dict(ohms=None if np.isinf(l) else l,code13=float(z[13]),code15=float(z[15]),effective_output_resistance=rr))
wbad=[float(bad[1<<i]) for i in [3,2,1,0]]
# randomized independent component ratio model, exactly uniform ±1%, no product statistics
rng=np.random.default_rng(901);trials=300;miss=0;mins=[];maxerr=0
for _ in range(trials):
 n=8; br=2*R*(1+rng.uniform(-.01,.01,n));li=R*(1+rng.uniform(-.01,.01,n-1));te=2*R*(1+rng.uniform(-.01,.01))
 z,_,_=solve(n,br,li,te);diff=np.diff(z);mins.append(float(diff.min()));miss+=bool(np.any(diff<0))
 for k in [0,1,127,128,255,int(rng.integers(0,256))]:
  bits=(k>>np.arange(n-1,-1,-1))&1;maxerr=max(maxerr,abs(thevenin(bits,br,li,te)-z[k]))
for n in [2,4,6,8,10]:
 z,_,_=solve(n);assert np.max(np.abs(z-V*np.arange(2**n)/2**n))<1e-12
result=dict(R=R,V=V,ideal=ideal.tolist(),nodes=nodes.tolist(),rout=rout,weights=weights,bad=bad.tolist(),bad_weights=wbad,bad_rout=brout,bad_branch=badbr.tolist(),load_results=load_results,random_trials=trials,random_seed=901,nonmonotonic_count=miss,random_minsteps=mins,thevenin_maxerr=maxerr)
(ROOT/'results.json').write_text(json.dumps(result,indent=2))
meta=[]
def fig(t,s=(7.2,4.7)):
 f,a=plt.subplots(figsize=s,dpi=110,layout='constrained');a.set_title(t,fontproperties=title);return f,a
def save(f,n,role):
 p=ROOT/'assets'/f'{n:02}.png';f.savefig(p);plt.close(f)
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path=f'assets/{n:02}.png',type='原创电路示意或节点方程计算',role=role,width=w,height=h,minimum_font_px=23))
def line(a,x1,y1,x2,y2,c=D,lw=2):a.plot([x1,x2],[y1,y2],color=c,lw=lw)
def resistor(a,x1,y1,x2,y2,label,c=D,off=.18):
 # rectangle IEC symbol, terminals wires
 x=(x1+x2)/2;y=(y1+y2)/2
 if y1==y2:
  line(a,x1,y1,x-.24,y,c);line(a,x+.24,y,x2,y2,c);a.add_patch(Rectangle((x-.24,y-.09),.48,.18,fc='white',ec=c,lw=2));a.text(x,y+off,label,ha='center',va='bottom',color=c)
 else:
  line(a,x1,y1,x,y+.24,c) if y1>y2 else line(a,x1,y1,x,y-.24,c)
  line(a,x,y-.24,x2,y2,c) if y1>y2 else line(a,x,y+.24,x2,y2,c)
  a.add_patch(Rectangle((x-.09,y-.24),.18,.48,fc='white',ec=c,lw=2));a.text(x+.16,y,label,va='center',ha='left',color=c)
def ground(a,x,y):
 line(a,x,y,x,y-.10);line(a,x-.18,y-.10,x+.18,y-.10);line(a,x-.11,y-.17,x+.11,y-.17);line(a,x-.05,y-.24,x+.05,y-.24)
def canvas(a,x,y):a.set(xlim=x,ylim=y);a.set_aspect('equal');a.axis('off')
def ladder(a,n=4,bits=None,values=None,highlight=None):
 xs=np.arange(n)*1.3
 for j,x in enumerate(xs):
  c=O if j==highlight else D
  if j<n-1:resistor(a,x,1.5,x+1.3,1.5,'R')
  resistor(a,x,1.5,x,.25,'2R',c);a.scatter([x],[1.5],color=c,s=35,zorder=4)
  a.scatter([x],[.25],facecolors='white',edgecolors=c,s=38,zorder=4)
  if bits is None:a.text(x,.05,f'b{n-1-j}',ha='center',va='top',color=c)
  else:a.text(x,.05,str(int(bits[j])*4)+'V',ha='center',va='top',color=c)
  if values is not None:a.text(x,1.87,f'{values[j]:.3f}V',ha='center',color=B,fontsize=16)
 line(a,-.55,1.5,0,1.5);a.text(-.5,1.77,'输出',ha='center',color=B)
 xt=xs[-1]+1.05;line(a,xs[-1],1.5,xt,1.5);resistor(a,xt,1.5,xt,.25,'2R');ground(a,xt,.25)
 a.text(xs[-1]/2,-.52,'各支路电压共地' if bits is not None else '各b位控制端选择0V或4V，共地',ha='center',color=D,fontsize=17);canvas(a,(-.8,xt+.62),(-.75,2.25))
f,a=fig('四位输入，16个电压台阶')
a.step(np.arange(16),ideal,where='post',color=B,lw=3);a.scatter(np.arange(16),ideal,color=O,s=32);a.set(xlabel='数字码（十进制）',ylabel='输出电压（V）',xticks=[0,4,8,12,15],ylim=(-.1,4.1));a.grid(alpha=.2);save(f,1,'实际节点方程算出的四位DAC阶梯')
f,a=fig('只用R和2R，构成四位电路')
ladder(a);save(f,2,'完整电压模式梯DAC拓扑端接和每位支路')
f,a=fig('一位开关：在0V与4V之间选择')
for j,b in enumerate([0,1]):
 x=j*2.8;resistor(a,x+1.1,2.15,x+1.1,1.1,'2R');a.scatter([x+1.1],[1.1],s=35,facecolors='white',edgecolors=D,zorder=5)
 for xx,label in [(x+.3,'0V'),(x+1.9,'4V')]:
  a.scatter([xx],[.5],s=35,facecolors='white',edgecolors=D,zorder=5);line(a,xx,.5,xx,.22);a.text(xx,.02,label,ha='center',va='top')
 line(a,x+1.1,1.1,x+(.3 if b==0 else 1.9),.5,O,3);a.text(x+1.1,2.38,f'b={b}',ha='center',color=O)
a.text(2.5,-.5,'理想二选一开关，电压源共地',ha='center');canvas(a,(-.1,5.2),(-.75,2.7));save(f,3,'二进制位控制理想电压源的两个状态')
f,a=fig('末端两根2R并联，等效为R')
resistor(a,0,1.8,0,.3,'2R');resistor(a,1.2,1.8,1.2,.3,'2R');line(a,0,1.8,1.2,1.8);line(a,0,.3,1.2,.3);ground(a,.6,.3)
a.scatter([.6],[1.8],color=B,s=45,zorder=4);a.text(.6,2.1,'从端口看入',ha='center',color=B);a.annotate('',(2.15,1.05),(1.7,1.05),arrowprops=dict(arrowstyle='->',lw=2))
resistor(a,2.8,1.8,2.8,.3,'R',B);a.scatter([2.8],[1.8],color=B,s=45,zorder=4);ground(a,2.8,.3);canvas(a,(-.4,3.5),(-.2,2.5));save(f,4,'置零源后最末端的并联等效电阻')
f,a=fig('向左一节：右侧等效仍为2R')
resistor(a,0,1.5,1.3,1.5,'R');resistor(a,1.3,1.5,1.3,.25,'R',B);ground(a,1.3,.25);resistor(a,0,1.5,0,.25,'2R');ground(a,0,.25);a.scatter([0],[1.5],color=B,s=44,zorder=4);a.annotate('从此看入',(0,1.5),(-.25,2.05),arrowprops=dict(arrowstyle='->',color=B),color=B,ha='center');a.text(.65,-.3,'两路都是2R',ha='center',color=O);canvas(a,(-.6,2.1),(-.55,2.3));save(f,5,'递推等效阻值为何不随级数改变')
f,a=fig('两条等阻路径：节点取电压平均')
resistor(a,0,1.4,1.7,1.4,'2R');resistor(a,1.7,1.4,3.4,1.4,'2R');a.scatter([1.7],[1.4],color=O,s=80,zorder=4);a.text(0,1.85,'4V',ha='center');a.text(3.4,1.85,'0V',ha='center');a.text(1.7,.8,'2V',ha='center',color=O);canvas(a,(-.4,3.8),(.3,2.25));save(f,6,'两等阻源并联开路节点电压平均')
f,a=fig('最高位单独为1：输出2V')
ladder(a,bits=[1,0,0,0],highlight=0);save(f,7,'最高位支路接4V其余0V的单比特权重')
f,a=fig('下一位单独为1：输出1V')
ladder(a,bits=[0,1,0,0],highlight=1);save(f,8,'次高位与输出之间多一级减半')
f,a=fig('每位的电压贡献依次减半')
a.bar(np.arange(4),weights,color=[B,O,P,G]);a.set(xticks=range(4),xticklabels=['b3','b2','b1','b0'],ylabel='输出电压（V）',ylim=(0,2.3))
for j,w in enumerate(weights):a.text(j,w+.06,f'{w:g}',ha='center')
save(f,9,'实际单位置1输出权重')
f,a=fig('1101：四个节点的实际电压')
ladder(a,bits=[1,1,0,1],values=nodes[13]);save(f,10,'1101时各实际节点电压由节点方程计算')
f,a=fig('三份有效贡献相加得到3.25V')
a.barh([0],[2],color=B);a.barh([0],[1],left=2,color=O);a.barh([0],[.25],left=3,color=P);a.text(1,0,'2',color='white',ha='center');a.text(2.5,0,'1',color='white',ha='center');a.annotate('0.25',(3.12,0),(3.2,.55),arrowprops=dict(arrowstyle='->'),ha='center');a.set(xlabel='输出电压（V）',yticks=[],xlim=(0,3.6),ylim=(-.7,.85));save(f,11,'1101的二进制电压贡献实际加和')
f,a=fig('分辨率越高，同一参考电压的台阶越小')
ns=[2,4,6,8,10];a.semilogy(ns,[4/2**n for n in ns],'-o',color=B);a.set(xticks=ns,xlabel='位数 N',ylabel='理想码步（V）');a.grid(alpha=.2);save(f,12,'实际理想码步随位数指数变化')
f,a=fig('输出端接上负载，电压会变低')
resistor(a,0,1.5,1.5,1.5,'10kΩ');a.scatter([0],[1.5],facecolors='white',edgecolors=D,s=50,zorder=5);a.text(0,1.95,'理想源 +3.25V',ha='center');a.scatter([1.5],[1.5],color=O,s=50,zorder=3);resistor(a,1.5,1.5,1.5,.25,'RL=10kΩ',O);ground(a,1.5,.25);a.text(.5,-.18,'电压源与负载共地',ha='center');a.text(1.5,1.95,'1.625V',ha='center',color=O);canvas(a,(-.9,3.0),(-.5,2.3));save(f,13,'对外等效源接同阻负载的实际分压')
f,a=fig('1101的实际负载电压计算')
xx=[1,10,100,1000];yy=[z['code13'] for z in load_results[:-1]]
a.semilogx(xx,yy,'-o',color=O);a.axhline(ideal[13],ls='--',color=B,label='空载 3.25 V');a.set(xticks=xx,xticklabels=[str(i) for i in xx],xlabel='外接负载（kΩ）',ylabel='输出电压（V）',ylim=(0,3.65));a.legend(loc='lower right');save(f,14,'多个实际阻性负载的电压解')
f,a=fig('最高位电阻偏大，权重改变')
a.bar(np.arange(4)-.18,weights,width=.36,color=B,label='理想');a.bar(np.arange(4)+.18,wbad,width=.36,color=O,label='最高位2R偏大20%');a.set(xticks=range(4),xticklabels=['b3','b2','b1','b0'],ylabel='单位置1的电压（V）');a.legend(loc='upper right');save(f,15,'单一支路失配引发四位权重偏移')
f,a=fig('码值从0111到1000，电压反而下降')
a.plot(np.arange(16),ideal,'-o',color=B,label='理想');a.plot(np.arange(16),bad,'-o',color=O,label='最高位偏差20%');a.set(xlim=(5.5,9.5),ylim=(1.2,2.5),xticks=[6,7,8,9],xticklabels=['0110','0111','1000','1001'],ylabel='输出电压（V）');a.legend(loc='upper left');save(f,16,'进位处实际非单调反例')
f,a=fig('随机电阻误差下的最小相邻码步')
a.hist(np.array(mins)*1000,bins=24,color=B);a.axvline(0,color=O,ls='--',lw=2);a.axvline(15.625,color=P,ls='--',lw=2);a.set_xlim(-18,20);a.set(xlabel='每组最小码步（mV）',ylabel='试验组数');a.text(.03,.94,f'{miss}/{trials}组有负码步',ha='left',va='top',transform=a.transAxes,color=O);a.annotate('理想码步\n15.625mV',(15.625,32),(1,36),ha='left',color=P,arrowprops=dict(arrowstyle='->',color=P));save(f,17,'八位梯网随机失配的实际最小码步分布')
f,a=fig('理想输出不会达到4V参考端')
ns=[2,4,6,8,10];top=[V*(1-2**-n) for n in ns];a.plot(ns,top,'-o',color=B);a.axhline(4,ls='--',color=O,label='参考4V');a.set(xticks=ns,xlabel='位数 N',ylabel='全1码输出（V）',ylim=(2.9,4.1));a.legend(loc='lower right');save(f,18,'有限位数理想满码输出接近但低于参考')
(ROOT/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in result.items() if k not in ['nodes','random_minsteps']},indent=2))
