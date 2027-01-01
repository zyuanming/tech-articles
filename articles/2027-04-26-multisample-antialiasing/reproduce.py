from pathlib import Path
from fractions import Fraction as F
import json,os,platform,random,itertools
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Polygon
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=os.environ.get('MSAA_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
font_manager.fontManager.addfont(FONT)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':17,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5','text.color':'#24354b','axes.labelcolor':'#24354b','axes.titlecolor':'#24354b'})
META=[]
def fig(rows=1,cols=1,h=4.7):return plt.subplots(rows,cols,figsize=(6.4,h),squeeze=False)
def done(f,n,role):
    f.tight_layout(pad=1.2);p=OUT/f'{n:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
    with Image.open(p) as im:w,h=im.size
    META.append(dict(path=f'assets/{n:02}.png',role=role,type='原创数值渲染或教学图',width=w,height=h,minimum_font_px=33))
def grid(k):return np.array([((i+.5)/k,(j+.5)/k) for j in range(k) for i in range(k)])
PAT={1:grid(1),4:grid(2),16:grid(4)}
ROT=np.array([[.375,.125],[.875,.375],[.125,.625],[.625,.875]])
def srgb(x):
    x=np.clip(x,0,1);return np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)
def sample_arrays(w,h,p):
    y,x=np.indices((h,w));return x[...,None]+p[:,0],y[...,None]+p[:,1]
def bary(t,X,Y):
    x0,y0=t[0,:2];x1,y1=t[1,:2];x2,y2=t[2,:2]
    den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
    if abs(den)<1e-12:return None
    a=((y1-y2)*(X-x2)+(x2-x1)*(Y-y2))/den
    b=((y2-y0)*(X-x2)+(x0-x2)*(Y-y2))/den
    c=1-a-b
    return a,b,c
def tri_mask(t,X,Y):
    b=bary(t,X,Y)
    if b is None:return np.zeros_like(X,dtype=bool)
    return (b[0]>=-1e-12)&(b[1]>=-1e-12)&(b[2]>=-1e-12)
# Real 3D geometry constructed from cube vertex coordinates, orthographic projection.
verts=np.array(list(itertools.product([-1.,1.],repeat=3)))
faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def cube(cx,cy,scale,yaw,pitch,roll,zcenter,palette):
    y,x,z=np.deg2rad([yaw,pitch,roll])
    Ry=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]])
    Rx=np.array([[1,0,0],[0,np.cos(x),-np.sin(x)],[0,np.sin(x),np.cos(x)]])
    Rz=np.array([[np.cos(z),-np.sin(z),0],[np.sin(z),np.cos(z),0],[0,0,1]])
    v=verts@(Rz@Rx@Ry).T;v[:,0]=v[:,0]*scale+cx;v[:,1]=v[:,1]*scale+cy;v[:,2]+=zcenter
    tris=[]
    for f,c in zip(faces,palette):
        for idx in [(f[0],f[1],f[2]),(f[0],f[2],f[3])]:tris.append((v[list(idx)],np.array(c)))
    return v,tris
v1,t1=cube(45,39,23,32,-24,17,0,[[.07,.25,.48],[.12,.39,.70],[.05,.15,.30],[.23,.50,.75],[.09,.30,.58],[.38,.65,.82]])
v2,t2=cube(76,53,16,-28,19,-15,-.8,[[.65,.21,.06],[.85,.38,.10],[.48,.12,.05],[.92,.58,.15],[.58,.20,.08],[.95,.68,.25]])
TRIS=t1+t2;W,H=120,96;BG=np.array([.035,.045,.065])
def render(p):
    X,Y=sample_arrays(W,H,p);depth=np.full(X.shape,np.inf);col=np.broadcast_to(BG,(*X.shape,3)).copy();owners=np.full(X.shape,-1)
    coverage_tests=covered_samples=covered_primitive_pixels=0
    for i,(t,c) in enumerate(TRIS):
        b=bary(t,X,Y)
        if b is None:continue
        mask=(b[0]>=-1e-12)&(b[1]>=-1e-12)&(b[2]>=-1e-12)
        z=b[0]*t[0,2]+b[1]*t[1,2]+b[2]*t[2,2]
        coverage_tests+=mask.size;covered_samples+=int(mask.sum());covered_primitive_pixels+=int(mask.any(axis=-1).sum())
        upd=mask&(z<depth)
        depth[upd]=z[upd];col[upd]=c;owners[upd]=i
    return col.mean(axis=2),owners,dict(tests=coverage_tests,covered_samples=covered_samples,covered_primitive_pixels=covered_primitive_pixels)
