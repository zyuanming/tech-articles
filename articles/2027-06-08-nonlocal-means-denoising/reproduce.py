"""Uniform-patch non-local means, synthetic input and PD photo test, scalar reference."""
from pathlib import Path
import os,math,json,hashlib,platform
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.ndimage import gaussian_filter,median_filter
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('NLM_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
def integer(x,lo,hi):
    if isinstance(x,(bool,np.bool_)) or not isinstance(x,(int,np.integer)):raise ValueError('integer radius')
    x=int(x)
    if not lo<=x<=hi:raise ValueError('radius range')
    return x
def validated(a,p,s,h):
    if type(a) is not np.ndarray or a.ndim!=2 or min(a.shape)<1 or a.dtype.kind not in 'iuf':raise ValueError('nonempty 2D real NumPy array')
    if not np.all(np.isfinite(a)) or np.min(a)<0 or np.max(a)>1:raise ValueError('intensity range')
    a=a.astype(float)
    if not np.all(np.isfinite(a)) or np.min(a)<0 or np.max(a)>1:raise ValueError('converted range')
    p=integer(p,0,4);s=integer(s,0,16)
    if isinstance(h,np.ndarray) and type(h) is not np.ndarray:raise ValueError('h must not be an ndarray subclass')
    h0=np.asarray(h)
    if h0.ndim!=0 or h0.dtype.kind not in 'iuf' or not np.isfinite(h0) or h0<1e-6 or h0>1:raise ValueError('h within [float64(1e-6),1] before conversion')
    hf=float(h0)
    if not math.isfinite(hf) or hf<1e-6 or hf>1:raise ValueError('h within [float64(1e-6),1] after conversion')
    return a,p,s,hf
def nlm(a,p=1,s=8,h=.12):
    a,p,s,h=validated(a,p,s,h);H,W=a.shape
    patches=sliding_window_view(np.pad(a,p,mode='reflect'),(2*p+1,2*p+1))
    num=a.copy();den=np.ones_like(a)
    # center candidates restricted to original image, reference and candidate patches reflect.
    for dy in range(-min(s,H-1),min(s,H-1)+1):
      for dx in range(-min(s,W-1),min(s,W-1)+1):
        if dx==dy==0:continue
        y0=max(0,-dy);y1=min(H,H-dy);x0=max(0,-dx);x1=min(W,W-dx)
        i=np.s_[y0:y1,x0:x1];j=np.s_[y0+dy:y1+dy,x0+dx:x1+dx]
        d=np.mean((patches[i]-patches[j])**2,axis=(-1,-2));w=np.exp(-d/(h*h))
        num[i]+=w*a[j];den[i]+=w
    return num/den
def reflect(x,n):
    if n==1:return 0
    m=x%(2*n-2);return m if m<n else 2*n-2-m
def scalar(a,p,s,h,coord=None):
    a,p,s,h=validated(a,p,s,h);H,W=a.shape
    out=np.empty_like(a)
    for y in range(H):
      for x in range(W):
       terms=[];weights=[]
       for yy in range(max(0,y-s),min(H,y+s+1)):
        for xx in range(max(0,x-s),min(W,x+s+1)):
          ds=[]
          for u in range(-p,p+1):
           for v in range(-p,p+1):
            aa=float(a[reflect(y+u,H),reflect(x+v,W)]);bb=float(a[reflect(yy+u,H),reflect(xx+v,W)])
            ds.append((aa-bb)**2)
          d=math.fsum(ds)/len(ds);w=math.exp(-d/(h*h));weights.append(w);terms.append(w*float(a[yy,xx]))
       out[y,x]=math.fsum(terms)/math.fsum(weights)
    return out
def weights(a,p,s,h,y,x):
    a,p,s,h=validated(a,p,s,h);H,W=a.shape;patches=sliding_window_view(np.pad(a,p,mode='reflect'),(2*p+1,2*p+1))
    out=np.zeros_like(a)
    for yy in range(max(0,y-s),min(H,y+s+1)):
     for xx in range(max(0,x-s),min(W,x+s+1)):
      out[yy,xx]=np.exp(-np.mean((patches[y,x]-patches[yy,xx])**2)/(h*h))
    return out
rng=np.random.default_rng(20270102);checks=0;err=0.;pixels=0
for H0 in range(1,7):
 for W0 in range(1,7):
    a=rng.random((H0,W0))
    for p,s,h in [(0,0,.1),(0,2,.2),(1,1,.08),(2,3,.18),(4,5,.8)]:
      q=nlm(a,p,s,h);ref=scalar(a,p,s,h);e=float(np.max(abs(q-ref)));err=max(err,e);assert e<3e-15;checks+=1;pixels+=H0*W0
assert np.allclose(nlm(np.full((3,4),.37),4,16,.1),.37)
assert np.array_equal(nlm(np.array([[.2,.5]]),1,0,.1),[[.2,.5]])
bad=[lambda:nlm([[.5]]),lambda:nlm(np.empty((0,1))),lambda:nlm(np.ones((2,2,1))),lambda:nlm(np.array([[True]])),lambda:nlm(np.array([[np.nan]])),lambda:nlm(np.array([[-.1]])),lambda:nlm(np.array([[1.0001]])),lambda:nlm(np.array([[1j]])),lambda:nlm(np.ones((1,1)),True),lambda:nlm(np.ones((1,1)),1,1.0),lambda:nlm(np.ones((1,1)),5),lambda:nlm(np.ones((1,1)),1,17),lambda:nlm(np.ones((1,1)),1,1,0),lambda:nlm(np.ones((1,1)),1,1,1e-300),lambda:nlm(np.ones((1,1)),1,1,float('nan')),lambda:nlm(np.ones((1,1)),1,1,True)]
rejected=0
for fn in bad:
 try:fn()
 except ValueError:rejected+=1
 else:raise AssertionError('invalid accepted')
for v in [np.nextafter(np.longdouble(1),np.longdouble(2)),np.longdouble('-1e-400')]:
 if v>1 or v<0:
    try:nlm(np.array([[v]],dtype=np.longdouble))
    except ValueError:rejected+=1
    else:raise AssertionError('extended range accepted')
subclass_checks=0;h_boundary_checks=0
for fn in [lambda:nlm(np.ma.array([[2.,.4]],mask=[[True,False]])),lambda:nlm(np.ma.array([[np.nan,.4]],mask=[[True,False]])),lambda:nlm(np.matrix([[.3,.7]])),lambda:nlm(np.ones((1,1)),h=np.ma.array(.12,mask=True)),lambda:nlm(np.ones((1,1)),h=np.ma.array(.12,mask=False))]:
    try:fn()
    except ValueError:subclass_checks+=1;rejected+=1
    else:raise AssertionError('subclass accepted')
for h0 in [np.float32(1e-6),np.nextafter(np.float64(1e-6),np.float64(0)),np.nextafter(np.float64(1),np.float64(2)),np.nextafter(np.longdouble(float(1e-6)),np.longdouble(0)),np.nextafter(np.longdouble(1),np.longdouble(2))]:
    try:nlm(np.array([[.4,.5]]),h=h0)
    except ValueError:h_boundary_checks+=1;rejected+=1
    else:raise AssertionError('out-of-range h accepted')
h_valid_checks=0
for h0 in [np.float64(1e-6),np.float64(1.),np.nextafter(np.float32(1e-6),np.float32(1)),np.longdouble(float(1e-6)),np.array(.12)]:
    q=nlm(np.array([[.4,.5]]),h=h0)
    assert np.all(np.isfinite(q));h_valid_checks+=1
assert np.allclose(nlm(np.array([[.3,.7]]),np.uint64(1),np.int32(1),np.float64(.12)),nlm(np.array([[.3,.7]]),1,1,.12))
# source demonstrator: a repeating 8x8 tile with four intensity levels.
tile=np.full((8,8),.26);tile[1:7,1:7]=.75;tile[2:6,2:6]=.42;tile[3:5,3:5]=.88
synt=np.tile(tile,(6,8))
photo_path=HERE/'originals/photos/canyon-trail.jpg';sha=hashlib.sha1(photo_path.read_bytes()).hexdigest();assert sha=='715af180dffeca5a9bff1b53e7acf0364c3c8468';photo=Image.open(photo_path).convert('RGB')
clean=np.array(photo.convert('L').resize((96,128),Image.Resampling.LANCZOS),float)/255
noise_rng=np.random.default_rng(17);sigma=.08
def noisy(a):return np.clip(a+noise_rng.normal(0,sigma,a.shape),0,1)
sn=noisy(synt);pn=noisy(clean)
def mse(a,b):return float(np.mean((a-b)**2))
def psnr(a,b):
    v=mse(a,b);return -10*math.log10(v) if v>0 else None
def make(a):
    return {'noisy':a,'Gaussian':gaussian_filter(a,1,mode='mirror'),'Median':median_filter(a,size=3,mode='mirror'),'NLM .05':nlm(a,1,8,.05),'NLM .12':nlm(a,1,8,.12),'NLM .28':nlm(a,1,8,.28)}
so=make(sn);po=make(pn)
def scores(clean,outputs):
    return {k:{'mse':mse(clean,a),'psnr_db':psnr(clean,a)} for k,a in outputs.items()}
search={str(s):nlm(sn,1,s,.12) for s in [2,4,8,12]}
# unique feature in otherwise flat gray, deliberately weak contrast; large h averages it.
unique=np.full((33,33),.4);unique[16,16]=.6;unique[14:19,8]=.52
un=noisy(unique);uo={'.05':nlm(un,1,8,.05),'.12':nlm(un,1,8,.12),'.28':nlm(un,1,8,.28)}
# hand one-dimensional 3-sample patches, h=.2; center same but local context differs
P=np.array([.2,.8,.2]);Q=np.array([.3,.7,.3]);R=np.array([.8,.8,.8]);S=np.array([.2,.9,.2]);ps=[P,Q,R,S]
ds=np.array([np.mean((P-x)**2) for x in ps]);ws=np.exp(-ds/.2**2);weighted=float(np.sum(ws*np.array([x[1] for x in ps]))/sum(ws))
# Independent equal-signal patches, difference of noise realizations; no clipping here.
nr=np.random.default_rng(333);D=(nr.normal(0,sigma,(5000,9))-nr.normal(0,sigma,(5000,9)))**2;D=D.mean(axis=1)
# weights for periodic sample center (20,20), h=.12, search radius8.
wm=weights(sn,1,8,.12,20,20);cropw=wm[12:29,12:29]
r={'environment':{'python':platform.python_version(),'numpy':np.__version__},'hand':{'patches':[x.tolist() for x in ps],'d':ds.tolist(),'weights':ws.tolist(),'normalized':(ws/sum(ws)).tolist(),'output':weighted},'photo':{'source_sha1':sha,'original_dimensions':list(photo.size),'test_dimensions':[96,128],'metrics':scores(clean,po)},'synthetic':{'metrics':scores(synt,so),'search':{k:psnr(synt,v) for k,v in search.items()}},'unique':{'clean_center':float(unique[16,16]),'noisy_center':float(un[16,16]),'centers':{k:float(v[16,16]) for k,v in uo.items()}},'noise_distance':{'sigma':sigma,'simulated_mean':float(D.mean()),'expected':2*sigma**2,'samples':len(D)},'weight_map':{'center':[20,20],'range':8,'sum':float(wm.sum()),'nonself_max':float(np.max(np.delete(cropw.ravel(),144)))},'oracle':{'cases':checks,'pixels':pixels,'maximum_abs_error':err,'invalid_rejected':rejected,'uint_signed_passed':True,'subclasses_rejected':subclass_checks,'h_boundary_rejected':h_boundary_checks,'h_valid_boundary_passed':h_valid_checks}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,2400),BG);self.d=ImageDraw.Draw(self.im);self.box=[];self.sizes=[];self.text(title,44,26,46);self.y=100
    if sub:self.text(sub,44,self.y,34,GRAY);self.y+=72
 def text(self,s,x,y,size=36,c=INK):
    f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),str(s),font=f,anchor='lt');assert b[0]>=0 and b[2]<=W and b[1]>=0 and b[3]<2400,(s,b)
    assert all(b[2]<=a[0] or a[2]<=b[0] or b[3]<=a[1] or a[3]<=b[1] for a in self.box),(s,b)
    self.box.append(b);self.sizes.append(size);self.d.text((x,y),str(s),font=f,fill=c,anchor='lt')
 def line(self,p,c=INK,width=4):self.d.line(p,fill=c,width=width,joint='curve')
 def note(self,s,c=INK):self.text(s,44,self.y,34,c);self.y+=55
 def table(self,heads,rows,widths):
    xs=[40]
    for ww in widths:xs.append(xs[-1]+ww)
    yy=self.y
    for i,a in enumerate(heads):self.text(a,xs[i]+8,yy,34,BLUE)
    yy+=56
    for j,row in enumerate(rows):
      if j%2==0:self.d.rectangle((40,yy-8,920,yy+46),fill='#e8efee')
      for i,a in enumerate(row):self.text(str(a),xs[i]+8,yy,34)
      yy+=61
    self.y=yy+12
 def chart(self,series,ylim,yticks,ticks,xname,yname):
    self.text(yname,44,self.y,34);top=self.y+62;bot=top+430;left=145;right=900;lo,hi=ylim;n=len(series[0][0])
    P=lambda x,y:(int(left+(right-left)*x/(n-1)),int(bot-(bot-top)*(y-lo)/(hi-lo)))
    for a in yticks:
      _,b0=P(0,a);self.line([(left,b0),(right,b0)],PALE,2);self.text(f'{a:g}',30,b0-15,34,GRAY)
    for a in ticks:
      b0,_=P(a,lo);self.text(f'{a*.002:g}',b0-20,bot+14,34,GRAY)
    self.line([(left,top),(left,bot),(right,bot)],INK,3)
    for yy,c,l in series:self.line([P(i,v) for i,v in enumerate(yy)],c,5)
    self.y=bot+70;self.text(xname,580,self.y,34);self.y+=56
    for yy,c,l in series:self.line([(44,self.y+17),(110,self.y+17)],c,6);self.text(l,130,self.y,34);self.y+=54
 def save(self,n,role):
    hh=int(self.y+32);assert max(b[3] for b in self.box)<hh
    for b in self.box:assert max(hi-lo for lo,hi in self.im.crop(b).getextrema())>15,(role,b)
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'原创非局部均值教学及实算图','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
def picture(s,a,label,x=44,width=872):
    s.text(label,x,s.y,36,BLUE);s.y+=55
    a=np.asarray(a);im=Image.fromarray(np.round(np.clip(a,0,1)*255).astype('uint8'))
    h=round(im.height*width/im.width);s.im.paste(im.resize((width,h),Image.Resampling.NEAREST),(x,s.y));s.y+=h+28
