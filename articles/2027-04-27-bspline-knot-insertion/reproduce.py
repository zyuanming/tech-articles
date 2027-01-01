from pathlib import Path
from fractions import Fraction as F
from bisect import bisect_right
from functools import lru_cache
import json,random,os,platform
import numpy as np
from scipy.interpolate import BSpline
import scipy
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=os.environ.get('BSPLINE_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
font_manager.fontManager.addfont(FONT)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':17,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5','text.color':'#24354b','axes.labelcolor':'#24354b','axes.titlecolor':'#24354b'})
META=[]
def fig(rows=1,cols=1,h=4.7):return plt.subplots(rows,cols,figsize=(6.4,h),squeeze=False)
def done(f,n,role):
    f.tight_layout(pad=1.2);p=OUT/f'{n:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
    with Image.open(p) as im:w,h=im.size
    META.append(dict(path=f'assets/{n:02}.png',role=role,type='原创几何示意或实际精确/数值计算',width=w,height=h,minimum_font_px=33))
def mix(a,b,t):return tuple((1-t)*x+t*y for x,y in zip(a,b))
def valid(U,P,p):
    assert p>=1 and len(P)>=p+1 and len(U)==len(P)+p+1
    assert all(a<=b for a,b in zip(U,U[1:]))
    assert U[0]<U[-1] and U[:p+1]==[U[0]]*(p+1) and U[-p-1:]==[U[-1]]*(p+1)
    assert U.count(U[0])==U.count(U[-1])==p+1
    assert all(U.count(t)<=p for t in set(U) if U[0]<t<U[-1])
def span(U,P,p,u):
    assert U[p]<=u<=U[len(P)]
    return len(P)-1 if u==U[len(P)] else bisect_right(U,u)-1
def de_boor(U,P,p,u,trace=False):
    valid(U,P,p);k=span(U,P,p,u)
    d=list(P[k-p:k+1]);steps=[d.copy()]
    for r in range(1,p+1):
        for j in range(p,r-1,-1):
            i=k-p+j;den=U[i+p-r+1]-U[i];assert den>0
            a=(u-U[i])/den;d[j]=mix(d[j-1],d[j],a)
        steps.append(d[r:].copy())
    return (d[p],steps) if trace else d[p]
def bases(U,p,u,clamped=True):
    count=len(U)-p-1
    if clamped and u==U[-1]:return [F(0)]*(count-1)+[F(1)]
    @lru_cache(None)
    def b(i,d):
        if d==0:return F(int(U[i]<=u<U[i+1]))
        v=F(0)
        if U[i+d]!=U[i]:v+=(u-U[i])/(U[i+d]-U[i])*b(i,d-1)
        if U[i+d+1]!=U[i+1]:v+=(U[i+d+1]-u)/(U[i+d+1]-U[i+1])*b(i+1,d-1)
        return v
    return [b(i,p) for i in range(count)]
def direct(U,P,p,u):
    w=bases(U,p,u)
    assert sum(w)==1 and min(w)>=0
    return tuple(sum(a*pt[j] for a,pt in zip(w,P)) for j in range(len(P[0])))
def insert(U,P,p,u):
    valid(U,P,p);assert U[p]<u<U[len(P)]
    k=span(U,P,p,u);s=U.count(u);assert s<p
    Q=[]
    for i in range(len(P)+1):
        if i<=k-p:Q.append(P[i])
        elif i>=k-s+1:Q.append(P[i-1])
        else:
            den=U[i+p]-U[i];assert den>0
            Q.append(mix(P[i-1],P[i],(u-U[i])/den))
    V=U[:k+1]+[u]+U[k+1:];valid(V,Q,p)
    return V,Q