renders={n:render(p) for n,p in PAT.items()}
results={'shape':[H,W],'scene_stats':{str(n):v[2] for n,v in renders.items()},'samples':{str(n):v.tolist() for n,v in PAT.items()},'rotated':ROT.tolist()}
def panel(a,img,title,gray=False):
    a.imshow(img if gray else srgb(img),cmap='gray' if gray else None,vmin=0 if gray else None,vmax=1 if gray else None,interpolation='nearest')
    a.set_title(title);a.set_xticks([]);a.set_yticks([])
# first full scene
f,ax=fig(3,1,10.5)
for a,n in zip(ax[:,0],PAT):panel(a,renders[n][0],f'{n}x 采样')
done(f,1,'同一真实CPU投影双立方体场景的1/4/16采样')
# local diagonal silhouette
crop=(slice(8,36),slice(12,42))
f,ax=fig(3,1,9.2)
for a,n in zip(ax[:,0],PAT):panel(a,renders[n][0][crop],f'{n}x')
done(f,2,'同一斜边局部逐像素最近邻放大')
# One-pixel geometry
def pix(a,title):
    a.set(xlim=(0,1),ylim=(1,0),aspect='equal',xticks=[0,.5,1],yticks=[0,.5,1],title=title)
def halfplane(a,p,title,points=True):
    pix(a,title);a.add_patch(Polygon([[0,0],[.8,0],[0,.8]],facecolor='#b6d9e9',edgecolor='#3073ac',lw=2))
    if points:
        ok=p.sum(axis=1)<=.8
        a.scatter(p[ok,0],p[ok,1],c='#398550',s=65,zorder=5)
        a.scatter(p[~ok,0],p[~ok,1],c='#a54f40',marker='x',s=60,zorder=5)
f,ax=fig(3,1,9.6)
one={}
for a,n in zip(ax[:,0],PAT):
    p=PAT[n];k=int((p.sum(axis=1)<=.8).sum());one[str(n)]=k;halfplane(a,p,f'{n}x：{k}/{n}')
