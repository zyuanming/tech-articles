"""Exact integer planar predicates, teaching flips, independent circle oracle and figures."""
from pathlib import Path
from itertools import combinations
from collections import defaultdict
import json, math, os
import numpy as np
import scipy
from scipy.spatial import Delaunay
from PIL import Image, ImageDraw, ImageFont
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('DELAUNAY_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None)
if FONT is None:raise RuntimeError('Chinese font required')
W=960;BG='#f7f5ef';INK='#193243';BLUE='#247ca2';ORANGE='#c95538';GREEN='#168a75';PALE='#e6eceb';meta=[]
def ori(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def incircle(a,b,c,p):
    ax,ay=a[0]-p[0],a[1]-p[1];bx,by=b[0]-p[0],b[1]-p[1];cx,cy=c[0]-p[0],c[1]-p[1]
    A=ax*ax+ay*ay;B=bx*bx+by*by;C=cx*cx+cy*cy
    return ax*(by*C-B*cy)-ay*(bx*C-B*cx)+A*(bx*cy-by*cx)
def circle(a,b,c):
    a,b,c=map(np.asarray,(a,b,c));u=np.linalg.solve(2*np.array([b-a,c-a]),np.array([b@b-a@a,c@c-a@a],float));return u,float(np.dot(a-u,a-u))
def circle_exact_numerators(a,b,c):
    # Independent oracle: solve two line equations by Cramer's rule; no incircle determinant.
    x1,y1=a;x2,y2=b;x3,y3=c
    A,B=2*(x2-x1),2*(y2-y1);C=x2*x2+y2*y2-x1*x1-y1*y1
    D,E=2*(x3-x1),2*(y3-y1);F=x3*x3+y3*y3-x1*x1-y1*y1
    den=A*E-B*D;nx=C*E-B*F;ny=A*F-C*D
    if den==0:return None
    r2=(x1*den-nx)**2+(y1*den-ny)**2
    return den,nx,ny,r2
def oracle(points):
    out=set()
    for t in combinations(range(len(points)),3):
        v=circle_exact_numerators(*(points[i] for i in t))
        if v is None:continue
        d,x,y,r2=v
        if all((px*d-x)**2+(py*d-y)**2>=r2 for px,py in points):out.add(t)
    return out
def canonical(ts):return {tuple(sorted(map(int,t))) for t in ts}
def ccw(t,p):
    i,j,k=t;s=ori(p[i],p[j],p[k]);assert s
    return (i,j,k) if s>0 else (i,k,j)
def hull(p):
    ids=sorted(range(len(p)),key=p.__getitem__)
    def half(xs):
        part=[]
        for i in xs:
            while len(part)>=2 and ori(p[part[-2]],p[part[-1]],p[i])<=0:part.pop()
            part.append(i)
        return part
    return half(ids)[:-1]+half(ids[::-1])[:-1]
def mesh0(p):
    h=hull(p);ts=[ccw((h[0],h[i],h[i+1]),p) for i in range(1,len(h)-1)]
    H=list(ts);history=[]
    for k in range(len(p)):
        if k in h:continue
        inside=[t for t in ts if all(ori(p[t[i]],p[t[(i+1)%3]],p[k])>0 for i in range(3))]
        assert len(inside)==1
        u=inside[0];before=list(ts);ts.remove(u);ts.extend(ccw((u[j],u[(j+1)%3],k),p) for j in range(3))
        history.append((k,u,before,list(ts)))
    return h,H,ts,history
def flips(p,ts):
    ts=list(ts);history=[]
    while True:
        edges=defaultdict(list)
        for t in ts:
            for i in range(3):
                x,y,z=t[i],t[(i+1)%3],t[(i+2)%3]
                edges[tuple(sorted((x,y)))].append((t,z))
        bad=None
        for (a,b),adj in sorted(edges.items()):
            if len(adj)!=2:continue
            (t,c),(u,d)=adj
            if ori(p[c],p[d],p[a])*ori(p[c],p[d],p[b])>=0:continue
            if incircle(*(p[x] for x in t),p[d])>0:
                bad=(a,b,c,d,t,u);break
        if bad is None:return ts,history
        a,b,c,d,t,u=bad;before=list(ts);ts.remove(t);ts.remove(u)
        ts.extend((ccw((c,d,a),p),ccw((c,d,b),p)))
        history.append((bad,before,list(ts)))
        assert len(history)<len(p)**2
def angles(a,b,c):
    ans=[]
    for x,y,z in [(a,b,c),(b,a,c),(c,a,b)]:
        u=np.subtract(y,x,dtype=float);v=np.subtract(z,x,dtype=float)
        ans.append(math.degrees(math.atan2(abs(float(u[0]*v[1]-u[1]*v[0])),float(u@v))))
    return ans
def minima(p,ts):return [min(angles(*(p[i] for i in t))) for t in ts]
def general(rng,n,space=101):
    p=[]
    while len(p)<n:
        q=tuple(map(int,rng.integers(0,space,2)))
        if q in p or any(ori(a,b,q)==0 for a,b in combinations(p,2)):continue
        if any(incircle(a,b,c,q)==0 for a,b,c in combinations(p,3)):continue
        p.append(q)
    return p
class Sheet:
    def __init__(self):self.im=Image.new('RGB',(W,5000),BG);self.d=ImageDraw.Draw(self.im);self.y=28;self.boxes=[];self.sizes=[]
    def text(self,s,x,y,size=40,fill=INK):
        f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),s,font=f,anchor='lt')
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=5000,(s,b)
        assert all(b[2]<=c[0] or c[2]<=b[0] or b[3]<=c[1] or c[3]<=b[1] for c in self.boxes),(s,b)
        self.boxes.append(b);self.sizes.append(size);self.d.text((x,y),s,font=f,fill=fill,anchor='lt')
    def line(self,s,size=40,fill=INK):self.text(s,35,self.y,size,fill);self.y+=size+26
    def title(self,s):self.line(s,48)
    def panel(self,title,p,ts=(),bounds=None,edge=None,edge2=None,circs=(),labels=None,fill=None,points=None,mark=(),extra=(),height=600):
        self.line(title,39)
        if bounds is None:
            a=np.asarray(p);lo=a.min(0);hi=a.max(0);m=max(hi-lo)*.13;bounds=(lo[0]-m,hi[0]+m,lo[1]-m,hi[1]+m)
        x0,x1,y0,y1=bounds
        scale=min(850/(x1-x0),height/(y1-y0));w,h=round((x1-x0)*scale),round((y1-y0)*scale)
        l=(W-w)//2;t=self.y+(height-h)//2
        def xy(q):return (round(l+(q[0]-x0)*scale),round(t+(y1-q[1])*scale))
        self.d.rectangle((l,t,l+w,t+h),fill='#fcfcfa',outline='#b2c7ce',width=2)
        for i,u in enumerate(ts):
            v=[xy(p[k]) for k in u]
            self.d.polygon(v,fill=fill[i] if fill else '#e0eded')
            self.d.line(v+[v[0]],fill=BLUE,width=4)
        for c,r,col in circs:
            a,b=xy(c);rr=r*scale
            assert a-rr>=l-2 and a+rr<=l+w+2 and b-rr>=t-2 and b+rr<=t+h+2
            self.d.ellipse((a-rr,b-rr,a+rr,b+rr),outline=col,width=5)
        for a,b,col in extra:self.d.line((xy(a),xy(b)),fill=col,width=5)
        for ed,col in ((edge,ORANGE),(edge2,GREEN)):
            if ed:self.d.line((xy(p[ed[0]]),xy(p[ed[1]])),fill=col,width=9)
        if points is None:points=list(range(len(p)))
        for i in points:
            a,b=xy(p[i]);r=11 if i in mark else 8;co=ORANGE if i in mark else INK
            self.d.ellipse((a-r,b-r,a+r,b+r),fill=co,outline='white',width=2)
        if labels:
            for i,(s,dx,dy) in labels.items():
                a,b=xy(p[i]);self.text(s,a+dx,b+dy,34)
        self.y+=height+34
    def image(self,title,im):
        self.line(title,39);im=Image.fromarray(im).convert('RGB');h=round(im.height*880/im.width);im=im.resize((880,h),Image.Resampling.NEAREST);self.im.paste(im,(40,self.y));self.y+=h+34
    def bars(self,items,mx):
        for name,v,col in items:
            self.line(f'{name}：{v:.2f}°',39);x=35;w=round(850*v/mx);assert 0<=w<=850
            self.d.rectangle((x,self.y,x+850,self.y+35),fill='#e4e8ea');self.d.rectangle((x,self.y,x+w,self.y+35),fill=col);self.y+=65
    def table(self,rows):
        n=len(rows[0]);cell=890//n
        for row in rows:
            for k,v in enumerate(row):
                s=str(v);x=35+k*cell;self.d.rectangle((x,self.y,x+cell-3,self.y+66),fill=PALE)
                self.text(s,x+15,self.y+12,35)
            self.y+=69
        self.y+=28
    def end(self,n,role):
        im=self.im.crop((0,0,W,self.y+4));p=OUT/f'{n:02d}.png';im.save(p,optimize=True)
        for b in self.boxes:
            assert b[3]<=im.height
            a=np.asarray(im.crop(b));assert len(np.unique(a.reshape(-1,3),axis=0))>2,b
        with Image.open(p) as z:assert z.size==im.size
        meta.append(dict(path=f'assets/{n:02d}.png',type='原创几何示意或独立计算结果',role=role,width=im.width,height=im.height,minimum_font_px=min(self.sizes)))