def panels(s,items,width=422):
    xx=[44,494]
    hh=0
    for i,(a,label) in enumerate(items):
        s.text(label,xx[i],s.y,34,BLUE)
        a=np.asarray(a);im=Image.fromarray(np.round(np.clip(a,0,1)*255).astype('uint8'))
        h=round(im.height*width/im.width);s.im.paste(im.resize((width,h),Image.Resampling.NEAREST),(xx[i],s.y+55));hh=max(hh,h)
    s.y+=55+hh+30
def gray(a):return np.repeat(np.asarray(a)[...,None],3,-1)

def patch_cells(s,items):
    # items: label, patch vector
    for label,a in items:
       s.text(label,44,s.y+35,38,BLUE)
       for i,v in enumerate(a):
        x=270+i*205;v0=round(255*float(v));s.d.rectangle((x,s.y,x+175,s.y+125),fill=(v0,v0,v0),outline=GRAY,width=2)
        s.text(f'{v:.1f}',x+44,s.y+42,40,'#ffffff' if v<=.45 else INK)
       s.y+=156
s=Sheet('保住纹理，不等于把噪声留下','8×8纹理重复，加入人工高斯噪声')
panels(s,[(gray(synt),'参考图'),(gray(sn),'加噪图')]);panels(s,[(gray(so['Gaussian']),'高斯平滑'),(gray(so['NLM .12']),'非局部均值')]);s.save(1,'真实重复纹理的原始、噪声、高斯和NLM对照')
s=Sheet('真实照片里的岩层也是一种纹理','美国锡安国家公园；NPS 2005年2月9日');picture(s,np.array(photo)/255,'公版照片原画面',width=560);s.note('照片原件来自美国国家公园管理局。');s.save(2,'真实PD原照片对象与身份')
# mark candidates in actual synthetic clean texture at target and repeated area
s=Sheet('同样的图样可以出现在较远位置','局部放大；同一人工重复图案，框为3×3')
x0=44;y0=s.y;scale=44;start_y=15;start_x=15
im=Image.fromarray(np.round(synt[15:26,15:34]*255).astype('uint8')).convert('RGB').resize((19*scale,11*scale),Image.Resampling.NEAREST);s.im.paste(im,(x0,y0))
for yy,xx,col in [(20,20,ORANGE),(20,28,BLUE)]:
  s.d.rectangle((x0+(xx-start_x-1)*scale,y0+(yy-start_y-1)*scale,x0+(xx-start_x+2)*scale-1,y0+(yy-start_y+2)*scale-1),outline=col,width=7)
