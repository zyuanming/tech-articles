"""Original computational teaching experiment; no camera or microscopy measurements."""
from pathlib import Path
import json, math, os, platform
import numpy as np
import scipy
from scipy.ndimage import gaussian_filter, gaussian_laplace, maximum_filter
from PIL import Image, ImageDraw, ImageFont, ImageColor
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
SEED=20270102
rng=np.random.default_rng(SEED)
def center_response(s,sigma,A=1):
    return 2*A*s*s*sigma*sigma/(s*s+sigma*sigma)**2
def raw_center(s,sigma,A=1):
    return center_response(s,sigma,A)/sigma**2
def gauss(x,y,cx,cy,s,A=1):
    return A*np.exp(-((x-cx)**2+(y-cy)**2)/(2*s*s))
def log_response(im,sigma,truncate=6,mode='constant'):
    return -sigma*sigma*gaussian_laplace(im,sigma,mode=mode,cval=0,truncate=truncate)
def analytic_spatial(s,sigma,r,A=1):
    v=s*s+sigma*sigma
    return A*s*s*sigma*sigma/v**2*(2-r*r/v)*np.exp(-r*r/(2*v))
def dog(s,sigma,k,A=1):
    return A*s*s*(1/(s*s+sigma*sigma)-1/(s*s+(k*sigma)**2))
# Main scene: bright Gaussian marks; no true finite outline.
H,WIM=208,232
yy,xx=np.mgrid[:H,:WIM]; specs=[(35,35,2),(110,40,4),(48,142,8),(166,145,13)]
im=sum(gauss(xx,yy,cx,cy,s) for cx,cy,s in specs)
sigmas=2.**(np.arange(17)/4) # 1..16, 4 levels per octave
volume=np.stack([log_response(im,s) for s in sigmas])
fixed=log_response(im,5)
TH=.30
def peak_coords(a,threshold,ndim):
    # strictly greater than every neighbor; no border/scale endpoint classification
    mask=np.ones(a.shape,bool)
    for ax in range(ndim):
        sl=[slice(None)]*ndim;sl[ax]=0;mask[tuple(sl)]=False
        sl[ax]=-1;mask[tuple(sl)]=False
    footprint=np.ones((3,)*ndim,bool);footprint[(1,)*ndim]=False
    return np.argwhere(mask & (a>threshold) & (a>maximum_filter(a,footprint=footprint,mode='constant',cval=np.inf)))
pk=peak_coords(volume,TH,3)
fixedpk=peak_coords(fixed,TH,2)
def records(p,v,scales=None):
    if scales is None:return [dict(x=int(x),y=int(y),r=float(v[y,x]),sigma=5.) for y,x in p]
    return [dict(x=int(x),y=int(y),sigma=float(scales[j]),r=float(v[j,y,x])) for j,y,x in p]
mainpeaks=records(pk,volume,sigmas);fixpeaks=records(fixedpk,fixed)
assert len(mainpeaks)==4 and len(fixpeaks)==2
for cx,cy,s in specs:
    assert any(abs(p['x']-cx)<=1 and abs(p['y']-cy)<=1 and 1/2**(.125)<=p['sigma']/s<=2**(.125) for p in mainpeaks)
mainrows=[dict(x=cx,y=cy,s=s,fixed=float(fixed[cy,cx]),best_sigma=float(sigmas[np.argmax(volume[:,cy,cx])]),best_response=float(volume[:,cy,cx].max())) for cx,cy,s in specs]
# Independent analytical sampled center, direct 1-D separable sums and SciPy.
def weights(sigma,truncate):
    radius=int(truncate*sigma+.5)
    z=np.arange(-radius,radius+1,dtype=float)
    h=np.exp(-z*z/(2*sigma*sigma));h/=h.sum()
    h2=h*(z*z/sigma**4-1/sigma**2)
    return z,h,h2
def direct_gaussian_center(s,sigma,trunc):
    z,h,h2=weights(sigma,trunc)
    row=np.exp(-z*z/(2*s*s))
    return -2*sigma*sigma*np.dot(h2,row)*np.dot(h,row)
