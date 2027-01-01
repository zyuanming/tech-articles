"""Slanted-line educational calibration model, actual USGS display photo, not sensor measurements."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy.special import ndtr
from scipy.optimize import brentq
import scipy
import math,hashlib,json,os
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('BRIDGE_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None)
if FONT is None:raise RuntimeError('Chinese font required')
W=960;BG='#f7f5ef';INK='#193243';BLUE='#247ca2';ORANGE='#c95538';GREEN='#168a75';PURPLE='#784aa4';PALE='#e1eded';meta=[]
SIG=.65
def g(x,s=SIG):return np.exp(-np.asarray(x,dtype=float)**2/(2*s*s))/(s*math.sqrt(2*math.pi))
def mid(x,w,n=4000):
    if w==0:return g(x)
    q=(np.arange(n)+.5)*w/n-w/2
    return np.mean(g(np.asarray(x)[...,None]-q),axis=-1)
def analytic(x,w):
    if w==0:return g(x)
    return (ndtr((np.asarray(x)+w/2)/SIG)-ndtr((np.asarray(x)-w/2)/SIG))/w
def fwhm(fn):
    p=float(fn(0));return 2*brentq(lambda x:float(fn(x))-p/2,0,8,xtol=1e-13)
def mtf(f,s=SIG):return np.exp(-2*math.pi**2*s*s*np.asarray(f)**2)
class Sheet:
    def __init__(self):self.im=Image.new('RGB',(W,5000),BG);self.d=ImageDraw.Draw(self.im);self.y=27;self.boxes=[];self.sizes=[]
    def txt(self,s,x,y,size=40,fill=INK):
        f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),s,font=f,anchor='lt')
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=5000,(s,b)
        assert all(b[2]<=c[0] or c[2]<=b[0] or b[3]<=c[1] or c[3]<=b[1] for c in self.boxes),(s,b)
        self.boxes.append(b);self.sizes.append(size);self.d.text((x,y),s,font=f,fill=fill,anchor='lt')
    def line(self,s,size=40,fill=INK):self.txt(s,35,self.y,size,fill);self.y+=size+27
    def title(self,s):self.line(s,48)
    def pic(self,label,arr,maxw=880,nearest=False):
        self.line(label,39);z=Image.fromarray(arr).convert('RGB');h=round(z.height*maxw/z.width)
        z=z.resize((maxw,h),Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS)
        self.im.paste(z,((W-maxw)//2,self.y));self.y+=h+32
    def table(self,rows,colors=None):
        n=len(rows[0]);cell=890//n
        for j,row in enumerate(rows):
            for k,v in enumerate(row):
                s=str(v);x=35+k*cell;co=colors[j] if colors else PALE;self.d.rectangle((x,self.y,x+cell-3,self.y+65),fill=co)
                f=ImageFont.truetype(FONT,34);assert self.d.textlength(s,font=f)<cell-17,(s,cell)
                if s:self.txt(s,x+9,self.y+12,34)
            self.y+=69
        self.y+=25
    def plot(self,lines,points,xb,yb,xt,yt,xlabel,legends,height=390,extra=()):
        l,r,t,b=130,905,self.y+30,self.y+height+30
        def xy(x,y):return (round(l+(r-l)*(x-xb[0])/(xb[1]-xb[0])),round(b-(b-t)*(y-yb[0])/(yb[1]-yb[0])))
        for v in yt:
            yy=xy(xb[0],v)[1];self.d.line((l,yy,r,yy),fill='#cddadd',width=2);self.txt(f'{v:g}',12,yy-14,34)
        self.d.line((l,t,l,b,r,b),fill=INK,width=3)
        for v in xt:
            xx=xy(v,yb[0])[0];self.d.line((xx,b,xx,b+10),fill=INK,width=2)
            f=ImageFont.truetype(FONT,34);lab=f'{v:g}';tw=self.d.textlength(lab,font=f);self.txt(lab,round(xx-tw/2),b+16,34)
        for xs,ys,col in lines:
            q=[xy(x,y) for x,y in zip(xs,ys)]
            assert all(l-2<=x<=r+2 and t-2<=y<=b+2 for x,y in q)
            self.d.line(q,fill=col,width=6)
        for xs,ys,col in points:
            for x,y in zip(xs,ys):
                xx,yy=xy(x,y);assert l-2<=xx<=r+2 and t-2<=yy<=b+2
                self.d.ellipse((xx-8,yy-8,xx+8,yy+8),fill=col,outline='white',width=2)
        for (x1,y1),(x2,y2),col in extra:self.d.line((xy(x1,y1),xy(x2,y2)),fill=col,width=4)
        self.y=b+65;self.line(xlabel,36)
        for lab,col in legends:
            self.d.line((35,self.y+17,90,self.y+17),fill=col,width=8);self.txt(lab,110,self.y,37);self.y+=57
    def grid(self,header,rows,high=None):
        n=len(header);cell=880//n;start=(W-cell*n)//2
        for j,row in enumerate([header]+rows):
            for k,v in enumerate(row):
                xx=start+k*cell;co='#c8dde6' if j==0 or k==0 else '#a7dccc' if high and high(j-1,k-1) else '#e1eded'
                self.d.rectangle((xx,self.y,xx+cell-3,self.y+67),fill=co)
                s=str(v);f=ImageFont.truetype(FONT,34);tw=self.d.textlength(s,font=f);assert tw<cell-9,(s,cell)
                self.txt(s,round(xx+(cell-tw)/2),self.y+13,34)
            self.y+=70
        self.y+=27
    def end(self,n,role,typ='原创数值模拟或几何示意'):
        im=self.im.crop((0,0,W,self.y+4));p=OUT/f'{n:02d}.png';im.save(p,optimize=True)
        for b in self.boxes:
            assert b[3]<im.height
            a=np.asarray(im.crop(b));assert len(np.unique(a.reshape(-1,3),axis=0))>2,b
        with Image.open(p) as z:assert z.size==im.size
        meta.append(dict(path=f'assets/{n:02d}.png',type=typ,role=role,width=im.width,height=im.height,minimum_font_px=min(self.sizes)))
photo=HERE/'originals/photos/PontchartrainPan.jpg'
assert hashlib.sha1(photo.read_bytes()).hexdigest()=='b5977f0176625201c3bb1b963e7dabaf99d52311'
im=Image.open(photo).convert('RGB');box=(1600,650,2200,1750)
R={'versions':{'numpy':np.__version__,'scipy':scipy.__version__},'photo':{'size':list(im.size),'bytes':len(photo.read_bytes()),'sha1':hashlib.sha1(photo.read_bytes()).hexdigest(),'sha256':hashlib.sha256(photo.read_bytes()).hexdigest(),'crop_box_xyxy':box},'sigma_px':SIG}
s=Sheet();s.title('卫星照片里的跨湖直线');s.pic('USGS EROS：Landsat 8，2019-03-22',np.asarray(im));s.line('湖中央略斜的浅色细线是跨湖大桥',37);s.line('原始展示照片，非数值标定输入',36);s.end(1,'真实Landsat8完整公开展示场景','公有领域USGS原照等比显示')
s=Sheet();s.title('放大庞恰特雷恩湖中央主桥');s.pic('同一原件裁切（未经增强）',np.asarray(im.crop(box)),maxw=580);s.line('源图裁切：x 1600—2199',39);s.line('y 650—1749；仅用于观察实物',39);s.end(2,'真实主桥局部，保留背景差异','公有领域USGS原照裁切')
xx=np.linspace(-3,3,601);xn=np.arange(-3,4)
s=Sheet();s.title('相同像元间距，不同扩散宽度');s.plot([(xx,g(xx)/g(0),BLUE),(xx,g(xx,1.1)/g(0,1.1),ORANGE)],[(xn,g(xn)/g(0),BLUE),(xn,g(xn,1.1)/g(0,1.1),ORANGE)],(-3,3),(0,1.05),[-3,-2,-1,0,1,2,3],[0,.5,1],'横向距离（像元间距为 1）',[('窄响应，σ=0.65',BLUE),('宽响应，σ=1.10',ORANGE)]);s.line('纵轴峰值归一；圆点取自同一整数格',37);s.end(3,'统一采样晶格但有效响应不同')
# Explicit geometry x horizontal; y down. P=(3,2), Q=(.5,2), normal foot N.
s=Sheet();s.title('横向距离与垂直于桥的距离');s.line('坐标：x 向右，y 向下；直线 x=y/4',37)
l,t,sc=145,s.y+10,130
def geom(x,y):return (round(l+(x+1)*sc),round(t+(y+1)*sc))
s.d.rectangle((l,t,l+5*sc,t+6*sc),outline='#b1c5cc',width=3,fill='#fcfcfa')
s.d.line((geom(-.25,-1),geom(1.25,5)),fill=BLUE,width=7)
P=(3,2);Q=(.5,2);d=P[0]-P[1]/4
N=(P[0]-d/(1+1/16),P[1]+d/4/(1+1/16))
s.d.line((geom(*P),geom(*Q)),fill=ORANGE,width=6);s.d.line((geom(*P),geom(*N)),fill=GREEN,width=5)
for v,col in [(P,INK),(Q,ORANGE),(N,GREEN)]:
    a,b=geom(*v);s.d.ellipse((a-8,b-8,a+8,b+8),fill=col)
a,b=geom(*P);s.txt('P=(3,2)',a-20,b-56,34)
a,b=geom(*Q);s.txt('横向交点',a-148,b-52,34)
a,b=geom(*N);s.txt('垂足',a-90,b+20,34)
s.y=t+6*sc+30;s.line('橙：横向 d=2.5；绿：垂距≈2.425',37);s.line('本文全程以横向 d=x−y/4 为轴',37);s.end(4,'横截方向的距离坐标与垂直距离区别')
s=Sheet();s.title('理想细线变成一条有效响应');s.plot([(xx,g(xx),BLUE)],[],(-3,3),(0,.65),[-3,-2,-1,0,1,2,3],[0,.3,.6],'横向距离 d（像元间距）',[('面积归一化 LSF，σ=0.65',BLUE)],extra=[((0,0),(0,.64),ORANGE)]);s.line('橙线代表理想无限窄线的位置',37);s.line('蓝曲线面积为 1；不是其峰值为 1',37);s.end(5,'单位面积高斯线扩散函数与理想线位置')
# sample amplitude: fixed background and normalized response shape.
X=np.arange(-4,6,dtype=float);yrows=np.arange(4);dr=X[None,:]-yrows[:,None]/4
v=.12+.8*g(dr)/g(0);aligned=.12+.8*g(X)/g(0)
R['sample']={'x':X.tolist(),'y':yrows.tolist(),'d':dr.tolist(),'brightness':v.tolist(),'aligned':aligned.tolist(),'phases':[(int(y),(-int(y)/4)%1) for y in yrows]}
s=Sheet();s.title('竖直对齐：每一行重复同一组样本');xs=np.arange(-2,3);aa=.12+.8*g(xs)/g(0)
s.grid(['行']+[str(a) for a in xs],[[str(y)]+[f'{z:.2f}' for z in aa] for y in yrows],lambda y,k:k==2);s.line('列中心 x=−2 至 2；桥中心 x=0',36);s.line('每一行的横向采样相位都是 0',37);s.end(6,'轴对齐四行的实际采样强度完全重复')
s=Sheet();s.title('略斜的直线穿过不同像元相位');s.line('x=y/4，原点为第0行 x=0 列中心',39)
l,t,sc=155,s.y+5,145
for y in range(4):
    for x in range(-1,3):
        cx=l+(x+1)*sc;cy=t+y*sc
        s.d.rectangle((cx,cy,cx+sc-2,cy+sc-2),fill='#e5ebea',outline='#b7c6cd',width=2)
        s.d.ellipse((cx+sc//2-7,cy+sc//2-7,cx+sc//2+7,cy+sc//2+7),fill=INK)
        if x==0:s.d.ellipse((cx+sc//2-12,cy+sc//2-12,cx+sc//2+12,cy+sc//2+12),outline=ORANGE,width=3)
for x in range(-1,3):s.txt(str(x),l+(x+1)*sc+sc//2-12,t+4*sc+18,36)
for y in range(4):s.txt(str(y),l-60,t+y*sc+sc//2-14,36)
s.d.line((l+sc+sc//2,t+sc//2,l+sc+sc//2+3*sc/4,t+3*sc+sc//2),fill=BLUE,width=7)
s.y=t+4*sc+85;s.line('蓝线为桥中心；橙圈标同一列 x=0',36);s.end(7,'斜线x=y/4与整数像元中心逐行错位')
s=Sheet();s.title('同一列四行，横向相位不同');s.table([['行 y','d（x=0）','亮度'],*[ [int(y),f'{-y/4:g}',f'{v[y,4]:.3f}'] for y in yrows]],['#c8dde6']+['#e1eded']*4);s.line('d 的小数相位：0、0.75、0.5、0.25',36);s.line('亮度由同一个有效高斯响应产生',37);s.end(8,'实际x0四行坐标与亮度手算输入')
# combine samples by true horizontal distance, exact quarter-grid no averaging needed
cols=[BLUE,ORANGE,GREEN,PURPLE]
p=[];z=[]
for j in range(4):
    take=(dr[j]>=-3)&(dr[j]<=3);p.append((dr[j,take],v[j,take],cols[j]))
s=Sheet();s.title('把不同扫描行搬到同一距离轴');s.plot([],p,(-3,3),(0,1),[-3,-2,-1,0,1,2,3],[0,.5,1],'横向距离 d（像元间距）',[(f'第 {j} 行真实模型采样',cols[j]) for j in range(4)]);s.line('此处只是排序归并坐标，没有造新像素',36);s.end(9,'四相位散点按实际距离排序归并')
D=dr.ravel();VV=v.ravel();order=np.argsort(D);D=D[order];VV=VV[order]
q=np.linspace(-3,3,1201);truth=.12+.8*g(q)/g(0)
coarse=np.interp(q,X,aligned);dense=np.interp(q,D,VV)
R['reconstruction']={'max_error_aligned':float(np.max(abs(coarse-truth))),'max_error_slanted':float(np.max(abs(dense-truth)))}
s=Sheet();s.title('密一点的已知相位，重建更接近真值');s.plot([(q,truth,INK),(q,coarse,ORANGE),(q,dense,GREEN)],[],(-3,3),(0,1),[-3,-2,-1,0,1,2,3],[0,.5,1],'横向距离 d（像元间距）',[('已知模型真值',INK),('对齐单相位线性插值',ORANGE),('斜线四相位线性插值',GREEN)]);s.line(f'最大灰度差：{R["reconstruction"]["max_error_aligned"]:.4f} → {R["reconstruction"]["max_error_slanted"]:.4f}',36);s.end(10,'相同已知模型用整像元和四分之一相位重建误差')
base=fwhm(g);R['baseline_fwhm']=base
s=Sheet();s.title('在半峰值处量出有效宽度');s.plot([(xx,g(xx)/g(0),BLUE)],[],(-3,3),(0,1.05),[-3,-2,-1,0,1,2,3],[0,.5,1],'横向距离 d（像元间距）',[('峰值归一化曲线',BLUE)],extra=[((-3,.5),(3,.5),ORANGE),((-base/2,0),(-base/2,.5),GREEN),((base/2,0),(base/2,.5),GREEN)]);s.line(f'两个交点之间 FWHM={base:.5f} 像元',37);s.end(11,'真实高斯半峰宽几何定义与数值')
# Rectangular bridge model; unit-area top hat and resulting convolution output
ww=1.0
s=Sheet();s.title('桥本身也有横向宽度');s.plot([(np.array([-3,-.50001,-.5,.5,.50001,3]),np.array([0,0,1,1,0,0]),ORANGE),(xx,g(xx),BLUE),(xx,analytic(xx,ww),GREEN)],[],(-3,3),(0,1.05),[-3,-2,-1,0,1,2,3],[0,.5,1],'横向距离 d（像元间距）',[('宽 1 像元的单位面积矩形',ORANGE),('单位面积有效 LSF',BLUE),('二者卷积后的实际响应',GREEN)]);s.end(12,'条宽贡献与真实响应卷积示意')
widths=[0,.2,.5,1.,2.];vals=[]
for w in widths:
    a=fwhm(lambda x:mid(x,w,200));b=fwhm(lambda x:mid(x,w,4000));c=fwhm(lambda x:analytic(x,w))
    assert abs(b-c)<1e-6 and abs(a-b)<1e-5
    vals.append({'width':w,'mid200':a,'mid4000':b,'analytic':c,'increase_percent':100*(c/base-1)})
R['widths']=vals
s=Sheet();s.title('条带越宽，表观响应越宽');s.plot([(xx,analytic(xx,w)/analytic(0,w),col) for w,col in [(0,INK),(.5,BLUE),(1,GREEN),(2,ORANGE)]],[],(-3,3),(0,1.05),[-3,-2,-1,0,1,2,3],[0,.5,1],'横向距离 d（像元间距）',[('理想零宽线',INK),('宽 0.5 像元',BLUE),('宽 1 像元',GREEN),('宽 2 像元',ORANGE)]);s.line('宽0.2曲线近乎重合，图14列出数值',36);s.end(13,'不同矩形条宽卷积后的实际峰值归一化响应')
s=Sheet();s.title('固定 σ=0.65 的宽度扫描');s.table([['条宽','表观 FWHM','相对增加'],*[ [f'{a["width"]:g}',f'{a["mid4000"]:.5f}',f'{a["increase_percent"]:.2f}%'] for a in vals]],['#c8dde6']+['#e1eded']*5);s.line('条宽、FWHM 均以像元间距为单位',36);s.line('中点积分 200/4000 与解析解交叉核验',35);s.end(14,'宽0至2实际卷积半高全宽定量及独立积分')
# Three-tap discrete illustration and continuous MTF Fourier integration.
fs=np.linspace(0,.5,201);disc=.5+.5*np.cos(2*math.pi*fs)
R['mtf_discrete']={'positions':[-1,0,1],'weights':[.25,.5,.25],'f':[0,.25,.5],'values':[1,.5,0]}
s=Sheet();s.title('由归一化三点响应求频率权重');s.table([['偏移 d','−1','0','1'],['面积权重','1/4','1/2','1/4']],['#c8dde6',PALE]);s.plot([(fs,disc,BLUE)],[(np.array([0,.25,.5]),np.array([1,.5,0]),ORANGE)],(0,.5),(0,1.05),[0,.25,.5],[0,.5,1],'空间频率（周期/像元）',[('离散三点模型 MTF',BLUE)]);s.line('f=0.25 时相加后的幅值 = 0.5',37);s.end(15,'独立三点离散LSF的可手算傅里叶幅值')
dnum=np.linspace(-12,12,24001);gnum=g(dnum);gnum/=np.trapezoid(gnum,dnum)
num=np.array([abs(np.trapezoid(gnum*np.exp(-2j*np.pi*f*dnum),dnum)) for f in fs])
assert np.max(abs(num-mtf(fs)))<1e-12
wide=analytic(dnum,1.0);wide/=np.trapezoid(wide,dnum)
nwide=np.array([abs(np.trapezoid(wide*np.exp(-2j*np.pi*f*dnum),dnum)) for f in fs])
analytic_mtf=mtf(fs)*np.abs(np.sinc(fs))
assert np.max(abs(nwide-analytic_mtf))<1e-12
R['mtf']={'max_gaussian_integral_error':float(np.max(abs(num-mtf(fs)))),'max_width1_integral_error':float(np.max(abs(nwide-analytic_mtf))),
          'f':[0,.25,.5],'gaussian':mtf(np.array([0,.25,.5])).tolist(),'width1':(mtf(np.array([0,.25,.5]))*np.abs(np.sinc([0,.25,.5]))).tolist()}
s=Sheet();s.title('同一有效 LSF 与有限宽桥的 MTF');s.plot([(fs,num,BLUE),(fs,nwide,ORANGE)],[],(0,.5),(0,1.05),[0,.1,.2,.3,.4,.5],[0,.5,1],'空间频率（周期/像元）',[('零宽线：高斯有效响应',BLUE),('宽 1 像元的条带表观响应',ORANGE)]);s.end(16,'面积归一化LSF实际傅里叶积分与解析式对照')
# direction-dependent model same imaging system; different normal widths.
sx,sy=.65,1.1
gx,gy=np.meshgrid(np.linspace(-3,3,100),np.linspace(-3,3,100));ellipse=np.uint8(np.exp(-.5*((gx/sx)**2+(gy/sy)**2))*255+.5)
s=Sheet();s.title('镜头和运动可能让两个方向不同');s.pic('人造二维响应：横向窄，纵向宽',ellipse,maxw=480,nearest=True);s.plot([(xx,g(xx,sx)/g(0,sx),BLUE),(xx,g(xx,sy)/g(0,sy),ORANGE)],[],(-3,3),(0,1.05),[-3,-2,-1,0,1,2,3],[0,.5,1],'沿各自法向距离（像元间距）',[('竖线横截：σx=0.65',BLUE),('横线纵截：σy=1.10',ORANGE)]);s.line('两条曲线各自按峰值归一',36);s.end(17,'方向性模糊的二维模型及两方向LSF')
# Row-dependent background; use same exact profile and known subtract control.
bgs=np.array([.12,.20,.06,.16]);bad=bgs[:,None]+.8*g(dr)/g(0);corr=bad-bgs[:,None]
raw=[];correct=[]
for j in range(4):
    t=(dr[j]>=-3)&(dr[j]<=3);raw.append((dr[j,t],bad[j,t]-.12,cols[j]));correct.append((dr[j,t],corr[j,t],cols[j]))
s=Sheet();s.title('水面背景不一样，也会污染曲线');s.plot([],raw,(-3,3),(-.1,1),[-3,-2,-1,0,1,2,3],[0,.4,.8],'d（像元间距）；固定减去背景0.12',[(f'第 {j} 行',cols[j]) for j in range(4)],height=300)
s.plot([],correct,(-3,3),(-.1,1),[-3,-2,-1,0,1,2,3],[0,.4,.8],'d（像元间距）；各自减去真实背景',[],height=300);s.line('同一响应，仅改变各行背景亮度',37);s.end(18,'改变背景条件的实际散点及独立扣背景对照')
R['background']={'B':bgs.tolist(),'A_peak':.8,'fixed_background':.12,'max_offset_error':float(np.max(np.abs(bad-.12-corr)))}
# Explicit processing example: unsharp filtering alters width of the illustrative continuous response.
sblur=.6;sharp=lambda x:1.5*g(x)-.5*g(x,math.sqrt(SIG*SIG+sblur*sblur))
sf=fwhm(sharp);R['processing']={'sharpen_fwhm':sf,'original_fwhm':base,'blur_sigma':sblur,'amount':.5,'sharpen_negative_min':float(np.min(sharp(xx)))}
s=Sheet();s.title('后处理能让表观曲线变尖');s.plot([(xx,g(xx)/g(0),BLUE),(xx,sharp(xx)/sharp(0),ORANGE)],[],(-3,3),(-.1,1.05),[-3,-2,-1,0,1,2,3],[0,.5,1],'横向距离 d（像元间距）',[('原始有效响应',BLUE),('加入人为锐化后的显示响应',ORANGE)]);s.line(f'FWHM：{base:.4f} → {sf:.4f} 像元',38);s.line('曲线各自峰值归一；并非传感器升级',37);s.end(19,'人工锐化后表观FWHM改变及负旁瓣')
(HERE/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n');(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(R,ensure_ascii=False,indent=2))