done(f,3,'同一像素三种采样的覆盖判定')
results['single_pixel']={'exact':'8/25','covered':one}
w=bary(np.array([[0.,0.],[.8,0.],[0.,.8]]),np.array(.25),np.array(.25))
z=sum(v*d for v,d in zip(w,[.2,.6,.8]))
assert np.allclose(w,[.375,.3125,.3125]) and abs(z-.5125)<1e-15
results['single_pixel']['barycentric']=[float(v) for v in w]
results['single_pixel']['interpolated_depth']=float(z)
# Area estimation
f,ax=fig();a=ax[0,0];labels=['面积真值','1x','4x','16x'];vals=[.32]+[one[str(n)]/n for n in PAT]
a.bar(labels,vals,color=['#729cb9','#aab5bc','#e9bb73','#6ca779'])
for j,v in enumerate(vals):a.text(j,v+.016,f'{v:g}',ha='center')
a.set(ylabel='覆盖比例',ylim=(0,.49),title='精确三角面积与离散估计')
done(f,4,'同一像素真实面积与采样覆盖比例')
# mask, sample labels
f,ax=fig(h=5);a=ax[0,0];halfplane(a,PAT[4],'4位覆盖掩码：依次为1、0、0、0')
for i,(x,y) in enumerate(PAT[4]):a.text(x+.06,y+.04,str(i),color='#24354b')
done(f,5,'四个编号采样点对应覆盖布尔位')
# resolve color
r=srgb(np.array(.25)).item();results['linear_resolve']={'linear':.25,'srgb_encoded':r}
f,ax=fig(1,1,4);a=ax[0,0];a.set(xlim=(0,5),ylim=(0,2));a.axis('off')
for i,v in enumerate([1.,0.,0.,0.]):a.add_patch(plt.Rectangle((.2+i*.75,1.05),.62,.62,facecolor=str(v),edgecolor='#aaa'));a.text(.51+i*.75,.82,str(int(v)),ha='center')
a.annotate('',(4,1.37),(3.2,1.37),arrowprops=dict(arrowstyle='->',lw=2))
a.add_patch(plt.Rectangle((4.03,1.05),.75,.62,facecolor=str(r),edgecolor='#aaa'))
a.text(4.4,.82,'0.537',ha='center');a.text(2.5,.28,'线性平均为0.25，再编码为sRGB',ha='center');a.set_title('等权 resolve：白色1份，黑色3份')
done(f,6,'线性颜色平均及sRGB显示编码')
# two primitives masks and depth
p=PAT[4];ma=p.sum(axis=1)<=1.1;mb=p[:,0]>=.5
near=np.where(mb,2,np.where(ma,1,0));far=np.where(ma,1,np.where(mb,2,0))
results['depth_example']={'A_mask':ma.astype(int).tolist(),'B_mask':mb.astype(int).tolist(),'B_near_owner':near.tolist(),'B_far_owner':far.tolist()}
f,ax=fig(2,2,7)
for a,vals,title in zip(ax.flat,[ma.astype(int),2*mb.astype(int),near,far],['A：覆盖3点','B：覆盖2点','B较近：逐点归属','B较远：逐点归属']):
    pix(a,title)
    if title.startswith('A：'):a.add_patch(Polygon([[0,0],[1,0],[1,.1],[.1,1],[0,1]],facecolor='#c8e0ed',edgecolor='#3073ac',lw=1.3))
    if title.startswith('B：'):a.add_patch(plt.Rectangle((.5,0),.5,1,facecolor='#f4d9c4',edgecolor='#d9763e',lw=1.3))
    for (x,y),i in zip(p,vals):
        a.scatter(x,y,c={0:'#d7dbe0',1:'#3073ac',2:'#d9763e'}[int(i)],s=150,edgecolors='#555');a.text(x,y+.12,{0:'空',1:'A',2:'B'}[int(i)],ha='center')
done(f,7,'同一像素的覆盖与逐样本深度归属')
# Pixel-frequency vs sample-frequency, actual source sampling counts simple model.
f,ax=fig(1,2,4.8)
for a,title,multi in [(ax[0,0],'共享一次着色',False),(ax[0,1],'每采样点着色',True)]:
    pix(a,title)
    if not multi:
        a.scatter(.5,.5,s=180,c='#d9763e',marker='*')
        for x,y in p:a.annotate('',(x,y),(.5,.5),arrowprops=dict(arrowstyle='->',color='#999'))
    a.scatter(p[:,0],p[:,1],c='#3073ac',s=100)
done(f,8,'像素频率共享颜色与逐采样点着色的区别')
# Interior texture and alpha test
tex=(p[:,0]<.5).astype(float);results['texture_example']={'shared_center':0.,'sample_values':tex.tolist(),'sample_mean':float(tex.mean())}
f,ax=fig(1,2,4.6)
for a,title,vals in [(ax[0,0],'共享中心：0',[0]*4),(ax[0,1],'逐点：平均0.5',tex)]:
    pix(a,title);a.add_patch(plt.Rectangle((0,0),.5,1,facecolor='#e5e5e5'));a.add_patch(plt.Rectangle((.5,0),.5,1,facecolor='#444'))
    for (x,y),v in zip(p,vals):a.scatter(x,y,c='white' if v else 'black',s=150,edgecolors='#e69b60',lw=2)
done(f,9,'全覆盖像素内的高频纹理共享与逐点着色反例')
f,ax=fig(1,2,4.6)
for a,title,vals in [(ax[0,0],'中心测试：全丢弃',[0]*4),(ax[0,1],'逐点测试：留2点',tex)]:
    pix(a,title);a.axvline(.5,ls='--',color='#aaa')
    for (x,y),v in zip(p,vals):a.scatter(x,y,c='#398550' if v else '#a54f40',marker='o' if v else 'x',s=120)