def fvec(a):return [str(x) for x in a]
def fpoints(P):return [fvec(p) for p in P]
P=[(F(0),F(0)),(F(2),F(4)),(F(4),F(0)),(F(6),F(2))]
U=list(map(F,[0,0,0,1,2,2,2]));p=2;u=F(1,2)
V,Q=insert(U,P,p,u)
C,steps=de_boor(U,P,p,u,True)
assert C==(F(7,4),F(5,2)) and direct(U,P,p,u)==direct(V,Q,p,u)==C
assert Q==[(F(0),F(0)),(F(1),F(2)),(F(5,2),F(3)),(F(4),F(0)),(F(6),F(2))]
Qedit=list(Q);Qedit[1]=(Q[1][0],Q[1][1]+F(4,5))
Pedit=list(P);Pedit[1]=(P[1][0],P[1][1]+F(4,5))
Pnaive=P[:2]+[C]+P[2:]
V2,Q2=insert(V,Q,p,u);V3,Q3=insert(V2,Q2,p,F(1))
assert Q2[2]==C
try:insert(V2,Q2,p,u)
except AssertionError:rejected=True
else:raise AssertionError('excess multiplicity accepted')
def spline(U,P,p):return BSpline(np.array(U,dtype=float),np.array(P,dtype=float),p,extrapolate=False)
xs=np.linspace(0,2,1001);old=spline(U,P,p)(xs);new=spline(V,Q,p)(xs)
edit=spline(V,Qedit,p)(xs);oldedit=spline(U,Pedit,p)(xs);naive=spline(V,Pnaive,p)(xs)
results={'degree':p,'knots':fvec(U),'controls':fpoints(P),'insert_u':str(u),'new_knots':fvec(V),'new_controls':fpoints(Q),'C_half':fvec(C),'de_boor_steps':[fpoints(s) for s in steps],
 'basis_half':fvec(bases(U,p,u)),'new_basis_half':fvec(bases(V,p,u)),
 'dense_error_max':float(np.linalg.norm(old-new,axis=1).max()),'naive_error_max':float(np.linalg.norm(old-naive,axis=1).max()),
 'edit_max':float(np.linalg.norm(edit-new,axis=1).max()),'edit_outside_max':float(np.linalg.norm(edit[xs>=1]-new[xs>=1],axis=1).max()),
 'second_insert_controls':fpoints(Q2),'second_insert_knots':fvec(V2),'bezier_controls':fpoints(Q3),'bezier_knots':fvec(V3),'excess_rejected':rejected}
# Exact polynomial equality certificate for each nonempty refined span: p+1 distinct interior rational points,
# plus every boundary. Independent direct basis and de Boor.
def certificate(U,P,V,Q,p):
    bounds=sorted(set(V[p:len(Q)+1]));tests=0
    for a,b in zip(bounds,bounds[1:]):
        for j in range(1,p+2):
            t=a+(b-a)*F(j,p+2)
            assert direct(U,P,p,t)==direct(V,Q,p,t)==de_boor(U,P,p,t)==de_boor(V,Q,p,t)
            tests+=1
    for t in bounds:
        assert direct(U,P,p,t)==direct(V,Q,p,t)==de_boor(U,P,p,t)==de_boor(V,Q,p,t)
        tests+=1
    return tests
results['hand_certificate_points']=certificate(U,P,V,Q,p)
# Explicit random nonuniform clamped knots; repeat insert into existing knots when possible.
rng=random.Random(1827);cases=tests=repeat_cases=0;scipyerr=0.;controlerr=0.
for case in range(60):
    pp=rng.randint(1,4)
    interior=sorted(rng.sample(range(1,24),rng.randint(1,5)))
    UK=[F(0)]*(pp+1)
    for t in interior:UK += [F(t,8)]*rng.randint(1,min(2,pp))
    UK += [F(3)]*(pp+1)
    PK=[(F(rng.randint(-12,12),3),F(rng.randint(-12,12),3)) for _ in range(len(UK)-pp-1)]
    elig=[t for t in sorted(set(UK)) if 0<t<3 and UK.count(t)<pp]
    if case%2==0 and elig:
        xi=rng.choice(elig);repeat_cases+=1
    else:
        distinct=sorted(set(UK));a,b=rng.choice(list(zip(distinct,distinct[1:])));xi=(a+b)/2
    VK,QK=insert(UK,PK,pp,xi)
    tests+=certificate(UK,PK,VK,QK,pp);cases+=1
    s=spline(UK,PK,pp);v=s.insert_knot(float(xi))
    dense=np.linspace(0,3,101)
    assert np.array_equal(v.t,np.array(VK,dtype=float))
    controlerr=max(controlerr,float(abs(v.c-np.array(QK,dtype=float)).max()))
    scipyerr=max(scipyerr,float(np.linalg.norm(s(dense)-spline(VK,QK,pp)(dense),axis=1).max()))