# Four-point example: CCW mathematical y upward.
Q=[(0,0),(6,0),(5,3),(0,4)]
T0=[(0,1,3),(1,2,3)];T1=[(0,1,2),(0,2,3)]
labels={0:('A',-37,18),1:('B',13,20),2:('C',17,-38),3:('D',-40,-36)}
B=(-1,7,-1,5)
a0=minima(Q,T0);a1=minima(Q,T1)
c0,r0=circle(*(Q[i] for i in T0[0]));c1,r1=circle(*(Q[i] for i in T1[0]));c2,r2=circle(*(Q[i] for i in T1[1]))
R={'versions':{'numpy':np.__version__,'scipy':scipy.__version__},'quad':{'points':Q,'before_min_angles':a0,'after_min_angles':a1,'ABD':[c0.tolist(),r0],'ABC':[c1.tolist(),r1],'ACD':[c2.tolist(),r2],'incircle_ABD_C':incircle(Q[0],Q[1],Q[3],Q[2]),'old_opposite_angle_sum':angles(Q[0],Q[1],Q[3])[0]+angles(Q[2],Q[1],Q[3])[0]}}
# Integer point set, independently reproduce final mesh and compare SciPy + exact oracle.
rng=np.random.default_rng(20270102);P=general(rng,23)
h,H,initial,ins=mesh0(P);final,history=flips(P,initial)
assert canonical(final)==canonical(Delaunay(P).simplices)==oracle(P)
R['model']={'seed':20270102,'points':P,'hull':h,'initial':initial,'final':final,'insertion_count':len(ins),'flip_count':len(history),'first_insert':{'index':ins[0][0],'triangle':ins[0][1]},'first_flip':{'edge':history[0][0][:2],'opposites':history[0][0][2:4]},'initial_min':min(minima(P,initial)),'final_min':min(minima(P,final)),'initial_below_20':sum(v<20 for v in minima(P,initial)),'final_below_20':sum(v<20 for v in minima(P,final))}
# True rasterized piecewise affine synthetic height (not geographic data).
ps=np.array(P);z=20+12*np.sin(ps[:,0]/18)+10*np.cos(ps[:,1]/23)+.12*ps[:,0]
X,Y=np.meshgrid(np.linspace(0,100,350),np.linspace(100,0,350));xy=np.stack([X,Y],axis=-1)
dt=Delaunay(P);ids=dt.find_simplex(xy);valid=ids>=0;ids2=ids[valid]
q=xy[valid]-dt.transform[ids2,2,:];uv=np.einsum('nij,nj->ni',dt.transform[ids2,:2,:],q);bc=np.c_[uv,1-uv.sum(1)]
zz=np.sum(bc*z[dt.simplices[ids2]],axis=1);im=np.zeros((350,350,3),np.uint8)+238
t=np.clip((zz-(z.min()))/(z.max()-z.min()),0,1)
im[valid]=np.asarray((np.c_[35+180*t,155-20*t,190-130*t]),np.uint8)
# Overlay final edges in raster coordinates.
im0=Image.fromarray(im);d=ImageDraw.Draw(im0)
for u in final:
    a=[(round(P[k][0]*349/100),round((100-P[k][1])*349/100)) for k in u];d.line(a+[a[0]],fill=(33,58,68),width=1)