rows=[];max_direct=0
for s in [1,2,4,8,16]:
    for sigma in [.5,.75,1,1.5,2,3,4,6,8,12,16,24]:
        z,h,h2=weights(sigma,6)
        n=int(max(6*sigma+3,6*s+3));y,x=np.mgrid[-n:n+1,-n:n+1]
        a=gauss(x,y,0,0,s)
        measured=float(log_response(a,sigma)[n,n])
        exact=float(center_response(s,sigma));ind=float(direct_gaussian_center(s,sigma,6))
        max_direct=max(max_direct,abs(measured-ind))
        assert abs(measured-ind)<2e-12
        rows.append(dict(s=s,sigma=sigma,continuous=exact,sampled=measured,abs_error=abs(measured-exact)))
# Independent direct 2D convolution of random arrays at interior points.
err=0; tests=0
for _ in range(160):
    sigma=float(rng.uniform(.7,3.5));z,h,h2=weights(sigma,4);r=len(z)//2
    a=rng.normal(size=(2*r+9,2*r+9));filtered=log_response(a,sigma,4)
    kernel=-sigma*sigma*(np.outer(h2,h)+np.outer(h,h2))
    for y,x in [(r+2,r+3),(r+4,r+4)]:
        d=float(np.sum(kernel*a[y-r:y+r+1,x-r:x+r+1]));err=max(err,abs(d-filtered[y,x]));tests+=1
assert err<2e-12
# DC leakage from sampled, truncated uncorrected derivative.
dcs=[]
for sigma in [.4,.5,.75,1,2,4,8]:
    z,h,h2=weights(sigma,4)
    vals=[]
    for trunc in [4,6]:
        z,h,h2=weights(sigma,trunc)
        val=-2*sigma*sigma*h2.sum()
        a=np.ones((2*len(z)+3,)*2)
        m=a.shape[0]//2;sc=float(log_response(a,sigma,trunc)[m,m])
        assert abs(val-sc)<2e-12
        vals.append(float(val))
    dcs.append(dict(sigma=sigma,trunc4=vals[0],trunc6=vals[1]))
# DoG analytic scale ratio and numerical center gradient check.
dogrows=[]
for k in [1.1,2**.25,math.sqrt(2),2,3]:
    s=8.;low=s/math.sqrt(k);v=dog(s,low,k)/math.log(k)
    assert abs(v-(k-1)/(k+1)/math.log(k))<1e-14
    dogrows.append(dict(k=k,lower=low,mid=low*math.sqrt(k),peak=float(v),relative_error=float(v/.5-1)))
graderr=0
for _ in range(300):
    s=float(2**rng.uniform(-1,5));sigma=float(2**rng.uniform(-2,5));h=1e-5
    d=dog(s,sigma*math.exp(-h/2),math.exp(h))/h
    graderr=max(graderr,abs(d-center_response(s,sigma)))
assert graderr<1e-9
# Dark and bright sanity, separate fields (no interference).
z=np.arange(-80,81);ay,ax=np.meshgrid(z,z,indexing='ij')
spot=gauss(ax,ay,0,0,8)
dark=1-spot
positive=log_response(spot,8,mode='reflect');negative=log_response(dark,8,mode='reflect')
# Constant kernel residual: when background is one, sum equals DC leakage.
dc8=log_response(np.ones_like(spot),8,mode='reflect')
assert np.max(abs(positive+negative-dc8))<1e-12
# Disk sampled response and continuous R/sqrt(2).
disk=(ax*ax+ay*ay<=8**2).astype(float)
disk_scales=np.geomspace(2,12,61)
diskvals=np.array([log_response(disk,s)[80,80] for s in disk_scales])
diskbest=float(disk_scales[diskvals.argmax()])
# Interactions: two equal Gaussian peaks with variable separation.
pgrid=np.arange(0,145);py,px=np.meshgrid(pgrid,pgrid,indexing='ij');pairsc=2**(np.arange(1,17)/4)
pairs=[]
for d in [6,12,18,30]:
    a=gauss(px,py,72-d/2,72,5)+gauss(px,py,72+d/2,72,5)
    v=np.stack([log_response(a,s) for s in pairsc]);p=records(peak_coords(v,.25,3),v,pairsc)
    pairs.append((d,a,v,p))
# Edge/boundary: off-frame bright spot, sample image; extension changes fitted center response.
boundary=gauss(xx,yy,2,35,8)
boundrows=[]
for sig in [2,4,8,12]:
    boundrows.append(dict(sigma=sig,constant=float(log_response(boundary,sig,mode='constant')[35,2]),reflect=float(log_response(boundary,sig,mode='reflect')[35,2]),full=float(center_response(8,sig))))
