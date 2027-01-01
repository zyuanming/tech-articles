"""Regenerate all figures and exact data from any working directory."""
from pathlib import Path
from collections import deque
import hashlib, json, os
import numpy as np
import scipy
from scipy.ndimage import correlate, gaussian_filter, label
from PIL import Image, ImageDraw, ImageFont
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets'
OUT.mkdir(exist_ok=True)
FONT=next((p for p in [os.getenv('CANNY_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if p and Path(p).is_file()),None)
if FONT is None: raise RuntimeError('Chinese font required')
W=960;BG='#f7f5ef';INK='#182e40';BLUE='#1778a5';GREEN='#159b82';ORANGE='#db8334';meta=[]
K=np.array([[-1,0,1],[-2,0,2],[-1,0,1]],float)/8
D=((0,1),(1,1),(1,0),(1,-1))
def stages(I,sigma=1):
    A=gaussian_filter(I,sigma,mode='reflect',truncate=4.0) if sigma else I.copy()
    gx=correlate(A,K,mode='reflect');gy=correlate(A,K.T,mode='reflect')
    m=np.hypot(gx,gy);theta=np.rad2deg(np.arctan2(gy,gx))%180
    bins=np.floor((theta+22.5)/45).astype(int)%4
    n=np.zeros_like(m)
    for b,(dy,dx) in enumerate(D):
        c=m[1:-1,1:-1]
        p=m[1+dy:m.shape[0]-1+dy,1+dx:m.shape[1]-1+dx]
        q=m[1-dy:m.shape[0]-1-dy,1-dx:m.shape[1]-1-dx]
        n[1:-1,1:-1]+=np.where((bins[1:-1,1:-1]==b)&(c>0)&(c>=p)&(c>q),c,0)
    return A,gx,gy,m,n
def trace(n,lo,hi,eight=True):
    assert 0<lo<=hi
    candidate=n>=lo;seeds=n>=hi;found=seeds.copy()
    distance=np.full(n.shape,-1,dtype=int);distance[seeds]=0
    q=deque(map(tuple,np.argwhere(seeds)))
    dirs=[(dy,dx) for dy in (-1,0,1) for dx in (-1,0,1) if (dy or dx) and (eight or abs(dy)+abs(dx)==1)]
    while q:
        y,x=q.popleft()
        for dy,dx in dirs:
            a,b=y+dy,x+dx
            if 0<=a<n.shape[0] and 0<=b<n.shape[1] and candidate[a,b] and not found[a,b]:
                found[a,b]=True;distance[a,b]=distance[y,x]+1;q.append((a,b))
    return found,distance
def color(n,lo,hi):
    a=np.zeros((*n.shape,3),np.uint8)+20
    a[(n>=lo)&(n<hi)]=(219,131,52);a[n>=hi]=(48,177,163)
    return a
def gray(a,hi=1):return np.uint8(np.clip(a/hi,0,1)*255+.5)
def overlay(I,E):
    im=np.repeat(gray(I)[...,None],3,axis=2);im[E]=[16,205,189];return im
class Sheet:
    def __init__(self):
        self.img=Image.new('RGB',(W,5000),BG);self.d=ImageDraw.Draw(self.img);self.y=25;self.boxes=[];self.fonts=[]
    def txt(self,s,x,y,size=41,fill=INK):
        f=ImageFont.truetype(FONT,size);bb=self.d.textbbox((x,y),s,font=f,anchor='lt')
        assert 0<=bb[0]<bb[2]<=W and 0<=bb[1]<bb[3]<=self.img.height,(s,bb)
        assert all(bb[2]<=b[0] or b[2]<=bb[0] or bb[3]<=b[1] or b[3]<=bb[1] for b in self.boxes),(s,bb)
        self.boxes.append(bb);self.fonts.append(size);self.d.text((x,y),s,font=f,fill=fill,anchor='lt')
    def title(self,s):self.txt(s,35,self.y,48);self.y+=85
    def panel(self,s,a,maxw=880,maxh=None,nearest=True):
        self.txt(s,35,self.y,40);self.y+=65
        i=Image.fromarray(a).convert('RGB');h=round(i.height*maxw/i.width)
        if maxh and h>maxh:h=maxh;maxw=round(i.width*h/i.height)
        i=i.resize((maxw,h),Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS)
        self.img.paste(i,((W-maxw)//2,self.y));self.y+=h+38
    def table(self,a,fmt,kind=None):
        arr=np.asarray(a);rows,cols=arr.shape;size=min(128,880//cols);x=(W-size*cols)//2
        for y in range(rows):
            for c in range(cols):
                v=arr[y,c];s=fmt(v);f=ImageFont.truetype(FONT,34);tw=self.d.textlength(s,font=f);assert tw<size-5,(s,tw,size)
                fill=kind(y,c,v) if kind else '#e2e9ed';xx=x+c*size;yy=self.y+y*size
                self.d.rectangle((xx,yy,xx+size-3,yy+size-3),fill=fill)
                if s.strip():self.txt(s,round(xx+(size-tw)/2),yy+(size-38)//2,34)
        self.y+=rows*size+30
    def chart(self,points,ymax,labels,colors):
        l,t,r,b=110,self.y+30,905,self.y+390
        self.d.line((l,t,l,b,r,b),fill=INK,width=3)
        for val in [0,ymax/2,ymax]:
            yy=int(b-(b-t)*val/ymax);self.d.line((l,yy,r,yy),fill='#d3d8de',width=2)
            self.txt(f'{val:g}',15,max(t-12,yy-15),34)
        for z,col in zip(points,colors):
            xy=[(round(l+(r-l)*j/(len(z)-1)),round(b-(b-t)*v/ymax)) for j,v in enumerate(z)]
            self.d.line(xy,fill=col,width=6)
            for x,y in xy:self.d.ellipse((x-5,y-5,x+5,y+5),fill=col)
        self.y=b+20;self.txt('从左到右：采样位置',l,self.y,37);self.y+=60
        for lab,col in zip(labels,colors):
            self.d.line((35,self.y+17,90,self.y+17),fill=col,width=8);self.txt(lab,110,self.y,37);self.y+=58
    def save(self,n,role):
        h=self.y+2;im=self.img.crop((0,0,W,h));p=OUT/f'{n:02}.png';im.save(p,optimize=True)
        assert all(b[3]<h for b in self.boxes)
        for b in self.boxes:
            a=np.asarray(im.crop(b));assert len(np.unique(a.reshape(-1,3),axis=0))>2,b
        with Image.open(p) as z:assert z.size==(W,h)
        meta.append(dict(path=f'assets/{n:02}.png',type='原创演算图或原照处理结果',role=role,width=W,height=h,minimum_font_px=min(self.fonts)))
source=HERE.parent/'2027-03-09-sobel-scharr/originals/photos/jones-point.jpg'
assert hashlib.sha1(source.read_bytes()).hexdigest()=='c7392271a3d198a7fbf5f428ac310adb322b1a93'
I=np.asarray(Image.open(source).convert('L'),dtype=float)/255
P=stages(I);nm=P[-1];lo=.018;hi=.055;E,dd=trace(nm,lo,hi)
R={'versions':{'numpy':np.__version__,'scipy':scipy.__version__},'source_sha1':hashlib.sha1(source.read_bytes()).hexdigest(),'photo_shape':list(I.shape),'photo_sigma':1,'photo_thresholds':[lo,hi],'photo_candidates':int((nm>=lo).sum()),'photo_seeds':int((nm>=hi).sum()),'photo_retained':int(E.sum())}
s=Sheet();s.title('同一张灯塔照片');s.panel('1961 年原照（灰度显示）',gray(I),nearest=False);s.panel('青色：两道门槛保留下来的像素',overlay(I,E));s.save(1,'真实照片与实际边缘位置')
x=np.array([.2,.2,.2,.2,.8,.8,.8,.8,.8]);zz=np.tile(x,(5,1))
s=Sheet();s.title('像素的数值突然变了');s.panel('左暗右亮，界面是一条竖线',gray(zz),maxh=240);s.chart([x],1,['灰度值（0 为黑，1 为白）'],[BLUE]);s.save(2,'灰度横切面给边缘赋予数值意义')
noise=x.copy();noise[1]=.48;sm=gaussian_filter(noise,1,mode='reflect',truncate=4)
s=Sheet();s.title('平滑降低孤立亮点的影响');s.chart([noise,sm],1,['带一个亮点的灰度','高斯平滑后的灰度'],[ORANGE,BLUE]);s.save(3,'同一条采样线上降噪和模糊的代价')
patch=np.array([[20,20,80],[20,20,80],[20,20,80]])
s=Sheet();s.title('一次手算：横向变化');s.txt('灰度样本（百分之一）',35,s.y,40);s.y+=60;s.table(patch,lambda v:f'{v:d}')
s.txt('Sobel 横向系数（最后除以 8）',35,s.y,40);s.y+=60;s.table((K*8).astype(int),lambda v:f'{v:d}')
s.txt(f'横向结果：{(patch*K).sum():g} / 100 = 0.30',35,s.y,40);s.y+=70;s.save(4,'实际三乘三相关运算手算输入与权重')
Y,X=np.indices((64,64));diag=(X+Y>=64)*.6+.2;a,gx,gy,m,n=stages(diag,1)
s=Sheet();s.title('变化最快的方向不沿轮廓');s.panel('斜线：右下方更亮',gray(diag),maxw=640)
im=Image.fromarray(gray(diag)).convert('RGB').resize((640,640),Image.Resampling.NEAREST);d=ImageDraw.Draw(im)
for x0,y0 in [(200,420),(320,300),(440,180)]:
    d.line((x0,y0,x0+84,y0+84),fill=(245,126,45),width=10);d.polygon([(x0+84,y0+84),(x0+50,y0+74),(x0+74,y0+50)],fill=(245,126,45))
s.panel('橙箭头：朝较亮处的梯度方向',np.asarray(im),maxw=640);s.save(5,'沿斜边的法向梯度而非切线方向')
step=np.tile(np.r_[np.full(8,.2),np.full(9,.8)],(15,1));st=stages(step,1)
s=Sheet();s.title('一条边产生了不止一个响应');s.chart([st[3][7],st[-1][7]],.3,['梯度大小','非极大值抑制后的大小'],[ORANGE,GREEN]);s.save(6,'同一横切面的梯度宽峰与保留峰')
s=Sheet();s.title('沿变化方向比两个邻点');local=np.array([[12,9,3],[8,10,7],[3,4,14]])
s.txt('梯度方向为左右：8、10、7',35,s.y,40);s.y+=65;s.table(local,lambda v:str(v),lambda y,x,v:'#9de1cf' if y==1 else '#e2e9ed');s.txt('10 最大，保留；14 不参与比较',35,s.y,40);s.y+=68;s.save(7,'NMS方向性：不能简单比较八个邻居')
s=Sheet();s.title('斜线的梯度与细化结果');s.panel('细化前：亮表示梯度大',gray(m,.25),maxw=640);s.panel('细化后：峰值仍有强弱',gray(n,.25),maxw=640);s.save(8,'斜线实际数值图，显示四方向量化效果')
G=np.array([[0,0,0,0,0,0,0,0],[0,9,5,0,0,0,0,0],[0,0,0,4,0,0,5,0],[0,0,0,0,4,0,0,5],[0,0,0,0,0,0,0,0]])
L,H=4,8;keep,dist=trace(G,L,H);k4,_=trace(G,L,H,False)
R['toy']={'nms_hundredths':G.tolist(),'low':L,'high':H,'retained':int(keep.sum()),'retained_4':int(k4.sum()),'distance':dist.tolist(),'retained_cells':np.argwhere(keep).tolist()}
s=Sheet();s.title('两条线都含较弱的像素');s.txt('数字是细化后的梯度 × 100',35,s.y,40);s.y+=65;s.table(G,lambda v:str(v),lambda y,x,v:'#a5e5d1' if v>=H else '#f6d6a8' if v>=L else '#e9edf0');s.txt('绿：至少 8；橙：至少 4 但不足 8',35,s.y,40);s.y+=65;s.save(9,'手算候选图和强弱像素分类')
s=Sheet();s.title('从强点出发，逐步扩展');s.txt('数字表示最短步数；空格未到达',35,s.y,40);s.y+=65;s.table(dist,lambda v:str(v) if v>=0 else ' ',lambda y,x,v:'#a5e5d1' if v>=0 else '#e9edf0');s.txt('图 9 右侧的两格未到达',35,s.y,40);s.y+=65;s.save(10,'BFS每个候选首次到达的最短步数')
s=Sheet();s.title('对角线算不算相邻？');s.panel('四邻域：只走上下左右',gray(k4),maxw=770);s.panel('八邻域：还可以走四个斜方向',gray(keep),maxw=770);s.save(11,'同一格阵的4邻域与8邻域追踪差异')
Y,X=np.indices((180,240));contrast=.17+.39/(1+np.exp((Y-65)/10));clean=.22+contrast*(X>=85)+.17*((X-185)**2+(Y-84)**2<26**2)
rng=np.random.default_rng(20270102);real=np.clip(clean+rng.normal(0,.012,clean.shape),0,1);p=stages(real,1);N=p[-1];a=.028;b=.10;high=N>=b;low=N>=a;tr,ds=trace(N,a,b)
roi=np.abs(X-85)<=2;ring=((X-185)**2+(Y-84)**2<29**2)&((X-185)**2+(Y-84)**2>23**2)
def summary(z):return {'pixels':int(z.sum()),'edge_rows':int(np.any(z&roi,axis=1).sum()),'weak_end_rows':int(np.any((z&roi)[110:],axis=1).sum()),'ring_pixels':int((z&ring).sum())}
R['synthetic']={'size':list(real.shape),'seed':20270102,'noise_sigma':.012,'sigma':1,'lo':a,'hi':b,'high_only':summary(high),'low_only':summary(low),'hysteresis':summary(tr),'before_nms':int((p[3]>=a).sum())}
s=Sheet();s.title('合成图片：目标竖边与干扰圆');s.panel('左侧竖边从强对比逐渐变弱',gray(real));s.panel('青线为主边定位区域；橙线为圆环',np.where(roi[...,None],np.array([16,205,189]),np.where(ring[...,None],np.array([219,131,52]),np.repeat(gray(real)[...,None],3,axis=2))).astype('uint8'));s.save(12,'人工输入和指标计算区域')
s=Sheet();s.title('候选保留了强弱差异');s.panel('青色：强种子；橙色：弱候选',color(N,a,b));s.save(13,'合成图实际候选分类，可见弱圆与主边')
s=Sheet();s.title('同一个输入，单门槛怎么选？');s.panel(f'只取高门槛：{summary(high)["weak_end_rows"]} 行弱边',gray(high));s.panel(f'只取低门槛：{summary(low)["ring_pixels"]} 个圆环像素',gray(low));s.save(14,'固定输入单阈值的两个可比较失误')
s=Sheet();s.title('保留能走到强点的弱轮廓');s.panel(f'双门槛：{summary(tr)["weak_end_rows"]} 行弱边',gray(tr));s.save(15,'双阈值的实际合成图输出及末段覆盖')
Ggap=G.copy();Ggap[2,3]=3;Gbridge=G.copy();Gbridge[2,5]=4
for key,z,num,title in [('gap',Ggap,16,'中间掉到下门槛以下'),('bridge',Gbridge,17,'多一个弱点能接通两条线')]:
    zkeep,_=trace(z,L,H);R[key]={'retained':int(zkeep.sum()),'grid':z.tolist()};s=Sheet();s.title(title);s.txt('绿：最后保留；橙：候选但未到达',35,s.y,40);s.y+=65;s.table(z,lambda v:str(v),lambda y,x,v:'#a5e5d1' if zkeep[y,x] else '#f6d6a8' if v>=L else '#e9edf0');s.save(num,'连通性反例：'+key)
stripe=np.zeros((64,64))+.25;stripe[:,30:33]+=.5
z1=stages(stripe,.6);z3=stages(stripe,3);R['stripe']={'peak_sigma_0_6':float(z1[-1].max()),'peak_sigma_3':float(z3[-1].max())}
s=Sheet();s.title('平滑越强，越可能丢掉细线');s.chart([z1[3][30,22:40],z3[3][30,22:40]],.3,['标准差 0.6 像素','标准差 3 像素'],[BLUE,ORANGE]);s.save(18,'固定三像素亮带的梯度幅值随尺度变化')
sl=np.s_[150:410,170:480]
s=Sheet();s.title('回到灯塔：同一处局部');s.panel('原照局部',gray(I[sl]),maxw=760);s.panel('只取高门槛',gray((nm>=hi)[sl]),maxw=760);s.panel('双门槛输出',gray(E[sl]),maxw=760);s.save(19,'真照局部单高与双阈值差异，非分割真值')
R['photo_crop']={'rows':[150,410],'cols':[170,480],'high':int((nm>=hi)[sl].sum()),'retained':int(E[sl].sum())}
rng=np.random.default_rng(123);cases=0
for eight in (False,True):
    S=np.ones((3,3),int) if eight else np.array([[0,1,0],[1,1,1],[0,1,0]])
    for _ in range(100):
        z=rng.integers(0,10,size=(int(rng.integers(1,20)),int(rng.integers(1,20))));found,_=trace(z,4,8,eight)
        lab,_=label(z>=4,S);valid=np.unique(lab[z>=8]);assert np.array_equal(found,np.isin(lab,valid)&(lab>0));cases+=1
R['component_oracle_cases']=cases
(HERE/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(R,ensure_ascii=False,indent=2))

