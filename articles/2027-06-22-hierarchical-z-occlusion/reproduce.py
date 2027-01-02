"""Original conservative depth-pyramid visibility model, not a GPU benchmark."""
from pathlib import Path
import json,os,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets'; OUT.mkdir(exist_ok=True)
FONT=next(p for p in [os.getenv('HIZ_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if p and Path(p).is_file())
INDEX=int(os.getenv('HIZ_FONT_INDEX','2'))
CMAP=TTFont(FONT,fontNumber=INDEX).getBestCmap()
MAXD=100
D=np.array([[20,20,30,30,100,100,100],
            [20,25,30,30,100,100,100],
            [20,20,30,30,50,100,100],
            [20,20,30,30,50,50,100],
            [100,100,100,100,100,100,100]],dtype=np.int64)
def pyramid(a,reversed_z=False):
    """Custom ceil-sized hierarchy; only valid children per 2x2 tile."""
    a=np.asarray(a)
    assert a.ndim==2 and a.size and np.all((0<=a)&(a<=MAXD))
    levels=[a.copy()]
    reducer=np.min if reversed_z else np.max
    while levels[-1].shape!=(1,1):
        v=levels[-1];h,w=v.shape
        reduced=np.empty(((h+1)//2,(w+1)//2),dtype=v.dtype)
        for y in range(reduced.shape[0]):
            for x in range(reduced.shape[1]):
                reduced[y,x]=reducer(v[2*y:min(2*y+2,h),2*x:min(2*x+2,w)])
        levels.append(reduced)
    return levels
def coarse(levels,r,reversed_z=False):
    """Rect has integer clipped, half-open pixel-index ranges, x0,y0,x1,y1."""
    x0,y0,x1,y1=r;h,w=levels[0].shape
    assert 0<=x0<x1<=w and 0<=y0<y1<=h
    level=min((max(x1-x0,y1-y0)-1).bit_length(),len(levels)-1)
    s=1<<level
    u0,u1=x0//s,(x1-1)//s;v0,v1=y0//s,(y1-1)//s
    values=levels[level][v0:v1+1,u0:u1+1]
    assert values.size<=4
    return dict(level=level,tile=s,coords=[(x,y) for y in range(v0,v1+1) for x in range(u0,u1+1)],values=values.flatten().tolist(),bound=int(values.min() if reversed_z else values.max()))
def exact_query(levels,r,reversed_z=False):
    """Read only a nonoverlapping cover by fully contained tiles; descend partial tiles."""
    x0,y0,x1,y1=r;h,w=levels[0].shape
    assert 0<=x0<x1<=w and 0<=y0<y1<=h
    tiles=[]
    def visit(l,x,y):
        s=1<<l;left,top,right,bottom=x*s,y*s,min((x+1)*s,w),min((y+1)*s,h)
        if max(left,x0)>=min(right,x1) or max(top,y0)>=min(bottom,y1):return
        if x0<=left and y0<=top and right<=x1 and bottom<=y1:
            tiles.append((l,x,y,int(levels[l][y,x])));return
        assert l>0
        ch,cw=levels[l-1].shape
        for cy in range(2*y,min(2*y+2,ch)):
            for cx in range(2*x,min(2*x+2,cw)):visit(l-1,cx,cy)
    visit(len(levels)-1,0,0)
    vals=[z[-1] for z in tiles];assert vals
    return dict(bound=min(vals) if reversed_z else max(vals),tiles=tiles)
def pixel_oracle(d,z,mask,reversed_z=False):
    """Separate actual fragment oracle: strict LESS or GREATER, no rectangle bound."""
    assert d.shape==z.shape==mask.shape and mask.any()
    return not np.any((z>d if reversed_z else z<d)&mask)
def case(name,r,near,actual,mask=None):
    x0,y0,x1,y1=r;dd=D[y0:y1,x0:x1]
    z=np.full(dd.shape,actual,dtype=np.int64) if np.isscalar(actual) else np.array(actual,dtype=np.int64)
    mask=np.ones(dd.shape,dtype=bool) if mask is None else np.array(mask,dtype=bool)
    assert near<=int(z[mask].min())
    c=coarse(P,r);e=exact_query(P,r)
    hidden=bool(pixel_oracle(dd,z,mask));visible=np.argwhere((z<dd)&mask).tolist()
    for t in [c,e]:
        assert not(near>t['bound'] and not hidden)
    return dict(name=name,rect=r,near=near,depths=z.tolist(),mask=mask.tolist(),coarse=c,exact=e,hidden=hidden,cull_coarse=near>c['bound'],cull_exact=near>e['bound'],visible_local_yx=visible)
P=pyramid(D);Q=pyramid(MAXD-D,True)
assert [p.shape for p in P]==[(5,7),(3,4),(2,2),(1,1)] and all(np.array_equal(q,MAXD-p) for p,q in zip(P,Q))
A=case('A',(1,1,4,4),60,60)
B=case('B',(4,2,5,4),60,60)
C=case('C',(4,2,6,4),60,60)
E=case('E',(1,1,4,4),10,60)
F=case('F',(4,2,6,4),60,60,[[1,0],[1,1]])
G=case('G',(1,1,4,4),30,30)
H=case('H',(1,1,4,4),10,[[60,60,60],[60,60,60],[60,10,60]])
J=case('J',(3,2,5,4),40,40)
assert A['cull_coarse'] and B['hidden'] and not B['cull_coarse'] and B['cull_exact']
assert not C['hidden'] and not E['cull_coarse'] and E['hidden'] and F['hidden'] and not F['cull_exact']
assert G['hidden'] and not G['cull_coarse'] and not H['hidden'] and not J['hidden']
assert J['coarse']['values']==[30,100] # using only first touched tile would wrongly cull
assert H['coarse']['bound']==30 and H['near']==10 # center=60 invalid -> incorrectly cull
# Validate every tile's exact base-level support via independent brute slicing.
rng=np.random.default_rng(20270102)
tile_checks=0
for h in range(1,20):
    for w in range(1,20):
        a=rng.integers(0,101,(h,w));ps=pyramid(a);qs=pyramid(MAXD-a,True)
        for l,(p,q) in enumerate(zip(ps,qs)):
            s=1<<l
            for y in range(p.shape[0]):
                for x in range(p.shape[1]):
                    region=a[y*s:min((y+1)*s,h),x*s:min((x+1)*s,w)]
                    assert p[y,x]==region.max() and q[y,x]==MAXD-region.max()
                    tile_checks+=1
# Check every rect, every possible constant depth on hand map against direct oracle.
exhaust=dict(rects=0,cases=0,hidden=0,shown=0,coarse_culls=0,coarse_false_negative=0,exact_culls=0,exact_false_negative=0,false_positive=0)
for y0 in range(D.shape[0]):
 for y1 in range(y0+1,D.shape[0]+1):
  for x0 in range(D.shape[1]):
   for x1 in range(x0+1,D.shape[1]+1):
    r=(x0,y0,x1,y1);d=D[y0:y1,x0:x1];c=coarse(P,r);e=exact_query(P,r);rc=coarse(Q,r,True);re=exact_query(Q,r,True)
    assert e['bound']==d.max() and c['bound']>=d.max() and rc['bound']==100-c['bound'] and re['bound']==100-e['bound']
    exhaust['rects']+=1
    for near in range(101):
        z=np.full(d.shape,near);m=np.ones(d.shape,bool);occ=pixel_oracle(d,z,m)
        assert occ==pixel_oracle(MAXD-d,MAXD-z,m,True)
        cc=near>c['bound'];ec=near>e['bound']
        assert cc==(MAXD-near<rc['bound']) and ec==(MAXD-near<re['bound'])
        assert not((cc or ec) and not occ)
        exhaust['cases']+=1;exhaust['hidden']+=int(occ);exhaust['shown']+=int(not occ)
        exhaust['coarse_culls']+=cc;exhaust['coarse_false_negative']+=occ and not cc
        exhaust['exact_culls']+=ec;exhaust['exact_false_negative']+=occ and not ec
assert exhaust['rects']==420 and exhaust['cases']==42420
# Independent random per-fragment ground truth across varied shapes and conservative bounds.
randoms=dict(cases=0,hidden=0,shown=0,coarse_culls=0,coarse_false_negative=0,exact_culls=0,exact_false_negative=0,false_positive=0)
max_tiles=0
for i in range(3000):
    h=int(rng.integers(1,20));w=int(rng.integers(1,20))
    a=rng.integers(0,101,(h,w))
    # Stratify cases: some entirely near occluders, some include clear holes, general random others.
    if i%3==0:a=rng.integers(0,51,(h,w))
    if i%3==1:a[rng.random((h,w))<.2]=100
    ps=pyramid(a);qs=pyramid(MAXD-a,True)
    x0=int(rng.integers(w));x1=int(rng.integers(x0+1,w+1));y0=int(rng.integers(h));y1=int(rng.integers(y0+1,h+1))
    r=(x0,y0,x1,y1);dd=a[y0:y1,x0:x1]
    z=rng.integers(0,101,dd.shape) if i%3 else rng.integers(51,101,dd.shape)
    mask=rng.random(dd.shape)<.75;mask.flat[0]=True
    near=max(0,int(z[mask].min())-int(rng.integers(0,21)))
    c=coarse(ps,r);e=exact_query(ps,r);rc=coarse(qs,r,True);re=exact_query(qs,r,True)
    assert e['bound']==dd.max()<=c['bound'] and rc['bound']==MAXD-c['bound'] and re['bound']==MAXD-e['bound']
    occ=pixel_oracle(dd,z,mask)
    assert occ==pixel_oracle(MAXD-dd,MAXD-z,mask,True)
    cc=near>c['bound'];ec=near>e['bound']
    assert cc==(MAXD-near<rc['bound']) and ec==(MAXD-near<re['bound'])
    assert not((cc or ec) and not occ)
    max_tiles=max(max_tiles,len(c['coords']))
    randoms['cases']+=1;randoms['hidden']+=int(occ);randoms['shown']+=int(not occ)
    randoms['coarse_culls']+=cc;randoms['coarse_false_negative']+=occ and not cc
    randoms['exact_culls']+=ec;randoms['exact_false_negative']+=occ and not ec
# A former wall/pillar moves away, leaving a visible opening in current depth.
current=D.copy();current[1:4,3]=100
r=A['rect'];now=coarse(pyramid(current),r)
assert A['cull_coarse'] and not(60>now['bound']) and not pixel_oracle(current[1:4,1:4],np.full((3,3),60),np.ones((3,3),bool))
# One cell with four samples, one unfilled; occlusion cannot use the near-most sample.
ms=np.array([20,25,30,100]);assert 60>ms.min() and not(60>ms.max()) and (60<ms).sum()==1
res=dict(scope='single sample depth integer ticks 0..100, smaller is nearer, strict LESS pixel oracle, cull only strict > bound; reversed exact order mapping 100-z',numpy=np.__version__,seed=20270102,depth=D.tolist(),levels=[p.tolist() for p in P],reversed_levels=[q.tolist() for q in Q],cases=[A,B,C,E,F,G,H,J],tile_checks=tile_checks,exhaustive=exhaust,random=randoms,random_max_coarse_tiles=max_tiles,temporal_current=current.tolist(),temporal_coarse=now,msaa_samples=ms.tolist(),msaa_candidate=60)
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:res[k] for k in ['tile_checks','exhaustive','random','random_max_coarse_tiles','temporal_coarse']},indent=2))
W=960
BG='#f8fafc'; INK='#172b42'; GRAY='#405771'; BLUE='#104a95'; ORANGE='#b54a08'; GREEN='#08684e'; PALE='#e7edf5'; GRID='#afbfce'
def rgb(c):
    return tuple(int(c[i:i+2],16) for i in (1,3,5)) if isinstance(c,str) else c
def lum(c):
    v=[x/255 for x in rgb(c)];return sum(w*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x,w in zip(v,[.2126,.7152,.0722]))
def contrast(a,b):
    l=sorted([lum(a),lum(b)]);return (l[1]+.05)/(l[0]+.05)
meta=[]
class Sheet:
    def __init__(self,title,sub=None):
        self.im=Image.new('RGB',(W,4000),BG);self.d=ImageDraw.Draw(self.im);self.boxes=[];self.y=34
        self.txt(40,self.y,title,43,INK);self.y+=68
        if sub:self.note(sub,GRAY)
    def txt(self,x,y,t,size=36,color=INK,anchor=None,back=BG,frame=None):
        t=str(t);assert size>=34 and all(ord(c) in CMAP or c.isspace() for c in t),(t,[c for c in t if ord(c) not in CMAP])
        font=ImageFont.truetype(FONT,size,index=INDEX)
        b=self.d.textbbox((x,y),t,font=font,anchor=anchor)
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=4000,(t,b)
        if frame:assert frame[0]+5<=b[0] and b[2]<=frame[2]-5 and frame[1]+5<=b[1] and b[3]<=frame[3]-5,(t,b,frame)
        for q in self.boxes:assert min(b[2],q[2])<=max(b[0],q[0]) or min(b[3],q[3])<=max(b[1],q[1]),(t,b,q)
        assert contrast(color,back)>=4.5,(color,back)
        before=self.im.crop(b).tobytes()
        self.d.text((x,y),t,fill=color,font=font,anchor=anchor)
        assert self.im.crop(b).tobytes()!=before,t
        self.boxes.append(b)
    def note(self,t,color=INK):
        self.txt(40,self.y,t,36,color);self.y+=58
    def line(self,xy,fill=GRID,width=4):
        self.d.line(xy,fill=fill,width=width)
    def box(self,b,fill=PALE,outline=GRID):
        self.d.rounded_rectangle(b,radius=15,fill=fill,outline=outline,width=3)
    def table(self,heads,rows,widths):
        for i,row in enumerate([heads]+rows):
            x=40; back=PALE if i%2 else BG
            if i%2:self.d.rectangle((40,self.y-3,920,self.y+52),fill=back)
            for t,w in zip(row,widths):
                self.txt(x+10,self.y,t,35,BLUE if i==0 else INK,back=back,frame=(x,self.y-5,x+w,self.y+55));x+=w
            self.y+=65
    def block(self,t,sub=None):
        h=115 if sub else 76;b=(70,self.y,890,self.y+h);self.box(b)
        self.txt(480,self.y+12,t,38,BLUE,'mt',PALE,b)
        if sub:self.txt(480,self.y+62,sub,35,INK,'mt',PALE,b)
        self.y+=h
    def down(self):
        self.line([(480,self.y+5),(480,self.y+44)],GRAY,7)
        self.d.polygon([(468,self.y+36),(492,self.y+36),(480,self.y+51)],fill=GRAY)
        self.y+=58
    def save(self,n,role):
        h=self.y+20;assert h<=4000 and max(b[3] for b in self.boxes)<h
        p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,h));im.save(HERE/p)
        meta.append({'path':p,'type':'原创游戏渲染机制示意与深度数值真实计算','role':role,'width':im.width,'height':h,'minimum_font_px':34})