assert scipyerr<1e-12 and controlerr<1e-12
results['independent']={'cases':cases,'existing_knot_cases':repeat_cases,'exact_certificate_points':tests,'scipy_comparison_points':cases*101,'max_scipy_control_error':controlerr,'max_float_curve_error':scipyerr,'scipy_version':scipy.__version__}
def geom(a):
    a.set(xlim=(-.3,6.4),ylim=(-.3,4.9),xlabel='x',ylabel='y',aspect='equal');a.grid(alpha=.2)
def curve(a,z,**kw):a.plot(z[:,0],z[:,1],**kw)
def poly(a,P0,label=None,color='#7e8f9c',name=None):
    d=np.array(P0,dtype=float);a.plot(d[:,0],d[:,1],'o--',color=color,lw=1.4,label=label,ms=5)
    if name:
        for i,(x,y) in enumerate(d):a.annotate(f'{name}{i}',(x,y),xytext=(-6,8) if x>5.8 else (5,7),ha='right' if x>5.8 else 'left',textcoords='offset points',fontsize=16,color=color)
# First: insertion with no geometry change vs intentional edit.
f,ax=fig(2,1,7.5)
for a,z,title in zip(ax[:,0],[new,edit],['插节点后：形状不变','移动新控制点后：局部变形']):
    curve(a,old,c='#3073ac',lw=3,label='原曲线');curve(a,z,c='#dc783d',ls='--',lw=2,label='新曲线');poly(a,Q if '不变' in title else Qedit);geom(a);a.set_title(title);a.legend(loc='upper right')
done(f,1,'同一编辑路径插入节点前后及主动局部调整')
# degree 1 through same controls vs quadratic
f,ax=fig();a=ax[0,0];poly(a,P,label='一次：折线',color='#8998a3',name='P');curve(a,old,c='#3073ac',lw=3,label='二次B样条');geom(a);a.legend(loc='upper right');a.set_title('控制点相同，次数不同')
done(f,2,'折线控制多边形与二次曲线形状区别')
def knots(a,U0,title):
    a.axhline(0,color='#9aa7b0');groups={}
    for t in U0:groups[t]=groups.get(t,0)+1
    for x,n in groups.items():
        for y in range(n):a.scatter(float(x),.35*y,s=100,c='#3073ac')
        a.text(float(x),.35*n+.04,f'{float(x):g} ×{n}',ha='center')
    a.set(xlim=(-.25,2.25),ylim=(-.15,1.4),yticks=[],xlabel='参数 u（无量纲）',title=title,xticks=[0,.5,1,1.5,2])
f,ax=fig(h=3.3);knots(ax[0,0],U,'7个节点：端点各重复3次');done(f,3,'参数节点向量及端点重复与控制点空间区分')
# zero and first bases
xt=np.linspace(0,2,400,endpoint=False);xf=[F(str(float(v))) for v in xt]
f,ax=fig();a=ax[0,0]
for i,c in [(2,'#3073ac'),(3,'#dc783d')]:a.step(xt,[float(bases(U,0,z,False)[i]) for z in xf],where='post',label=f'N{i},0',color=c,lw=2)
a.set(xlabel='u',ylabel='基函数值',ylim=(-.08,1.1),title='零次基函数：每个非空区间值为1');a.legend();a.grid(alpha=.2)
done(f,4,'Cox–de Boor零次基函数的半开区间')
f,ax=fig();a=ax[0,0]
for i in [1,2,3]:a.plot(xt,[float(bases(U,1,z,False)[i]) for z in xf],label=f'N{i},1',lw=2)
a.set(xlabel='u',ylabel='基函数值',ylim=(-.08,1.1),title='一次基函数：相邻区间线性组合');a.legend();a.grid(alpha=.2)
done(f,5,'一次基函数三条线性帽形基函数')
f,ax=fig();a=ax[0,0]
for i in range(4):a.plot(xs,BSpline(np.array(U,dtype=float),np.eye(4)[i],2)(xs),label=f'N{i},2',lw=2)
a.axvline(.5,color='#777',ls='--');a.set(xlabel='u',ylabel='基函数权重',title='二次基函数：局部支撑与权重');a.legend(ncol=2);a.grid(alpha=.2)
done(f,6,'原二次基函数权重及其局部支撑')
f,ax=fig();a=ax[0,0];w=[float(t) for t in bases(U,p,u)];a.bar(['P0','P1','P2','P3'],w,color=['#7aa4c3','#dc9d66','#6aa67d','#aaa'])
for j,v in enumerate(w):a.text(j,v+.02,f'{v:g}',ha='center')
a.set(ylabel='权重',ylim=(0,.8),title='u=0.5：三个控制点共同决定位置')
done(f,7,'同一参数的实际Cox–de Boor权重')
# de Boor geometric first stage
f,ax=fig();a=ax[0,0];poly(a,P[:3],color='#8998a3',name='P')
for q,t,c in zip(steps[1],['D1','D2'],['#dc783d','#6aa67d']):
    x,y=map(float,q);a.scatter(x,y,c=c,s=100,zorder=4);a.annotate(t,(x,y),xytext=(7,8),textcoords='offset points')
