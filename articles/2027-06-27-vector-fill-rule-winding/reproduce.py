"""Exact polygon fill predicates, original SVG fixtures and real Chromium raster checks."""
from pathlib import Path
from fractions import Fraction
from itertools import combinations,permutations
from io import BytesIO
import json,math,os,platform,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets';EX=HERE/'examples';OUT.mkdir(exist_ok=True);EX.mkdir(exist_ok=True)
H=14;S=16;P=H*S;SEED=20270102
rng=random.Random(SEED)
FILL='#1f649c';WHITE='#ffffff';STROKE='#a93d08'
outer=[(1,1),(13,1),(13,13),(1,13)]
inner=[(4,4),(10,4),(10,10),(4,10)]
tiny=[(6,6),(8,6),(8,8),(6,8)]
star=[(7,13),(11,1),(1,8),(13,8),(3,1)]
overlapA=[(1,3),(9,3),(9,11),(1,11)]
overlapB=[(5,1),(13,1),(13,9),(5,9)]
triangle=[(2,2),(11,2),(7,12)]
cases={'nested_same':[outer,inner],'nested_opposite':[outer,inner[::-1]],'nested_three':[outer,inner,tiny],'star':[star],'overlap':[overlapA,overlapB],'duplicate_same':[outer,outer],'duplicate_reverse':[outer,outer[::-1]],'open_triangle':[triangle]}
def edges(paths):
    for ring in paths:
        if not ring:continue
        for a,b in zip(ring,ring[1:]+ring[:1]):yield a,b
def classify(paths,p):
    """Exact if coordinates are ints/Fractions; ray +x, math y-up, boundary separate."""
    px,py=p;w=c=0;boundary=False
    for (x0,y0),(x1,y1) in edges(paths):
        dx=x1-x0;dy=y1-y0;cross=dx*(py-y0)-dy*(px-x0)
        if cross==0 and min(x0,x1)<=px<=max(x0,x1) and min(y0,y1)<=py<=max(y0,y1):
            boundary=True
        if y0<=py<y1 and cross>0:w+=1;c+=1
        elif y1<=py<y0 and cross<0:w-=1;c+=1
    return dict(boundary=boundary,w=None if boundary else w,count=None if boundary else c,nonzero=None if boundary else w!=0,evenodd=None if boundary else c%2==1)
def vertical_oracle(paths,p):
    """Independent exact +y ray, using rational intersections on x, leftward edge +1."""
    px,py=map(Fraction,p);w=c=0;boundary=False
    for (x0,y0),(x1,y1) in edges(paths):
        a,b,cx,d=map(Fraction,(x0,y0,x1,y1))
        dx=cx-a;dy=d-b
        # Independent segment parameter test; handles points and vertical segments.
        if dx:
            t=(px-a)/dx
            if 0<=t<=1 and b+t*dy==py:boundary=True
        elif px==a and min(b,d)<=py<=max(b,d):boundary=True
        if dx and min(a,cx)<=px<max(a,cx):
            yi=b+(px-a)*dy/dx
            if yi>py:w+=1 if dx<0 else -1;c+=1
    return dict(boundary=boundary,w=None if boundary else w,parity=None if boundary else c%2)
def crossings(paths,p):
    px,py=map(Fraction,p);r=[]
    for i,path in enumerate(paths):
        for j,(a,b) in enumerate(edges([path])):
            (x0,y0),(x1,y1)=a,b
            if min(y0,y1)<=py<max(y0,y1):
                x=Fraction(x0)+(py-y0)*Fraction(x1-x0,y1-y0)
                if x>px:r.append((x,1 if y1>y0 else -1,i,j))
    return sorted(r)
def both(paths,p):
    a=classify(paths,p);b=vertical_oracle(paths,p)
    assert a['boundary']==b['boundary']
    if not a['boundary']:
        assert a['w']==b['w'] and a['count']%2==b['parity'] and a['w']%2==a['count']%2
    return a