# Noise experiment. Results are seed-specific.
noise=rng.normal(0,.12,im.shape);noisy=im+noise
nv=np.stack([log_response(noisy,s) for s in sigmas])
noiserows=[]
for threshold in [.10,.20,.30,.40]:
    p=records(peak_coords(nv,threshold,3),nv,sigmas)
    matched=sum(any(math.hypot(q['x']-cx,q['y']-cy)<=2 and abs(math.log2(q['sigma']/s))<=.4 for q in p) for cx,cy,s in specs)
    nonmatch=sum(not any(math.hypot(q['x']-cx,q['y']-cy)<=2 and abs(math.log2(q['sigma']/s))<=.4 for cx,cy,s in specs) for q in p)
    noiserows.append(dict(threshold=threshold,total=len(p),matched_marks=matched,unmatched_candidates=nonmatch))
# Scale-grid mismatch and rescale isolated spot.
gridrows=[]
for s in [2,2**1.125,3,4.7,7,10,13]:
    j=int(np.argmax(center_response(s,sigmas)))
    gridrows.append(dict(s=s,grid=float(sigmas[j]),rel_scale=float(sigmas[j]/s-1),peak=float(center_response(s,sigmas[j]))))
results=dict(scope="Synthetic float64 pixel arrays; no camera, microscopy, physical measurement, or SIFT implementation.",python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,seed=SEED,shape=[H,WIM],truncate=6,threshold=TH,scales=sigmas.tolist(),mainrows=mainrows,mainpeaks=mainpeaks,fixedpeaks=fixpeaks,analytic_sampled=rows,independent_center_max=max_direct,random_direct_queries=tests,random_direct_max=err,dc_rows=dcs,dog=dogrows,dog_derivative_300_max=graderr,dark_bright=dict(positive=float(positive[80,80]),negative=float(negative[80,80]),dc=float(dc8[80,80])),disk=dict(radius=8,analytic_sigma=8/math.sqrt(2),sampled_best=diskbest,sampled_peak=float(diskvals.max()),scales=disk_scales.tolist(),values=diskvals.tolist()),pair=[dict(distance=d,peaks=p) for d,a,v,p in pairs],boundary=boundrows,noise=noiserows,grid=gridrows)
(HERE/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:results[k] for k in ('mainrows','mainpeaks','fixedpeaks','dc_rows','disk','pair','boundary','noise','grid','random_direct_max') if k!='disk'},ensure_ascii=False,indent=2))