s=Sheet();s.title('23 个测点怎样铺成一张网？');s.panel('人工测点：平面坐标（0 至 100）',P,bounds=(0,100,0,100),height=550);s.image('实际三角网与分片高度插值结果',np.asarray(im0));s.line('蓝绿较低，橙色较高；非真实地形',37);s.end(1,'固定人工散点与实际三角网插值')
s=Sheet();s.title('相同四点，两种合法三角网');s.panel('橙色 BD：原对角线',Q,T0,bounds=B,edge=(1,3),labels=labels,height=500);s.panel('绿色 AC：换一条对角线',Q,T1,bounds=B,edge2=(0,2),labels=labels,height=500);s.end(2,'同一凸四边形两种不交叉剖分')
s=Sheet();s.title('比较其中最小的角');s.bars([('BD 剖分中的最小角',min(a0),ORANGE),('AC 剖分中的最小角',min(a1),GREEN)],60);s.line('同一尺度，条形满格为 60°',38);s.end(3,'同尺度条形量化最小角改善')
# circumcircle with center and midpoint lines; draw C and center identified
V=Q+[tuple(c0),(3,0),(0,2)]
lab={**labels,4:('O',12,8)}
s=Sheet();s.title('三角形 ABD 的外接圆');s.panel('两条边的垂直平分线交于 O',V,[T0[0]],bounds=(-1.8,7.7,-2,6),circs=[(c0,math.sqrt(r0),BLUE)],labels=lab,mark=(2,),extra=[((3,-1.4),(3,5.4),GREEN),((-0.5,2),(6.5,2),GREEN),(c0,Q[0],ORANGE),(c0,Q[2],ORANGE)],height=650);s.line('圆心 O=(3,2)，橙色 C 落在圆内',37);s.end(4,'垂直平分线确定圆心，C在ABD外接圆内')
s=Sheet();s.title('不求半径，直接算圆内符号');s.line('以 C=(5,3) 为新原点',39);s.table([['点','横差','纵差','平方和'],['A',-5,-3,34],['B',1,-3,10],['D',-5,1,26]]);s.line('展开三阶行列式',40);# Correct explicit cofactor terms from data.
ax,ay=-5,-3;bx,by=1,-3;cx,cy=-5,1;A=34;Bv=10;C=26
terms=[ax*(by*C-Bv*cy),-ay*(bx*C-Bv*cx),A*(bx*cy-by*cx)]
assert sum(terms)==R['quad']['incircle_ABD_C']
s.line(f'{terms[0]} + {terms[1]} − {abs(terms[2])} = {sum(terms)}',40);s.line('ABD 逆时针，正号表示 C 在圆内',37);s.end(5,'incircle相对坐标及逐项乘加计算')
# after flip circle each separately; both circles empty wrt remaining point
s=Sheet();s.title('翻边后，第四点都在圆外');s.panel('ABC 的圆：D 在圆外',Q,[T1[0]],bounds=(-2,8,-4,6),circs=[(c1,math.sqrt(r1),BLUE)],labels=labels,edge2=(0,2),mark=(3,),height=550);s.panel('ACD 的圆：B 在圆外',Q,[T1[1]],bounds=(-2,8,-2,6),circs=[(c2,math.sqrt(r2),BLUE)],labels=labels,edge2=(0,2),mark=(1,),height=550);s.end(6,'翻边后的两个实际外接圆满足空圆')
# inset nonconvex quadrilateral: C and D vertices across AB, new CD misses AB.
F=[(0,0),(5,0),(1,3),(1,-3)] # convex; use alternate end: A inside BCD, CD intersects line AB outside AB
F=[(0,0),(5,0),(-2,3),(-2,-3)]
s=Sheet();s.title('并不是每条内边都能翻');s.panel('橙色旧边 AB，绿色 CD 不穿过 AB',F,[(0,1,2),(1,0,3)],bounds=(-3,6,-4,4),edge=(0,1),edge2=(2,3),labels={0:('A',10,-42),1:('B',12,-40),2:('C',-40,-42),3:('D',-40,16)},height=650);s.line('两三角形并集凹入，换边会越界',37);s.end(7,'非凸两三角形合并区域不允许翻边')
s=Sheet();s.title('先圈出全部点的凸包');s.panel('凸包边界内先从左端点连扇形',P,H,points=list(range(len(P))),height=650);s.end(8,'实际凸包与初始扇形覆盖全部点')
k,u,before,after=ins[0]
ilabel={k:(str(k),-45,-43),u[0]:(str(u[0]),-48,15),u[1]:(str(u[1]),16,16),u[2]:(str(u[2]),13,-43)}
local_after=[t for t in after if k in t];ibounds=(-8,100,20,96);ipoints=list(u)+[k]
s=Sheet();s.title('把一个内部点加入旧三角形');s.panel('局部：橙点为第 0 号待插入点',P,[u],bounds=ibounds,labels=ilabel,points=ipoints,mark=(k,),fill=['#ffedd9'],height=600);s.panel('原三角形被编号 0 分成三个',P,local_after,bounds=ibounds,labels=ilabel,points=ipoints,mark=(k,),fill=['#ffedd9']*3,height=600);s.end(9,'实际第一次内部插入的1分3操作')
s=Sheet();s.title('所有点已加入，但还未优化');s.panel(f'翻边前：{len(initial)} 个三角形',P,initial,height=800);s.end(10,'所有内部点插入后的有效初始三角网')
bad,before,after=history[0];a,b,c,d,t,u=bad
flabel={a:(str(a),16,-43),b:(str(b),-52,12),c:(str(c),18,15),d:(str(d),-55,-44)}
fpts=[a,b,c,d];fbounds=(-8,81,22,64);newpair=[ccw((c,d,a),P),ccw((c,d,b),P)]
s=Sheet();s.title('实际算法的第一次翻边');s.panel('局部：移除橙色边 0—14',P,[t,u],bounds=fbounds,edge=(a,b),labels=flabel,points=fpts,mark=(c,d),fill=['#ffedd9']*2,height=490);s.panel('同一块区域：改用绿色边 2—20',P,newpair,bounds=fbounds,edge2=(c,d),labels=flabel,points=fpts,mark=(c,d),fill=['#ffedd9']*2,height=490);s.end(11,'实际翻边前后同一局部四点编号和新旧边')
s=Sheet();s.title('翻边后的完整网格');s.panel(f'经过 {len(history)} 次合法性修正',P,final,height=800);s.end(12,'真实算法最终网，顶点数与三角形数不变')
s=Sheet();s.title('最小角的数值对照');s.bars([('初始网中的最小角',R['model']['initial_min'],ORANGE),('最终网中的最小角',R['model']['final_min'],GREEN)],2);s.line('共同尺度，条形满格为 2°',37);s.line(f'小于20°的三角形：{R["model"]["initial_below_20"]} → {R["model"]["final_below_20"]}',40);s.end(13,'固定23点集的全网最小角与小角数量')
# interpolation same query and vertices
Qh=Q+[(2,1)];lab={0:('A 10',-75,18),1:('B 16',12,18),2:('C 22',13,-40),3:('D 12',-75,-40),4:('P',18,15)}
s=Sheet();s.title('改一条边，插值也会改变');s.panel('同一 P=(2,1)，BD 网中落入 ABD',Qh,T0,bounds=(-1.4,7.4,-1.2,5.2),labels=lab,edge=(1,3),mark=(4,),height=510);s.line('插值高度：12.50',39);s.panel('换 AC 后，P 落入 ABC',Qh,T1,bounds=(-1.4,7.4,-1.2,5.2),labels=lab,edge2=(0,2),mark=(4,),height=510);s.line('插值高度：14.33',39);s.end(14,'固定顶点高度与查询点下的分片线性插值差异')
R['interp']={'P':[2,1],'old_weights':[5/12,1/3,1/4],'new_weights':[11/18,1/18,1/3],'old_height':12.5,'new_height':14+1/3}
S=[(0,0),(4,0),(4,4),(0,4)];O,rr=circle(*S[:3]);assert incircle(*S[:3],S[3])==0
s=Sheet();s.title('四点共圆：两种答案都合法');s.panel('统一外接圆，选 BD',S,T0,bounds=(-1.3,5.3,-1.3,5.3),edge=(1,3),circs=[(O,math.sqrt(rr),BLUE)],height=450);s.panel('同一外接圆，选 AC',S,T1,bounds=(-1.3,5.3,-1.3,5.3),edge2=(0,2),circs=[(O,math.sqrt(rr),BLUE)],height=450);s.end(15,'共圆退化时两条对角线均满足非严格空圆')
skin=[(0,0),(10,0),(10,.1)];sk=min(angles(*skin));R['skinny_min_angle']=sk
s=Sheet();s.title('三个点就足以逼出细长三角形');s.panel('等比例：底边 10，竖直短边 0.1',skin,[(0,1,2)],bounds=(-.5,10.5,-1,1),height=260);s.panel('示意放大：纵坐标扩大 20 倍',[(0,0),(10,0),(10,2)],[(0,1,2)],bounds=(-.5,10.5,-.5,2.5),height=310);s.line(f'真实最小角只有 {sk:.3f}°',42);s.line('只有一种剖分，没有任何边可翻',38);s.end(16,'任意小角不可避免的反例')
L=[(0,0),(6,0),(6,2),(2,2),(2,6),(0,6)];lt=[tuple(t) for t in Delaunay(L).simplices];lt2=[(0,1,2),(0,2,3),(0,3,5),(3,4,5)]
s=Sheet();s.title('点集凸包不等于真实边界');s.panel('普通 Delaunay 连到凸包',L,lt,fill=['#ffd6bd' if set(t)=={2,3,4} else '#e0eded' for t in lt],bounds=(-.8,6.8,-.8,6.8),height=550);s.panel('要求 L 形轮廓内才有三角形',L,lt2,bounds=(-.8,6.8,-.8,6.8),height=550);s.line('下图是人工合法三角网，非 CDT 实测',37);s.end(17,'凹域约束：普通Delaunay填补缺角与合法域网对比')
# Draw dual graph using circumcentres for shared triangle edge, clipped only by chosen plot bounds.
small=Q;tt=T1;cent=[circle(*(small[i] for i in t))[0] for t in tt]
U=small+[tuple(cent[0]),tuple(cent[1])]
s=Sheet();s.title('外接圆心与 Voronoi 的关系');s.panel('两相邻圆心连线垂直于公共边 AC',U,tt,bounds=(-1.5,7,-1.7,5.6),edge2=(0,2),extra=[(cent[0],cent[1],ORANGE)],labels={0:('A',-37,18),1:('B',13,20),2:('C',17,-38),3:('D',-40,-36),4:('O1',10,14),5:('O2',-55,-40)},mark=(4,5),height=650);s.end(18,'相邻Delaunay三角形圆心连接是Voronoi边')
# Three-way independent verification on deterministic small general-position point sets.
rng=np.random.default_rng(731);tot=0;fl=0;tri=0
for k in range(100):
    p=general(rng,int(rng.integers(5,13)),101)
    _,_,ts,_=mesh0(p);out,his=flips(p,ts)
    assert canonical(out)==canonical(Delaunay(p).simplices)==oracle(p)
    assert min(minima(p,out))+1e-9>=min(minima(p,ts))
    tot+=1;fl+=len(his);tri+=len(out)
R['random_checks']={'seed':731,'cases':tot,'triangles':tri,'flips':fl}
(HERE/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(R,ensure_ascii=False,indent=2))

