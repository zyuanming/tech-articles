"""Original 3D RGB LUT interpolation, independent barycentric oracle and actual color ramps."""
from pathlib import Path
import os,json,itertools,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next(f for f in [os.getenv('LUT_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file())
PERMS=list(itertools.permutations(range(3)));BITS=list(itertools.product((0,1),repeat=3))
def arr(a):
    if type(a) is not np.ndarray or a.dtype.kind not in 'iuf' or not np.isfinite(a).all():raise ValueError('ordinary finite real array required')
    return a
def checked(lut,x,mode,clamp):
    lut=arr(lut);x=arr(x)
    if lut.ndim!=4 or lut.shape[-1]!=3 or lut.shape[0]!=lut.shape[1] or lut.shape[0]!=lut.shape[2] or not 2<=lut.shape[0]<=65:raise ValueError('cubic LUT shape')
    if lut.min()<-4 or lut.max()>4:raise ValueError('LUT range')
    if x.ndim<1 or x.shape[-1]!=3:raise ValueError('RGB shape')
    if type(mode) is not str or mode not in ('nearest','tri','tetra') or type(clamp) is not bool:raise ValueError('mode or clamp')
    if clamp:x=np.clip(x,0,1)
    elif np.any(x<0) or np.any(x>1):raise ValueError('domain')
    return lut.astype(np.float64),x.astype(np.float64)
def locate(x,n):
    u=x*(n-1);lo=np.minimum(np.floor(u).astype(np.int64),n-2);return lo,u-lo
def sample(lut,x,mode='tetra',clamp=False):
    lut,x=checked(lut,x,mode,clamp);n=lut.shape[0];shape=x.shape;z=x.reshape(-1,3);lo,f=locate(z,n)
    def get(idx):return lut[idx[:,0],idx[:,1],idx[:,2]]
    if mode=='nearest':val=get(lo+(f>=.5))
    elif mode=='tri':
        val=np.zeros_like(z)
        for b in BITS:
            val+=get(lo+np.array(b))*np.prod(np.where(np.array(b),f,1-f),axis=1)[:,None]
    else:
        order=np.argsort(-f,axis=1,kind='stable');f_sort=np.take_along_axis(f,order,axis=1)
        w=np.column_stack([1-f_sort[:,0],f_sort[:,0]-f_sort[:,1],f_sort[:,1]-f_sort[:,2],f_sort[:,2]])
        v=lo.copy();val=get(v)*w[:,0,None];rows=np.arange(len(v))
        for i in range(3):
            v[rows,order[:,i]]+=1;val+=get(v)*w[:,i+1,None]
    return val.reshape(shape)
def scalar_reference(lut,p,mode):
    n=len(lut);u=np.array(p)*(n-1);base=np.array([min(math.floor(q),n-2) for q in u]);f=u-base
    if mode=='tri':
        v=lut[base[0]:base[0]+2,base[1]:base[1]+2,base[2]:base[2]+2]
        r=v[0]*(1-f[0])+v[1]*f[0];g=r[0]*(1-f[1])+r[1]*f[1];return g[0]*(1-f[2])+g[1]*f[2]
    for perm in PERMS:
        verts=np.zeros((4,3),int)
        for j,a in enumerate(perm):verts[j+1: ,a]=1
        mat=np.vstack([verts.T,np.ones(4)])
        weights=np.linalg.solve(mat,np.r_[f,1.])
        if np.min(weights)>=-1e-12:
            return sum(w*lut[tuple(base+v)] for v,w in zip(verts,weights))
    raise AssertionError('no simplex')
def mesh(n):
    a=np.linspace(0,1,n);return np.stack(np.meshgrid(a,a,a,indexing='ij'),axis=-1)
def nonlinear(x):
    r,g,b=np.moveaxis(x,-1,0)
    return np.stack([.08+.55*r+.22*g*g+.1*r*b,.05+.55*g+.25*b*b+.1*r*g,.05+.55*b+.2*r*r+.15*g*b],axis=-1)
def minimum_model(x):
    r,g,b=np.moveaxis(x,-1,0)
    return np.stack([np.minimum(r,g),.2+.6*g,.1+.8*b],axis=-1)
def xy_model(x):
    r,g,b=np.moveaxis(x,-1,0);return np.stack([r*g,g,b],axis=-1)
def stats(a,b):return {'rmse':float(np.sqrt(np.mean((a-b)**2))),'max':float(np.max(np.abs(a-b)))}
# Explicit scalar example, N=2.
lut=xy_model(mesh(2))
p=np.array([.75,.5,.25]);tr=sample(lut,p,'tri');te=sample(lut,p,'tetra')
assert np.array_equal(tr,np.array([.375,.5,.25])) and np.array_equal(te,np.array([.5,.5,.25]))
rng=np.random.default_rng(20270102);points=rng.random((400,3));ties=np.array([[.5,.5,.2],[.5,.2,.5],[.2,.5,.5],[.5,.5,.5],[0,.5,1],[1,1,1],[0,0,0]])
points=np.vstack([points,ties,np.array(list(itertools.permutations([.75,.5,.25])))])
errors={};checks=0
for n in [2,3,5,17]:
    q=rng.uniform(-1,1,(n,n,n,3))
    for mode in ['tri','tetra']:
        a=sample(q,points,mode);b=np.array([scalar_reference(q,p,mode) for p in points]);e=np.max(np.abs(a-b));assert e<3e-12;errors[f'{mode}_{n}']=float(e);checks+=len(points)
    xyz=mesh(n);assert np.max(np.abs(sample(q,xyz,'tri')-q))<2e-14 and np.max(np.abs(sample(q,xyz,'tetra')-q))<2e-14
    af=xyz@np.array([[.6,.1,.2],[.2,.5,.1],[.1,.2,.6]])+np.array([.01,.02,.03]);truth=points@np.array([[.6,.1,.2],[.2,.5,.1],[.1,.2,.6]])+np.array([.01,.02,.03])
    for mode in ['tri','tetra']:assert np.max(np.abs(sample(af,points,mode)-truth))<2e-14
# Exact known mappings xy/min against both methods, fixed random sample.
test=rng.random((25000,3));compare={}
for name,fn in [('xy',xy_model),('minimum',minimum_model),('nonlinear',nonlinear)]:
    actual=fn(test);compare[name]={}
    for n in [2,5,17,33,65]:
        q=fn(mesh(n));compare[name][str(n)]={mode:stats(sample(q,test,mode),actual) for mode in ['nearest','tri','tetra']}
# 2D input color ramp, coordinates vary channel values, not spatial filtering.
ww,hh=360,192;rx,gy=np.meshgrid(np.linspace(0,1,ww),np.linspace(0,1,hh));ramp=np.stack([rx,gy,.2+.6*(1-rx)*gy],axis=-1)
true_r=nonlinear(ramp);q=nonlinear(mesh(5));r_imgs={mode:sample(q,ramp,mode) for mode in ['nearest','tri','tetra']}
err_imgs={mode:np.max(np.abs(im-true_r),axis=-1) for mode,im in r_imgs.items()}
# Face/tie continuity: both sides of each equality, shared grid face with varying fractions.
cont=[]
for e in [1e-2,1e-4,1e-6,1e-8]:
    q=nonlinear(mesh(5));a=np.array([.4375+e,.4375-e,.31]);b=np.array([.4375-e,.4375+e,.31])
    d1=float(np.max(np.abs(sample(q,a)-sample(q,b))))
    a=np.array([.5+e,.4,.63]);b=np.array([.5-e,.4,.63]);d2=float(np.max(np.abs(sample(q,a)-sample(q,b))))
    cont.append({'epsilon':e,'tetra_order_face_delta':d1,'adjacent_cell_face_delta':d2})
# Bounds, dtype and domain.
tiny=nonlinear(mesh(2));bad=[lambda:sample(tiny,np.array([True,False,True])),lambda:sample(tiny,[0,0,0]),lambda:sample(np.ones((2,3,2,3)),p),lambda:sample(tiny,np.array([0,np.nan,0])),lambda:sample(tiny,np.array([.2,.4,1.1])),lambda:sample(tiny,p,'bad'),lambda:sample(tiny,p,clamp=1),lambda:sample(np.ma.array(tiny,mask=False),p),lambda:sample(tiny,np.matrix([[0,0,0]])),lambda:sample(tiny,np.array([1j,0,0])),lambda:sample(np.ones((2,2,2,3))*5,p),lambda:sample(tiny,np.array([0,1,2],dtype=np.uint64)),lambda:sample(tiny,np.array(0)),lambda:sample(np.ones((1,1,1,3)),p)]
for f in bad:
    try:f()
    except ValueError:pass
    else:raise AssertionError('accepted invalid')
ext=0
if np.finfo(np.longdouble).nmant>np.finfo(np.float64).nmant:
    for z in [np.nextafter(np.longdouble(1),np.longdouble(2)),np.nextafter(np.longdouble(0),np.longdouble(-1))]:
        try:sample(tiny,np.array([z,0,0],dtype=np.longdouble))
        except ValueError:ext+=1
        else:raise AssertionError('extended boundary accepted')
assert np.array_equal(sample(tiny,np.array([-10.,2.,.5]),clamp=True),sample(tiny,np.array([0,1,.5])))
assert np.array_equal(sample(mesh(2),np.array([.5,.49,.5]),'nearest'),np.array([1.,0.,1.]))
assert np.array_equal(sample(mesh(5),np.array([.375,.125,.875]),'nearest'),np.array([.5,.25,1.]))
assert np.array_equal(sample(tiny,np.array([-np.finfo(np.longdouble).max,np.finfo(np.longdouble).max,.5],dtype=np.longdouble),clamp=True),sample(tiny,np.array([0.,1.,.5])))
assert sample(tiny,np.empty((0,3))).shape==(0,3);assert sample(tiny,np.array([0,1,0],dtype=np.uint64)).shape==(3,)
r={'hand':{'point':p.tolist(),'tri':tr.tolist(),'tetra':te.tolist(),'weights_tetra':[.25,.25,.25,.25]},'oracle':{'point_method_checks':checks,'max_error':max(errors.values()),'errors':errors,'invalid':len(bad),'extended_boundary_invalid':ext,'nearest_tie_checks':2,'clamp_extreme_longdouble_passed':True,'grid_node_abs_tolerance':2e-14},'comparisons':compare,'continuity':cont,'ramp':{mode:stats(im,true_r) for mode,im in r_imgs.items()},'storage':[{'n':n,'points':n**3,'float32_rgb_bytes':12*n**3} for n in [17,33,65]]}
(HERE/'results.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,1900),BG);self.d=ImageDraw.Draw(self.im);self.y=38;self.txt(40,self.y,title,43,INK);self.y+=74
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
 def show(self,a,label,w=840):
    self.note(label,INK)
    im=Image.fromarray(np.round(np.clip(a,0,1)*255).astype(np.uint8));im=im.resize((w,round(im.height*w/im.width)),Image.Resampling.NEAREST);self.im.paste(im,((W-w)//2,self.y));self.y+=im.height+30
 def save(self,n,role):
    p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,self.y+28));im.save(HERE/p);meta.append({'path':p,'type':'原创色彩LUT模型与实算结果','role':role,'width':im.width,'height':im.height,'minimum_font_px':32})
def cube(s,highlight=(),point=None,edges=(),labels=True):
    origin=np.array([195,s.y+510]);axes=np.array([[500,-55],[135,-150],[0,-245]])
    pos=lambda v:tuple(np.round(origin+np.array(v)@axes).astype(int))
    for b in BITS:
      for a in range(3):
        if b[a]==0:
          v=list(b);v[a]=1;s.line([pos(b),pos(v)],GRAY,3)
    for a,b in edges:s.line([pos(a),pos(b)],ORANGE,8)
    for b in BITS:
      x,y=pos(b);co=ORANGE if b in highlight else BLUE
      s.d.ellipse((x-12,y-12,x+12,y+12),fill=co)
      if labels:s.txt(x+(17 if b[0] else -17),y+(28 if b[1]==0 else -28),''.join(map(str,b)),32,co,'lm' if b[0] else 'rm')
    if point is not None:
      x,y=pos(point);s.d.ellipse((x-16,y-16,x+16,y+16),fill=GREEN);s.txt(x+20,y+25,'P',38,GREEN)
    s.y+=570
s=Sheet('一张稀疏颜色表，能映射所有颜色','合成色彩坡度；5³网格，实际同一输入。');s.show(ramp,'输入色彩坡度');s.show(r_imgs['nearest'],'最近邻：可见色块');s.show(r_imgs['tetra'],'四面体：连续变化');s.save(1,'开头真实色彩坡度对照')
s=Sheet('RGB 是颜色空间的三个坐标','000、111代表本示意单元的局部顶点。');cube(s,point=p);s.note('P=(0.75,0.50,0.25)，不是图像坐标。');s.save(2,'颜色立方体内点与八顶点')
s=Sheet('为什么 17³ 只有4913个采样点','每轴N点，含0和1，间距1/(N−1)。');s.table(['每轴N','采样点','RGB float32字节'],[[j['n'],j['points'],j['float32_rgb_bytes']] for j in r['storage']],[220,220,420]);s.note('256³个8位输入组合：16777216。');s.save(3,'网格密度和有效载荷')
s=Sheet('把颜色换算成网格索引','N=5，输入 (0.70,0.30,1.00)');s.table(['轴','u=4x','下标i','小数f'],[['R','2.8',2,'.8'],['G','1.2',1,'.2'],['B','4.0',3,'1.0']],[190,220,220,210]);s.note('末端取最后一个体素，f=1。');s.save(4,'普通及末端坐标定位')
s=Sheet('一个可以手算的 2³ LUT','F(r,g,b)=(rg,g,b)，每行是输出三元组。');s.table(['输入','输出RGB'],[[''.join(map(str,b)),str(tuple(int(a) for a in lut[b]))] for b in BITS],[310,510]);s.save(5,'完整八顶点手例')
s=Sheet('三线性第一层：沿 R 插值','四条平行边，r=.75；只列每条红通道。');cube(s,edges=[((0,g,b),(1,g,b)) for g in (0,1) for b in (0,1)]);s.table(['g,b','R 插值输出红'],[['0,0','0'],['0,1','0'],['1,0','.75'],['1,1','.75']],[360,500]);s.save(6,'三线性四条R边')
s=Sheet('继续沿 G 与 B 插值','R层结果是0或.75；g=.5，b=.25。');s.table(['步骤','红通道结果'],[['G，b=0','0.375'],['G，b=1','0.375'],['B 混合','0.375']],[360,500]);s.note('其余通道：G=.5，B=.25。');s.save(7,'三线性第二三层手算')
s=Sheet('四面体从四个局部顶点取值','r≥g≥b；沿000→100→110→111。');vs=[(0,0,0),(1,0,0),(1,1,0),(1,1,1)]
cube(s,highlight=vs,point=p,edges=list(itertools.combinations(vs,2)));s.note('P 落在橙色四顶点围成的体积内。');s.save(8,'选中四面体几何')
s=Sheet('差分权重的实际数字','r=.75, g=.50, b=.25');s.table(['顶点','权重','输出RGB'],[['000','1−.75=.25','(0,0,0)'],['100','.75−.50=.25','(0,0,0)'],['110','.50−.25=.25','(1,1,0)'],['111','.25','(1,1,1)']],[210,320,320]);s.note('总和为1；结果(.50,.50,.25)。');s.save(9,'四面体重心手算')
s=Sheet('三个小数的六种排序','轴的排序决定由哪个顶点依次增加坐标。');s.table(['大→小','第一步','第二步'],[[''.join('RGB'[a] for a in perm),''.join(str(int(a==perm[0])) for a in range(3)),''.join(str(int(a in perm[:2])) for a in range(3))] for perm in PERMS],[240,310,310]);s.note('起点皆000，终点皆111。');s.save(10,'完整六个四面体的顶点索引')
s=Sheet('排序相等时，有一个权重变为零','r=g=.6，b=.2；两种排序共享三个顶点。');s.table(['排序','4权重','零权重顶点'],[['R G B','.4,0,.4,.2','100'],['G R B','.4,0,.4,.2','010']],[220,390,250]);s.note('共享000、110、111，结果连续。');s.save(11,'并列排序共面连续')
s=Sheet('跨越网格单元，也不应突跳','实际非线性 LUT N=5；看边界两侧差。');s.table(['ε','排序面差','单元面差'],[[f"{z['epsilon']:.0e}",f"{z['tetra_order_face_delta']:.2e}",f"{z['adjacent_cell_face_delta']:.2e}"] for z in cont],[240,310,310]);s.note('每行逐渐靠近同一边界。');s.save(12,'真实两类边界连续性检查')
s=Sheet('反例一：交叉项 rg','切片 b=.25，2³ LUT，输出红通道。');n=192;x,y=np.meshgrid(np.linspace(0,1,n),np.linspace(1,0,n));pts=np.stack([x,y,np.full_like(x,.25)],-1)
def gray(a):return np.repeat(a[...,None],3,axis=-1)
s.show(gray(x*y),'参考与三线性（精确）',520);s.show(gray(sample(lut,pts,'tetra')[...,0]),'四面体（min(r,g)）',520);s.note('r 左→右 0→1；g 下→上 0→1。');s.note('黑色0，白色1；只显示输出红通道。');s.save(13,'rg参考和四面体不同')
s=Sheet('反例二：min(r,g)','同一切片，目标红通道是 min(r,g)。');ml=minimum_model(mesh(2));s.show(gray(np.minimum(x,y)),'参考与四面体（精确）',520);s.show(gray(sample(ml,pts,'tri')[...,0]),'三线性（rg）',520);s.note('r 左→右 0→1；g 下→上 0→1。');s.note('黑色0，白色1；只显示输出红通道。');s.save(14,'min反例与三线性不同')
s=Sheet('同一张坡度图，同一张5³ LUT','逐像素三通道转换，非空间邻域滤波。');s.show(true_r,'已知解析映射');s.show(r_imgs['tri'],'实际三线性');s.show(r_imgs['tetra'],'实际四面体');s.save(15,'真实人工色彩坡度三方法比较')
s=Sheet('小差异放大后可能出现在不同位置','三通道最大绝对差；统一四次根色阶。');mx=max(float(z.max()) for z in err_imgs.values())
for mode in ['nearest','tri','tetra']:
 s.show(gray(np.sqrt(np.sqrt(err_imgs[mode]/mx))),{'nearest':'最近邻','tri':'三线性','tetra':'四面体'}[mode],600)
s.note(f'黑色0，白色{mx:.4f}；非真实显示颜色。');s.save(16,'统一误差图实际位置')
s=Sheet('25000随机颜色的实际误差','非线性解析映射；RMSE是编码值单位。');s.table(['N','最近邻','三线性','四面体'],[[n,*[f"{compare['nonlinear'][str(n)][a]['rmse']:.2e}" for a in ['nearest','tri','tetra']]] for n in [2,5,17,33,65]],[130,250,250,230]);s.save(17,'网格尺寸与实际RMSE')
s=Sheet('不同函数，不同插值胜负','2³ LUT，25000随机RGB；最大绝对差。');s.table(['映射','三线性','四面体'],[[a,*[f"{compare[a]['2'][b]['max']:.3e}" for b in ['tri','tetra']]] for a in ['xy','minimum','nonlinear']],[270,300,270]);s.note('近机器精度不等于有任意非线性保证。');s.save(18,'不同映射误差反例')
s=Sheet('独立方程检查插值','遍历六个四面体，解四元线性方程。');s.table(['验证项','结果'],[['独立对照',checks],['最大绝对差',f"{max(errors.values()):.2e}"],['所有网格节点/仿射','通过'],['非法输入拒绝',len(bad)],['扩展精度越界拒绝',ext]],[570,280]);s.save(19,'独立重心求解与边界测试')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'hand':r['hand'],'oracle':r['oracle'],'comparisons':compare,'continuity':cont,'ramp':r['ramp']},ensure_ascii=False))

