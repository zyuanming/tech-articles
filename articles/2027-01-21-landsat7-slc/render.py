"""Landsat SLC teaching diagrams. Not instrument telemetry or a georeferencing algorithm."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json,hashlib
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
# alternating raw scan bands, coordinate axes: across x, spacecraft direction y
i,d=c(785,'前进的时候，镜子来回扫')
t(d,(425,105),'横向：跨轨扫描',38,B,'mt')
a(d,(130,168),(720,168),B)
a(d,(775,212),(775,635),O)
t(d,(765,685),'前进',36,O,'rt')
for j in range(5):
 y=245+j*79;s=35 if j%2==0 else -35
 p=(112,y-s);q=(700,y+s)
 a(d,p,q,G,8) if j%2==0 else a(d,q,p,G,8)
t(d,(425,740),'示意：不是传感器的光路图',36,INK,'ms')
save(i,'01-sweep.png','交替扫描方向、飞行位移与斜轨迹')
i,d=c(795,'中间恰好相接，边缘却错开')
x0,x1=100,750;yc=215;h=86;s=35
for j in range(5):
 y=yc+j*h;shift=s if j%2==0 else -s
 d.polygon([(x0,y-shift-h/2),(x1,y+shift-h/2),(x1,y+shift+h/2),(x0,y-shift+h/2)],fill=LG if j%2==0 else BL,outline=G if j%2==0 else B)
# overlay overlap zone between j=0 and j=1 where right is overlap, left gap
for j in range(4):
 y=yc+j*h+h/2
 ls=-s if j%2==0 else s
 rs=-ls
 if j%2==0:
  d.polygon([(425,y),(x1,y-s),(x1,y+s)],fill=O)
 else:d.polygon([(x0,y-s),(425,y),(x0,y+s)],fill=O)
l(d,[(425,135),(425,665)],INK,3)
l(d,[(75,223),(75,293)],INK,4);l(d,[(66,223),(84,223)],INK,4);l(d,[(66,293),(84,293)],INK,4)
l(d,[(775,223),(775,293)],INK,4);l(d,[(766,223),(784,223)],INK,4);l(d,[(766,293),(784,293)],INK,4)
t(d,(45,258),'70',36,INK,'mm');t(d,(805,258),'70',36,INK,'mm')
t(d,(425,685),'中心',40,G,'mt')
t(d,(100,685),'边缘',40,INK,'mt');t(d,(750,685),'边缘',40,INK,'mt')
t(d,(425,765),'空白：漏扫；橙色：重复覆盖',36,INK,'ms')
save(i,'02-gap-geometry.png','固定扫描带宽/交替斜率的几何模型；边缘漏扫与重叠')
i,d=c(520,'看起来一样黑，含义却不同')
for x,label,v,col in [(65,'有观测值','暗色',G),(460,'无观测值','缺测',O)]:
 d.rounded_rectangle((x,125,x+320,310),radius=12,fill='#121617')
 t(d,(x+160,340),label,39,col,'mt');t(d,(x+160,415),v,39,col,'mt')
t(d,(425,495),'颜色不是有效性标记',36,INK,'ms');save(i,'03-dark-vs-missing.png','相同显示色不可推断数据有效；需掩膜')
def row(d,vals,y,colors=None,nums=False):
 for j,v in enumerate(vals):
  x=45+j*64;col=(colors or {}).get(v,G if v=='A' else B if v=='B' else WHITE)
  d.rectangle((x,y,x+59,y+72),fill=col,outline=INK,width=2)
  t(d,(x+29,y+36),v,39,WHITE if v in ('A','B') else INK,'mm')
  if nums:t(d,(x+29,y+86),str(j+1),36,INK,'mt')
primary=['A' if j not in (3,4,5) else '·' for j in range(1,13)]
donor=['B' if j not in (8,9,10) else '·' for j in range(1,13)]
donor2=['B' if j not in (4,5,6) else '·' for j in range(1,13)]
def combine(a,b):return [x if x!='·' else y for x,y in zip(a,b)]
out=combine(primary,donor);out2=combine(primary,donor2)
i,d=c(400,'第一次经过：丢了第3—5格')
row(d,primary,140,nums=True);t(d,(425,365),'9格 A，3格缺测',40,G,'ms')
save(i,'04-primary.png','十二格主景玩具样本，确定第3—5格未知')
i,d=c(655,'另一次经过：缺口换了位置')
t(d,(45,105),'第一景',38,G);row(d,primary,160,nums=True)
t(d,(45,300),'第二景',38,B);row(d,donor,355,nums=True)
t(d,(425,625),'第一景第3—5格可由第二景补上',36,INK,'ms')
save(i,'05-donor.png','两景相异缺口逐格对照')
i,d=c(435,'补齐后的12格，来自两个日期')
row(d,out,150,nums=True)
t(d,(425,360),'9格 A + 3格 B = 12格',42,G,'ms')
save(i,'06-filled.png','合并后主景优先，9原始3外部0缺测')
i,d=c(730,'如果两次缺口撞在一起')
t(d,(45,100),'第一景',38,G);row(d,primary,150)
t(d,(45,260),'第二景',38,B);row(d,donor2,310)
t(d,(45,420),'合并后',38,INK);row(d,out2,470,nums=True)
t(d,(425,695),'9格 A + 1格 B；仍缺2格',38,O,'ms')
save(i,'07-overlap.png','反例：重合的4、5仍缺测，不能承诺完全填充')
i,d=c(700,'同一个像素，日期可能不同')
# two rows 6x3 synthetic waterfront; no real satellite data
patterns=[['L','L','L','L','W','W'],['L','L','L','W','W','W']]
for j,pat in enumerate(patterns):
 y0=157+j*242;t(d,(45,y0-50),['5月1日（假定）','5月9日（假定）'][j],38,INK)
 for k,v in enumerate(pat):
  x=45+k*126;d.rectangle((x,y0,x+116,y0+105),fill=WHITE if (j==0 and k==3) else G if v=='L' else B,outline=INK,width=3)
  t(d,(x+58,y0+52),'？' if j==0 and k==3 else '陆' if v=='L' else '水',42,INK if j==0 and k==3 else WHITE,'mm')
t(d,(425,660),'后一天的水面，不是前一天的实测',36,O,'ms')
save(i,'08-shoreline.png','假设水陆变化、主景未知；不可把补值当原日期观测')
sources={'scene.jpg':('a-landsat-7-slc-scene-example','原始USGS局部及放大示例，未修改'),
'model.jpg':('landsat-7-etm-sensor-getting-ready-transport','ETM+工程模型搬运，2023-03-07，未修改'),
'with-without.jpg':('illustration-landsat-7-scan-line-corrector-slc-failure','USGS原始示意，未修改'),
'gsl7.jpg':('crop-landsat-7-path-38-row-31-acquired-march-29-2013','2013-03-29 L7同日同轨行裁剪，未修改'),
'gsl8.jpg':('crop-landsat-8-path-38-row-31-acquired-march-29-2013','2013-03-29 L8同日同轨行裁剪，未修改'),
'gap-mask.jpg':('sample-slc-slc-gap-mask','USGS多景来源颜色样例，未修改'),
'salton.jpg':('salton-sea-california-usa','USGS原始缺口填充并排比较，未修改')}
for file,(url,role) in sources.items():
 p=P/'originals'/'photos'/file;im=Image.open(p)
 meta.append(dict(path=str(p.relative_to(P)),width=im.width,height=im.height,role=role,author='USGS',license='Public Domain (USGS source page)',source='https://www.usgs.gov/media/images/'+url,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(P/'experiment.json').write_text(json.dumps(dict(primary=primary,donor=donor,donor_overlap=donor2,filled=out,filled_overlap=out2,counts={k:{v:r.count(v) for v in ('A','B','·')} for k,r in [('primary',primary),('filled',out),('filled_overlap',out2)]},geometry=dict(band_width=86,edge_shift=35,center_gap=0,edge_gap=70,edge_overlap=70,unit='schematic pixels only')),ensure_ascii=False,indent=2)+'\n')
