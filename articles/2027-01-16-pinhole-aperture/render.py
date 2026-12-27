"""Optical pinhole teaching experiment: scalar paraxial Fresnel propagation.
All lengths in mm. The object is a synthetic projected grayscale target.
"""
from pathlib import Path
import hashlib, json, math, numpy as np
from scipy.special import j0,j1
from scipy.signal import fftconvolve
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).parent; A=P/'assets';A.mkdir(exist_ok=True)
BG='#f5f2e9'; INK='#25382e'; GREEN='#23745f'; ORANGE='#bd5e34'; BLUE='#326f99'; GRID='#d9ded5'; WHITE='#fffefa'
W=850; MIN=36
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def f(s=MIN):return ImageFont.truetype(FONT,s,index=2)
def canvas(h):
 im=Image.new('RGB',(W,h),BG);return im,ImageDraw.Draw(im)
def txt(d,p,s,sz=36,col=INK,anchor=None):
 d.text(p,s,font=f(sz),fill=col,anchor=anchor)
def line(d,pts,col=INK,width=5):d.line(pts,fill=col,width=width)
def arrow(d,p,q,col=INK,width=5):
 line(d,[p,q],col,width)
 a=math.atan2(q[1]-p[1],q[0]-p[0])
 d.polygon([q,(q[0]-20*math.cos(a-.45),q[1]-20*math.sin(a-.45)),(q[0]-20*math.cos(a+.45),q[1]-20*math.sin(a+.45))],fill=col)
def dot(d,p,col=ORANGE,r=8):d.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),fill=col)
def title(d,s):txt(d,(35,26),s,44,GREEN)
meta=[]
def save(im,name,role):
 p=A/name;im.save(p,optimize=True);meta.append(dict(path='assets/'+name,width=im.width,height=im.height,min_font_px=MIN,role=role));return p
def paste_gray(im,a,box):
 x,y,w,h=box
 im.paste(Image.fromarray(np.uint8(np.clip(a,0,1)*255+.5)).resize((w,h),Image.Resampling.NEAREST),(x,y))
D=(.08,.22,.8); Z=50; L=.00055; DX=.01
r=np.linspace(0,5.7,2301)
def radial(d,z=Z,l=L):
 a=d/2;rho=np.linspace(0,a,801)
 phase=rho*np.exp(1j*np.pi*rho*rho/(l*z))
 amp=np.trapezoid(j0((2*np.pi/(l*z))*np.outer(r,rho))*phase,rho,axis=1)
 return abs(amp)**2
gx=np.arange(-400,401)*DX;rad=np.hypot(gx[:,None],gx[None,:])
def kernel(d,z=Z,l=L):
 v=np.interp(rad,r,radial(d,z,l),right=0);return v/v.sum()