pts=[(0,7),(2,7),(7,7)]
examples={name:{str(p):both(paths,p) for p in pts} for name,paths in cases.items()}
assert examples['nested_same']['(7, 7)']['w']==2
assert examples['nested_opposite']['(7, 7)']['w']==0
assert examples['star']['(7, 7)']['w']==-2
assert examples['nested_three']['(7, 7)']['w']==3
assert examples['duplicate_same']['(7, 7)']['w']==2
assert examples['duplicate_reverse']['(7, 7)']['w']==0
assert both([outer],(13,7))['boundary']
assert both([outer],(7,1))['boundary']
# Exact exhaustive small ordered triangles, including collinear triples and boundaries.
audit=dict(triangle_cases=0,triangle_queries=0,random_cases=0,random_queries=0,boundary_queries=0,nonboundary_queries=0,reflection_queries=0,reflection_raw_count_changes=0)
grid=[(i,j) for i in range(3) for j in range(3)]
def audit_query(paths,p):
    a=both(paths,p)
    if a['boundary']:audit['boundary_queries']+=1
    else:
        audit['nonboundary_queries']+=1
        refl=[[(x,-y) for x,y in path] for path in paths];q=(p[0],-p[1]);r=classify(refl,q)
        assert r['w']==-a['w'] and r['evenodd']==a['evenodd']
        audit['reflection_raw_count_changes']+=r['count']!=a['count']
        a2=classify([list(reversed(path)) for path in paths],p);assert a2['w']==-a['w'] and a2['count']==a['count']
        audit['reflection_queries']+=1
for t in combinations(grid,3):
    for q in permutations(t):
        audit['triangle_cases']+=1
        for i in range(5):
            for j in range(5):
                audit_query([list(q)],(Fraction(i,2),Fraction(j,2)));audit['triangle_queries']+=1
for _ in range(600):
    paths=[[(rng.randrange(-5,6),rng.randrange(-5,6)) for _ in range(rng.randrange(1,10))] for __ in range(rng.randrange(1,4))]
    audit['random_cases']+=1
    for _ in range(20):
        q=(Fraction(rng.randrange(-12,13),3),Fraction(rng.randrange(-12,13),3))
        audit_query(paths,q);audit['random_queries']+=1
assert audit['triangle_cases']==504 and audit['triangle_queries']==12600 and audit['random_queries']==12000
# Polygon masks on the actual pixel center grid: all orientation predicates are integer.
py,px=np.indices((P,P),dtype=np.int64)
X=2*px+1;Y=2*P-(2*py+1) # centers in units of 1/(2S); mathematical upward y.
def mask(paths):
    winding=np.zeros((P,P),dtype=int);count=np.zeros((P,P),dtype=int)
    boundary=np.zeros((P,P),dtype=bool);dist=np.full((P,P),np.inf)
    for a,b in edges(paths):
        x0,y0=[int(v*2*S) for v in a];x1,y1=[int(v*2*S) for v in b]
        assert all(Fraction(v)*2*S==k for v,k in zip((*a,*b),(x0,y0,x1,y1)))
        dx=x1-x0;dy=y1-y0;cross=dx*(Y-y0)-dy*(X-x0)
        boundary|=(cross==0)&(np.minimum(x0,x1)<=X)&(X<=np.maximum(x0,x1))&(min(y0,y1)<=Y)&(Y<=max(y0,y1))
        up=(y0<=Y)&(Y<y1)&(cross>0)
        down=(y1<=Y)&(Y<y0)&(cross<0)
        winding+=up.astype(int)-down.astype(int);count+=up.astype(int)+down.astype(int)
        t=np.clip(((X-x0)*dx+(Y-y0)*dy)/(dx*dx+dy*dy),0,1) if dx or dy else 0.
        d=np.hypot(X-(x0+t*dx),Y-(y0+t*dy))/2 # units actual device pixels
        dist=np.minimum(dist,d)
    assert np.all(winding%2==count%2)
    return dict(w=winding,c=count,b=boundary,d=dist,nonzero=winding!=0,evenodd=count%2==1)
masks={name:mask(paths) for name,paths in cases.items()}
# Exact curve: quadratic Bezier P0=(2,2), P1=(7,13), P2=(12,2).
# x(t)=2+10t, y(t)=2+22 t(1-t); interior above baseline and below curve.
# Pixel-center comparison in exact integer units uses common denominator 100*(2S)^2.
u=X-2*(2*S);den=10*(2*S);deltaY=Y-2*(2*S)
# y_curve-y = 22*u*(den-u)/den^2 - deltaY/(2S)
num=22*u*(den-u)*(2*S)-deltaY*den*den
within=(0<=u)&(u<=den)
curve_inside=within&(deltaY>0)&(num>0)
curve_boundary=within&(((deltaY==0)&(num>=0))|((num==0)&(deltaY>=0)))
curve_vert=num/(den*den*(2*S))
# For x inside [2,12], |vertical gap|/sqrt(1+2.2^2) is a lower bound on
# Euclidean distance to the quadratic graph (Lipschitz bound). Also avoid base/endpoints.
curve_safe=(within&(np.abs(curve_vert)*S/math.sqrt(1+2.2**2)>1.5)&(np.abs(deltaY)/2>1.5)&(u/2>1.5)&((den-u)/2>1.5)) | (~within&((np.minimum(np.abs(u),np.abs(den-u))/2)>1.5))
curve_safe&=~curve_boundary
def quad(t):
    t=Fraction(t);return (2+10*t,2+22*t*(1-t))