# Original mobile-readable technical figures.
W=960;BG='#f8fafc';INK='#172b42';GRAY='#405771';BLUE='#104a95';ORANGE='#a93d08';GREEN='#08684e';PALE='#e7edf5';GRID='#9aafc4';PURPLE='#72398c'
FONT=next(p for p in [os.getenv('BLOB_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if p and Path(p).is_file())
INDEX=int(os.getenv('BLOB_FONT_INDEX','2'));CMAP=TTFont(FONT,fontNumber=INDEX).getBestCmap()
def rgb(c):return ImageColor.getrgb(c)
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
    def save(self,n,role):
        h=self.y+22;assert max(b[3] for b in self.boxes)<h<=3800
        p=f'assets/{n:02}.png';self.im.crop((0,0,W,h)).save(HERE/p)
        meta.append(dict(path=p,type='原创数学模型与真实数值实验',role=role,width=W,height=h,minimum_font_px=34))
    def plot(self,curves,limits,xt,yt,xlabel,ylabel,guide=None,legend=True):
        # curves: list of (x,y,color,label); shared numeric axes.
        xmin,xmax,ymin,ymax=limits;X0=135;X1=890;Y0=self.y+65;Y1=Y0+400
        tr=lambda x,y:(X0+(x-xmin)/(xmax-xmin)*(X1-X0),Y1-(y-ymin)/(ymax-ymin)*(Y1-Y0))
        self.txt(X0,self.y,ylabel,34,GRAY)
        for y,t in yt:
            x0,y0=tr(xmin,y);self.line([(X0,y0),(X1,y0)],GRID,2);self.txt(X0-20,y0,t,34,GRAY,'rm')
        for x,t in xt:
            x0,y0=tr(x,ymin);self.line([(x0,Y1),(x0,Y1+9)],INK,3);self.txt(x0,Y1+16,t,34,GRAY,'mt')
        self.line([(X0,Y0),(X0,Y1),(X1,Y1)],INK,3)
        if guide:
            for x,y in guide:
                p=tr(x,y);self.d.ellipse((p[0]-7,p[1]-7,p[0]+7,p[1]+7),fill=ORANGE)
        for x,y,c,l in curves:
            coords=[tr(float(a),float(b)) for a,b in zip(x,y)]
            assert all(X0-1<=a<=X1+1 and Y0-1<=b<=Y1+1 for a,b in coords),(l,min(b for a,b in coords),max(b for a,b in coords),Y0,Y1)
            self.line(coords,c,5)
        self.txt(X1,Y1+70,xlabel,34,GRAY,'rt');self.y=Y1+126
        if legend:
            for j,(_,_,c,l) in enumerate(curves):
                x=35+(j%2)*450;y=self.y+(j//2)*55
                self.line([(x,y+22),(x+48,y+22)],c,7);self.txt(x+62,y,l,34,INK)
            self.y+=((len(curves)+1)//2)*55
    def scene(self,a,peaks,label,x,y,ww=420,low=0,high=1,truth=False,ring=True):
        self.txt(x,y,label,34,INK);y+=56
        bh,bw=a.shape;hh=round(ww*bh/bw)
        arr=np.uint8(np.clip((a-low)/(high-low)*255,0,255));pic=Image.fromarray(arr,'L').convert('RGB').resize((ww,hh),Image.Resampling.NEAREST)
        dr=ImageDraw.Draw(pic);r=ww/bw
        if truth:
            for cx,cy,s in specs:
                u=(cx+.5)*r;v=(cy+.5)*r
                dr.line([(u-10,v),(u+10,v)],fill='#fbd34c',width=3);dr.line([(u,v-10),(u,v+10)],fill='#fbd34c',width=3)
        for q in peaks:
            cx=(q['x']+.5)*r;cy=(q['y']+.5)*r;rad=max(5,math.sqrt(2)*q['sigma']*r)
            if ring:dr.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),outline='#5eead4',width=4)
            else:dr.line([(cx-7,cy),(cx+7,cy)],fill='#5eead4',width=4);dr.line([(cx,cy-7),(cx,cy+7)],fill='#5eead4',width=4)
        self.im.paste(pic,(x,y))
        return y+hh+22
    def pair_scenes(self,a,b,pa,pb,la,lb,low=0,high=1,truth=False,ring=True):
        self.y=max(self.scene(a,pa,la,35,self.y,420,low,high,truth,ring),self.scene(b,pb,lb,505,self.y,420,low,high,truth,ring))

# 01: first effect
f=Sheet('同一张人造亮斑图，为什么漏掉两个？','灰度相同；青圈是实际程序检出的标记')
f.pair_scenes(im,im,fixpeaks,mainpeaks,'固定尺度 σ=5','跨空间和尺度搜索')
f.note('同一阈值 0.30；固定只找出两个')
f.note('多尺度找到四个；圈半径为 √2σ')
f.save(1,'同一输入固定尺度漏检与空间尺度局部极大值实际输出')
# 02: profile of same scene features, no geometric boundary
f=Sheet('高斯亮斑没有一条突然结束的边','四个亮斑中心幅度都为1，宽度不同')
x=np.linspace(-30,30,501);colors=[BLUE,ORANGE,GREEN,PURPLE]
f.plot([(x,np.exp(-x*x/(2*s*s)),c,f's={s} px') for (_,_,s),c in zip(specs,colors)],(-30,30,0,1.02),[(-30,'-30'),(-15,'-15'),(0,'0'),(15,'15'),(30,'30')],[(0,'0'),(.5,'0.5'),(1,'1')],'距中心（像素）','亮度')
f.note('距中心 s 处，亮度为峰值的约 60.7%')
f.save(2,'高斯斑标准差定义与不同大小的真实模型剖面')
# 03: blur spreading with amplitude drop, same mass
f=Sheet('模糊把同一团亮度铺到更大的范围','独立亮斑 s=4，A=1；高斯核总和归一')
x=np.linspace(-22,22,401)
f.plot([(x,16/(16+sig**2)*np.exp(-x*x/(2*(16+sig**2))),c,l) for sig,c,l in [(0,BLUE,'原斑'),(3,ORANGE,'σ=3'),(4,GREEN,'σ=4'),(8,PURPLE,'σ=8')]],(-22,22,0,1.02),[(-20,'-20'),(-10,'-10'),(0,'0'),(10,'10'),(20,'20')],[(0,'0'),(.5,'0.5'),(1,'1')],'距中心（像素）','亮度')
f.note('模糊后方差为 s²+σ²，峰值随之下降')
f.save(3,'卷积前后同一亮斑宽度与幅度的定量变化')
#04: LoG kernel sign cross-section, normalized kernel integral not same center response
f=Sheet('拉普拉斯看曲率；负号让亮斑为正','σ=4 的归一化负 LoG 核，中央截面')
x=np.linspace(-17,17,401);sigma=4
K=(2-x*x/sigma**2)*np.exp(-x*x/(2*sigma**2))/(2*math.pi*sigma**2)
f.plot([(x,K,BLUE,'-σ²∇²G')],(-17,17,-.004,.021),[(-16,'-16'),(-8,'-8'),(0,'0'),(8,'8'),(16,'16')],[(-.004,'-.004'),(0,'0'),(.01,'.01'),(.02,'.02')],'距核中心（像素）','卷积核数值',legend=False)
f.note('中心为正，外圈为负；零点在 √2σ')
f.note('完整二维连续核积分为 0')
f.save(4,'负归一化LoG核的中心外环极性和零交叉')
#05: response spatial sign and inflection, derivative of blurred spot.
f=Sheet('响应图不是原来的亮斑图','s=4，选 σ=2、4、8；原亮斑 A=1')
x=np.linspace(-25,25,501)
f.plot([(x,analytic_spatial(4,s,x),c,f'σ={s}') for s,c in [(2,BLUE),(4,ORANGE),(8,GREEN)]],(-25,25,-.08,.52),[(-24,'-24'),(-12,'-12'),(0,'0'),(12,'12'),(24,'24')],[(-.05,'-.05'),(0,'0'),(.25,'.25'),(.5,'.5')],'距斑中心（像素）','归一化负LoG')
f.note('位置相同，中心峰强度和负环宽度不同')
f.save(5,'单斑经过不同尺度归一化LoG的实际连续剖面')
#06: raw laplacian center, unequal amplitudes
f=Sheet('不归一化：更小的尺度总占便宜','四个同峰值独立斑，比较中心负拉普拉斯')
ss=np.linspace(.05,18,401)
f.plot([(ss,raw_center(s,ss),c,f's={s}') for (_,_,s),c in zip(specs,colors)],(0,18,0,.51),[(0,'0'),(6,'6'),(12,'12'),(18,'18')],[(0,'0'),(.25,'.25'),(.5,'.5')],'滤波尺度 σ（像素）','未归一化响应')
f.note('连续模型中 σ 越小，响应越大')
f.save(6,'未归一化尺度偏好和大小亮斑原始曲率差异')
#07: normalized scale peak collapse
f=Sheet('乘上 σ² 后，峰分别移动到自己的宽度','同峰值 A=1；最大响应都是 0.5')
ss=np.linspace(.05,20,601)
f.plot([(ss,center_response(s,ss),c,f's={s}') for (_,_,s),c in zip(specs,colors)],(0,20,0,.52),[(0,'0'),(5,'5'),(10,'10'),(15,'15'),(20,'20')],[(0,'0'),(.25,'.25'),(.5,'.5')],'滤波尺度 σ（像素）','归一化响应')
f.note('中心最佳尺度 σ=s；不是同一个 σ')
f.save(7,'四种大小同峰值斑归一化后各自峰值位置')
#08: hand response values and equation table
f=Sheet('手算一个宽度 s=4 的亮斑','幅度 A=1，分别用三个滤波尺度')
f.table(['σ','s²+σ²','分子 2s²σ²','响应'],[[str(q),str(16+q*q),str(32*q*q),f'{center_response(4,q):.3f}'] for q in [2,4,8]],[115,225,315,235])
f.note('分母是 (s²+σ²)²，不是简单的方差')
f.note('σ=4 时 512/1024=0.5')
f.save(8,'归一化公式逐数代入及中心峰值手算')
#09 grid and actual estimates
f=Sheet('尺度搜索采用等比阶梯','合成图的实际响应；每倍频程四步')
f.table(['斑宽 s','固定 σ=5','选中 σ','峰响应'],[[str(q['s']),f"{q['fixed']:.3f}",f"{q['best_sigma']:.2f}",f"{q['best_response']:.3f}"] for q in mainrows],[170,230,230,260])
f.note('13 不在网格上，程序选中约 13.45')
f.note('两张图都用同一个 0.30 阈值')
f.save(9,'主场景实际固定响应与离散尺度估计表')
#10 real maps same shared color ramp in grayscale, clipped negative explicit.
f=Sheet('每个尺度都有一张自己的响应图','只显示正响应；0 黑，0.5 白（同一色阶）')
for a,b in [(4,8),(12,15)]:
 f.pair_scenes(volume[a],volume[b],[],[],f'σ={sigmas[a]:.2f}',f'σ={sigmas[b]:.2f}',0,.5)
f.note('四幅图是同一张输入的实际滤波结果')
f.save(10,'不同尺度的实际二维响应图及中心峰强弱变化')
#11 3x3 neighborhood around s=4 actual values across 3 scales; 3 slices stacked.
f=Sheet('一个尺度候选要胜过 26 个邻居','斑中心 (110,40)；三个相邻尺度层')
for j in [7,8,9]:
 f.note(f'σ={sigmas[j]:.3f}，空间 3×3 邻域',BLUE)
 arr=volume[j,39:42,109:112]
 f.table(['y/x','109','110','111'],[[str(39+i)]+[f'{a:.4f}' for a in row] for i,row in enumerate(arr)],[160,240,240,250])
f.note('中层中央 0.5000，严格大于所有邻点')
f.save(11,'局部空间尺度极大值的真实27点数值邻域')
#12 signed bright and dark
f=Sheet('亮斑和暗斑：极值符号相反','人工灰度输入；同样 s=8，σ=8')
f.pair_scenes(spot,dark,[],[],'亮斑 g','暗斑 1-g')
x=np.arange(-30,31)
f.plot([(x,positive[80,50:111],BLUE,'亮斑响应'),(x,negative[80,50:111],ORANGE,'暗斑响应')],(-30,30,-.52,.52),[(-30,'-30'),(-15,'-15'),(0,'0'),(15,'15'),(30,'30')],[(-.5,'-.5'),(0,'0'),(.5,'.5')],'距中心（像素）','归一化负LoG')
f.save(12,'明暗反极性真实离散滤波响应')
#13 DoG difference of smoothed profiles and relation
f=Sheet('DoG：两张相邻尺度的平滑图相减','s=8；较小 σ=8/√2，较大 σ=8√2')
# k is 2, assigned geometric midpoint 8
x=np.linspace(-35,35,501);s=8.;a=s/math.sqrt(2);b=s*math.sqrt(2)
p1=s*s/(s*s+a*a)*np.exp(-x*x/(2*(s*s+a*a)))
p2=s*s/(s*s+b*b)*np.exp(-x*x/(2*(s*s+b*b)))
f.plot([(x,p1,BLUE,'较小尺度 L1'),(x,p2,ORANGE,'较大尺度 L2'),(x,(p1-p2)/math.log(2),GREEN,'(L1-L2)/ln2')],(-35,35,-.1,.75),[(-30,'-30'),(-15,'-15'),(0,'0'),(15,'15'),(30,'30')],[(-.1,'-.1'),(0,'0'),(.25,'.25'),(.5,'.5'),(.75,'.75')],'距中心（像素）','亮度或归一化差')
f.note('差分为 log 尺度区间的平均负导数')
f.save(13,'高斯差分原始两模糊曲线与实际差值关系')
#14 DoG ratios and unbiased midpoint
f=Sheet('DoG 标注在哪个尺度，会改变估计','连续 s=8；每对尺度 ratio=k')
f.table(['k','较小 σ','几何中点','峰值'],[[f"{q['k']:.2f}",f"{q['lower']:.2f}",f"{q['mid']:.2f}",f"{q['peak']:.3f}"] for q in dogrows],[160,240,245,245])
f.note('峰值用 (L小-L大)/ln(k) 归一化')
f.note('间隔越大，峰值偏离 0.5 越明显')
f.save(14,'不同DoG尺度比及几何中点消除孤立斑标注偏差')
#15 continuous vs sampled at narrow scales
f=Sheet('像素太粗时，连续公式会失真','孤立 s=1、2 斑；同一连续公式与离散核')
r=[v for v in rows if v['s']==1 and v['sigma']<=4]
r2=[v for v in rows if v['s']==2 and v['sigma']<=4]
f.table(['σ','s1 理论','s1 采样','s2 理论','s2 采样'],[[str(q['sigma']),f"{q['continuous']:.3f}",f"{q['sampled']:.3f}",f"{u['continuous']:.3f}",f"{u['sampled']:.3f}"] for q,u in zip(r,r2)],[110,195,195,195,195])
f.note('离散：SciPy 二阶高斯导数，截断 6σ')
f.note('小 σ 的采样误差不靠扩大窗口消失')
f.save(15,'连续孤立斑公式与小尺度离散采样真实误差')
#16 DC leakage
f=Sheet('平坦的灰面理论上不该有 LoG 响应','真实离散程序：全1数组中心值')
f.table(['σ','截断 4σ','截断 6σ'],[[str(q['sigma']),f"{q['trunc4']:.3e}",f"{q['trunc6']:.3e}"] for q in dcs],[185,350,355])
f.note('较宽核扩大截断范围可降低残差')
f.note('极窄高斯核仍有显著采样误差')
f.save(16,'常量图像实测残余响应及采样截断误差')
#17 disk radius vs sigma
f=Sheet('圆盘半径并不等于高斯斑的标准差','人工半径 R=8 的硬边圆盘，幅度1')
f.pair_scenes(disk,spot,[],[],'硬边圆盘 R=8','高斯斑 s=8')
xxs=np.geomspace(2,12,200);cont=64/(xxs*xxs)*np.exp(-64/(2*xxs*xxs))
f.plot([(xxs,cont,BLUE,'圆盘连续模型'),(disk_scales,diskvals,ORANGE,'圆盘离散采样')],(2,12,0,.76),[(2,'2'),(4,'4'),(6,'6'),(8,'8'),(10,'10'),(12,'12')],[(0,'0'),(.25,'.25'),(.5,'.5'),(.75,'.75')],'滤波 σ（像素）','中心响应')
f.note(f'理论最佳 8/√2≈{8/math.sqrt(2):.2f}；采样约 {diskbest:.2f}')
f.save(17,'硬边圆盘与高斯斑形状不同导致不同尺度半径关系')
#18 pair interactions actual
f=Sheet('两个邻近亮斑可能被当成一个','每个分量 s=5，峰幅1；叠加后检测')
for ix in [0,2]:
 d,a,v,p=pairs[ix];d2,a2,v2,p2=pairs[ix+1]
 f.pair_scenes(a,a2,p,p2,f'd={d}；检出 {len(p)} 个',f'd={d2}；检出 {len(p2)} 个',0,2)
f.note('同一阈值 0.25；圈半径 √2σ')
f.save(18,'两亮斑间距变化真实局部空间尺度候选合并及分离')
#19 boundary extension
f=Sheet('裁切掉左半边，会改变尺度响应','s=8，中心 x=2；靠近左边缘')
f.pair_scenes(boundary,im*0+gauss(xx,yy,44,35,8),[],[],'靠边被裁切','同形状移到内部')
f.table(['σ','补零','反射','完整理论'],[[str(q['sigma']),f"{q['constant']:.3f}",f"{q['reflect']:.3f}",f"{q['full']:.3f}"] for q in boundrows],[150,240,240,260])
f.save(19,'同一合成亮斑边界外延假设改变中心尺度响应')
#20 noise result; true matches criterion explicit body.
f=Sheet('噪声会制造自己的局部极大值','人工噪声标准差 0.12；固定随机种子')
p10=records(peak_coords(nv,.10,3),nv,sigmas);p30=records(peak_coords(nv,.30,3),nv,sigmas)
f.pair_scenes(noisy,noisy,p10,p30,'阈值 0.10','阈值 0.30',0,1,ring=False)
f.table(['阈值','候选总数','匹配斑数','未匹配'],[[f"{q['threshold']:.2f}",str(q['total']),str(q['matched_marks']),str(q['unmatched_candidates'])] for q in noiserows],[170,260,240,220])
f.note('青十字为实际候选中心，不是分割边界')
f.save(20,'同一噪声输入阈值对实际检测的影响')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
assert len(meta)==20