done(f,10,'全覆盖四边形内透明裁切的共享测试局限')
# alternative pattern
f,ax=fig(1,2,4.6)
for a,p0,t in zip(ax[0],[PAT[4],ROT],['规则四点','旋转式四点']):
    k=int((p0.sum(axis=1)<=.8).sum());halfplane(a,p0,f'{t}：{k}/4')
done(f,11,'相同样本数不同采样位置的覆盖区别')
results['single_pixel']['rotated4']=int((ROT.sum(axis=1)<=.8).sum())
# Exact polygon clipping oracle for isolated triangle.
def sub(a,b):return (a[0]-b[0],a[1]-b[1])
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def edge(a,b,p):return cross(sub(b,a),sub(p,a))
def area(poly):
    if len(poly)<3:return F(0)
    return abs(sum(cross(a,b) for a,b in zip(poly,poly[1:]+poly[:1])))/2
def clip(poly,axis,limit,lo):
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        va=a[axis]-limit;vb=b[axis]-limit;ia=va>=0 if lo else va<=0;ib=vb>=0 if lo else vb<=0
        if ia!=ib:
            t=va/(va-vb);out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
        if ib:out.append(b)
    return out
def pixel_poly(t,x,y):
    p=list(t)
    for ax,lim,lo in [(0,F(x),True),(0,F(x+1),False),(1,F(y),True),(1,F(y+1),False)]:
        if not p:break
        p=clip(p,ax,lim,lo)
    return p
def inside(t,p):
    es=[edge(a,b,p) for a,b in zip(t,t[1:]+t[:1])]
    return all(e>=0 for e in es) or all(e<=0 for e in es)
# independent vertex + segment intersection + convex hull method
def independent_poly(t,x,y):
    corners=[(F(x),F(y)),(F(x+1),F(y)),(F(x+1),F(y+1)),(F(x),F(y+1))]
    pts=[p for p in t if x<=p[0]<=x+1 and y<=p[1]<=y+1]+[p for p in corners if inside(t,p)]
    for a,b in zip(t,t[1:]+t[:1]):
        for c,d in zip(corners,corners[1:]+corners[:1]):
            u=sub(b,a);v=sub(d,c);den=cross(u,v)
            if not den:continue
            s=cross(sub(c,a),v)/den;z=cross(sub(c,a),u)/den
            if 0<=s<=1 and 0<=z<=1:pts.append((a[0]+s*u[0],a[1]+s*u[1]))
    pts=sorted(set(pts))
    if len(pts)<=2:return pts
    def chain(seq):
        h=[]
        for p in seq:
            while len(h)>1 and edge(h[-2],h[-1],p)<=0:h.pop()
            h.append(p)
        return h
    return chain(pts)[:-1]+chain(reversed(pts))[:-1]
T=[(F(6,5),F(11,10)),(F(53,5),F(14,5)),(F(37,10),F(91,10))]
tf=np.array(T,dtype=float)
# edge sign example
f,ax=fig(h=5.1);a=ax[0,0];a.add_patch(Polygon(tf,facecolor='#b6d9e9',edgecolor='#3073ac',lw=2))
for q in tf:a.scatter(*q,c='#3073ac',s=45)
q=np.array([[3.25,3.25],[9.75,7.75]])
ok=tri_mask(tf,q[:,0],q[:,1])
for i,z in enumerate(q):a.scatter(*z,c='#398550' if ok[i] else '#a54f40',s=90,marker='o' if ok[i] else 'x');a.text(z[0]+.15,z[1],['内','外'][i])
a.set(xlim=(0,12),ylim=(12,0),aspect='equal',xlabel='x（像素）',ylabel='y（像素）',title='三条边的符号判断采样点')
done(f,12,'实际三角形内部与外部采样点判定')
EA=[[area(pixel_poly(T,x,y)) for x in range(12)] for y in range(12)]
exact=np.array(EA,dtype=float)
# choose boundary pixel closest to .5
y,x=min(((i,j) for i,j in np.ndindex(exact.shape) if 0<exact[i,j]<1),key=lambda ij:abs(exact[ij]-.5))
pp=pixel_poly(T,x,y);results['area_pixel']={'x':x,'y':y,'polygon':[[str(v) for v in q] for q in pp],'area':str(EA[y][x])}
f,ax=fig(h=5.2);a=ax[0,0];a.add_patch(Polygon(tf,facecolor='#b6d9e9',edgecolor='#3073ac',lw=1.5));a.add_patch(plt.Rectangle((x,y),1,1,fill=False,edgecolor='#24354b',lw=3));a.add_patch(Polygon(np.array(pp,dtype=float),facecolor='#e9b570',edgecolor='#d9763e',lw=2))
a.set(xlim=(x-.7,x+1.7),ylim=(y+1.7,y-.7),aspect='equal',xticks=[x,x+1],yticks=[y,y+1],title=f'像素({x},{y})：裁剪交集面积{float(EA[y][x]):.4f}')
done(f,13,'将三角裁剪到单个像素方格以求真覆盖面积')
maps={};errs={};edgepixels=(exact>0)&(exact<1)
for n,p0 in PAT.items():
    X,Y=sample_arrays(12,12,p0);z=tri_mask(tf,X,Y).mean(axis=2);maps[n]=z
    errs[str(n)]={'mae_all':float(abs(z-exact).mean()),'mae_partial':float(abs(z-exact)[edgepixels].mean()),'max':float(abs(z-exact).max())}
