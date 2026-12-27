"""Periodic grating and sampling experiments; not camera sensor measurements."""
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
def grating(w,h,p,theta=0,phase=0):
 yy,xx=np.mgrid[:h,:w];x=(xx-w/2)*math.cos(theta)+(yy-h/2)*math.sin(theta)
 return .5+.5*np.cos(2*np.pi*x/p+phase)
def pic(d,i,arr,x,y,w,h=None):
 data=np.uint8(np.clip(arr,0,1)*255+.5);v=Image.fromarray(data).convert('RGB');v=v.resize((w,h or arr.shape[0]),Image.Resampling.NEAREST);i.paste(v,(x,y))
def bar(d,x1,x2,y,label):
 l(d,[(x1,y),(x2,y)],O,4);l(d,[(x1,y-12),(x1,y+12)],O,4);l(d,[(x2,y-12),(x2,y+12)],O,4);t(d,((x1+x2)/2,y+16),label,36,O,'mt')
# two individual gratings and result use same physical units
w,h=768,220;g1=grating(w,h,12);g2=grating(w,h,13);prod=g1*g2
i,d=c(700,'原本只有细纹，叠成宽带')
for j,(arr,label) in enumerate([(g1,'单层：间距12像素'),(g2,'单层：间距13像素')]):
 y=116+140*j;t(d,(40,y),label,36,INK);pic(d,i,arr,40,y+52,768,70)
t(d,(40,410),'相乘后的透光率示意',36,INK);pic(d,i,prod,40,465,768,187)
save(i,'01-grating.png','同一像素尺度真实数组，单层对照与相乘后的低频纹')
i,d=c(540,'一根根线的位置逐渐分开')
for j,p in enumerate((12,13)):
 y=150+j*122;t(d,(40,y-54),f'间距 {p}',36,B if j else G)
 for x in range(0,157,p):l(d,[(75+4*x,y),(75+4*x,y+70)],B if j else G,5)
bar(d,75,699,395,'156 像素后重新重合')
t(d,(425,510),'线的位置示意放大4倍',36,INK,'ms')
save(i,'02-alignment.png','12/13整数栅距逐根对齐，从初始错位到156周期')
i,d=c(550,'每156像素出现一次相同粗纹')
# coordinate x zero at left 40. use uncentred matching
x=np.arange(768);phase=2*np.pi*x*(1/12-1/13);envelope=.5+.5*np.cos(phase)
v1=.5+.5*np.cos(2*np.pi*x/12);v2=.5+.5*np.cos(2*np.pi*x/13)
pic(d,i,np.tile(v1*v2,(165,1)),40,125,768,165)
for k in (0,156,312,468,624):
 l(d,[(40+k,300),(40+k,342)],G,4)
bar(d,40+156,40+312,355,'156 px')
t(d,(425,505),'12×13 ÷ (13−12) = 156',40,G,'ms')
save(i,'03-beat-period.png','实算乘积，差频周期长度标注')
# difference-frequency of product of sinusoids, lowpass ideal mathematical term
i,d=c(650,'粗条纹是相乘产生的差频')
for k in range(0,768,156):
 x=80+k*720/767;l(d,[(x,150),(x,555)],GRID,3)
for j,arr in enumerate([v1*v2,.25+.125*np.cos(phase)]):
 y=240+210*j;pts=[(80+k*720/767,y+75*(1-2*a)) for k,a in enumerate(arr)]
 l(d,[(80,y-75),(80,y+75)],INK,3);t(d,(64,y-75),'1',36,INK,'rm');t(d,(64,y+75),'0',36,INK,'rm')
 l(d,pts,G if j==0 else O,4);t(d,(80,y-125),'完整乘积（透光率）' if not j else '只保留低频和常量项',36,G if not j else O)
t(d,(425,620),'高频仍然存在，并没有真的消失',36,INK,'ms')
save(i,'04-frequency.png','乘积包含低频差项；与仅留低频/DC对照')
# equal pitch rotations, actual grating overlays
i,d=c(1360,'只改角度，粗纹宽度也改变')
for j,angle in enumerate((3,8)):
 y=135+j*600;t(d,(40,y-48),f'{angle}°：法向周期约 {12/(2*math.sin(math.radians(angle)/2)):.1f} px',36,INK);arr=grating(768,500,12,0)*grating(768,500,12,math.radians(angle));pic(d,i,arr,40,y,768,500)
