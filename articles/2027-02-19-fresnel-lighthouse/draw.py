from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json,numpy as np
p=Path(__file__).parent;meta=[];ink='#263d4b';blue='#2c8495';amber='#e6a74b';white='#faf6eb';glass='#b1dbdd';gray='#c4d2cf';red='#b24a3c'
def begin(title,h=640):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),white);d=ImageDraw.Draw(im);tx(450,32,title,42,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def ln(a,b,c=ink,w=4):d.line([a,b],fill=c,width=w)
def disc(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def poly(pts,c,outline=None):d.polygon(pts,fill=c,outline=outline)
def save(i,role):
 f=f'assets/{i:02}.png';im.save(p/f);meta.append(dict(path=f,width=900,height=H,min_font_px=34,role=role))
R=100;A=80;base=4;f=200;n=1.5
def z(r):return math.sqrt(R*R-r*r)
def thick(r):return base+z(r)-z(A)
def step(r):
 end=min(A,20*(math.floor(r/20)+1));return base+z(r)-z(end)
def V(a,b):
 return 2*math.pi*((base-z(b))*(b*b-a*a)/2+(z(a)**3-z(b)**3)/3)
v_full=V(0,A);vols=[V(a,a+20) for a in range(0,A,20)];v_step=sum(vols)
def angles(y):
 theta=math.atan(y/f);beta=math.asin(math.sin(theta)/n);gamma=math.atan2(n*math.sin(beta),n*math.cos(beta)-1);out=gamma+math.asin(n*math.sin(beta-gamma));return [math.degrees(x) for x in (theta,beta,gamma,out)]
rays={y:angles(y) for y in [0,20,40,60,80]}
begin('普通灯向很多方向发光')
disc(450,315,30,amber)
for i in range(24):
 a=2*math.pi*i/24;ln((450+42*math.cos(a),315+42*math.sin(a)),(450+235*math.cos(a),315+235*math.sin(a)),amber,5)
tx(450,595,'在没有透镜的模型里，光向多个方向散开');save(1,'点源多方向发光模型')
begin('把不同方向的光变成近似平行光')
disc(110,320,20,amber)
for y in [160,220,270,320,370,420,480]:
 ln((110,320),(455,y),amber,5);ln((455,y),(840,y),blue,5)
d.ellipse((415,126,495,514),outline=ink,width=7)
tx(450,570,'点源位于理想透镜焦点；右侧是平行光',34);save(2,'聚光准直模型')
begin('玻璃的边缘倾斜程度决定折射',680)
theta,beta,gamma,out=map(math.radians,rays[80])
O=(510,385);L=280
# air/glass boundary first, exit facet ideal point
a=(510-200*math.sin(gamma),385-200*math.cos(gamma));b=(510+200*math.sin(gamma),385+200*math.cos(gamma))
poly([(305,a[1]),a,b,(305,b[1])],glass)
ln((305,a[1]),(305,b[1]),ink,5)
ln(a,b,ink,5)
ln((510,385),(843,385),blue,6)
ln((305,385+205*math.tan(beta)),O,amber,6)
ln((95,385+205*math.tan(beta)+210*math.tan(theta)),(305,385+205*math.tan(beta)),amber,6)
ln(O,(510+L*math.cos(gamma),385-L*math.sin(gamma)),red,4)
entry=(305,385+205*math.tan(beta));ln((entry[0]-84,entry[1]),(entry[0]+75,entry[1]),red,3)
tx(214,379,'入口法线',34,red);tx(402,196,'玻璃');tx(714,470,'出射光');tx(722,200,'出射面法线',34,red);tx(100,562,'空气')
poly([(833,385),(810,374),(810,396)],blue)
tx(450,632,'光从空气入玻璃，再由倾斜面折回空气',34);save(3,'两界面折射光路示意')
begin('同一盏灯，光线高度越大越斜',650)
for y in [0,20,40,60,80]:
 yy=490-y*2;ln((105,490),(505,yy),amber,5);tx(700,yy,f'{y} mm / {rays[y][0]:.2f}°',34)
ln((505,285),(505,500),ink,4);disc(105,490,17,amber);tx(305,545,'距离200 mm');tx(450,610,'右列：入口高度／入射角',34);save(4,'焦点距离与各高度入射角')
begin('每一处需要不同斜率',670)
for i,y in enumerate([20,40,60,80]):
 xx=133+i*211;ga=math.radians(rays[y][2]);be=math.radians(rays[y][1]);o=(xx+5,315);a=(o[0]-105*math.sin(ga),o[1]-105*math.cos(ga));b=(o[0]+105*math.sin(ga),o[1]+105*math.cos(ga))
 poly([(xx-76,a[1]),a,b,(xx-76,b[1])],glass,ink)
 ln((xx-76,315+81*math.tan(be)),o,amber,5);ln(o,(xx+94,315),blue,5)
 ln(o,(o[0]+79*math.cos(ga),o[1]-79*math.sin(ga)),red,3)
 tx(xx,530,f'{y} mm');tx(xx,578,f'{rays[y][2]:.2f}°',34)
tx(450,630,'橙：玻璃内光；蓝：出射；红：法线',34);save(5,'四位置出口法线计算')
begin('厚透镜的中间，其实是大量玻璃',670)
def pts_profile(fn,lo,hi,x0,y0,sx=7,sy=2.5):
 return [(x0+fn(abs(r))*sx,y0-r*sy) for r in np.linspace(lo,hi,161)]
x0=245;y0=340
poly([(x0,y0+A*2.5)]+pts_profile(thick,-A,A,x0,y0)+[(x0,y0-A*2.5)],glass,ink)
ln((x0,340),(x0+thick(0)*7,340),red,4);tx(450,310,'44 mm');tx(450,568,'模型半径80 mm，曲率半径100 mm，边厚4 mm');tx(450,614,'厚度方向放大2.8倍',34)
save(6,'球面厚透镜截面与实际尺寸比例')
begin('按半径每20 mm分区',670)
for i,a in enumerate(range(0,A,20)):
 b=a+20
 for side in [-1,1]:
  rs=np.linspace(a,b,50)*side
  pts=[(245+thick(abs(r))*7,340-r*2.5) for r in rs]
  poly([(245,340-rs[0]*2.5)]+pts+[(245,340-rs[-1]*2.5)],[glass,'#93cbd0','#68aebd','#488fa5'][i],ink)
tx(450,596,'中心圆盘+三个环（厚度方向放大2.8倍）',34);save(7,'厚透镜的四个同心环分区')
begin('每一环向基底移近，保留曲面斜率',670)
for i,a in enumerate(range(0,A,20)):
 b=a+20
 for side in [-1,1]:
  rs=np.linspace(a,b,50)*side;pts=[(245+(base+z(abs(r))-z(b))*7,340-r*2.5) for r in rs]
  poly([(245,340-rs[0]*2.5)]+pts+[(245,340-rs[-1]*2.5)],[glass,'#93cbd0','#68aebd','#488fa5'][i],ink)
tx(450,596,'削薄截面模型（厚度方向放大2.8倍）',34);save(8,'分区移动保持局部表面斜率')
begin('从正面看，这些台阶就变成圆环')
for i in range(4,0,-1):
 rad=52*i;d.ellipse((450-rad,325-rad,450+rad,325+rad),fill=[glass,'#93cbd0','#68aebd','#488fa5'][i-1],outline=ink,width=5)
tx(450,592,'中心是圆盘，外面三环是台阶边界',34);save(9,'旋转对称表面圆环')
begin('模型中实际减少了多少玻璃？',680)
for y,val,label in [(240,v_full,'连续球面'),(405,v_step,'四环台阶')]:
 tx(130,y,label);w=395*val/v_full;d.rectangle((260,y-40,260+w,y+40),fill=blue if y>300 else amber);tx(775,y,f'{val/1000:.1f} cm³')
tx(450,570,f'体积减少{100*(1-v_step/v_full):.1f}%；不包含支架和透镜之间的缝',34);save(10,'旋转积分计算模型玻璃体积')
begin('点光源不在焦点，会有不同出射方向',650)
for y in [165,235,305,375,445]:
 ln((110,305),(450,y),amber,5);ln((450,y),(830,y+(y-305)*0.27),blue,5)
ln((450,115),(450,500),ink,5);disc(110,305,20,amber);disc(55,305,9,red);tx(62,245,'焦点',34,red);ln((55,305),(450,305),gray,2);tx(450,575,'光源位于焦点和镜片之间，出射发散',34);save(11,'理想薄透镜光源近于焦点时发散')
begin('旋转透镜组，光束会扫过海面',660)
disc(450,325,40,amber)
for ang in [0,math.pi/2,math.pi,3*math.pi/2]:
 a=(450+70*math.cos(ang),325+70*math.sin(ang));b=(450+240*math.cos(ang-.16),325+240*math.sin(ang-.16));c=(450+240*math.cos(ang+.16),325+240*math.sin(ang+.16));poly([a,b,c],amber)
d.arc((280,155,620,495),30,315,fill=blue,width=5);poly([(597,202),(574,187),(582,215)],blue)
tx(450,586,'四面集中光束的示意；不是所有灯塔都旋转',34);save(12,'四面闪光透镜的俯视演示')
for filename,role in [('cape.jpg','真实Cape Willoughby透镜'),('ganot.png','1872年Ganot灯塔光路图'),('jones.jpg','Jones Point五等透镜照片')]:
 q=p/'originals/photos'/filename
 im=Image.open(q);meta.append(dict(path=str(q.relative_to(p)),width=im.width,height=im.height,role=role))
(p/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(p/'calculation.json').write_text(json.dumps(dict(radius_mm=A,curvature_mm=R,base_mm=base,n=n,f_mm=f,continuous_mm3=v_full,ring_volumes_mm3=vols,stepped_mm3=v_step,angles_deg=rays),indent=2)+'\n')