geom(a);a.set_title('第一轮：在两条控制边上插值')
done(f,8,'de Boor第一轮实际两处线性组合')
f,ax=fig();a=ax[0,0];poly(a,P[:3],color='#b6bec1')
z=np.array(steps[1],dtype=float);a.plot(z[:,0],z[:,1],'o-',c='#dc783d',lw=3);a.scatter(*map(float,C),s=130,color='#3073ac',zorder=5);a.annotate('C(0.5)',tuple(map(float,C)),xytext=(10,12),textcoords='offset points')
geom(a);a.set_title('第二轮：再取两点之间的中点')
done(f,9,'de Boor第二轮获得精确曲线点')
# New knots comparison
f,ax=fig(2,1,5.8);knots(ax[0,0],U,'插入前');knots(ax[1,0],V,'插入0.5后：次数不变')
done(f,10,'节点插入前后的参数分段及重数')
# polygon correspondence and preserved curve
f,ax=fig(2,1,8.2)
for a,pts0,c,t,lab in zip(ax[:,0],[P,Q],['#8998a3','#dc783d'],['原控制多边形','新控制多边形（蓝曲线不变）'],['P','Q']):
    curve(a,old,c='#3073ac',lw=3);poly(a,pts0,color=c,name=lab);geom(a);a.set_title(t)
done(f,11,'按凸组合得到新控制多边形而曲线不变')
f,ax=fig(h=5.4);a=ax[0,0]
for i in range(5):a.plot(xs,BSpline(np.array(V,dtype=float),np.eye(5)[i],2)(xs),label=f'M{i},2',lw=2)
a.axvline(.5,color='#777',ls='--');a.set(xlabel='u',ylabel='权重',title='插入后基函数重新分配');a.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.18));a.grid(alpha=.2)
done(f,12,'新节点向量的新基函数及局部支撑变化')
# Float numerical difference
f,ax=fig();a=ax[0,0];a.plot(xs,np.linalg.norm(old-new,axis=1)*1e15,c='#3073ac',lw=1.4);a.set(xlabel='u',ylabel='距离误差（×10^-15）',title='1001点浮点曲线差：仅舍入级');a.grid(alpha=.2)
done(f,13,'原与插入曲线浮点采样残差')
# Local edit parameter support (exact shape already figure1)
f,ax=fig();a=ax[0,0]
a.plot(xs,np.linalg.norm(oldedit-old,axis=1),label='移动原P1',lw=2,c='#8998a3')
a.plot(xs,np.linalg.norm(edit-new,axis=1),label='移动新Q1',lw=2,c='#dc783d')
a.axvline(1,color='#777',ls='--');a.set(xlabel='u',ylabel='曲线位移距离',title='同样移动0.8：新增局部自由度');a.legend();a.grid(alpha=.2)
done(f,14,'同样编辑量时原控制点和新控制点影响范围')
f,ax=fig();a=ax[0,0];curve(a,old,c='#3073ac',lw=3,label='原曲线');curve(a,naive,c='#dc783d',ls='--',lw=2,label='直接插曲线上一点');poly(a,Pnaive);geom(a);a.legend(loc='upper right');a.set_title('只在原控制点列中加一点：形状改变')
done(f,15,'误将曲线采样点直接插入控制点列的实际反例')
f,ax=fig();a=ax[0,0];curve(a,old,c='#3073ac',lw=3);poly(a,Q2,color='#dc783d',name='R');a.scatter(*map(float,C),c='#3073ac',s=115,zorder=5);geom(a);a.set_title('重复插入0.5：一个控制点落到曲线上')
done(f,16,'将内部节点重数提高至次数p得到曲线上的控制点')
# Piecewise Bezier after full interior multiplicities.
f,ax=fig();a=ax[0,0]
for j,c in enumerate(['#3073ac','#dc783d','#6aa67d']):
    pts=Q3[j*2:j*2+3];z=np.array(pts,dtype=float);t=np.linspace(0,1,201)
    y=(1-t[:,None])**2*z[0]+2*t[:,None]*(1-t[:,None])*z[1]+t[:,None]**2*z[2]
    curve(a,y,c=c,lw=3,label=f'段{j}');poly(a,pts,color=c)