# Exact rational predicate used for flattened polygons at pixel centers.
# Use a vectorized float implementation only to propose results, then independently
# verify every pixel with rational closed-form piecewise linear heights.
flatten=[]
for m in [1,2,4,8,16]:
    points=[quad(Fraction(i,m)) for i in range(m+1)]
    # For each x-center, choose exact interval and find linear interpolated height.
    pred=np.zeros((P,P),dtype=bool);exact_boundary=np.zeros((P,P),dtype=bool)
    for j in range(P):
        xx=Fraction(2*j+1,2*S)
        if not 2<=xx<=12:continue
        t=min(m-1, int((xx-2)*m/10));a,b=points[t:t+2]
        height=a[1]+(xx-a[0])*(b[1]-a[1])/(b[0]-a[0])
        for i in range(P):
            yy=Fraction(2*P-(2*i+1),2*S)
            pred[i,j]=2<yy<height
            exact_boundary[i,j]=yy==2 or yy==height
    valid=~curve_boundary&~exact_boundary
    diff=int(np.count_nonzero((pred!=curve_inside)&valid))
    # For the concave-down arc, chords never exceed the curve; no false-positive interiors.
    assert not np.any(pred&~curve_inside&~curve_boundary)
    flatten.append(dict(segments=m,bound=5.5/m**2,mismatches=diff,checked=int(valid.sum()),points=[tuple(map(float,p)) for p in points]))
# SVG syntax: convert math y-up to SVG coordinates y-down via H-y.
def path_d(paths,close=True):
    parts=[]
    for path in paths:
        if not path:continue
        parts.append('M '+ ' L '.join(f'{x:g} {H-y:g}' for x,y in path)+(' Z' if close else ''))
    return ' '.join(parts)
def svg(d,rule,fill=FILL,stroke='none',sw=0.25):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{P}" height="{P}" viewBox="0 0 {H} {H}"><rect width="{H}" height="{H}" fill="white"/><path d="{d}" fill="{fill}" fill-rule="{rule}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="butt" stroke-linejoin="round"/></svg>'
def doc(content):
    return '<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;padding:0;background:white}svg{display:block}</style></head><body>'+content+'</body></html>'
curve_d=f'M 2 {H-2} Q 7 {H-13} 12 {H-2} Z'
svgcases={}
for name,paths in cases.items():
    for rule in ['nonzero','evenodd']:
        d=path_d(paths,name!='open_triangle')
        svgcases[name+'_'+rule]=svg(d,rule)
for rule in ['nonzero','evenodd']:
    svgcases['curve_'+rule]=svg(curve_d,rule)
svgcases['open_stroke']=svg(path_d([triangle],False),'nonzero',fill=FILL,stroke=STROKE)
svgcases['closed_stroke']=svg(path_d([triangle]),'nonzero',fill=FILL,stroke=STROKE)
# Two separate elements use individual fill-rule; their paints do not cancel each other.
svgcases['separate_evenodd']=f'<svg xmlns="http://www.w3.org/2000/svg" width="{P}" height="{P}" viewBox="0 0 {H} {H}"><rect width="{H}" height="{H}" fill="white"/><path d="{path_d([outer])}" fill="{FILL}" fill-rule="evenodd"/><path d="{path_d([inner])}" fill="{FILL}" fill-rule="evenodd"/></svg>'
(EX/'demo.html').write_text(doc('<div style="display:flex;flex-wrap:wrap;gap:16px">'+''.join(f'<figure style="margin:0"><figcaption>{name}</figcaption>{im}</figure>' for name,im in svgcases.items())+'</div>'))
browser_audit={};captures={}
def rgb(c):return tuple(int(c[i:i+2],16) for i in (1,3,5))
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or None,args=['--disable-gpu','--no-zygote'])
    version=browser.version
    page=browser.new_page(viewport={'width':P,'height':P},device_scale_factor=1)
    user_agent=page.evaluate('navigator.userAgent')
    for name,im in svgcases.items():
        page.set_content(doc(im));page.locator('svg').wait_for()
        raw=page.screenshot();(EX/(name+'.png')).write_bytes(raw)
        cap=Image.open(BytesIO(raw)).convert('RGB');assert cap.size==(P,P);captures[name]=cap
        arr=np.asarray(cap)
        if name in ['open_stroke','closed_stroke']:continue
        if name=='separate_evenodd':
            m=mask([outer]);safe=(m['d']>1.5)&(masks['nested_same']['d']>1.5);inside=m['evenodd']
        else:
            shape,rule=name.rsplit('_',1)
            if shape=='curve':inside=curve_inside;safe=curve_safe
            else:
                m=masks[shape];inside=m[rule];safe=(m['d']>1.5)&~m['b']
        expected=np.where(inside[:,:,None],np.array(rgb(FILL)),np.array(rgb(WHITE)))
        bad=np.any(arr!=expected,axis=2)&safe
        count=int(safe.sum());mismatch=int(bad.sum())
        assert mismatch==0,(name,count,mismatch)
        browser_audit[name]=dict(safe=count,skipped=P*P-count,inside_safe=int((inside&safe).sum()),mismatch=mismatch)
    browser.close()
