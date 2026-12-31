from pathlib import Path
from fractions import Fraction as F
import json,random
import numpy as np
import scipy
from scipy.interpolate import CubicSpline,PchipInterpolator
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
base=Path(__file__).resolve().parent;assets=base/'assets';assets.mkdir(exist_ok=True)
def sign(a):return (a>0)-(a<0)
def pchip(x,y):
 h=[b-a for a,b in zip(x,x[1:])];d=[(b-a)/v for a,b,v in zip(y,y[1:],h)]
 if len(x)==2:return [d[0],d[0]],h,d
 def edge(h0,h1,d0,d1):
  m=((2*h0+h1)*d0-h0*d1)/(h0+h1)
  if sign(m)!=sign(d0):return F(0)
  if sign(d0)!=sign(d1) and abs(m)>3*abs(d0):return 3*d0
  return m
 m=[edge(h[0],h[1],d[0],d[1])]
 for i in range(1,len(x)-1):
  if d[i-1]*d[i]<=0:m.append(F(0))
  else:
   w1=2*h[i]+h[i-1];w2=h[i]+2*h[i-1]
   m.append((w1+w2)/(w1/d[i-1]+w2/d[i]))
 m.append(edge(h[-1],h[-2],d[-1],d[-2]))
 return m,h,d
# Local cubic in t=(X-x_i)/h_i, exact rational coefficients ascending.
def hermite(y0,y1,h,m0,m1):return [y0,h*m0,3*(y1-y0)-h*(2*m0+m1),2*(y0-y1)+h*(m0+m1)]
def val(c,t):return sum(c[i]*t**i for i in range(4))
def min_derivative(c):
 q=[c[1],2*c[2],3*c[3]]
 pts=[F(0),F(1)]
 if q[2]!=0:
  t=-q[1]/(2*q[2])
  if 0<t<1:pts.append(t)
 v=[q[0]+q[1]*t+q[2]*t*t for t in pts];return min(v),max(v)
def extrema(c):
 roots=np.roots([3*float(c[3]),2*float(c[2]),float(c[1])]);ts=[0.,1.]+[float(t.real) for t in roots if abs(t.imag)<1e-12 and 0<t.real<1]
 vv=[float(val(c,t)) for t in ts];return dict(min=min(vv),max=max(vv),extrema=[[t,v] for t,v in zip(ts,vv)])
def floats(seq):return [float(v) for v in seq]
x=list(map(F,[0,1,2,4,5]));y=[F(0),F(1),F(21,20),F(11,10),F(2)]
m,h,d=pchip(x,y);xf,yf=floats(x),floats(y);pc=PchipInterpolator(xf,yf);cs=CubicSpline(xf,yf,bc_type='natural')
C=[hermite(y[i],y[i+1],h[i],m[i],m[i+1]) for i in range(len(h))]
# natural spline via exact Fraction tridiagonal equations for second derivatives M.
def natural(x,y):
 n=len(x);h=[b-a for a,b in zip(x,x[1:])];d=[(b-a)/v for a,b,v in zip(y,y[1:],h)]
 mat=[[F(int(i==j)) if i in (0,n-1) else F(0) for j in range(n)]+[F(0)] for i in range(n)]
 for i in range(1,n-1):
  mat[i][i-1]=h[i-1];mat[i][i]=2*(h[i-1]+h[i]);mat[i][i+1]=h[i];mat[i][-1]=6*(d[i]-d[i-1])
 for i in range(n):
  v=mat[i][i];mat[i]=[z/v for z in mat[i]]
  for j in range(n):
   if j==i:continue
   v=mat[j][i];mat[j]=[a-v*b for a,b in zip(mat[j],mat[i])]
 M=[r[-1] for r in mat];left=[d[i]-h[i]*(2*M[i]+M[i+1])/6 for i in range(n-1)];right=d[-1]+h[-1]*(M[-2]+2*M[-1])/6
 return left+[right],M
nm,M=natural(x,y);NC=[hermite(y[i],y[i+1],h[i],nm[i],nm[i+1]) for i in range(len(h))]
assert max(abs(pc(xf,1)-m))<1e-12 and max(abs(cs(xf,1)-nm))<1e-12
for i in range(4):
 for j in range(101):
  t=F(j,100);xx=float(x[i]+h[i]*t)
  assert abs(float(val(C[i],t))-pc(xx))<1e-12
  assert abs(float(val(NC[i],t))-cs(xx))<1e-12