for xx,col in [(20,ORANGE),(21,GREEN),(28,BLUE)]:
  x=x0+(xx-start_x+.5)*scale;y=y0+(20-start_y+.5)*scale;s.d.ellipse((x-12,y-12,x+12,y+12),fill=col)
s.y=y0+11*scale+28;s.note('橙框目标，蓝框远8列；绿点右移1列。');s.save(3,'真实周期纹理上跨空间与紧邻候选的位置')
s=Sheet('中心亮度相同，周围却可能完全不同','手算一维3点小块，P为待估计块')
patch_cells(s,[('P 目标',P),('Q 相似',Q),('R 不同',R),('S 相似',S)]);s.note('P、R中心同为0.8，但周围纹理不同。');s.save(4,'手算patch相同中心不同结构反例')
s=Sheet('比较的是对应位置的平方差','以P与Q/R/S为例；除以3得平均平方差')
s.table(['候选','三项差值平方','d'],[[n, ' '.join(f'{z:.2f}' for z in (P-a)**2),f'{d:.3f}'] for n,a,d in zip(['P','Q','R','S'],ps,ds)],[150,520,180]);s.note('中心相同的R，整块差反而最大。');s.save(5,'真实手算patch均方距离')
s=Sheet('相似性怎样变成权重？','w=exp(−d/h²)，横轴d；灰度单位的平方');dd=np.linspace(0,.24,121)
s.chart([(np.exp(-dd/.05**2),ORANGE,'h=0.05'),(np.exp(-dd/.12**2),BLUE,'h=0.12'),(np.exp(-dd/.28**2),GREEN,'h=0.28')],(0,1.05),[0,.25,.5,.75,1],[0,30,60,90,120],'d 灰度平方','未归一权重');s.save(6,'指数核随距离和h变化的真实函数曲线')
s=Sheet('最后平均的是中心像素','P/Q/R/S手算例，h=0.2；自身权重1')
s.table(['块','中心值','权重','归一权重'],[[n,f'{a[1]:.1f}',f'{w:.4f}',f'{w/sum(ws):.4f}'] for n,a,w in zip(['P','Q','R','S'],ps,ws)],[150,230,230,250]);s.note(f'加权平均的实际输出={weighted:.5f}。');s.save(7,'实际候选中心值、权重、归一与加权结果')
s=Sheet('搜索范围与小块大小是两回事','绿色搜索区5×5；橙色目标块3×3')
yy=s.y+20;xx=170;b=84
for j in range(7):
 for i in range(7):
    col='#dbe9dc' if 1<=i<=5 and 1<=j<=5 else '#eeece6'
    s.d.rectangle((xx+i*b,yy+j*b,xx+(i+1)*b,yy+(j+1)*b),fill=col,outline=GRAY,width=2)