res=dict(scope='Exact piecewise-linear directed closed contours, +x ray in mathematical y-up, boundary reported separately (SVG fill includes geometric outline). Artificial original SVG, browser 1 CSS pixel per device pixel, 16 px per unit, 224x224, opaque fill and white background. Compare center classifications only beyond 1.5 physical pixels from all polygon edges; quadratic graph conservative distance lower bound with endpoint exclusions. No Apple hardware rendering test.',python=platform.python_version(),numpy=np.__version__,seed=SEED,coordinates=cases,queries=examples,audits=audit,crossings={name:{str(p):[[str(q[0]),*q[1:]] for q in crossings(paths,p)] for p in pts} for name,paths in [('same',[outer,inner]),('opposite',[outer,inner[::-1]])]},curve=dict(single_control_deviation=5.5,flattens=flatten),browser=dict(version=version,user_agent=user_agent,P=P,S=S,audits=browser_audit,total_checked=sum(v['safe'] for v in browser_audit.values()),total_skipped=sum(v['skipped'] for v in browser_audit.values()),total_mismatch=sum(v['mismatch'] for v in browser_audit.values()),captures=len(captures)))
(HERE/'results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:res[k] for k in ['audits','queries','curve','browser']},indent=2,ensure_ascii=False))

# Original mobile-friendly raster diagrams and captured SVG panels.
W=960;BG='#f8fafc';INK='#172b42';GRAY='#405771';BLUE='#104a95';ORANGE='#a93d08';GREEN='#08684e';PALE='#e7edf5';GRID='#9aafc4';PURPLE='#72398c'
FONT=next(p for p in [os.getenv('FILL_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if p and Path(p).is_file())
INDEX=int(os.getenv('FILL_FONT_INDEX','2'));CMAP=TTFont(FONT,fontNumber=INDEX).getBestCmap()
def lum(c):
    v=[q/255 for q in rgb(c)]
    return sum(w*(q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4) for q,w in zip(v,[.2126,.7152,.0722]))
def contrast(a,b):
    l,h=sorted([lum(a),lum(b)]);return (h+.05)/(l+.05)
meta=[]
class Sheet:
    def __init__(self,title,sub=None):
        self.im=Image.new('RGB',(W,3800),BG);self.d=ImageDraw.Draw(self.im);self.boxes=[];self.y=30
        self.txt(35,self.y,title,42);self.y+=72
        if sub:self.note(sub,GRAY)
    def txt(self,x,y,t,size=36,color=INK,anchor=None,back=BG,frame=None):
        t=str(t);assert size>=34 and all(ord(q) in CMAP or q.isspace() for q in t),(t,[q for q in t if ord(q) not in CMAP])
        font=ImageFont.truetype(FONT,size,index=INDEX);b=self.d.textbbox((x,y),t,font=font,anchor=anchor)
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=3800,(t,b)
        if frame:assert frame[0]+4<=b[0] and b[2]<=frame[2]-4 and frame[1]+4<=b[1] and b[3]<=frame[3]-4,(t,b,frame)
        for q in self.boxes:assert min(b[2],q[2])<=max(b[0],q[0]) or min(b[3],q[3])<=max(b[1],q[1]),(t,b,q)
        assert contrast(color,back)>=4.5,(color,back)
        before=self.im.crop(b).tobytes();self.d.text((x,y),t,fill=color,font=font,anchor=anchor);assert self.im.crop(b).tobytes()!=before,t
        self.boxes.append(b)
    def note(self,t,c=INK):
        self.txt(35,self.y,t,35,c);self.y+=56
    def line(self,xy,c=GRID,w=4):self.d.line(xy,fill=c,width=w)
    def arrow(self,a,b,c=BLUE,w=6,head=20):
        self.line([a,b],c,w);dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
        if l:
            ux=dx/l;uy=dy/l;self.d.polygon([b,(b[0]-head*ux+.5*head*uy,b[1]-head*uy-.5*head*ux),(b[0]-head*ux-.5*head*uy,b[1]-head*uy+.5*head*ux)],fill=c)
    def table(self,heads,rows,widths):
        for i,row in enumerate([heads]+rows):
            x=35;back=PALE if i%2 else BG
            if i%2:self.d.rectangle((35,self.y-3,925,self.y+52),fill=back)
            for t,ww in zip(row,widths):
                self.txt(x+8,self.y,t,34,BLUE if i==0 else INK,back=back,frame=(x,self.y-6,x+ww,self.y+55));x+=ww
            self.y+=64
    def captures(self,items):
        for i in range(0,len(items),2):
            for j,(label,name) in enumerate(items[i:i+2]):
                x=40+j*450;self.txt(x,self.y,label,35,INK)
                # Same size and identical photo scale in each panel, original capture saved.
                im=captures[name].resize((400,400),Image.Resampling.NEAREST)
                self.im.paste(im,(x,self.y+58))
            self.y+=475
    def plane(self,paths,ray=None,points=None,arrows=True,side=680,lim=(0,14,0,14),color=None):
        xlo,xhi,ylo,yhi=lim;X0=(W-side)//2;Y0=self.y+25
        f=lambda p:(X0+side*(p[0]-xlo)/(xhi-xlo),Y0+side*(yhi-p[1])/(yhi-ylo))
        self.d.rectangle((X0,Y0,X0+side,Y0+side),outline=GRID,width=2)
        for r,path in enumerate(paths):
            col=color or [BLUE,ORANGE,GREEN,PURPLE][r%4]
            for a,b in edges([path]):
                aa,bb=f(a),f(b)
                self.line([aa,bb],col,5)
                if arrows and a!=b:
                    mid=((aa[0]+bb[0])/2,(aa[1]+bb[1])/2)
                    d=(bb[0]-aa[0],bb[1]-aa[1]);l=math.hypot(*d)
                    self.arrow((mid[0]-20*d[0]/l,mid[1]-20*d[1]/l),(mid[0]+20*d[0]/l,mid[1]+20*d[1]/l),col,5,16)
        if ray is not None:
            a=f(ray);b=f((xhi,ray[1]));self.arrow(a,b,GREEN,5,17);self.d.ellipse((a[0]-8,a[1]-8,a[0]+8,a[1]+8),fill=GREEN)
            for xp,sign,*_ in crossings(paths,ray):
                p=f((float(xp),ray[1]));self.d.ellipse((p[0]-9,p[1]-9,p[0]+9,p[1]+9),fill=ORANGE if sign<0 else BLUE)
                self.txt(p[0],p[1]-55,('+' if sign==1 else '-')+'1',35,ORANGE if sign<0 else BLUE,'mt')
        if points:
            for p,label in points:
                x,y=f(p);self.d.ellipse((x-7,y-7,x+7,y+7),fill=GREEN);self.txt(x+12,y+12,label,34,GREEN)
        self.y=Y0+side+18
    def save(self,n,role,type_='原创路径计算及机制示意'):
        h=self.y+22;assert max(b[3] for b in self.boxes)<h<=3800
        p=f'assets/{n:02}.png';self.im.crop((0,0,W,h)).save(HERE/p)
        meta.append(dict(path=p,type=type_,role=role,width=W,height=h,minimum_font_px=34))
# 1 actual renderer
f=Sheet('同一条复合路径，孔可以消失或留下','实际 Chromium SVG 结果；内外轮廓同向')
f.captures([('nonzero','nested_same_nonzero'),('evenodd','nested_same_evenodd')])
f.note('坐标、颜色、路径完全相同，只改规则')
f.save(1,'真实SVG同向内外轮廓两种填充结果','自绘SVG实际Chromium截图衍生')
# 2 geometry and coordinates
f=Sheet('两条有方向的闭合轮廓','数学坐标：x 向右、y 向上')
f.plane([outer,inner],points=[((0,7),'R'),((2,7),'Q'),((7,7),'P')],lim=(-1,15,-1,15))
f.note('蓝：外框 (1,1) 至 (13,13)')
f.note('橙：内框 (4,4) 至 (10,10)')
f.note('两条路径沿相同方向绕圈')
f.save(2,'精确嵌套轮廓方向和点的位置')
# 3 ray and signs
f=Sheet('从中心向右，射线穿过两条向上边','查询点 P=(7,7)；本图仍为数学 y-up')
f.plane([outer,inner],ray=(7,7))
f.note('交点 x=10 与 x=13，方向均向上')
f.note('总次数 2；带符号和 +2')
f.save(3,'中心射线两次正向交叉的精确计算')
# 4 sample table including shell 3 crossings
f=Sheet('换一个出发点，次数也不同','同向的两条轮廓，统一向右射线')
r=[]
for p in pts:
    q=classify([outer,inner],p);r.append([str(p).replace(' ',''),str(q['count']),str(q['w']),'内' if q['evenodd'] else '外','内' if q['nonzero'] else '外'])
f.table(['查询点','次数','带符号和','偶奇','非零'],r,[190,145,225,165,165])
f.note('外部点、环带点、中心点')
f.note('次数为奇数时内；带符号和非零时内')
f.save(4,'三个典型位置的实际判定表')
# 5 reverse orientation
f=Sheet('把内框反向，中心两次交叉相抵','外框保持方向，内框按相反顺序')
f.plane([outer,inner[::-1]],ray=(7,7))
f.note('内框 -1，外框 +1，和为 0')
f.captures([('nonzero','nested_opposite_nonzero'),('evenodd','nested_opposite_evenodd')])
f.save(5,'反向内框交叉符号与真实浏览器孔','原创路径计算和实际Chromium截图衍生')
# 6 triple nested
f=Sheet('多嵌一层，偶奇规则再翻一次','外、中、内三个轮廓方向相同')
f.captures([('非零规则','nested_three_nonzero'),('偶奇规则','nested_three_evenodd')])
f.note('从外向内，带符号和 0、1、2、3')
f.note('偶奇：外、内、外、内')
f.save(6,'三层同向嵌套孔与岛的真实填充','自绘SVG实际Chromium截图衍生')
# 7 star exact ray
f=Sheet('一条五角星路径可以绕中心两次','按顶部、右下、左上、右上、左下顺序')
f.plane([star],ray=(7,7),color=BLUE)
f.note('中心射线实际穿两次向下的边')
f.note('总次数 2；带符号和 -2')
f.save(7,'自交五角星的中心射线与绕数')
# 8 actual star
f=Sheet('自交星形的中央五边形算不算里面？','同一路径，实际 Chromium SVG 输出')
f.captures([('nonzero','star_nonzero'),('evenodd','star_evenodd')])
f.note('星形的五个尖角保留；中心不同')
f.save(8,'自交五角星真实两填充方式','自绘SVG实际Chromium截图衍生')
# 9 slanted edge
f=Sheet('不用除法，怎样判断交点在右边？','边 A=(8,2)，B=(10,10)，P=(5,6)')
L=150;T=f.y+20;sc=53;pos=lambda p:(L+sc*p[0],T+sc*(12-p[1]))
f.arrow(pos((8,2)),pos((10,10)),BLUE,7,25)
f.arrow(pos((5,6)),pos((13,6)),GREEN,5,18)
for p0,label in [((8,2),'A'),((10,10),'B'),((5,6),'P'),((9,6),'交点')]:
    ux,uy=pos(p0);f.d.ellipse((ux-7,uy-7,ux+7,uy+7),fill=ORANGE if label=='交点' else BLUE)
    f.txt(ux+12,uy-45,label,35,INK)
f.y=T+12*sc+8
f.note('只计算向上斜边 A 到 B')
f.note('射线交点 x=9，大于 P 的 x=5')
f.note('叉积 = 2×4 - 8×(-3) = 32 > 0')
f.note('向上边满足跨越、叉积正，贡献 +1')
f.save(9,'斜边交点与叉积免除法判断')
# 10 local vertex cases, unclosed neighboring segments (diagram only)
f=Sheet('命中顶点，只算符合半开条件的边','射线水平；两个相邻线段共享一个端点')
def vertex_case(f,label,pts_local,text):
    f.note(label)
    x0,y0=150,f.y+26;scale=100
    pos=lambda p:(x0+p[0]*scale,y0+(3-p[1])*70)
    vx,vy=pos(pts_local[1])
    f.arrow((vx-235,vy),(vx+240,vy),GREEN,5,16)
    f.arrow(pos(pts_local[0]),pos(pts_local[1]),BLUE,6,17)
    f.arrow(pos(pts_local[1]),pos(pts_local[2]),ORANGE,6,17)
    f.d.ellipse((vx-7,vy-7,vx+7,vy+7),fill=INK)
    f.y=y0+222;f.note(text)
vertex_case(f,'真正经过顶点（向上）',[(1,0),(3,1.5),(5,3)],'下面边排除、上面边计 +1')
vertex_case(f,'局部最低点（两边都向上延伸）',[(1,3),(3,1),(5,3)],'两条边分别 -1、+1，互相抵消')
vertex_case(f,'局部最高点（两边都向下延伸）',[(1,0),(3,2),(5,0)],'两条边均排除，不翻转状态')
f.save(10,'半开纵坐标区间在普通顶点和极值处的行为')
# 11 edge and boundary
f=Sheet('边上的点，单独报告为边界','外框水平边 y=1，竖直边 x=13')
f.plane([outer],points=[((7,1),'A'),((13,7),'B'),((7,7),'C')],arrows=False,side=590)
f.table(['点','精确状态'],[['A (7,1)','边界（水平段上）'],['B (13,7)','边界（竖直段上）'],['C (7,7)','内部，绕数 +1']],[380,510])
f.note('教学分类单独报告边界，不作像素规则')
f.save(11,'横边与竖边上的点精确边界分类')
# 12 overlap
f=Sheet('两个部分重叠的轮廓也会出现差异','相交区域带符号和为 2')
f.captures([('非零','overlap_nonzero'),('偶奇','overlap_evenodd')])
f.note('重叠不是轮廓包含，仍可触发规则差异')
f.save(12,'交叠路径真实填充而非简单包含','自绘SVG实际Chromium截图衍生')
# 13 identical contours
f=Sheet('完全相同的轮廓画两遍，并非涂两次','一个 path 元素，两个重合子路径')
f.captures([('同向 / 非零','duplicate_same_nonzero'),('同向 / 偶奇','duplicate_same_evenodd'),('反向 / 非零','duplicate_reverse_nonzero'),('反向 / 偶奇','duplicate_reverse_evenodd')])
f.note('重合边界处仍需遵循渲染器边界策略')
f.save(13,'完全重合两个同反向子路径的实际浏览器结果','自绘SVG实际Chromium截图衍生')
# 14 implicit closure/stroke
f=Sheet('填充视作闭合，描边却不会自动补边','左：没有 Z；右：同样几何顶点加 Z')
f.captures([('开子路径：填充+描边','open_stroke'),('闭子路径：填充+描边','closed_stroke')])
f.note('蓝色内部一致，橙色最后一边不同')
f.save(14,'实际SVG开闭子路径的fill与stroke差别','自绘SVG实际Chromium截图衍生')
# 15 y-up/down
f=Sheet('换成屏幕 y 向下，绕数符号会整体翻转','同一中心点，两条同向矩形轮廓')
for label,flip in [('数学 y-up：y 正向朝上',False),('SVG y-down：y 正向朝下',True)]:
    f.note(label)
    side=320;L=320;T=f.y;pos=lambda p:(L+side*p[0]/14,T+side*(14-p[1])/14)
    for i,path in enumerate([outer,inner]):
        col=[BLUE,ORANGE][i]
        for a,b in edges([path]):f.line([pos(a),pos(b)],col,5)
        a=path[1];b=path[2];aa,bb=pos(a),pos(b)
        mid=((aa[0]+bb[0])/2,(aa[1]+bb[1])/2);f.arrow((mid[0],mid[1]+20),(mid[0],mid[1]-20),col,5,14)
    a=pos((7,7));f.arrow(a,pos((14,7)),GREEN,4,14)
    yy=T+side/2
    f.arrow((220,yy-45 if flip else yy+45),(220,yy+45 if flip else yy-45),GRAY,5,17)
    f.txt(185,yy,'+y',36,GRAY,'rm')
    f.txt(670,yy-60,'-2' if flip else '+2',42,INK,'mt')
    f.y=T+side+12
f.table(['坐标约定','绕数','偶奇状态','非零状态'],[['y-up','+2','外','内'],['y-down','-2','外','内']],[310,160,210,210])
f.note('对同一方向约定的整体反射，两规则不变')
f.save(15,'镜像坐标约定整体符号反转但填充保持')
# 16 scanline spans
f=Sheet('扫一整行，可以一次确定多个区间','y=7；同向外框、内框的精确交点')
X0=44;Y0=f.y+55;factor=62
f.line([(X0,Y0),(X0+14*factor,Y0)],GRAY,4)
for q in [1,4,10,13]:
    u=X0+q*factor;f.line([(u,Y0-25),(u,Y0+35)],ORANGE,4);f.txt(u,Y0-60,str(q),34,INK,'mt')
f.y=Y0+65
f.table(['横向区间','绕数','偶奇','非零'],[[s,str(classify([outer,inner],(x,7))['w']),'内' if classify([outer,inner],(x,7))['evenodd'] else '外','内' if classify([outer,inner],(x,7))['nonzero'] else '外'] for s,x in [('x<1',0),('1<x<4',2),('4<x<10',7),('10<x<13',11),('x>13',14)]],[280,190,210,210])
f.note('区间端点为边界，表只说开区间')
f.save(16,'排序扫描线交点及各开区间累积状态')
# 17 quadratic flatten
f=Sheet('曲线摊成折线，精度取决于容差','二次曲线 P0=(2,2)，P1=(7,13)，P2=(12,2)')
f.note('蓝：曲线；橙：两段近似折线')
side=680;L=(W-side)//2;T=f.y+30;pos=lambda p:(L+side*p[0]/14,T+side*(14-p[1])/14)
f.line([pos((2+10*t,2+22*t*(1-t))) for t in np.linspace(0,1,300)],BLUE,7)
q=[quad(Fraction(i,2)) for i in range(3)];f.line([pos(p) for p in q],ORANGE,5)
f.line([pos((2,2)),pos((12,2))],GRID,4)
for p in q:
    x0,y0=pos(p);f.d.ellipse((x0-7,y0-7,x0+7,y0+7),fill=ORANGE)
f.y=T+side+10
f.table(['等分段数','本曲线的最大偏离界'],[[str(v['segments']),f'{v["bound"]:.6f} 单位'] for v in flatten],[260,630])
f.save(17,'实际二次Bezier与折线近似的几何偏离界')
# 18 quadratic model accuracy and true svg
f=Sheet('折线越细，像素中心判定越接近曲线','实际 SVG 曲线加人工折线精确判定对照')
f.captures([('真实 SVG 非零','curve_nonzero'),('真实 SVG 偶奇','curve_evenodd')])
f.table(['近似段数','不同中心数','比较中心数'],[[str(q['segments']),str(q['mismatches']),str(q['checked'])] for q in flatten],[230,330,330])
f.note('排除落在任一精确边界的中心')
f.save(18,'实际曲线填充与不同细分折线模型误差','原创数值计算和实际Chromium截图衍生')
# 19 independent compares
f=Sheet('实际渲染与几何判定，远边界逐点核对','224×224像素，每逻辑单位16像素')
r=[]
for key in ['nested_same_nonzero','nested_same_evenodd','star_nonzero','star_evenodd','curve_nonzero','separate_evenodd']:
    q=browser_audit[key];r.append([{'nested_same_nonzero':'同向框非零','nested_same_evenodd':'同向框偶奇','star_nonzero':'星形非零','star_evenodd':'星形偶奇','curve_nonzero':'曲线非零','separate_evenodd':'独立元素'}[key],str(q['safe']),str(q['mismatch'])])
f.table(['实际样例','参与比较','不一致'],r,[370,300,220])
f.note(f'全部 {len(browser_audit)} 个校验场景')
f.note(f'远边界中心共 {res["browser"]["total_checked"]:,}；不一致 {res["browser"]["total_mismatch"]}')
f.note('近边界抗锯齿像素另行排除')
f.save(19,'真实Chromium远离边界中心核对结果')
# 20 separate paths vs compound
f=Sheet('两个独立元素，不会跨元素相互抵消','均设置 evenodd，同色不透明绘制')
f.captures([('一个复合 path','nested_same_evenodd'),('两个独立 path','separate_evenodd')])
f.note('规则针对各自路径的全部子路径')
f.note('两元素叠画是另一个绘制问题')
f.save(20,'同一复合路径与两个独立元素极易混淆的实际对比','自绘SVG实际Chromium截图衍生')
assert len(meta)==20
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
for q in meta:
    with Image.open(HERE/q['path']) as im:assert im.size==(q['width'],q['height'])