ext=[extrema(c) for c in NC]
# independent exact rational monotonicity test, including reversals and flat intervals
rng=random.Random(20270327);counts={'tables':0,'intervals':0,'increasing':0,'decreasing':0,'flat':0,'exact_sign_failures':0,'scipy_samples':0,'max_scipy_error':0.0}
for k in range(300):
 n=rng.randrange(2,13);xx=[F(0)];yy=[F(rng.randrange(-4,5))]
 for i in range(n-1):
  xx.append(xx[-1]+F(rng.randrange(1,11),rng.randrange(1,6)));inc=rng.randrange(0,8) if k%3==0 else -rng.randrange(0,8) if k%3==1 else rng.randrange(-7,8);yy.append(yy[-1]+F(inc,rng.randrange(1,6)))
 mm,hh,dd=pchip(xx,yy);sp=PchipInterpolator(floats(xx),floats(yy));counts['tables']+=1
 for i in range(n-1):
  c=hermite(yy[i],yy[i+1],hh[i],mm[i],mm[i+1]);lo,hi=min_derivative(c);counts['intervals']+=1
  kind='increasing' if dd[i]>0 else 'decreasing' if dd[i]<0 else 'flat';counts[kind]+=1
  good=(lo>=0 if kind=='increasing' else hi<=0 if kind=='decreasing' else lo==hi==0)
  counts['exact_sign_failures']+=not good;assert good
  for j in range(17):
   t=F(j,16);v=abs(float(val(c,t))-float(sp(float(xx[i]+hh[i]*t))));counts['max_scipy_error']=max(counts['max_scipy_error'],v);counts['scipy_samples']+=1