def cell_color(v):
    # Fixed bins and explicit numeric label; pale ground is high/deeper.
    if v<=25:return '#c8e9db'
    if v<=40:return '#d8e9f5'
    if v<100:return '#f7e2c5'
    return '#ebedf0'
def grid(f,arr,label=None,coords=True,rects=(),mask=None,cell=100,fit=False):
    arr=np.asarray(arr);h,w=arr.shape
    if label:f.note(label)
    if fit:cell=min(140,780//w)
    left=112 if coords else 75; top=f.y+(52 if coords else 12);ch=min(86,cell)
    if coords:
        for x in range(w):f.txt(left+x*cell+cell/2,f.y+5,x,34,GRAY,'mt')
        for y in range(h):f.txt(left-18,top+y*ch+ch/2,y,34,GRAY,'rm')
    for y in range(h):
        for x in range(w):
            v=int(arr[y,x]);fill=cell_color(v) if mask is None or mask[y][x] else BG
            b=(left+x*cell+2,top+y*ch+2,left+(x+1)*cell-2,top+(y+1)*ch-2)
            f.d.rectangle(b,fill=fill,outline=GRID,width=2)
            f.txt((b[0]+b[2])/2,b[1]+12,str(v) if mask is None or mask[y][x] else '空',36,INK,'mt',fill,b)
    for r,col,width in rects:
        x0,y0,x1,y1=r
        f.d.rectangle((left+x0*cell,top+y0*ch,left+x1*cell,top+y1*ch),outline=col,width=width)
    f.y=top+h*ch+27
def game_scene(f):
    y=f.y+12
    f.d.rectangle((50,y,910,y+300),fill='#bed9eb',outline=GRID,width=2)
    f.d.polygon([(50,y+175),(910,y+175),(910,y+300),(50,y+300)],fill='#d5d9d4')
    # wall has actual opening x560..690; hidden crate represented by dashed illustrative box only.
    f.d.rectangle((110,y+70,560,y+255),fill='#81929f',outline=INK,width=4)
    f.d.rectangle((690,y+70,825,y+255),fill='#81929f',outline=INK,width=4)
    f.d.rectangle((560,y+70,690,y+110),fill='#81929f',outline=INK,width=4)
    f.d.rectangle((595,y+150,670,y+235),fill='#ad7544',outline=INK,width=4)
    f.d.line([(595,y+150),(628,y+135),(697,y+135),(670,y+150)],'#72452b',5)
    for x in range(240,420,22):
        f.line([(x,y+130),(min(x+13,420),y+130)],'#fff1b6',5);f.line([(x,y+235),(min(x+13,420),y+235)],'#fff1b6',5)
    for yy in range(y+130,y+235,22):
        f.line([(240,yy),(240,min(yy+13,y+235))],'#fff1b6',5);f.line([(420,yy),(420,min(yy+13,y+235))],'#fff1b6',5)
    f.y=y+324
    f.note('虚框：墙后的候选箱子（并非实画出来）。')
    f.note('开口处：另一只箱子确实能露出来。')
f=Sheet('一只箱子在墙后，另一只露出开口','原创游戏场景示意，不是某款游戏或实机截图。')
game_scene(f);f.save(1,'游戏场景中整个隐藏对象与部分可见对象')
f=Sheet('普通深度测试和对象级剔除不同','只画概念阶段，真实GPU可能早深度测试。')
f.note('普通提交路径',BLUE)
f.block('对象几何进入绘制','顶点处理、裁剪、光栅化等')
f.down();f.block('对覆盖样本做深度比较','落在前方不透明物体后面的样本被拒绝')
f.y+=25;f.note('对象级保守剔除路径',GREEN)
f.block('先检查对象包围范围','若能证明全被遮住，可不提交其后续绘制')
f.save(2,'对象级预拒绝与常规片元深度测试流程区别')
f=Sheet('先建立一张7×5的深度图','每格一采样；0近、100远，100是清除值。')
grid(f,D,cell=108)
f.note('x 向右，y 向下；数字为归一化深度×100。')
f.note('这里只画已确认的不透明遮挡物深度。')
f.save(3,'主例实际35像素整数深度数组')
f=Sheet('应当记住离相机最远的那一个深度','取 x=4至5、y=2至3 的2×2区域。')
grid(f,D[2:4,4:6],coords=False,cell=160)
f.table(['汇总','值','候选60的判断'],[['最小值',50,'错误地剔除'],['最大值',100,'保留']],[240,180,460])
f.note('候选在100处可以通过严格LESS深度测试。')
f.save(4,'同一2×2含清除空洞区域的错误min和保守max')
f=Sheet('不断取最大值，得到深度金字塔','每层把前一层实际存在的2×2子格归约。')
for l,p in enumerate(P[1:],1):
    h,w=p.shape;grid(f,p,f'第{l}层：{w}×{h}，每格覆盖至多{1<<l}×{1<<l}基格',cell=140,fit=True)
f.note('第3层代表整张图：100，不能全局拒绝。')
f.save(5,'实际ceil层次的最大深度归约结果')
f=Sheet('奇数尺寸的边缘不能丢','7×5到4×3，右下角只有一个真实子格。')
grid(f,D,rects=[((6,4,7,5),ORANGE,6)],cell=108)
grid(f,P[1],label='第1层右下角，来自上图橙框',rects=[((3,2,4,3),ORANGE,6)],cell=140)
f.note('不存在的格子不参与归约；实际100必须保留。')
f.save(6,'非偶数图宽高的边缘子格及归约支持')
f=Sheet('候选A跨3×3基格，却只需查1个粗格','绿框：候选矩形；蓝框：实际读取的4×4范围。')
grid(f,D,rects=[((0,0,4,4),BLUE,6),(A['rect'],GREEN,6)],cell=108)
f.note('选第2层，坐标(0,0)，最大已有深度30。')
f.note('最近可能深度60大于30：确定可剔除。',GREEN)
f.save(7,'主例A的整数矩形与单粗格保守覆盖')
f=Sheet('候选J很小，却跨过两格边界','矩形 x∈[3,5)，y∈[2,4)；深度40。')
grid(f,D,rects=[((2,2,4,4),BLUE,6),((4,2,6,4),BLUE,6),(J['rect'],GREEN,6)],cell=108)
f.note('第1层，每格跨度2；横向粗格1、2。')
f.note('纵向粗格1；两格都要查，不能只查中心。')
f.save(8,'半开矩形跨粗格边界的实际支持范围')
f=Sheet('漏查一个粗格，会把可见对象误剔除','J 的两个粗格值为30与100，候选深度40。')
grid(f,D[2:4,3:5],label='J 覆盖的真实4个深度（x3、4）',coords=False,cell=150)
f.table(['查询','比较','结果'],[['只查左格','40>30','错误剔除'],['两格取max','40>100不成立','保留']],[260,340,280])
f.note('右列真实深度50；候选40，两个点能通过。')
f.save(9,'实际跨界J漏查粗格造成错误剔除的反例')
f=Sheet('候选B全部被挡，却未必能剔除','绿框是2个目标点；蓝框是粗格所覆盖的4点。')
grid(f,D[2:4,4:6],coords=False,rects=[((0,0,2,2),BLUE,6),((0,0,1,2),GREEN,6)],cell=160)
f.note('真实矩形最大50，60在后面，确实被挡。')
f.note('粗格最大100，保留B；这是允许的漏剔除。')
f.save(10,'粗层覆盖扩大后产生保守漏剔除')
f=Sheet('包围矩形也可能含有实际未覆盖点','F 是L形覆盖；右上清除格留空。')
grid(f,D[2:4,4:6],label='矩形内已有深度',coords=False,cell=160)
grid(f,np.full((2,2),60),label='实际候选样本，空为不覆盖',coords=False,cell=160,mask=F['mask'])
f.note('F三个真实样本全在深度50后面。')
f.note('但整个矩形仍含100；查询不敢剔除。')
f.save(11,'真实掩码与外接矩形的保守差异')
f=Sheet('不能用对象中心的深度替代最近可能深度','H 的矩形与A相同，却有一小块靠近镜头。')
grid(f,D[1:4,1:4],label='先前已绘制的不透明深度',coords=False,cell=130)
grid(f,np.asarray(H['depths']),label='H在各采样处的实际候选深度',coords=False,cell=130,rects=[((1,2,2,3),ORANGE,6)])
f.note('中心60，但橙框深度10；已有深度30。')
f.note('近侧可通过；有效保守近界不能大于10。')
f.save(12,'中心深度不保守导致局部可见物被误判')
f=Sheet('边界过松或相等：宁可继续绘制','同一矩形A，粗层已有深度上界为30。')
f.table(['案例','真实最小','近界','剔除'],[['A',60,60,'是'],['E',60,10,'否'],['G',30,30,'否']],[210,210,210,250])
f.note('E真实被挡，近界太松；仍保留。')
f.note('G严格LESS本来全失败，但比较留出余地。')
f.save(13,'松弛近界和保守严格比较的额外漏剔除')
f=Sheet('若采用Reversed-Z，归约方向要反过来','教学用 z_rev = 100 − z，近大远小。')
grid(f,P[1],label='第1层普通Z：max',cell=140)
grid(f,Q[1],label='第1层反转Z：min',cell=140)
f.note('A普通Z：60>30；反转：40<70。')
f.note('同一个遮挡结论，背景清除值变成0。')
f.save(14,'可逆深度顺序映射与真实min金字塔')
f=Sheet('按矩形递归细分，可以不多取外部像素','对于A，选取全包含的粗格；部分相交则往下。')
r=A['rect'];covers=[]
for l,x,y,v in A['exact']['tiles']:
    s=1<<l;covers.append(((x*s,y*s,min((x+1)*s,7),min((y+1)*s,5)),ORANGE,5))
grid(f,D,rects=covers+[(r,GREEN,6)],cell=108)
f.note(f'实际互不重叠的覆盖格：{len(covers)}个。')
f.note('1个2×2与5个1×1，绿色为矩形边界。')
f.note('精确矩形最大30；每个真实格只覆盖一次。')
f.save(15,'实际递归层次覆盖矩形与精确归约')
f=Sheet('一个像素内有多采样，也要检查覆盖','MSAA教学反例：四个采样位置，仍有一个空。')
grid(f,ms.reshape(2,2),coords=False,cell=160)
f.note('候选深度60；三个样本在已有表面之后。')
f.note('第4个样本的清除深度100，可能通过。')
f.note('若为遮挡证明汇成一格，普通Z取最远值。')
f.save(16,'多采样覆盖空洞与保守样本合并')
f=Sheet('用逐样本真值检验保守判定','固定7×5图，420个半开矩形，各101个深度。')
f.table(['统计','粗矩形','精确矩形'],[['实际隐藏',exhaust['hidden'],exhaust['hidden']],['正确剔除',exhaust['coarse_culls'],exhaust['exact_culls']],['漏剔除',exhaust['coarse_false_negative'],exhaust['exact_false_negative']],['误剔除',0,0]],[320,280,280])
f.note(f'总共{exhaust["cases"]}组；普通/反转结论一致。')
f.note('等号也保留，故精确矩形仍有漏剔除。')
f.save(17,'穷举矩形和深度的实际分类计数')
f=Sheet('再把形状、深度图和近界都随机化','3000组掩码候选，整数坐标，宽高1至19。')
f.table(['统计','粗矩形','精确矩形'],[['实际隐藏',randoms['hidden'],randoms['hidden']],['正确剔除',randoms['coarse_culls'],randoms['exact_culls']],['漏剔除',randoms['coarse_false_negative'],randoms['exact_false_negative']],['误剔除',0,0]],[320,280,280])
f.note(f'另查验{tile_checks}个基格支持映射。')
f.note(f'每次粗格读取最多{max_tiles}格；不是性能基准。')
f.save(18,'独立随机样本oracle与全层块覆盖核对')
f=Sheet('上一帧的遮挡，并不保证现在仍挡着','候选A保持不动，但一列墙已经移开。')
grid(f,D,label='上一帧深度',rects=[(A['rect'],GREEN,6)],cell=108)
grid(f,current,label='当前帧深度',rects=[(A['rect'],GREEN,6)],cell=108)
f.note('旧粗格30，当前粗格100。')
f.note('深度60可通过当前已有深度比较。')
f.save(19,'真实人工前后帧遮挡变化导致旧深度证据失效')
f=Sheet('先有有效的当前深度，才有剔除依据','绘制组织的一种方案，不是所有引擎的固定流水线。')
f.block('清除深度、画一批有效不透明遮挡物','要真的在当前视角里覆盖这些采样')
f.down();f.block('生成深度层次，检查候选包围范围','近界和屏幕范围均保守；不放心就保留')
f.down();f.block('提交未被证明遮挡的对象','常规深度比较仍然需要执行')
f.note('额外预绘制与构建成本，需要实际场景评估。')
f.save(20,'有效当前帧深度的层次查询与绘制流程')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
for m in meta:
    with Image.open(HERE/m['path']) as im:assert im.size==(m['width'],m['height'])
