"""DCT-II orthonormal derivation and mirror DFT equivalence, numeric teaching."""
from pathlib import Path
import hashlib,json,math,os,platform
import numpy as np
import scipy
from scipy.fft import dct,idct,dctn,idctn
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
SEED=20270102;rng=np.random.default_rng(SEED)
def U(N):
    if not isinstance(N,(int,np.integer)) or N<1:raise ValueError("positive integer N required")
    x=np.arange(N);k=np.arange(N)[:,None]
    m=np.cos(np.pi/N*k*(x+.5))*math.sqrt(2/N)
    m[0,:]=1/math.sqrt(N)
    return m
def raw_dct(x):
    n=len(x)
    return 2*np.cos(np.pi/n*np.arange(n)[:,None]*(np.arange(n)+.5))@x
def via_fft(x):
    n=len(x);extended=np.r_[x,x[::-1]];Y=np.fft.fft(extended);rot=Y[:n]*np.exp(-1j*np.pi*np.arange(n)/(2*n))
    out=rot.real/math.sqrt(2*n);out[0]/=math.sqrt(2)
    return extended,Y,rot,out
def energy(x):return float(np.sum(np.abs(x)**2))
def err(x,y):return float(np.max(np.abs(x-y)))
def rmse(x,y):return float(np.sqrt(np.mean((x-y)**2)))
def frac(x,q,ac=False):
    a=np.abs(x)**2
    if ac:
        a=a.copy();a[0,0]=0
    return float(a[:q,:q].sum()/a.sum()) if a.sum()>0 else None
photo_path=HERE/'originals/photos/canyon-trail.jpg'
source_bytes=photo_path.read_bytes();assert hashlib.sha1(source_bytes).hexdigest()=='715af180dffeca5a9bff1b53e7acf0364c3c8468'
photo=Image.open(photo_path).convert('RGB');assert photo.size==(324,432)
gray=np.asarray(photo.convert('L'),dtype=float)
cx,cy=150,260
block=gray[cy:cy+8,cx:cx+8]
row=block[0,:];B=U(8);rc=B@row;rr=B.T@rc
assert err(rr,row)<1e-11
x=np.array([1,2,3,4],float);A=U(4);c=A@x
z,Y,rot,c_fft=via_fft(x);raw=raw_dct(x);S=raw/2
kall=np.arange(5);rot_all=Y[:5]*np.exp(-1j*np.pi*kall/8)
assert err(c,c_fft)<1e-12
assert np.max(np.abs(rot_all.imag))<1e-12 and abs(Y[4])<1e-12
assert err(raw,rot.real)<1e-12
G=A@A.T
contrib=c[:,None]*A
assert err(contrib.sum(axis=0),x)<1e-12
# 2D independent check; center samples by 128 for this block only.
X=block-128
R=X@B.T;C=B@R;full=B.T@C@B
assert err(C,dctn(X,type=2,norm='ortho'))<1e-11
assert err(full,X)<1e-11
recons={}
for q in [1,2,4,8]:
    trunc=np.zeros_like(C);trunc[:q,:q]=C[:q,:q]
    recon=B.T@trunc@B+128
    recons[q]=dict(matrix=recon,rmse=rmse(recon,block),retained_total=frac(C,q),retained_ac=frac(C,q,True))
    assert abs(energy(recon-block)-(energy(C)-energy(trunc)))<1e-8
# Synthetic comparison: smooth 2D gradient, random mean-zero-like texture,
# and exact high-frequency basis outer product. Compare identical nested masks.
yy,xx=np.indices((8,8));grad=2.0*(xx-3.5)+3.0*(yy-3.5)
noise=rng.normal(0,1,(8,8));noise-=noise.mean()
mode=np.outer(B[7],B[7])*20
cases={}
for name,mat in [('photo',X),('gradient',grad),('noise',noise),('high_mode',mode)]:
    cc=B@mat@B.T;cases[name]=dict(X=mat,C=cc,total=energy(cc),low_tot=frac(cc,2),low_ac=frac(cc,2,True),low4_ac=frac(cc,4,True))