# plateau and nonmonotonic distinct examples
xp=[0,1,2,3];yp=[0,1,1,2];cp=CubicSpline(xp,yp,bc_type='natural');pp=PchipInterpolator(xp,yp)
xt=[0,1,2,3,4];yt=[0,2,1,1,3];pt=PchipInterpolator(xt,yt)
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);tf=FontProperties(fname=font.get_file(),size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#367b9f';green='#259887';orange='#ce6a31';gray='#dce3e6';purple='#8764a1'
meta=[]
def fg(title,sz=(7.2,4.7)):
 f,a=plt.subplots(figsize=sz,layout='constrained');a.set_title(title,fontproperties=tf,pad=12);return f,a
def save(f,num,role):
 path=assets/f'{num:02}.png';f.savefig(path,dpi=110);plt.close(f)
 with Image.open(path) as im:im.verify()
 with Image.open(path) as im:w,h=im.size
 meta.append(dict(path='assets/'+path.name,type='原创数值实验/几何教学图',role=role,width=w,height=h,minimum_font_px=23))
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def nodes(a,x=xf,y=yf):a.scatter(x,y,c='#263c49',s=65,zorder=6)
tt=np.linspace(0,5,1001)
f,a=fg('同样穿过五个点，曲线却往下掉');a.plot(tt,cs(tt),color=orange,lw=3,label='自然三次样条');a.plot(tt,pc(tt),color=green,lw=3,label='PCHIP');nodes(a);a.legend(prop=font,loc='upper left');a.set_xlabel('表格输入');a.set_ylabel('表格输出');save(f,1,'同一单调表格数据两种实际插值的逆向下跌对照')
f,a=fg('原始表格：输入越大，输出不下降');a.plot(xf,yf,'-o',color=blue,lw=3)
for i,(u,v) in enumerate(zip(xf,yf)):text(a,u,v+.07,str(v),ha='center')
a.set_xticks(xf);a.set_ylim(-.1,2.25);a.set_xlabel('输入');a.set_ylabel('输出');save(f,2,'合成单调标定表与具体五个样本，折线作为参照')
f,a=fg('局部放大：两个相邻区间外溢');t=np.linspace(1,4,601);a.plot(t,cs(t),color=orange,label='自然三次',lw=3);a.plot(t,pc(t),color=green,label='PCHIP',lw=3);a.hlines([1,1.05],1,2,color=gray,linestyle='--');a.fill_between([1,2],1,1.05,color=blue,alpha=.12);a.fill_between([2,4],1.05,1.1,color=blue,alpha=.12);nodes(a,xf[1:4],yf[1:4]);a.set_xlabel('输入');a.set_ylabel('输出');a.legend(prop=font,loc='lower left');save(f,3,'两个缓慢上升区间的端点值范围与自然样条实际越界')
f,a=fg('曲线局部斜率为负，就在倒退');a.plot(tt,cs(tt,1),c=orange,label='自然三次',lw=3);a.plot(tt,pc(tt,1),c=green,label='PCHIP',lw=3);a.axhline(0,c='#56656e',ls='--');a.set_xlabel('输入');a.set_ylabel('导数');a.legend(prop=font);save(f,4,'实际两种曲线导数，显示自然样条负斜率区间')
f,a=fg('连端点都相等，仍可能出现波动');t=np.linspace(1,2,501);a.plot(t,cp(t),color=orange,label='自然三次',lw=3);a.plot(t,pp(t),color=green,label='PCHIP',lw=3);nodes(a,[1,2],[1,1]);a.legend(prop=font,loc='upper right');a.set_xlabel('输入');a.set_ylabel('输出');save(f,5,'独立平台表[0,1,1,2]上自然样条过冲与PCHIP保持平坦')
f,a=fg('割线斜率：每段平均上升多少');a.bar(np.arange(4),floats(d),color=[blue,green,green,blue]);a.set_xticks(range(4),['0→1','1→2','2→4','4→5']);a.set_ylabel('割线斜率')
for i,v in enumerate(d):text(a,i,float(v)+.03,f'{float(v):.3g}',ha='center')
a.set_ylim(0,1.18);save(f,6,'实际四段割线斜率1、.05、.025、.9，与非等间距有关')
f,a=fg('同一节点：算术平均与调和平均');v=[float((d[0]+d[1])/2),float(m[1])];a.bar([0,1],v,color=[orange,green]);a.set_xticks([0,1],['算术平均','调和平均'],fontproperties=font);a.set_ylim(0,.62);a.set_ylabel('节点斜率')
for i,z in enumerate(v):text(a,i,z+.02,f'{z:.4f}',ha='center')
save(f,7,'相邻斜率1和.05时两种平均值的真实差异')
f,a=fg('相邻间距不同，权重也不同');a.plot(xf[1:4],yf[1:4],'-o',color=blue,lw=3);a.annotate('h左=1',(1.5,1.025),xytext=(1.25,1.085),fontproperties=font,arrowprops=dict(arrowstyle='->'));a.annotate('h右=2',(3,1.075),xytext=(2.6,1.13),fontproperties=font,arrowprops=dict(arrowstyle='->'));a.set_xlim(.85,4.15);a.set_ylim(.98,1.15);a.set_xticks([1,2,4]);a.set_xlabel('输入');a.set_ylabel('输出');save(f,8,'节点x=2左右间隔1、2及对应加权调和公式的几何来源')
f,a=fg('端点斜率不一定等于割线斜率');t=np.linspace(0,1,201);a.plot(t,pc(t),c=green,lw=3,label='PCHIP局部');a.plot(t,t,c=blue,ls='--',label='首段割线');u=np.linspace(0,.5,101);a.plot(u,float(m[0])*u,c=orange,ls='--',label='左端切线');nodes(a,[0,1],[0,1]);a.set_xlabel('输入');a.set_ylabel('输出');a.legend(prop=font,loc='lower right');save(f,9,'左端一侧估算斜率1.475，并非首段割线1')
f,a=fg('两个端点加两条切线，确定一段三次');t=np.linspace(1,2,301);a.plot(t,pc(t),c=green,lw=3);u=np.linspace(1,1.25,101);a.plot(u,1+float(m[1])*(u-1),c=orange,lw=2);u=np.linspace(1.75,2,101);a.plot(u,1.05+float(m[2])*(u-2),c=orange,lw=2);nodes(a,[1,2],[1,1.05]);a.set_xlabel('输入');a.set_ylabel('输出');save(f,10,'实际[1,2]段Hermite，端点切线决定曲形')
f,a=fg('同一点左右导数接上了');t=np.linspace(1,4,501);a.plot(t,pc(t,1),c=green,lw=3);a.scatter([2],[float(m[2])],s=90,c=orange,zorder=9);a.set_xlabel('输入');a.set_ylabel('一阶导数');save(f,11,'PCHIP节点x=2的连续一阶导数')
f,a=fg('二阶导数却允许在节点跳变');t1=np.linspace(1,2,201);t2=np.linspace(2,4,201);left2=(2*float(C[1][2])+6*float(C[1][3])*(t1-1)/float(h[1]))/float(h[1])**2;right2=(2*float(C[2][2])+6*float(C[2][3])*(t2-2)/float(h[2]))/float(h[2])**2;a.plot(t1,left2,c=blue,lw=3,label='左段二阶导');a.plot(t2,right2,c=orange,lw=3,label='右段二阶导');a.scatter([2,2],[left2[-1],right2[0]],c=[blue,orange],s=60,zorder=9);a.axvline(2,ls='--',c=gray);a.set_xlabel('输入');a.set_ylabel('二阶导数');a.legend(prop=font);save(f,12,'实际PCHIP在x=2的二阶导数左右变化')
f,a=fg('归一化导数的四个安全角点');t=np.linspace(0,1,301)
for z,label,c in [(6*t*(1-t),'(0,0)',blue),(3*(1-t)**2,'(3,0)',green),(3*t*t,'(0,3)',orange),(3*(2*t-1)**2,'(3,3)',purple)]:a.plot(t,z,label=label,c=c,lw=3)
a.set_xlabel('段内位置 t');a.set_ylabel('P′ / 割线斜率');a.legend(prop=font,ncol=2);a.set_ylim(-.08,3.4);save(f,13,'正方形[0,3]²四角的归一化导数均非负')
f,a=fg('涨、跌、平台：每段尊重局部方向');t=np.linspace(0,4,801);a.plot(t,pt(t),c=green,lw=3);nodes(a,xt,yt);a.set_xlabel('输入');a.set_ylabel('输出');a.set_xticks(xt);save(f,14,'非全局单调的独立数据示例；拐点斜率为零、平台保持平坦')
f,a=fg('300组有理数表格：逐段核查');vals=[counts[k] for k in ['increasing','decreasing','flat']];a.bar([0,1,2],vals,color=[green,orange,blue]);a.set_xticks([0,1,2],['上升段','下降段','平台段'],fontproperties=font);a.set_ylabel('区间数')
for i,z in enumerate(vals):text(a,i,z+25,str(z),ha='center')
a.set_ylim(0,max(vals)*1.18);save(f,15,'精确有理二次导数区间极值检查的实际样本分类')
f,a=fg('外推：表格之外仍可能转弯');t=np.linspace(-1.1,6.2,801);a.plot(t,pc(t),color=green,lw=3);a.axvspan(0,5,color=blue,alpha=.10);nodes(a);a.set_xlabel('输入');a.set_ylabel('输出');save(f,16,'实际PCHIP默认外推在数据范围外不受保单调保证')
f,a=fg('九个节点：只改中间一个值');xl=np.arange(9,dtype=float);yl=np.array([0.,1.,1.05,1.1,2.,2.1,2.3,3.,3.1]);yl2=yl.copy();yl2[4]=2.05;pc1=PchipInterpolator(xl,yl);pc2=PchipInterpolator(xl,yl2);cs1=CubicSpline(xl,yl,bc_type='natural');cs2=CubicSpline(xl,yl2,bc_type='natural');tl=np.linspace(0,8,1601);pchange=pc2(tl)-pc1(tl);nchange=cs2(tl)-cs1(tl);assert np.max(abs(pchange[(tl<=2)|(tl>=6)]))<1e-13;a.plot(tl,pchange,c=green,label='PCHIP变化量',lw=3);a.plot(tl,nchange,c=orange,label='自然三次变化量',lw=3);a.axhline(0,c=gray);a.axvline(4,ls='--',c=blue);a.set_xlabel('输入');a.set_ylabel('修改后减修改前');a.legend(prop=font);save(f,17,'九节点修改x=4一个样本后的两种插值改变量，PCHIP在[0,2]和[6,8]无变化')
res={'x':xf,'y':yf,'h':floats(h),'secants':floats(d),'pchip_slopes':floats(m),'pchip_slopes_exact':[str(v) for v in m],'natural_slopes':floats(nm),'natural_exact':[str(v) for v in nm],'natural_second_exact':[str(v) for v in M],'pchip_coeff_exact':[[str(v) for v in cc] for cc in C],'natural_coeff_exact':[[str(v) for v in cc] for cc in NC],'natural_extrema':ext,'pchip_derivative_minmax_t':[[str(v) for v in min_derivative(c)] for c in C],'random':counts,'seed':20270327,'scipy':scipy.__version__,'local_change':{'x':xl.tolist(),'y':yl.tolist(),'y2':yl2.tolist(),'pchip_far_max':float(np.max(abs(pchange[(tl<=2)|(tl>=6)]))),'natural_far_max':float(np.max(abs(nchange[(tl<=2)|(tl>=6)])))}}
(base/'results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print(res)
