"""Original 1D steady-conduction linear FEM and independent exact physical reference."""
from pathlib import Path
import os,math,json,random
from fractions import Fraction
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next(f for f in [os.getenv('FEM_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file())
def real(v,lo,hi):
    if isinstance(v,(bool,np.bool_)) or not isinstance(v,(int,float,np.integer,np.floating)):raise ValueError('real scalar required')
    if isinstance(v,np.integer):v=int(v)
    if not lo<=v<=hi:raise ValueError('value out of bounds')
    v=float(v)
    if not math.isfinite(v) or not lo<=v<=hi:raise ValueError('finite scalar in bounds')
    return v
def vector(a,lo,hi,n=None):
    if type(a) not in (list,tuple) or len(a)>129 or (n is not None and len(a)!=n):raise ValueError('list or tuple length')
    return np.array([real(z,lo,hi) for z in a],float)
def fem(x,c,q,T0,T1):
    x=vector(x,0,10)
    if len(x)<2 or np.any(np.diff(x)<1e-5):raise ValueError('strict grid, spacing >=1e-5')
    m=len(x)-1;c=vector(c,1e-3,1e4,m);q=vector(q,-1e4,1e4,m);T0=real(T0,-1e3,1e3);T1=real(T1,-1e3,1e3)
    h=np.diff(x);g=c/h
    D=np.zeros(m+1);U=-g.copy();F=np.zeros(m+1)
    D[:-1]+=g;D[1:]+=g;F[:-1]+=q*h/2;F[1:]+=q*h/2
    T=np.empty(m+1);T[0]=T0;T[-1]=T1
    if m>1:
        diag=D[1:-1].copy();off=U[1:-1].copy();rhs=F[1:-1].copy()
        rhs[0]-=U[0]*T0;rhs[-1]-=U[-1]*T1
        # Thomas elimination for strictly positive definite interior system.
        for i in range(1,len(diag)):
            ratio=off[i-1]/diag[i-1];diag[i]-=ratio*off[i-1];rhs[i]-=ratio*rhs[i-1]
        z=np.empty(len(diag));z[-1]=rhs[-1]/diag[-1]
        for i in range(len(diag)-2,-1,-1):z[i]=(rhs[i]-off[i]*z[i+1])/diag[i]
        T[1:-1]=z
    residual=D*T-F;residual[:-1]+=U*T[1:];residual[1:]+=U*T[:-1]
    Q=-c*np.diff(T)/h
    return {'x':x,'c':c,'q':q,'D':D,'U':U,'F':F,'T':T,'Q':Q,'residual':residual}
def exact_nodes(x,c,q,T0,T1):
    # Independent continuous piecewise integration using exact rational arithmetic.
    fr=Fraction;x=[fr(z) for z in x];c=[fr(z) for z in c];q=[fr(z) for z in q];a=fr(T0);b=fr(T1)
    h=[r-l for l,r in zip(x,x[1:])];R=sum(l/k for l,k in zip(h,c));prefix=fr(0);offset=fr(0)
    for l,k,s in zip(h,c,q):
        offset+=(prefix*l+s*l*l/2)/k;prefix+=s*l
    Q0=(a-b-offset)/R
    T=[a];Q=Q0
    for l,k,s in zip(h,c,q):
        T.append(T[-1]-(Q*l+s*l*l/2)/k);Q+=s*l
    assert T[-1]==b
    return T,Q0,Q
def dense_reference(x,c,q,T0,T1):
    n=len(x);K=np.zeros((n,n));F=np.zeros(n)
    # Explicit full matrix assembly, separate solver.
    for i in range(n-1):
        h=x[i+1]-x[i];ke=c[i]/h*np.array([[1.,-1.],[-1.,1.]])
        K[i:i+2,i:i+2]+=ke;F[i:i+2]+=q[i]*h/2
    t=np.r_[T0,np.zeros(n-2),T1].astype(float)
    if n>2:t[1:-1]=np.linalg.solve(K[1:-1,1:-1],F[1:-1]-K[1:-1,0]*T0-K[1:-1,-1]*T1)
    return t,K,F
def serial(d):return {k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in d.items()}
hand=fem([0,1,2],[2,4],[0,0],80,20);assert np.allclose(hand['T'],[80,40,20]) and np.allclose(hand['Q'],[80,80])
_,K,F=dense_reference([0,1,2],[2,4],[0,0],80,20)
heated=fem([0,.25,.5,.75,1],[2]*4,[12]*4,20,20)
assert np.allclose(heated['T'],[20,20.5625,20.75,20.5625,20])
# Exact L2 and energy norm comparison for analytic quadratic T=20+3x(1−x).
def heat_true(x):return 20+3*x*(1-x)
def grad_true(x):return 3-6*x
gauss,gw=np.polynomial.legendre.leggauss(3);errors=[]
for n in [2,4,8,16,32,64,128]:
    xx=np.linspace(0,1,n+1);d=fem(xx.tolist(),[2]*n,[12]*n,20,20);L2=E=0.
    for i in range(n):
        h=xx[i+1]-xx[i];p=(gauss+1)/2*h+xx[i];a=(p-xx[i])/h;th=(1-a)*d['T'][i]+a*d['T'][i+1];grad=(d['T'][i+1]-d['T'][i])/h
        L2+=float(h/2*np.dot(gw,(heat_true(p)-th)**2));E+=float(h/2*np.dot(gw,2*(grad_true(p)-grad)**2))
    l2=math.sqrt(L2);en=math.sqrt(E);assert abs(l2-3/(math.sqrt(30)*n*n))<2e-11 and abs(en-math.sqrt(6)/n)<2e-11
    errors.append({'elements':n,'L2':l2,'energy_norm':en,'node_max_error':float(np.max(np.abs(d['T']-heat_true(xx))))})
# Misaligned material interface: integrate c exactly for constant basis derivative;
# effective arithmetic mean is correct weak form for constrained linear space, not physical series resistance.
mis_x=[0,.75,1.5,2];mis_c=[2,10/3,4];mis=fem(mis_x,mis_c,[0,0,0],80,20)
def hand_true(x):return np.where(x<=1,80-40*x,40-20*(x-1))
xx=np.linspace(0,2,801);mis_temp=np.interp(xx,mis['x'],mis['T']);mis_err=float(np.max(np.abs(mis_temp-hand_true(xx))))
mis_grad=(mis['T'][2]-mis['T'][1])/.75;mis_actual_Q=[-2*mis_grad,-4*mis_grad]
# Mixed nonuniform grid: physical source/shape nodal exact under aligned piecewise constants.
mix_x=[0,.25,.75,1,1.75,2];mix_c=[2,2,4,4,3];mix_q=[0,8,-4,12,0];mix=fem(mix_x,mix_c,mix_q,55,20);ref,Q0,Qend=exact_nodes(mix_x,mix_c,mix_q,55,20)
assert np.allclose(mix['T'],list(map(float,ref)))
# Random exact Fraction and dense solver references.
rng=random.Random(20270102);checked=0;totalnodes=0;maxfrac=0.;maxdense=0.;maxbalance=0.
for j in range(240):
    m=rng.randrange(1,12);h=[Fraction(rng.randrange(1,6),16) for _ in range(m)];x=[Fraction(0)]
    for z in h:x.append(x[-1]+z)
    c=[Fraction(rng.randrange(1,20),4) for _ in range(m)];q=[Fraction(rng.randrange(-16,17),2) for _ in range(m)];T0=rng.randrange(-20,81);T1=rng.randrange(-20,81)
    exact,ql,qr=exact_nodes(x,c,q,T0,T1);xf=list(map(float,x));cf=list(map(float,c));qf=list(map(float,q))
    sol=fem(xf,cf,qf,T0,T1);dense,*_=dense_reference(xf,cf,qf,T0,T1)
    e=float(np.max(np.abs(sol['T']-np.array(list(map(float,exact))))));d=float(np.max(np.abs(sol['T']-dense)))
    assert e<2e-10 and d<2e-10;maxfrac=max(maxfrac,e);maxdense=max(maxdense,d);maxbalance=max(maxbalance,abs(sol['residual'][0]+sol['residual'][-1]+sum(qf[i]*float(h[i]) for i in range(m))))
    if m>1:assert np.max(np.abs(sol['residual'][1:-1]))<2e-10
    assert abs(sol['residual'][0]-float(ql))<2e-10 and abs(sol['residual'][-1]+float(qr))<2e-10
    checked+=1;totalnodes+=m+1
bad=[lambda:fem([0],[1],[1],20,20),lambda:fem([0,0],[1],[0],20,20),lambda:fem([0,1e-6],[1],[0],20,20),lambda:fem([0,1,0],[1,1],[0,0],20,20),lambda:fem([0,1],[0],[0],20,20),lambda:fem([0,1],[1],[float('nan')],20,20),lambda:fem([0,1],[1],[0],True,20),lambda:fem([0,1],[True],[0],20,20),lambda:fem([0,1],[1],[],20,20),lambda:fem(np.array([0,1]),[1],[0],20,20),lambda:fem([0,11],[1],[0],20,20),lambda:fem([0,1],[1],[0],20,1e4),lambda:fem([0,1],[1],[1e5],20,20),lambda:fem([0,1],[1e5],[0],20,20),lambda:fem([0,1j],[1],[0],20,20)]
for fn in bad:
    try:fn()
    except ValueError:pass
    else:raise AssertionError('invalid accepted')
ext=0
if np.finfo(np.longdouble).nmant>np.finfo(np.float64).nmant:
    for nodes_bad in [[np.nextafter(np.longdouble(0),np.longdouble(-1)),1],[0,np.nextafter(np.longdouble(10),np.longdouble(11))]]:
        try:fem(nodes_bad,[1],[0],20,20)
        except ValueError:ext+=1
        else:raise AssertionError('extended boundary')
assert np.array_equal(fem([np.uint32(0),np.uint64(1)],[np.uint32(2)],[np.uint32(0)],np.uint32(80),np.uint32(20))['T'],[80,20])
r={'hand':serial(hand),'hand_K':K.tolist(),'heated':serial(heated),'convergence':errors,'misaligned':{'fem':serial(mis),'max_temperature_error':mis_err,'material_interface_actual_approx_flux':mis_actual_Q},'mixed':{'fem':serial(mix),'exact_T':[str(v) for v in ref],'exact_Q0':str(Q0),'exact_Qend':str(Qend)},'oracle':{'cases':checked,'nodes':totalnodes,'max_fraction_error':maxfrac,'max_dense_error':maxdense,'max_total_balance_error':maxbalance,'invalid':len(bad),'extended_invalid':ext}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,1800),BG);self.d=ImageDraw.Draw(self.im);self.y=38;self.txt(40,self.y,title,43,INK);self.y+=74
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
 def plot(self,x,series,xlabel,ylabel,ylim=None,marks=None):
    x=np.array(x);left,right,top,bot=145,910,self.y+60,self.y+405
    ymin,ymax=ylim or (min(float(np.min(v[0])) for v in series),max(float(np.max(v[0])) for v in series));X=lambda a:left+(a-x.min())/(x.max()-x.min())*(right-left);Y=lambda a:bot-(a-ymin)/(ymax-ymin)*(bot-top)
    for v in np.linspace(ymin,ymax,5):self.line([(left,Y(v)),(right,Y(v))],PALE,2);self.txt(left-10,Y(v),f'{v:.4g}',32,GRAY,'rm')
    for v in np.linspace(x.min(),x.max(),5):self.txt(X(v),bot+10,f'{v:.3g}',32,GRAY,'mt')
    self.line([(left,top),(left,bot),(right,bot)],GRAY,4);self.txt(left,top-45,ylabel,32,GRAY);self.txt(right,bot+55,xlabel,32,GRAY,'rt')
    for arr,color in series:self.line([(X(a),Y(b)) for a,b in zip(x,arr)],color,5)
    if marks:
      for xx,yy in marks:
        a,b=X(xx),Y(yy);self.d.ellipse((a-9,b-9,a+9,b+9),fill=ORANGE)
    self.y=bot+105
 def save(self,n,role):
    p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,self.y+28));im.save(HERE/p);meta.append({'path':p,'type':'原创稳态导热有限元实算及教学图','role':role,'width':im.width,'height':im.height,'minimum_font_px':32})