assert cases['high_mode']['low_tot']<1e-25
# Type I endpoint extension example; DCT-III raw inverse scale 2N.
dct1ext=np.r_[x,x[-2:0:-1]]
assert err(np.fft.fft(dct1ext).real[:4],dct(x,type=1))<1e-12
raw3=dct(raw,type=3,norm='backward')
assert err(raw3,2*len(x)*x)<1e-12
assert err(idct(c,type=2,norm='ortho'),x)<1e-12
# Seeded independent FFT/SciPy/matrix, energy identity and recovery audits.
audits=[]
for N in [1,2,3,4,5,8,9,15,16,31,32,63,64,127,128]:
    T=U(N);g=err(T@T.T,np.eye(N));q=dict(N=N,cases=24,gram=g,fft=0.,scipy=0.,raw_fft=0.,scipy_raw=0.,rot_imag=0.,nyquist=0.,roundtrip=0.,scipy_inverse=0.,parseval=0.)
    for _ in range(24):
        v=rng.normal(0,80,N);t=T@v;e,ff,rz,cv=via_fft(v);rawv=raw_dct(v)
        q['fft']=max(q['fft'],err(cv,t));q['scipy']=max(q['scipy'],err(dct(v,type=2,norm='ortho'),t));q['raw_fft']=max(q['raw_fft'],err(rawv,rz.real));q['scipy_raw']=max(q['scipy_raw'],err(rawv,dct(v,type=2,norm='backward',orthogonalize=False)));q['rot_imag']=max(q['rot_imag'],float(np.max(np.abs(rz.imag))));q['nyquist']=max(q['nyquist'],abs(ff[N]));q['roundtrip']=max(q['roundtrip'],err(T.T@t,v));q['scipy_inverse']=max(q['scipy_inverse'],err(idct(t,type=2,norm='ortho'),v));q['parseval']=max(q['parseval'],abs(energy(v)-energy(t))/max(energy(v),1e-30))
    assert g<1e-12 and max(q[k] for k in ['fft','scipy','roundtrip','scipy_inverse'])<1e-9 and max(q[k] for k in ['raw_fft','scipy_raw','rot_imag','nyquist'])<1e-8 and q['parseval']<1e-12,q
    audits.append(q)
audits2=[]
for h,w in [(1,1),(1,8),(3,5),(8,8),(7,9),(16,8),(17,19)]:
    V,W=U(h),U(w);maxx=maxs=maxp=0.
    for _ in range(20):
        v=rng.normal(0,80,(h,w));f=V@v@W.T
        maxx=max(maxx,err(V.T@f@W,v));maxs=max(maxs,err(f,dctn(v,type=2,norm='ortho')));maxp=max(maxp,abs(energy(v)-energy(f))/max(energy(v),1e-30))
    assert maxx<1e-9 and maxs<1e-9 and maxp<1e-12
    audits2.append(dict(h=h,w=w,cases=20,roundtrip=maxx,scipy=maxs,parseval=maxp))
def simpleize(x):
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,np.floating):return float(x)
    if isinstance(x,np.integer):return int(x)
    if isinstance(x,dict):return {str(k):simpleize(v) for k,v in x.items()}
    if isinstance(x,list):return [simpleize(v) for v in x]
    return x
res=simpleize(dict(scope='Orthonormal real DCT-II of finite real samples, no quantization unless explicitly discarding coefficients. DFT forward no normalization, inverse 1/L, 2N half-sample reflected sequence. Gray code values, illustrative block center subtraction 128; no hardware codec test.',python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,seed=SEED,photo=dict(sha1=hashlib.sha1(source_bytes).hexdigest(),size=list(photo.size),crop_xy=[cx,cy],block=block,row=row,row_coeff=rc,row_recon=rr,row_error=err(row,rr)),hand=dict(x=x,extension=z,Y_real=Y.real,Y_imag=Y.imag,rot_real=rot_all.real,rot_imag=rot_all.imag,S=S,raw=raw,U=A,gram=G,c=c,contributions=contrib,raw_type3=raw3,full_error=err(A.T@c,x)),block=dict(X=X,row_transform=R,C=C,full_error=err(full,X),energy_input=energy(X),energy_coeff=energy(C),recons=recons),compaction=cases,audits=audits,audits2=audits2))
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(dict(hand=res['hand'],photo={k:v for k,v in res['photo'].items() if k!='block'},block={q:{k:v for k,v in r.items() if k!='matrix'} for q,r in res['block']['recons'].items()},compaction={k:{i:v for i,v in r.items() if i not in ['X','C']} for k,r in res['compaction'].items()},audits=audits,audits2=audits2),ensure_ascii=False,indent=2))