t(d,(425,1320),'原始两组细纹间距均为12 px',36,G,'ms')
save(i,'05-angle.png','同间距不同角度对比，粗纹的法向周期')
i,d=c(630,'差向量越短，粗纹的周期越长')
# schematic geometric triangle, exaggerated angle
o=(90,445);p=(650,445);q=(90+560*math.cos(math.radians(24)),445-560*math.sin(math.radians(24)));a(d,o,p,G,7);a(d,o,q,B,7);a(d,p,q,O,7)
t(d,(350,480),'第一组频率方向',36,G,'mt');t(d,(360,200),'第二组频率方向',36,B,'mt');t(d,(680,290),'差',40,O,'mt')
d.arc((o[0]-100,o[1]-100,o[0]+100,o[1]+100),start=336,end=360,fill=INK,width=4);t(d,(220,405),'θ',40)
t(d,(425,585),'此图只示意方向，角度夸大',36,INK,'ms')
save(i,'06-difference-vector.png','向量相减解释同间距转角产生低空间频率')
# 2D grid generated with crossed sinusoid; rotated 5°
def grid(p,a):return grating(768,450,p,a)*grating(768,450,p,a+math.pi/2)
i,d=c(600,'两组方格叠放，形成更大的格子')
pic(d,i,grid(12,0)*grid(12,math.radians(5)),40,110,768,450)
save(i,'07-grid.png','两张正交正弦栅格实际模拟转角5度的二维大网格')
# sample model I(t) = .5 + .5 cos(2 pi .95t), t units low-res pixels
freq=.95;alias=.05;n=np.arange(64);source=lambda x:.5+.5*np.cos(2*np.pi*freq*x)
sample=source(n);slow=.5+.5*np.cos(2*np.pi*alias*n)
box=.5+.5*np.sinc(freq)*np.cos(2*np.pi*freq*n)
assert np.allclose(sample,slow)
def graph(i,d,fn,x0,y0,width,height,xmax,color,step=0.01):
 xs=np.arange(0,xmax+step/2,step);ys=fn(xs)
 l(d,[(x0+x*width/xmax,y0+height*(1-y)) for x,y in zip(xs,ys)],color,4)
i,d=c(620,'细纹被相机像素离散取样')
x0,y0,width,height=45,170,760,260
graph(i,d,source,x0,y0,width,height,8,G)
for k in range(9):
 x=x0+k*width/8;y=y0+height*(1-source(k));l(d,[(x,y0),(x,y0+height)],GRID,3);d.ellipse((x-8,y-8,x+8,y+8),fill=O);t(d,(x,y0+height+15),str(k),36,INK,'mt')
t(d,(425,560),'橙点：每隔1个像素只读取一次',36,O,'ms')
save(i,'08-sampling.png','0.95周期/输出像素的连续信号与整数点采样')
i,d=c(600,'两种频率在整数点取值相同')
graph(i,d,source,45,140,760,300,8,G)
graph(i,d,lambda x:.5+.5*np.cos(2*np.pi*alias*x),45,140,760,300,8,B)
for k in range(9):
 x=45+k*760/8;y=140+300*(1-source(k));d.ellipse((x-8,y-8,x+8,y+8),fill=O);t(d,(x,445),str(k),36,INK,'mt')
t(d,(45,493),'绿：0.95 周期/像素',36,G);t(d,(45,545),'蓝：0.05 周期/像素',36,B)
save(i,'09-alias.png','不同连续频率的整数采样逐点一致，低频混叠')
i,d=c(505,'取64个点，粗纹却占了20格')
pic(d,i,np.tile(sample,(25,1)),40,125,768,250)
bar(d,40,40+20*12,410,'20格')
save(i,'10-point.png','64格点采样的量化模拟图，混叠周期20')
i,d=c(505,'在每个像素里平均，而非只取中心')
pic(d,i,np.tile(box,(25,1)),40,125,768,250)
t(d,(425,450),'仍有残余，但振幅仅为约5.24%',36,G,'ms')
save(i,'11-box.png','连续信号宽1像素积分，矩形低通减轻但不消除混叠')
i,d=c(700,'采样密度提高一倍')
dense_x=np.arange(128)/2
dense=source(dense_x)
for j,(arr,label) in enumerate([(sample,'间隔1：每周期不足2次采样'),(dense,'间隔0.5：每周期超过2次采样')]):
 y=120+j*270;t(d,(40,y),label,36,INK);pic(d,i,np.tile(arr,(25,1)),40,y+55,768,170)
t(d,(425,680),'同一物理范围；不同采样密度',36,G,'ms')
save(i,'12-denser.png','相同64像素空间范围，采样64/128点；加倍采样超过奈奎斯特')
photos={'cage.jpg':('Moiré_fringes_IMG_3712.jpg','Brocken Inaglory','CC BY-SA 3.0','旧金山动物园笼网摩尔纹原图'),
'kimono.jpg':('MET_DP261418.jpg','Metropolitan Museum of Art','CC0 1.0','明治时期夏季单衣，两层薄纱叠加，真实博物馆照片'),
'graphene.jpg':('Atomic_scale_moire_patterns_%285940480205%29.jpg','NIST','Public Domain USGov','错转石墨烯点阵示意图，不是显微照片')}
for name,(src,author,license,role) in photos.items():
 p=P/'originals/photos'/name;im=Image.open(p);meta.append(dict(path=str(p.relative_to(P)),width=im.width,height=im.height,role=role,source='https://commons.wikimedia.org/wiki/File:'+src,author=author,license=license,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(P/'experiment.json').write_text(json.dumps(dict(pitches=[12,13],beat_period=156,rotation_periods={str(a):12/(2*math.sin(math.radians(a)/2)) for a in (3,8)},frequency=freq,alias=alias,point=sample.tolist(),low_frequency=slow.tolist(),box=box.tolist(),box_amplitude_ratio=float(np.sinc(freq)),dense=dense.tolist(),max_point_alias_difference=float(np.max(np.abs(sample-slow)))),ensure_ascii=False,indent=2)+'\n')