results['triangle']={'vertices':[[str(v) for v in q] for q in T],'true_area':str(area(T)),'sum_pixel_areas':str(sum(sum(row) for row in EA)),'partial_pixels':int(edgepixels.sum()),'errors':errs}
assert sum(sum(row) for row in EA)==area(T)
f,ax=fig(2,2,8.0);f.suptitle('覆盖率直接映射灰度：0黑，1白',fontsize=17)
for a,z,t in zip(ax.flat,[exact,maps[1],maps[4],maps[16]],['精确覆盖面积','1x估计','4x估计','16x估计']):panel(a,z,t,True)
done(f,14,'同三角形面积真值及不同采样数的逐像素覆盖图')
f,ax=fig();a=ax[0,0];vals=[errs[str(n)]['mae_partial'] for n in PAT]
a.bar(['1x','4x','16x'],vals,color=['#aab5bc','#e9bb73','#6ca779'])
for j,v in enumerate(vals):a.text(j,v+.008,f'{v:.4f}',ha='center')
a.set(ylabel='部分覆盖像素 MAE',ylim=(0,max(vals)*1.25),title=f'{edgepixels.sum()}个部分覆盖像素的平均绝对误差')
done(f,15,'精确面积对照下边缘像素的实际误差')
# phases of same triangle over subpixel shifts
phase=[]
for i in range(8):
    tt=[(a+F(i,8),b) for a,b in T];q=np.array(tt,dtype=float)
    e=np.array([[float(area(pixel_poly(tt,x,y))) for x in range(12)] for y in range(12)])
    row=[]
    for p0 in [PAT[4],ROT,PAT[16]]:
        X,Y=sample_arrays(12,12,p0);row.append(float(abs(tri_mask(q,X,Y).mean(axis=2)-e).mean()))
    phase.append(row)
results['phase_mae']=phase
f,ax=fig();a=ax[0,0]
for j,t in enumerate(['规则4x','旋转式4x','规则16x']):a.plot(np.arange(8)/8,np.array(phase)[:,j],'o-',label=t,lw=2)
a.set(xlabel='水平亚像素平移（像素）',ylabel='全图覆盖 MAE',title='平移相位和样本布局都会改变误差');a.legend();a.grid(alpha=.2)
done(f,16,'相同形状移动分数像素时的真实误差曲线')
# 3D projection wireframe: from actual cube vertices and edge pairs
f,ax=fig();a=ax[0,0]
for v,c in [(v1,'#3073ac'),(v2,'#d9763e')]:
    for i,j in itertools.combinations(range(8),2):
        if sum(verts[i]!=verts[j])==1:a.plot(v[[i,j],0],v[[i,j],1],color=c,lw=1.4)
    a.scatter(v[:,0],v[:,1],color=c,s=30)