W=960;BG='#f8fafc';INK='#172b42';GRAY='#405771';BLUE='#104a95';ORANGE='#a93d08';GREEN='#08684e';PALE='#e7edf5';GRID='#9aafc4';PURPLE='#72398c'
FONT=next(p for p in [os.getenv('DCT_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if p and Path(p).is_file())
INDEX=int(os.getenv('DCT_FONT_INDEX','2'));CMAP=TTFont(FONT,fontNumber=INDEX).getBestCmap()
def rgb(c):return tuple(int(c[i:i+2],16) for i in (1,3,5)) if isinstance(c,str) else c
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
        for p in self.boxes:assert min(b[2],p[2])<=max(b[0],p[0]) or min(b[3],p[3])<=max(b[1],p[1]),(t,b,p)
        assert contrast(color,back)>=4.5,(color,back)
        before=self.im.crop(b).tobytes();self.d.text((x,y),t,fill=color,font=font,anchor=anchor);assert self.im.crop(b).tobytes()!=before,t
        self.boxes.append(b)
    def note(self,t,color=INK):
        self.txt(35,self.y,t,35,color);self.y+=56
    def line(self,xy,color=GRID,width=4):self.d.line(xy,fill=color,width=width)
    def table(self,heads,rows,widths):
        for i,row in enumerate([heads]+rows):
            x0=35;back=PALE if i%2 else BG
            if i%2:self.d.rectangle((35,self.y-3,925,self.y+52),fill=back)
            for t,ww in zip(row,widths):
                self.txt(x0+8,self.y,t,34,BLUE if i==0 else INK,back=back,frame=(x0,self.y-6,x0+ww,self.y+55));x0+=ww
            self.y+=64
    def pixelstrip(self,a):
        cell=108
        for i,v in enumerate(a):
            q=int(np.clip(round(v),0,255));x0=48+i*cell
            self.d.rectangle((x0,self.y,x0+cell-2,self.y+78),fill=(q,q,q),outline=GRID,width=2)
            self.txt(x0+cell/2,self.y+87,str(int(round(v))),34,INK,'mt')
        self.y+=142
    def plot(self,series,xlim,ylim,xticks,yticks,xlabel,ylabel,height=290,stem=False):
        self.note(ylabel,GRAY);L,R=145,915;T,Bb=self.y+20,self.y+height
        xx=lambda x:L+(x-xlim[0])/(xlim[1]-xlim[0])*(R-L)
        yy=lambda y:Bb-(y-ylim[0])/(ylim[1]-ylim[0])*(Bb-T)
        for v,t in yticks:
            y=yy(v);self.line([(L,y),(R,y)],GRID,2);self.txt(L-12,y,t,34,GRAY,'rm')
        for v,t in xticks:
            x=xx(v);self.line([(x,T),(x,Bb)],GRID,2);self.txt(x,Bb+20,t,34,GRAY,'mt')
        self.line([(L,T),(L,Bb),(R,Bb)],INK,3)
        for a,b,color in series:
            assert np.all(np.asarray(a)>=xlim[0]-1e-9) and np.all(np.asarray(a)<=xlim[1]+1e-9)
            assert np.all(np.asarray(b)>=ylim[0]-1e-9) and np.all(np.asarray(b)<=ylim[1]+1e-9)
            pts=[(xx(v),yy(q)) for v,q in zip(a,b)]
            self.line(pts,color,5)
            if stem and (len(series)==1 or color!=GRID):
                for x,y in pts:self.d.ellipse((x-7,y-7,x+7,y+7),fill=color)
        self.y=Bb+72;self.txt(535,self.y,xlabel,35,GRAY,'mt');self.y+=63
    def key(self,t,color):
        self.line([(35,self.y+24),(100,self.y+24)],color,7)
        self.txt(122,self.y,t,35,color);self.y+=55
    def panel(self,mat,label,mode='gray',lim=None,side=320):
        self.note(label)
        im=render_matrix(mat,mode,lim,side)
        x0=(W-side)//2;self.im.paste(im,(x0,self.y));self.y+=side+20
    def save(self,n,role,type_='原创数学示意与实际数值计算'):
        h=self.y+22;assert max(b[3] for b in self.boxes)<h<=3800
        p=f'assets/{n:02}.png';self.im.crop((0,0,W,h)).save(HERE/p)
        meta.append(dict(path=p,type=type_,role=role,width=W,height=h,minimum_font_px=34))
def tick(v):return [(q,str(q)) for q in v]
def signed(v,lim):
    v=float(np.clip(v/lim,-1,1)) if lim else 0
    rgb0=np.array([240,243,247]);col=np.array([16,74,149] if v>=0 else [169,61,8])
    return tuple(int(q) for q in rgb0+(col-rgb0)*abs(v))
def render_matrix(mat,mode='gray',lim=None,side=320):
    v=np.asarray(mat);h,w=v.shape
    if mode=='gray':
        pix=np.round(np.clip(v,0,255)).astype('uint8');im=Image.fromarray(pix,'L').convert('RGB')
    else:
        if lim is None:lim=max(float(np.max(np.abs(v))),1e-15)
        im=Image.new('RGB',(w,h));im.putdata([signed(a,lim) for a in v.ravel()])
    return im.resize((side,side),Image.Resampling.NEAREST)
def pairs(f,items,mode='gray',lim=None,side=390):
    for i in range(0,len(items),2):
        chunk=items[i:i+2]
        for j,(lab,mat) in enumerate(chunk):
            off=40+j*450;f.txt(off,f.y,lab,35,INK)
            f.im.paste(render_matrix(mat,mode,lim,side),(off,f.y+58))
        f.y+=side+78
# 1 opener 8 pixel row and exact coefficients.
f=Sheet('八个真实像素，变成八个余弦系数','NPS 峡谷步道照片灰度码值；未量化')
f.note('原始像素行');f.pixelstrip(row)
f.table(['系数','实算数值','系数','实算数值'],[[f'c{i}',f'{rc[i]:.4f}',f'c{i+4}',f'{rc[i+4]:.4f}'] for i in range(4)],[165,280,165,280])
f.note('保留全部系数后逆变换（显示取整）');f.pixelstrip(rr)
f.note(f'还原最大误差 {err(rr,row):.2e}')
f.save(1,'真实像素行、系数与完整逆变换入口','NPS公版照片像素的实际计算衍生')
# 2 original crop coordinates.
f=Sheet('这些数字来自照片中的哪一点？','National Park Service，2005，美国公版')
pic=photo.resize((486,648),Image.Resampling.LANCZOS);ox=237;oy=f.y
f.im.paste(pic,(ox,oy));f.d.rectangle((ox+cx*1.5,oy+cy*1.5,ox+(cx+8)*1.5,oy+(cy+8)*1.5),outline='#ff7b26',width=4)
f.y=oy+665;f.note('橙框左上角：x=150，y=260（从零计）')
f.note('8×8 灰度块最近邻放大，蓝框为首行')
side=320;start=(W-side)//2;f.im.paste(render_matrix(block,side=side),(start,f.y))
f.d.rectangle((start,f.y,start+side-1,f.y+side/8-1),outline='#006eed',width=4)
f.y+=side+15;f.note('首行恰好对应图1的八个数')
f.save(2,'原照片与块坐标、首行位置','NPS公版原照片及真实灰度裁切')
# 3 direct periodic repetition vs mirror repeat of 4
f=Sheet('两种延拓，边界处的连接方式不同','人工四点输入 [1,2,3,4] 的数学延拓')
f.key('直接重复原序列',ORANGE)
f.plot([(np.arange(16),np.tile(x,4),ORANGE)],(0,15),(0,4.5),tick([0,4,8,12,15]),tick([0,2,4]),'延拓后的样本下标','数值',height=245,stem=True)
f.key('镜像再重复',BLUE)
f.plot([(np.arange(16),np.tile(z,2),BLUE)],(0,15),(0,4.5),tick([0,4,8,12,15]),tick([0,2,4]),'延拓后的样本下标','数值',height=245,stem=True)
f.note('镜像连接处重复端点，而非首尾跳回')
f.save(3,'直接周期延拓与半采样镜像延拓')
# 4 mirror axes pairing
f=Sheet('镜面在两个采样点之间','四点扩展为八点；轴为 -0.5 和 3.5')
base=f.y+290;pos=lambda n:90+n*110
for i,v in enumerate(z):
    px=pos(i);f.d.ellipse((px-16,base-16,px+16,base+16),fill=BLUE if i<4 else ORANGE)
    f.txt(px,base+28,str(int(v)),36,INK,'mt');f.txt(px,base+80,str(i),34,GRAY,'mt')
for i in range(4):
    px,qx=pos(i),pos(7-i);y0=base-45-(3-i)*48
    f.line([(px,base-18),(px,y0),(qx,y0),(qx,base-18)],GRID,4)
for val in [-.5,3.5]:
    px=pos(val);f.line([(px,base-255),(px,base+5)],ORANGE,3)
f.y=base+138
f.note('蓝：原始样本；橙：镜像样本')
f.note('配对下标 n 与 7-n，值相等')
f.save(4,'半采样对称轴与镜像下标映射')
# 5 phasor geometry k=n=1, N=4
f=Sheet('一对复数箭头，相加后方向偏了半格','N=4，k=1，原样本编号 n=1')
cx0,cy0,r=480,f.y+280,220
f.d.ellipse((cx0-r,cy0-r,cx0+r,cy0+r),outline=GRID,width=3)
f.line([(cx0-r-25,cy0),(cx0+r+25,cy0)],GRID,3);f.line([(cx0,cy0-r-25),(cx0,cy0+r+25)],GRID,3)
for ang,length,col in [(-np.pi/4,1,BLUE),(np.pi/2,1,ORANGE),(np.pi/8,2*np.cos(3*np.pi/8),GREEN)]:
    ex=cx0+r*length*np.cos(ang);ey=cy0-r*length*np.sin(ang)
    f.line([(cx0,cy0),(ex,ey)],col,8);f.d.ellipse((ex-8,ey-8,ex+8,ey+8),fill=col)
f.y=cy0+r+35
f.key('原项角度 -π/4（未乘样本值）',BLUE)
f.key('镜像项角度 π/2',ORANGE)
f.key('合向量角度 π/8，长度约 0.7654',GREEN)
f.note('乘 exp(-jπ/8) 后合向量转到实轴')
f.save(5,'一个DFT镜像对相加后固定相位的复平面解释')
# 6 table complex FFT corrected
f=Sheet('实际八点 DFT，去相位后变成实数','输入 [1,2,3,4,4,3,2,1]')
fmt=lambda q:f'{q:.4f}' if abs(q)>5e-6 else '0.0000'
f.table(['k','Y 实部','Y 虚部','去相位后'],[[str(i),fmt(Y[i].real),fmt(Y[i].imag),fmt(rot_all[i].real)] for i in range(5)],[105,245,245,295])
f.note('乘 exp(-jπk/8)，即去掉固定相位')
f.note('k=4 为零，只需保留 k=0..3')
f.save(6,'实际2N DFT相位旋转与奈奎斯特零点')
# 7 half sample cosine argument
f=Sheet('余弦取样点，是每个小格的中心','N=4、k=1，从位置 n+0.5 取样')
t=np.linspace(0,4,400);v=np.cos(np.pi*t/4);p=np.arange(4)+.5
f.plot([(t,v,GRID),(p,np.cos(np.pi*p/4),BLUE)],(0,4),(-1.1,1.1),tick([0,1,2,3,4]),tick([-1,0,1]),'位置（不是整数下标）','cos(π位置/4)',stem=True)
f.note('灰线：连续余弦；蓝点：实际取样')
f.note('实际位置：0.5、1.5、2.5、3.5')
f.note('不是从余弦的端点 0 与 4 取样')
f.save(7,'半格位置对应DCT-II余弦参数')
# 8 raw basis rows as line samples (four)
f=Sheet('四个原始余弦方向，变化越来越细','N=4；横轴仍为样本下标 0..3')
for k in range(4):
    f.key(f'k={k}',BLUE)
    v=np.cos(np.pi/4*k*(np.arange(4)+.5))
    f.plot([(np.arange(4),v,BLUE)],(0,3),(-1.1,1.1),tick([0,1,2,3]),tick([-1,0,1]),'样本下标','基函数值',height=185,stem=True)
f.save(8,'N4四种独立余弦基的离散形状')
# 9 telescoping identity actual symbolic cancellation
f=Sheet('正负项怎样在求和中逐项抵消？','例：t=π/4；四个相邻正弦差')
f.table(['n','正弦增量'],[[str(n),f'sin({n+1}t) - sin({n}t)'] for n in range(4)],[180,710])
f.note('中间项一正一负，全部消掉')
f.note('只剩 sin(4t)-sin(0)=0',GREEN)
f.note('所以四个半格余弦之和为零')
f.save(9,'余弦求和望远镜恒等式可视化')
# 10 Gram verified with exact rounded values
f=Sheet('归一化之后，四个方向互相垂直','U 与其转置相乘，非对角元素趋近 0')
f.table(['行 / 列','0','1','2','3'],[[str(i)]+[f'{v:.3f}' if abs(v)>1e-10 else '0.000' for v in G[i]] for i in range(4)],[190,175,175,175,175])
f.note(f'单位矩阵最大绝对差 {err(G,np.eye(4)):.2e}')
f.note('对角为自身能量 1；其余为内积 0')
f.save(10,'实际正交矩阵Gram对照')
# 11 hand transform calibration
f=Sheet('把手算和库里的三个约定对齐','四点输入 [1,2,3,4]')
f.table(['k','S 余弦和','2S 原始II','正交系数'],[[str(i),fmt(S[i]),fmt(raw[i]),fmt(c[i])] for i in range(4)],[90,260,260,280])
f.note('直流：S/√N；其余：S√(2/N)')
f.note('原始 2S 不是正交系数')
f.save(11,'真实N4余弦和、FFT原始及正交归一化数值')
# 12 inverse contributions
f=Sheet('把四个余弦方向按系数加起来','表内四位小数仅为显示，实际用双精度')
f.table(['来源','n=0','n=1','n=2','n=3'],[[f'c{k}U{k}']+[fmt(q) for q in contrib[k]] for k in range(4)]+[['加总']+[fmt(q) for q in contrib.sum(axis=0)]],[174,179,179,179,179])
f.note('未删系数，未对系数取整')
f.save(12,'N4逆变换四项贡献逐样本恢复')
# 13 2D row pass and col pass
f=Sheet('二维 DCT 不是把 64 个数排成一长条','原始8×8块，灰度减128后再计算')
f.panel(block,'原灰度块（码值 0..255）')
rlim=float(np.max(np.abs(R)));f.panel(R,f'行变换后：蓝正橙负，模上限 {rlim:.1f}',mode='signed',lim=rlim)
clim=float(np.max(np.abs(C)));f.panel(C,f'再沿列变换：蓝正橙负，模上限 {clim:.1f}',mode='signed',lim=clim)
f.note('每张系数图使用单独标注的颜色尺度')
f.save(13,'真实二维块的可分离两次一维变换','NPS公版照片灰度块与实际变换')
# 14 2D modes
f=Sheet('二维余弦方向：看行、列频率如何组合','同一色标：蓝正、橙负，绝对值上限0.25')
modes=[(0,0),(0,2),(2,0),(2,3)]
pairs(f,[(f'v={v}, u={u}',np.outer(B[v],B[u])) for v,u in modes],'signed',.25,390)
f.note('v 沿竖直方向；u 沿水平方向')
f.save(14,'二维正交余弦基外积的四个模式')
# 15 reconstruction masks actual image block
f=Sheet('少留系数，才开始丢细节','同一 8×8 像素块；只保留左上 q×q')
pairs(f,[(f'q={q}，RMSE {recons[q]["rmse"]:.2f}',recons[q]['matrix']) for q in [1,2,4,8]],'gray',side=390)
f.note('展示灰度裁剪取整；误差用裁剪前实数')
f.note('q=8 为全部系数，只有浮点误差')
f.save(15,'真实灰度块的不同低频保留大小及误差','NPS公版照片计算重建')
# 16 compaction image/counterexamples two blocks and energies
f=Sheet('低频集中并非 DCT 的数学义务','同样 8×8 模型，查看实际系数位置')
lim=max(np.max(np.abs(cases['gradient']['C'])),np.max(np.abs(cases['high_mode']['C'])))
pairs(f,[('平滑斜坡系数',cases['gradient']['C']),('高频基模系数',cases['high_mode']['C'])],'signed',lim,390)
f.note(f'相同色标：蓝正橙负，绝对值上限 {lim:.2f}')
f.note('后者能量集中在右下 (v,u)=(7,7)')
f.save(16,'平滑与纯高频基的能量分布反例')
# 17 different boundary choices schematic
f=Sheet('DCT-I、II、III 的边界约定并不一样','N=4；圆点代表整数下标，竖线代表对称轴')
for label,l,r,notes in [('I 型',0,3,'两轴都在端点样本上，偶对称'),('II 型',-.5,3.5,'两轴都在样本间，偶对称'),('III 型',0,4,'左偶对称，右轴为奇对称')]:
    f.note(label);top=f.y+45
    pos=lambda q:150+q*160
    f.line([(pos(-.5),top),(pos(4),top)],GRID,4)
    for j in range(4):
        px=pos(j);f.d.ellipse((px-10,top-10,px+10,top+10),fill=BLUE)
        f.txt(px,top+25,str(j),35,GRAY,'mt')
    for val,col in [(l,ORANGE),(r,GREEN)]:
        p=pos(val);f.line([(p,top-34),(p,top+13)],col,6)
    f.y=top+82;f.note(notes)
f.note('III 型输入在逆变换语境是系数')
f.save(17,'FFTW约定的DCT-I/II/III输入边界位置')
# 18 formula reconstruction scaling
f=Sheet('未归一化 II 型与 III 型的逆变换缩放','四点算例，未归一化 DCT-II 与 III')
f.table(['n','原输入','III(II(x))','除以 2N'],[[str(i),fmt(x[i]),fmt(raw3[i]),fmt(raw3[i]/8)] for i in range(4)],[105,245,265,275])
f.note('本例 N=4，2N=8')
f.note('正交归一化下逆矩阵直接为 U 的转置')
f.save(18,'DCT-II与III未归一化缩放及正交逆差别')
# 19 audit table representative sizes
f=Sheet('非二次幂长度也能得到一致结果','每个 N 各24个随机向量；共360组')
sel=[a for a in audits if a['N'] in [1,3,8,15,32,127,128]]
f.table(['N','镜像FFT误差','SciPy误差','逆变换误差'],[[str(a['N']),f'{a["fft"]:.1e}',f'{a["scipy"]:.1e}',f'{a["roundtrip"]:.1e}'] for a in sel],[95,280,255,260])
f.note('误差为每组24个向量的最大绝对差')
f.note('另140个不同二维尺寸随机块验证通过')
f.save(19,'实际随机长度包括非二次幂的数值核对')
# 20 energy table AC separate, no deceptive DC
f=Sheet('只看 DC，容易高估低频纹理保留率','比较同一低频区域 v,u < 2 或 < 4')
labs={'photo':'照片块','gradient':'平滑斜坡','noise':'去均值噪声','high_mode':'高频基模'}
f.table(['输入','2×2 总能量','2×2 AC','4×4 AC'],[[labs[k],f'{r["low_tot"]*100:.2f}%',f'{r["low_ac"]*100:.2f}%',f'{r["low4_ac"]*100:.2f}%'] for k,r in cases.items()],[240,240,200,210])
f.note('总能量含 DC；AC 分母与分子均去掉 DC')
f.note('高频基模的低频能量为浮点误差量级')
f.save(20,'四类输入的低频能量比例与DC/AC区别')
assert len(meta)==20
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
for m in meta:
    with Image.open(HERE/m['path']) as im:assert im.size==(m['width'],m['height'])