# A known synthetic target: two groups of bars, asymmetric F and a white dot.
target=np.zeros((208,328))
target[25:183,16:27]=1;target[25:36,16:105]=1;target[96:107,16:82]=1
target[70:82,112:124]=1
for x in range(150,238,22):target[18:90,x:x+11]=1
for x in range(150,238,44):target[118:190,x:x+22]=1
target[25:183,260:288]=1
target[25:183,310:325]=1
def blur(d,z=Z,l=L):return np.clip(fftconvolve(target,kernel(d,z,l),mode='same'),0,1)
br={d:blur(d) for d in D}
# 01: big, useful synthetic result first.
im,g=canvas(1210);title(g,'同一测试图，不同孔径')
paste_gray(im,target,(170,100,500,316));txt(g,(30,107),'原图',36)
for j,d in enumerate(D):
 p=br[d]; x=55+(j%2)*400;y=470+(j//2)*350
 if j==2:x=225
 paste_gray(im,p,(x,y,370,235));txt(g,(x,y+245),f'{d:.2f} mm',38)
txt(g,(425,1173),'同一亮度标尺 · 数值模拟',36,INK,'ms');save(im,'01-comparison.png','开头同输入三种孔径的可见结果')
# 02: inversion rays. Central hole, object arrow and image plane.
im,g=canvas(610);title(g,'光线穿过同一个孔')
line(g,[(50,300),(800,300)],GRID,3)
line(g,[(420,125),(420,280)],INK,14);line(g,[(420,320),(420,505)],INK,14)
line(g,[(755,130),(755,505)],INK,6)
arrow(g,(95,300),(95,120),ORANGE,9)
arrow(g,(755,300),(755,485),ORANGE,9)
line(g,[(95,120),(420,300),(755,485)],ORANGE,5);line(g,[(95,300),(755,300)],GREEN,5)
dot(g,(420,300),GREEN);txt(g,(95,550),'物体',36,INK,'mt');txt(g,(420,550),'小孔',36,INK,'mt');txt(g,(755,550),'像面',36,INK,'mt');save(im,'02-inversion.png','两条直线说明倒像及中心投影')
# 03: finite aperture geometrical spreading.
im,g=canvas(760);title(g,'一个点也会变成一个斑')
for j,a in enumerate((44,14)):
 y=230+j*275
 txt(g,(35,y-108),('大孔','小孔')[j],40)
 dot(g,(65,y),ORANGE,9);line(g,[(370,y-95),(370,y-a)],INK,14);line(g,[(370,y+a),(370,y+95)],INK,14)
 line(g,[(765,y-110),(765,y+110)],INK,5)
 aa=a*(765-65)/(370-65)
 line(g,[(65,y),(370,y-a),(765,y-aa)],ORANGE,4);line(g,[(65,y),(370,y+a),(765,y+aa)],ORANGE,4)
 line(g,[(765,y-aa),(765,y+aa)],ORANGE,13)
 txt(g,(650,y+122),('宽光斑','窄光斑')[j],36,ORANGE,'mt')
txt(g,(425,708),'只考虑直线传播，未计算衍射',36,INK,'mt');save(im,'03-geometric.png','有限孔径的几何光斑随孔径变宽')
# 04: area throughput chart
im,g=canvas(530);title(g,'孔径减半，面积只剩四分之一')
for d,x in ((1,250),(.5,650)):
 rr=120*d
 g.ellipse((x-rr,240-rr,x+rr,240+rr),fill=GREEN)
 txt(g,(x,395),f'直径 {d:g} 倍',38,INK,'mt')
 txt(g,(x,451),f'面积 {d*d:g} 倍',38,ORANGE,'mt')
save(im,'04-area.png','同照度下通光面积的平方关系')
# 05: scalar wave concept, equal-phase source slit qualitative.
im,g=canvas(570);title(g,'波不是只能沿直线走')
for x in (75,150,225):line(g,[(x,115),(x,455)],BLUE,5)
line(g,[(350,95),(350,255)],INK,15);line(g,[(350,315),(350,485)],INK,15)
for rr in (65,125,185,245,305,365,425):
 g.arc((350-rr,285-rr,350+rr,285+rr),-30,30,fill=BLUE,width=5)
txt(g,(115,510),'入射波前',36,BLUE,'mt');txt(g,(640,510),'孔后扩展',36,BLUE,'mt');save(im,'05-wavefront.png','波前扩展概念示意，不是真实波动仿真')
# 06: normalized Airy pattern far-field small circular aperture; first zero.
x=np.linspace(0,4.6,400);q=np.pi*x; airy=np.ones_like(q);airy[1:]=(2*j1(q[1:])/q[1:])**2
im,g=canvas(625);title(g,'圆孔远场衍射：中心亮斑')
xx=np.linspace(-3,3,401);rr=np.hypot(xx[:,None],xx[None,:]);qq=np.pi*rr
pat=np.ones_like(qq);nz=qq>0;pat[nz]=(2*j1(qq[nz])/qq[nz])**2
paste_gray(im,pat**.38,(55,100,360,360))
px0,py0=470,420;pw,ph=330,255
txt(g,(470,100),"归一化强度",36,INK)
line(g,[(px0,py0-ph),(px0,py0),(px0+pw,py0)],INK,4)
line(g,[(px0+pw*(v/4.6),py0-ph*intens) for v,intens in zip(x,airy)],GREEN,5)
z=1.2196699;zx=px0+pw*z/4.6
dot(g,(zx,py0),ORANGE,8);arrow(g,(620,290),(zx,py0-10),ORANGE,4)
txt(g,(620,245),'第一暗环',36,ORANGE,'mt')
txt(g,(635,465),'径向距离 →',36,INK,'mt')
txt(g,(235,490),'增强显示微弱亮环',36,INK,'mt')
txt(g,(425,555),'实际强度曲线在右边',36,INK,'mt');save(im,'06-airy.png','远场 Airy 圆环及第一暗环位置，左侧显示增强')
# 07 Fresnel PSFs. Normalized peak independently, fixed scale.
im,g=canvas(1010);title(g,'用传播积分看三个点扩散斑')
# 81×81 each shows +-0.4mm, same scale for 3
axis=np.arange(-60,61)*DX;rr=np.hypot(axis[:,None],axis[None,:])
for j,d in enumerate(D):
 v=np.interp(rr,r,radial(d));v=v/v.max(); y=120+j*270
 paste_gray(im,v,(50,y,235,235));txt(g,(320,y+32),f'孔径 {d:.2f} mm',39)
 n=d*d/(4*L*Z);txt(g,(320,y+115),f'菲涅耳数 {n:.2f}',36,BLUE)
txt(g,(425,960),'方框宽 1.21 mm · 各自峰值归一',36,INK,'ms');save(im,'07-fresnel-points.png','同样尺度、不同孔径的实际数值传播点扩散图')
# 08 line profile from same simulated target center rows
im,g=canvas(745);title(g,'细条纹还能留下多少起伏？')
left,top,pw,ph=105,157,680,378
txt(g,(105,90),"相对强度",36,INK)
for val in (0,.5,1):
 y=top+ph*(1-val);line(g,[(left,y),(left+pw,y)],GRID,3);txt(g,(left-14,y),f'{val:g}',36,INK,'rm')
start,end=145,244
cols=[ORANGE,GREEN,BLUE]
for d,col in zip(D,cols):
 v=br[d][54,start:end]
 line(g,[(left+pw*i/(len(v)-1),top+ph*(1-e)) for i,e in enumerate(v)],col,5)
for j,(d,col) in enumerate(zip(D,cols)):
 x=30+270*j;line(g,[(x,688),(x+45,688)],col,6);txt(g,(x+55,665),f'{d:.2f} mm',36)
txt(g,(452,575),'水平位置（同一行）',36,INK,'mt');save(im,'08-line-profile.png','同一细条纹横截面保留起伏的实算曲线')
# 09 sweep use contrast max-min on specific middle segment.
ds=np.linspace(.05,.90,18)
def measure(b):
 v=b[54,157:225]
 return float(v.max()-v.min())
contrasts=[measure(blur(float(d))) for d in ds]
im,g=canvas(630);title(g,'不是越小越清楚')
l,t,pw,ph=120,155,670,335
txt(g,(120,85),"亮暗差",36,INK)
for val in (0,.5,1):
 y=t+ph*(1-val);line(g,[(l,y),(l+pw,y)],GRID,3);txt(g,(l-20,y),f'{val:g}',36,INK,'rm')
pts=[(l+pw*(d-ds[0])/(ds[-1]-ds[0]),t+ph*(1-c)) for d,c in zip(ds,contrasts)]
line(g,pts,GREEN,6)
for p in pts:dot(g,p,GREEN,5)
idx=int(np.argmax(contrasts));dot(g,pts[idx],ORANGE,10)
txt(g,(pts[idx][0]+100,pts[idx][1]-70),f"{ds[idx]:.2f} mm / {contrasts[idx]:.3f}",36,ORANGE,"mt")
# show values via separate row
for d in (.05,.45,.9):txt(g,(l+pw*(d-ds[0])/(ds[-1]-ds[0]),510),f'{d:.2f}',36,INK,'mt')
txt(g,(425,575),'横轴：孔径（mm）',40,INK,'mt');save(im,'09-sweep.png','对18个孔径实算，观察指定条纹亮暗差随孔径改变')
# 10 wavelength effect exact first min far-field scaling at same pinhole.
im,g=canvas(550);title(g,'波长更长，远场亮斑更宽')
for j,(lam,col) in enumerate(((.00045,BLUE),(.00065,ORANGE))):
 y=165+j*150;d=.08;a=1.22*lam*Z/d
 g.rounded_rectangle((190,y-34,190+round(390*a/.5),y+34),radius=30,fill=col)
 txt(g,(30,y),f'{lam*1e6:.0f} nm',36,INK,'lm');txt(g,(790,y),f'{a:.3f} mm',36,INK,'rm')
txt(g,(425,480),'远场近似：中心到第一暗环的半径',36,INK,'mt');save(im,'10-wavelength.png','波长变化的远场第一暗环半径，非实测色斑')
# 11 distance: point projection magnification.
im,g=canvas(600);title(g,'改像面距离，投影也跟着变')
line(g,[(35,300),(805,300)],GRID,3)
dot(g,(65,220),ORANGE);line(g,[(335,90),(335,285)],INK,14);line(g,[(335,315),(335,510)],INK,14)
line(g,[(65,220),(335,300),(785,433)],ORANGE,5)
for xpos,col in ((560,GREEN),(785,BLUE)):
 line(g,[(xpos,145),(xpos,510)],col,6)
 yy=300+(xpos-335)*80/270;dot(g,(xpos,yy),col,9)
txt(g,(335,535),'孔',36,INK,'mt');txt(g,(560,535),'25 mm',36,GREEN,'mt');txt(g,(785,535),'50 mm',36,BLUE,'mt')
txt(g,(65,155),'物点',36,ORANGE,'mt');save(im,'11-distance.png','移动像面改变像高；几何模型')
pmeta=[]
for p in sorted((P/'originals/photos').glob('*.jpg')):
 im=Image.open(p);im.verify();pmeta.append(dict(path=p.relative_to(P).as_posix(),width=im.width,height=im.height,role='开放许可真实照片，原件未改',min_font_px=None,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta+pmeta,ensure_ascii=False,indent=2)+'\n')
result=dict(model='paraxial scalar Fresnel, unit-sum PSF, finite sampled support',wavelength_mm=L,z_mm=Z,sample_mm=DX,diameters_mm=ds.tolist(),contrast=contrasts,peak_sampled_diameter=float(ds[idx]),three_contrast={str(d):measure(br[d]) for d in D},support_halfwidth_mm=4.0,airy_radii_mm=[1.22*.00045*Z/.08,1.22*.00065*Z/.08],numpy=np.__version__)
(P/'experiment.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(result)