a.set(xlim=(0,W),ylim=(H,0),aspect='equal',xlabel='屏幕 x（像素）',ylabel='屏幕 y（像素）',title='两个旋转立方体的实际投影线框')
done(f,17,'实际三维立方体顶点投影与遮挡前的线框')
# Show one actual multisampled pixel with foreground/background overlap.
own=renders[4][1]
different=np.any(own!=own[...,0,None],axis=-1)
both=(np.any((own>=0)&(own<12),axis=-1)&np.any(own>=12,axis=-1))
cy,cx=np.argwhere(both)[len(np.argwhere(both))//2]
owners=own[cy,cx]
results['scene_overlap_pixel']={'x':int(cx),'y':int(cy),'owners':owners.tolist(),'linear_resolve':renders[4][0][cy,cx].tolist()}
f,ax=fig(1,2,4.1)
panel(ax[0,0],renders[4][0][cy-4:cy+5,cx-4:cx+5],'重叠区域局部')
a=ax[0,0];a.add_patch(plt.Rectangle((3.5,3.5),1,1,fill=False,edgecolor='#ffffff',lw=2))
a=ax[0,1];pix(a,'白框像素的4点归属')
for (x,y),owner in zip(PAT[4],owners):
    col=TRIS[owner][1] if owner>=0 else BG
    a.scatter(x,y,c=[srgb(col)],s=160,edgecolors='#555')
done(f,18,'实渲染重叠像素的四个独立几何归属')
# counted primitive-pixel vs sample eval opportunity
f,ax=fig(h=5.7);a=ax[0,0];ns=list(PAT);c=[renders[n][2] for n in ns];xx=np.arange(3)
b1=a.bar(xx-.18,[z['covered_primitive_pixels'] for z in c],.36,label='共享着色候选',color='#6ca779')
b2=a.bar(xx+.18,[z['covered_samples'] for z in c],.36,label='逐样本候选',color='#e9bb73')
a.set(xticks=xx,xticklabels=['1x','4x','16x'],ylabel='候选数量',title='教具：未做提前深度排除的数量',ylim=(0,190000));a.legend(loc='upper left');a.text(0,c[0]['covered_samples']+4500,f"均{c[0]['covered_samples']}",ha='center',fontsize=16)
for bars in [b1,b2]:
    for b in bars[1:]:a.text(b.get_x()+b.get_width()/2,b.get_height()+4000,str(int(b.get_height())),ha='center',fontsize=16)
done(f,19,'实际教具模型按图元像素与覆盖样本的候选计数')
# Independent exact coverage oracle: random nondegenerate triangles and exact sample signs.
rng=random.Random(812);cases=polycases=signcases=0
while cases<30:
    t=[(F(rng.randrange(25),4),F(rng.randrange(25),4)) for _ in range(3)]
    if not area(t):continue
    numer=np.array(t,dtype=float)
    for y,x in np.ndindex((6,6)):
        aa=area(pixel_poly(t,x,y));bb=area(independent_poly(t,x,y));assert aa==bb;polycases+=1
        for p0 in PAT.values():
            for sx,sy in p0:
                q=(F(x)+F(float(sx)),F(y)+F(float(sy)))
                vv=bool(tri_mask(numer,np.array(float(q[0])),np.array(float(q[1]))))
                assert vv==inside(t,q);signcases+=1
    assert sum(area(pixel_poly(t,x,y)) for y,x in np.ndindex((6,6)))==area(t)
    cases+=1
results['independent']={'triangles':cases,'pixel_areas':polycases,'sample_tests':signcases,'all_equal':True}
f,ax=fig(1,1,3.7);a=ax[0,0];a.axis('off');a.set(xlim=(0,1),ylim=(0,1))
for y,label,n in [(.78,'随机三角形',cases),(.48,'独立精确面积',polycases),(.18,'逐点独立判定',signcases)]:
    a.text(.03,y,label,fontsize=20);a.text(.94,y,f'{n:,}',ha='right',fontsize=22,color='#3073ac')
a.set_title('裁剪算法与独立几何构造逐项相等')
done(f,20,'独立面积和采样判定实验覆盖量')
(HERE/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(results,ensure_ascii=False))