def rod(s,nodes,interfaces=None):
    left,right=80,880;X=lambda x:left+(x-nodes[0])/(nodes[-1]-nodes[0])*(right-left);y=s.y+50
    cuts=interfaces or [nodes[0],nodes[-1]]
    for i,(a,b) in enumerate(zip(cuts,cuts[1:])):s.d.rectangle((X(a),y,X(b),y+80),fill=[ORANGE,BLUE,PURPLE][i%3])
    for cut in cuts[1:-1]:
        if cut not in nodes:
            px=X(cut)
            for yy in range(y-15,y+112,16):s.line([(px,yy),(px,yy+8)],INK,4)
            s.txt(px,y-30,'界面 '+str(cut),32,INK,'mb')
    for i,x in enumerate(nodes):
        px=X(x);s.line([(px,y-20),(px,y+105)],INK,4);s.txt(px,y+124,f'{x:g}',32,INK,'mt')
    s.y=y+182
s=Sheet('两种材料，温度下降速度不同','2 m人工绝热侧壁模型；端点80°C、20°C。');rod(s,[0,1,2],[0,1,2]);s.plot(xx,[(hand_true(xx),BLUE)],'位置 x (m)','T (°C)',(20,80),list(zip(hand['x'],hand['T'])));s.note('左c=2，右c=4；界面40°C，Q=80 W。');s.save(1,'真实手例杆温度')
s=Sheet('一小段杆的稳态能量守恒','流入+产生=流出；正方向指向右。');y=s.y+105;s.d.rectangle((310,y,650,y+130),fill=PALE,outline=INK,width=4)
for a,b in [((90,y+65),(300,y+65)),((660,y+65),(870,y+65))]:
 s.line([a,b],ORANGE,8);s.d.polygon([b,(b[0]-25,b[1]-13),(b[0]-25,b[1]+13)],fill=ORANGE)