s.d.rectangle((xx+b,yy+b,xx+6*b,yy+6*b),outline=GREEN,width=6);s.d.rectangle((xx+2*b,yy+2*b,xx+5*b,yy+5*b),outline=ORANGE,width=6)
s.d.ellipse((xx+3.5*b-14,yy+3.5*b-14,xx+3.5*b+14,yy+3.5*b+14),fill=ORANGE);s.y=yy+7*b+28;s.note('每个绿色候选中心有自己的3×3小块。');s.save(8,'搜索窗口和patch窗口空间几何')
s=Sheet('权重图上，远处仍可能很亮','真实人工带噪图；目标(20,20)，半径8')
patch=sn[12:29,12:29];panels(s,[(gray(patch),'实际搜索范围'),(gray(np.sqrt(cropw)),'显示亮度为√w')]);s.note('两个图同为17×17；中心权重固定1。');s.note(f'非自身最大权重为{r["weight_map"]["nonself_max"]:.3f}。');s.save(9,'真实NLM搜索窗口及对应相似权重图')
s=Sheet('图像边界外的小块怎么取？','一行[0.2,0.4,0.8]；反射不重复边缘')
patch_cells(s,[('虚拟左',np.array([.4,.2,.4])),('原中间',np.array([.2,.4,.8])),('虚拟右',np.array([.4,.8,.4]))]);s.note('候选中心只在原图；小块超界才反射。');s.save(10,'边界反射小块的三种具体取值')
s=Sheet('相同真实图样，也会有非零距离','9像素独立同信号块、未裁剪高斯噪声')
s.table(['量','实际/理论值'],[['单点噪声σ','.08'],['理论距离均值',f'{2*sigma**2:.5f}'],['实算5000次',f'{D.mean():.5f}']],[450,400]);s.note('两份独立噪声之差，方差为2σ²。');s.save(11,'实际模拟噪声的patch距离偏置')
s=Sheet('h过小保留噪声，过大丢纹理','同一加噪图；patch 3×3，搜索17×17')
panels(s,[(gray(so['NLM .05']),'h=.05'),(gray(so['NLM .12']),'h=.12')]);picture(s,gray(so['NLM .28']),'h=.28',width=422);s.save(12,'实际三种h的重复纹理重建反例')
s=Sheet('把真实照片变成可测的噪声实验','灰度缩放为96×128；σ=.08人工噪声')
panels(s,[(gray(clean),'实验参考图'),(gray(pn),'人工加噪图')]);s.note('原照片并不被断言为绝对无噪声。');s.save(13,'真实PD照片转灰及人工加噪输入')
s=Sheet('在同一真实照片上比较三种去噪','全部使用同一加噪输入；不调色阶')
panels(s,[(gray(po['Gaussian']),'高斯 σ=1像素'),(gray(po['Median']),'中值 3×3')]);picture(s,gray(po['NLM .12']),'非局部均值 h=.12',width=422);s.save(14,'同一真实照片上高斯、中值、NLM计算结果')
s=Sheet('局部岩层细线，需要放大来看','同一坐标裁切y=28..51、x=8..47；逐像素放大')
cut=lambda a:gray(a[28:52,8:48])
panels(s,[(cut(clean),'参考'),(cut(pn),'加噪')]);panels(s,[(cut(po['Gaussian']),'高斯'),(cut(po['NLM .12']),'NLM')]);s.save(15,'同一真实岩层局部像素细节对照')
s=Sheet('误差比较要有相同参考图','PSNR，单位dB；越高仅表示本指标误差越小')
s.table(['方法','周期纹理','真实照片'],[[k,f'{psnr(synt,so[k]):.2f}',f'{psnr(clean,po[k]):.2f}'] for k in so],[300,270,270]);s.note('固定参数比较，不是算法全面调参排名。');s.save(16,'两类实际输入多个算法及h的PSNR')
s=Sheet('搜索区太小，会漏掉重复同相位置','人工周期8像素；patch 3×3、h=.12')
s.table(['搜索半径','最大候选数','PSNR（dB）'],[[s,(2*s+1)**2,f'{psnr(synt,v):.2f}'] for s,v in [(int(k),v) for k,v in search.items()]],[250,300,300]);s.note('最大候选数指远离边界的内部像素。');s.save(17,'真实搜索范围与周期结构的效果对比')
s=Sheet('没有重复的细点，可能被平均掉','人工弱亮点中心(16,16)和孤立细线；σ=.08')
panels(s,[(gray(unique),'参考'),(gray(un),'加噪')]);panels(s,[(gray(uo['.12']),'h=.12'),(gray(uo['.28']),'h=.28')]);s.note(f"中心参考.60；h=.12后{uo['.12'][16,16]:.3f}，.28后{uo['.28'][16,16]:.3f}。");s.save(18,'真实孤立纹理误平均与细节损失反例')
s=Sheet('小块与搜索半径一起增加运算量','内部像素的直接距离比较项数；不计优化')
s.table(['patch边长','搜索边长','平方差项数'],[[3,17,3*3*17*17],[5,17,5*5*17*17],[5,25,5*5*25*25]],[270,270,300]);s.note('每个候选比较整块；还需指数与中心累加。');s.save(19,'朴素计算的具体复杂度单位示例')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n');print(json.dumps(r,ensure_ascii=False))