geom(a);a.legend(loc='upper right');a.set_title('内部节点重数达2：三段二次Bézier')
done(f,17,'提取相邻共享端点的三段二次Bezier曲线')
# degree elevation distinct operation on first Bezier piece
A0,A1,A2=Q3[:3];E=[A0,mix(A0,A1,F(2,3)),mix(A1,A2,F(1,3)),A2]
def bez(P,t):
    d=list(P)
    while len(d)>1:d=[mix(a,b,t) for a,b in zip(d,d[1:])]
    return d[0]
for t in [F(i,20) for i in range(21)]:assert bez([A0,A1,A2],t)==bez(E,t)
results['degree_elevation']={'quadratic':fpoints([A0,A1,A2]),'cubic':fpoints(E),'exact_points':21}
f,ax=fig(h=5.6);a=ax[0,0];poly(a,[A0,A1,A2],label='二次3点',color='#8998a3');poly(a,E,label='升三次4点',color='#dc783d');z=np.array([bez(E,F(i,100)) for i in range(101)],dtype=float);curve(a,z,c='#3073ac',lw=3,label='相同曲线');a.set(xlim=(-.2,2.3),ylim=(-.2,3.1),aspect='equal',xlabel='x',ylabel='y',title='升次数：是另一类保持形状的操作');a.legend(loc='upper center',bbox_to_anchor=(.5,-.2),ncol=2);a.grid(alpha=.2)
done(f,18,'Beziér二次升三次的控制点变化，与节点插入区分')
# cubic repeated / nonuniform actual independent example
UC=list(map(F,[0,0,0,0,1,1,2,4,4,4,4]));PC=[(F(i),F(y)) for i,y in enumerate([0,4,2,5,-1,2,1])]
VC,QC=insert(UC,PC,3,F(1));cc=certificate(UC,PC,VC,QC,3);results['cubic_example']={'knots':fvec(UC),'new_knots':fvec(VC),'controls':fpoints(PC),'new_controls':fpoints(QC),'exact_certificate_points':cc}
ts=np.linspace(0,4,501);f,ax=fig(h=5.8);a=ax[0,0];poly(a,PC,color='#8998a3',label='原控制');poly(a,QC,color='#dc783d',label='重复插节点后');curve(a,spline(UC,PC,3)(ts),c='#3073ac',lw=3,label='相同三次曲线');a.set(xlim=(-.3,6.4),ylim=(-1.3,5.5),aspect='equal',xlabel='x',ylabel='y',title='三次非均匀节点：已重复的1再插一次');a.legend(loc='upper center',bbox_to_anchor=(.5,-.2),ncol=2);a.grid(alpha=.2)
done(f,19,'三次非均匀重复内部节点的精确插入验证')
f,ax=fig(1,1,3.9);a=ax[0,0];a.axis('off');a.set(xlim=(0,1),ylim=(0,1))
for y,label,n in [(.82,'随机非均匀曲线',cases),(.60,'已有节点再插入',repeat_cases),(.38,'精确证书参数点',tests),(.16,'SciPy对照参数点',cases*101)]:
    a.text(.03,y,label,fontsize=19);a.text(.94,y,f'{n:,}',ha='right',fontsize=22,color='#3073ac')
a.set_title('独立精确基函数与de Boor逐点相等')
done(f,20,'实际非均匀/重复边界随机验证覆盖量')
(HERE/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(results,ensure_ascii=False))