s.txt(185,y-45,'Q(x)',36,ORANGE,'mm');s.txt(760,y-45,'Q(x+Δx)',36,ORANGE,'mm');s.txt(480,y+65,'qΔx',40,GREEN,'mm');s.y=y+205;s.note('Q(x+Δx)−Q(x)=qΔx。');s.note('箭头为正方向；负Q表示实际向左。');s.save(2,'能量守恒微段')
s=Sheet('无热源：热阻像两段串联','c=kA；每段热阻 h/c，单位 K/W。');s.table(['段','c (W·m/K)','h/c (K/W)'],[['左 1 m','2','0.5'],['右 1 m','4','0.25'],['合计','','0.75']],[280,290,290]);s.note('热流：(80−20)/0.75=80 W。');s.note('中点：80−80×0.5=40°C。');s.save(3,'独立热阻手算参考')
s=Sheet('单元用直线连接两个节点','全局节点按位置编号，不是每段独立温度。');rod(s,[0,1,2],[0,1,2]);s.table(['单元','局部0映射','局部1映射'],[['左','全局0','全局1'],['右','全局1','全局2']],[240,310,310]);s.note('两单元共享x=1的同一个节点温度。');s.save(4,'相邻线性单元及共享节点')
s=Sheet('形函数是两个线性权重','局部 ξ=(x−左端)/h，从0到1。');u=np.linspace(0,1,101);s.plot(u,[(1-u,BLUE),(u,ORANGE)],'局部坐标 ξ','权重',(0,1));s.note('蓝 N1=1−ξ；橙 N2=ξ；总和始终1。');s.save(5,'线性形状函数')
s=Sheet('测试函数：只在相邻两段非零','内部节点x=1的帽形函数。');s.plot(xx,[(np.maximum(0,1-np.abs(xx-1)),GREEN)],'位置 x (m)','测试函数 v',(0,1));s.note('两端v=0；中心v=1。');s.save(6,'全局帽形函数与边界')
s=Sheet('弱式将二阶导数转为一阶','v 在固定温度端点为0。');s.note('强式：−(c T′)′=q',INK);s.note('乘测试函数并对长度积分。');s.note('边界项：−[v c T′]，两端为0。');s.note('留下：∫ c T′v′ dx = ∫ qv dx',BLUE);s.save(7,'从强式到弱式')
s=Sheet('每段只贡献一个2×2矩阵','h=1；左c=2，右c=4；本例q=0。');s.table(['单元','第一行','第二行'],[['左','2, −2','−2, 2'],['右','4, −4','−4, 4']],[240,310,310]);s.note('通式 K_e = c/h × [[1,−1],[−1,1]]。');s.save(8,'局部导热矩阵')
s=Sheet('组装：共用节点贡献相加','全局 K；行列索引从0开始。');s.table(['行/列','0','1','2'],[[str(i),*map(lambda z:f'{z:g}',row)] for i,row in enumerate(K)],[250,200,200,200]);s.note('K[1,1]=2+4=6；相邻项为负。');s.save(9,'实际全局矩阵')
s=Sheet('已知两端温度，只剩中点未知','T0=80°C；T2=20°C。');s.note('−2×80 + 6×T1 − 4×20 = 0',INK);s.note('6×T1 = 160+80 = 240',BLUE);s.note('T1 = 40°C',GREEN);s.save(10,'消元手算')
s=Sheet('温度梯度不同，热流相同','轴向热流Q=−cT′，单位 W。');s.table(['段','梯度 K/m','Q (W)'],[['左','−40','80'],['右','−20','80']],[260,320,280]);s.note('理想材料界面无接触热阻。');s.save(11,'真实无源界面热流')
s=Sheet('增加均匀热源：真实温度成为曲线','1 m、c=2、q=12 W/m、两端20°C。');px=np.linspace(0,1,401);s.plot(px,[(heat_true(px),BLUE),(np.interp(px,heated['x'],heated['T']),ORANGE)],'位置 x (m)','T (°C)',(20,20.8),list(zip(heated['x'],heated['T'])));s.note('蓝解析抛物线，橙4线性单元。');s.save(12,'实际受热杆内抛物线与离散结果')
s=Sheet('分布热源如何加到节点？','h=.25 m，q=12 W/m，每段生成3 W。');s.table(['节点','相邻段贡献','F (W)'],[[i,'1.5' if i in (0,4) else '1.5+1.5',f'{f:g}'] for i,f in enumerate(heated['F'])],[200,400,260]);s.note('所有节点载荷之和为12 W。');s.save(13,'实际均匀热源节点载荷')
s=Sheet('网格加密，实际误差如何下降？','解析温度与梯度对照，3点Gauss积分。');s.table(['单元数','L2 温度范数','能量范数'],[[z['elements'],f"{z['L2']:.3e}",f"{z['energy_norm']:.3e}"] for z in errors],[200,340,320]);s.note('L2: K·√m；能量范数: √(W·K)。');s.save(14,'实际L2与能量误差收敛')
s=Sheet('带热源时，线性单元的热流是阶梯','同一1m杆、4单元。');qx=np.linspace(0,1,401);qref=-2*grad_true(qx);qi=np.minimum((qx*4).astype(int),3);s.plot(qx,[(qref,BLUE),(heated['Q'][qi],ORANGE)],'位置 x (m)','Q (W)',(-6,6));s.note('蓝解析线性，橙单元内常值。');s.save(15,'热源时精确与离散热流')
s=Sheet('材料界面若落在单元内部','网格0、.75、1.5、2；界面x=1。');rod(s,mis_x,[0,1,2]);s.note('跨界单元长.75，左右长度.25和.5。');s.note('常梯度弱式 c平均=(2×.25+4×.5)/.75。');s.note('得到10/3；不等于串联热阻的等效值。');s.save(16,'界面不对齐的实际单元')
s=Sheet('不对齐会丢失真实斜率转折','同一两材料杆，实际FE与解析。');s.plot(xx,[(hand_true(xx),BLUE),(mis_temp,ORANGE)],'位置 x (m)','T (°C)',(20,80),list(zip(mis['x'],mis['T']))+[(1,float(np.interp(1,mis['x'],mis['T'])))]);s.note('x=1界面最大差约'+f'{mis_err:.3f}'+' K。');s.note('蓝解析，橙错位网格；橙点为查询位置。');s.note('跨界单元内真实c乘近似梯度：');s.note('左侧49.66 W，右侧99.31 W。');s.save(17,'未对齐界面的实际错误')
s=Sheet('混合材料、源项、不等网格','实际节点温度，与独立解析积分一致。');s.table(['节点x(m)','T (°C)'],[[f'{a:g}',f'{b:.5f}'] for a,b in zip(mix['x'],mix['T'])],[350,500]);s.note('q 可正可负；各单元参数见正文。');s.save(18,'非均匀材料和热源实际节点值')
s=Sheet('独立精确积分与稠密矩阵核对','240随机不同长度、材料、热源、端温。');s.table(['验证','结果'],[['随机案例',checked],['节点数',totalnodes],['Fraction最大温差 (K)',f'{maxfrac:.2e}'],['稠密求解最大差 (K)',f'{maxdense:.2e}'],['总热量平衡残差 (W)',f'{maxbalance:.2e}'],['非法输入拒绝',len(bad)],['扩展精度越界',ext]],[560,290]);s.save(19,'两种独立参考和能量平衡验证')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False))

