"""Ideal monochromatic binary pupil Fourier-optics demonstration; not a calibration of JWST/HST."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json,hashlib
import numpy as np
P=Path(__file__).parent;A=P/'assets';A.mkdir(exist_ok=True)
W=850;BG='#f5f2e8';INK='#26382f';G='#25795e';O='#bf6433';B='#326f98';GRID='#cedbd2';WHITE='#fffefa';LG='#daeadf';BL='#d3e7f3'
def f(s=36):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2)
def t(d,p,s,z=36,col=INK,anchor=None):d.text(p,str(s),font=f(z),fill=col,anchor=anchor)
def c(h,title):
 i=Image.new('RGB',(W,h),BG);d=ImageDraw.Draw(i);t(d,(35,25),title,44,G);return i,d
def l(d,pts,col=INK,w=5):d.line(pts,fill=col,width=w)
def a(d,p,q,col=G,w=5):
 l(d,[p,q],col,w);ang=math.atan2(q[1]-p[1],q[0]-p[0]);d.polygon([q,(q[0]-18*math.cos(ang-.45),q[1]-18*math.sin(ang-.45)),(q[0]-18*math.cos(ang+.45),q[1]-18*math.sin(ang+.45))],fill=col)
meta=[]
def save(i,n,role):
 i.save(A/n,optimize=True);meta.append(dict(path='assets/'+n,width=i.width,height=i.height,min_font_px=36,role=role))
N=512;NFFT=2048;u=(np.arange(N)-N//2)*3/N
X,Y=np.meshgrid(u,-u);R2=X*X+Y*Y
circle=R2<=1
def strip(angle,width=.035,half=False):
 a=math.radians(angle);parallel=X*math.cos(a)+Y*math.sin(a);normal=-X*math.sin(a)+Y*math.cos(a)
 return (np.abs(normal)<width/2)&((parallel>0) if half else np.ones_like(parallel,dtype=bool))
def psf(m):
 pad=(NFFT-N)//2;arr=np.pad(m.astype(float),pad);z=np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(arr)));p=np.abs(z)**2
 return p/p.max()
def central(arr,n):
 k=arr.shape[0]//2;return arr[k-n//2:k+n//2+1,k-n//2:k+n//2+1]
def pic(i,arr,x,y,w,n=801,scale=1,minlog=-7):
 z=central(arr,n);v=np.clip((np.log10(np.maximum(z*scale,10.**minlog))-minlog)/(-minlog),0,1)
 im=Image.fromarray((255*v+.5).astype('uint8')).resize((w,w),Image.Resampling.BILINEAR).convert('RGB')
 i.paste(im,(x,y))
def maskpic(i,m,x,y,w):
 im=Image.fromarray((m*255).astype('uint8')).resize((w,w),Image.Resampling.NEAREST).convert('RGB')
 i.paste(im,(x,y))
def pair(title,mask,output,name,role,n=801):
 i,d=c(650,title);t(d,(225,108),'光瞳（白：有效区）',36,G,'mt');t(d,(625,108),'衍射强度（对数）',36,G,'mt');maskpic(i,mask,45,165,360);pic(i,output,445,165,360,n)
 t(d,(425,593),'单色、理想模型；不是实际望远镜拍摄',36,INK,'ms');save(i,name,role)
circ=psf(circle)
pair('圆形光瞳：点光源也会扩散',circle,circ,'01-circle.png','理想圆孔的真实FFT强度艾里环，无直边定向尖刺',n=151)
# long vertical and short horizontal rectangle, same width .12
rect=(abs(X)<.055)&(abs(Y)<.75)
rot=(abs(Y)<.055)&(abs(X)<.75)
rp=psf(rect);rr=psf(rot)
i,d=c(710,'转动窄缝，衍射方向跟着转')
for j,(mask,out,desc) in enumerate(((rect,rp,'竖直窄缝 → 横向扩展'),(rot,rr,'水平窄缝 → 纵向扩展'))):
 y=112+285*j;t(d,(45,y),desc,37,G);maskpic(i,mask,45,y+55,220);pic(i,out,310,y+55,220,601);t(d,(650,y+155),'对数\n强度',36,INK,'mm')
save(i,'02-slits.png','旋转矩形孔径90度，FFT衍射点扩散方向旋转')
bar=circle&~strip(90,.055);bp=psf(bar)
pair('圆形光瞳加一根竖直挡条',bar,bp,'03-bar.png','竖直细遮挡条形成水平成对尖刺',n=801)
cross=circle&~strip(90,.04)&~strip(0,.04);cp=psf(cross)
pair('两组垂直支撑线：四道尖刺',cross,cp,'04-cross.png','理想圆形加水平竖直支撑，四道衍射尖刺；非Hubble精确模型')
def hexmask(cx,cy,r):
 # vertices on 0,60,... degrees; edge normals 30,90,150
 out=np.ones(X.shape,dtype=bool)
 for a in (30,90,150):
  n=math.radians(a);out &= np.abs((X-cx)*math.cos(n)+(Y-cy)*math.sin(n))<=r*math.cos(math.pi/6)
 return out
he=hexmask(0,0,1);hp=psf(he)
pair('一个六边形，也能出现六道尖刺',he,hp,'05-hex.png','单理想六边形边缘方向导致六个主要尖刺',n=801)
strut_angles=[90,240,-60]
obstruct=np.zeros(X.shape,dtype=bool)
for a0 in strut_angles:obstruct |= strip(a0,.055,half=True)
struts=circle&(R2>.12**2)&~obstruct;sp=psf(struts)
pair('三根支杆的方向，决定另外的尖刺',struts,sp,'06-struts.png','模拟圆形光瞳中三径向支杆及中间遮挡，主方向0/30/150')
seg=np.zeros(X.shape,dtype=bool);centers=[];s=.33
for q in range(-2,3):
 for r in range(-2,3):
  if max(abs(q),abs(r),abs(-q-r))<=2 and (q,r)!=(0,0):
   cx=1.5*s*q;cy=math.sqrt(3)*s*(r+q/2);centers.append((cx,cy));seg|=hexmask(cx,cy,s*.96)
assert len(centers)==18
combo=seg&~obstruct;co=psf(combo)
# 18 segmented no struts on left, same +struts on right with FFT
i,d=c(1090,'把18个理想六边形与支杆合在一起')
for j,(m,p0,label) in enumerate(((seg,psf(seg),'只有18段镜面'),(combo,co,'同一镜面加三根支杆'))):
 y=115+j*450;t(d,(425,y),label,40,G,'mt');maskpic(i,m,45,y+55,360);pic(i,p0,445,y+55,360,801)
t(d,(425,1045),'白色镜面掩膜 / 峰值归一化对数强度',36,INK,'ms')
save(i,'07-combine.png','18六角镜段与三支杆联合实际FFT，对照新增水平轴')
# directional overlay, not measured intensities
i,d=c(805,'六条镜面方向与支杆方向叠合')
cx,cy=425,350
def ray(theta,length,col,w):
 an=math.radians(theta);a(d,(cx,cy),(cx+length*math.cos(an),cy-length*math.sin(an)),col,w)
for an in (30,90,150,210,270,330):ray(an,215,G,9)
for an in (30,150,210,330):ray(an,155,O,5)
for an in (0,180):ray(an,100,O,7)
t(d,(45,615),'绿：镜面边缘引起的6道',36,G)
t(d,(45,671),'橙：支杆引起的6道，4道重合',36,O)
t(d,(425,770),'6 + 6 − 4 = 8 道',42,G,'ms')
save(i,'08-directions.png','角度示意，箭头长度不是测量强度；6+6-4=8方向')
i,d=c(655,'同一光学系统，只改变源的亮度')
t(d,(225,110),'源亮度1',38,G,'mt');t(d,(625,110),'源亮度1/100',38,G,'mt')
pic(i,co,45,165,360,801,scale=1);pic(i,co,445,165,360,801,scale=.01)
t(d,(425,600),'相同显示下限；不是重新各自归一化',36,INK,'ms')
save(i,'09-brightness.png','同一PSF按源亮度缩放，共用对数显示范围，弱尖刺较暗')
photos={'hh.jpg':('https://esawebb.org/images/weic2319a/','NASA, ESA, CSA, J. DePasquale (STScI)','CC BY 4.0 ESA/Webb','HH46/47 NIRCam观测屏幕版，真实亮星尖刺'),
'hubble.jpg':('https://esahubble.org/images/potw2304a/','ESA/Hubble & NASA, J. Bally, M. Robberto','CC BY 4.0 ESA/Hubble','V372 Orionis真实观测屏幕版四道尖刺'),
'neptune.jpg':('https://esawebb.org/images/weic2214b/','NASA, ESA, CSA, and STScI','CC BY 4.0 ESA/Webb','Neptune NIRCam官方标注版的Triton'),
'mirror18.jpg':('https://commons.wikimedia.org/wiki/File:James_Webb_Space_Telescope_18_mirrors.jpg','NASA/Chris Gunn','Public Domain NASA','2016安装完18块镜面的真实照片'),
'segment.jpg':('https://commons.wikimedia.org/wiki/File:James_Webb_Space_Telescope_Mirror30.jpg','NASA/Drew Noel','Public Domain NASA','2010年镀金EDU单镜段工程设计单元，非飞行镜段'),
'ote.jpg':('https://commons.wikimedia.org/wiki/File:Ote1jwst.jpg','NASA（原网站OTE图，具体作者未注明）','Public Domain NASA','官方旧版OTE光学组件分解示意图')}
for name,(src,author,license,role) in photos.items():
 p=P/'originals/photos'/name;im=Image.open(p);meta.append(dict(path=str(p.relative_to(P)),width=im.width,height=im.height,role=role,source=src,author=author,license=license,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
crop=Image.open(P/'originals/photos/hh.jpg').crop((717,380,957,620)).resize((720,720),Image.Resampling.NEAREST)
crop.save(A/'00-hh-closeup.png',optimize=True)
meta.append(dict(path='assets/00-hh-closeup.png',width=720,height=720,source='https://esawebb.org/images/weic2319a/',author='NASA, ESA, CSA, J. DePasquale (STScI)',license='CC BY 4.0 ESA/Webb',role='原HH真实影像亮星局部放大，具体裁剪(717,380,957,620)，3倍最近邻；未增强亮度',sha256=hashlib.sha256((A/'00-hh-closeup.png').read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
def anisotropy(p0):
 # samples on same 60-pixel radius. average +-1 in angle, radius 50..100, no claim power calibration
 val={}
 for ang in (0,15,30,45,60,75,90,105,120,135,150,165):
  vv=[]
  for r in range(40,101):
   a=math.radians(ang);x=round(NFFT/2+r*math.cos(a));y=round(NFFT/2-r*math.sin(a));vv.append(float(p0[y,x]))
  val[str(ang)]=float(np.mean(vv))
 return val
masks={'circle':circle,'vertical_slit':rect,'horizontal_slit':rot,'vertical_bar':bar,'cross':cross,'hex':he,'struts':struts,'segments':seg,'combined':combo}
(P/'experiment.json').write_text(json.dumps(dict(grid=N,fft_grid=NFFT,extent=3,segment_centers=centers,segment_r=s*.96,strut_angles=strut_angles,strut_width=.055,display_log_floor=-7,models={k:{'pupil_open_pixels':int(m.sum()),'pupil_sha256':hashlib.sha256(m.astype('uint8').tobytes()).hexdigest(),'normalized_peak':float(psf(m).max()),'angular_ring_means':anisotropy(psf(m))} for k,m in masks.items()}),ensure_ascii=False,indent=2)+'\n')
