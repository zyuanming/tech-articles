"""Projected Natural Earth polygons and spherical teaching models; not official surveying."""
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
R=6371;rad=math.radians;std=math.sqrt(.5)
data=json.loads((P/'originals/data/countries.geojson').read_text())['features']
def rings(f):
 c=f['geometry']['coordinates'];return c if f['geometry']['type']=='MultiPolygon' else [c]
def M(lon,lat):
 return rad(lon),math.asinh(math.tan(rad(max(-85,min(85,lat)))))
def E(lon,lat):return rad(lon)*std,math.sin(rad(lat))/std
def densify(r):
 out=[]
 for (x1,y1),(x2,y2) in zip(r,r[1:]):
  n=max(1,math.ceil(max(abs(x2-x1),abs(y2-y1))/.25))
  out.extend((x1+(x2-x1)*k/n,y1+(y2-y1)*k/n) for k in range(n))
 return out+[r[-1]]
def label(feature):
 p=feature['properties']
 return 'g' if p['ADMIN']=='Greenland' else 'a' if p['CONTINENT']=='Africa' else 'other'
def shp_area(p):
 return abs(sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(p,p[1:])))/2
def region_area(proj,group):
 return sum(sum(shp_area([proj(*q) for q in densify(r[0])])-sum(shp_area([proj(*q) for q in densify(h)]) for h in r[1:]) for r in rings(f)) for f in data if label(f)==group)
areas={name:{g:region_area(proj,g) for g in ('g','a')} for name,proj in [('mercator',M),('equal',E)]}
OTHER='#b3c4bc';OCEAN='#e2eef4'
def world(proj,name,title,cut,ylim):
 scale=116/(std if proj==E else 1);hh=math.ceil(ylim*scale*2);i,d=c(hh+290,title);cx,cy=425,116+hh/2
 d.rectangle((40,116,810,116+hh),fill=OCEAN)
 def pix(q):x,y=proj(*q);return (cx+scale*x,cy-scale*y)
 for lat in (-60,-30,0,30,60):
  a1=pix((-180,lat));a2=pix((180,lat));l(d,[a1,a2],GRID,2)
 for feat in data:
  if feat['properties']['CONTINENT']=='Antarctica':continue
  col={'a':G,'g':O,'other':OTHER}[label(feat)]
  for poly in rings(feat):
   d.polygon([pix(v) for v in densify(poly[0])],fill=col)
   for hole in poly[1:]:d.polygon([pix(v) for v in densify(hole)],fill=OCEAN)
 t(d,(65,136+hh),'■ 格陵兰',36,O);t(d,(470,136+hh),'■ 非洲',36,G)
 t(d,(425,hh+264),cut,36,INK,'ms')
 save(i,name,'同一公版地理数据投影的真实程序地图；仅强调格陵兰非洲')
world(M,'01-mercator.png','墨卡托投影：格陵兰像非洲一样大','纬度范围±85°，省略南极洲',M(0,85)[1])
world(E,'02-equal-area.png','等面积投影：非洲大得多','等面积圆柱投影，省略南极洲',E(0,85)[1])
# side by side true units within each chart. One unit equal-area coordinates corresponds to radius (dimensionless)
i,d=c(785,'在同一面积比例下比较轮廓')
for g,cx,cy in [('g',200,380),('a',565,380)]:
 polys=[]
 for f0 in data:
  if label(f0)==g:
   polys += [[[E(*v) for v in densify(h)] for h in r] for r in rings(f0)]
 xs=[x for p in polys for x,y in p[0]];ys=[y for p in polys for x,y in p[0]];mx=(min(xs)+max(xs))/2;my=(min(ys)+max(ys))/2
 for poly in polys:
  d.polygon([(cx+260*(x-mx),cy-260*(y-my)) for x,y in poly[0]],fill=O if g=='g' else G)
  for h0 in poly[1:]:d.polygon([(cx+260*(x-mx),cy-260*(y-my)) for x,y in h0],fill=BG)
t(d,(200,105),'格陵兰',38,O,'mt');t(d,(565,105),'非洲',38,G,'mt')
ratio=areas['equal']['a']/areas['equal']['g'];t(d,(425,735),f'非洲约为格陵兰的 {ratio:.1f} 倍',42,G,'ms')
save(i,'03-silhouettes.png','相同等面积投影比例、平移后两个实际数据轮廓')
# sphere parallels (orthographic facing equator)
i,d=c(700,'同样的经度差，地上距离不一样')
cx,cy,r=425,330,225
d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=OCEAN,outline=INK,width=4)
for lat,col in [(0,G),(60,O),(-60,GRID)]:
 y=cy-r*math.sin(rad(lat));rx=r*math.cos(rad(lat));l(d,[(cx-rx,y),(cx+rx,y)],col,6)
t(d,(90,330),'赤道',38,G,'mm');t(d,(805,180),'北纬60°',36,O,'rt');a(d,(705,225),(535,136),O)
t(d,(425,655),'纬圈半径：R × cos(纬度)',36,INK,'ms')
save(i,'04-latitude.png','球体在赤道与60°处纬圈半径变短的剖面')
i,d=c(525,'同样10°经度，北纬60°只有一半')
for j,(lat,val) in enumerate([(0,R*rad(10)),(60,R*rad(10)*.5)]):
 y=140+j*160;t(d,(50,y),f'{lat}°：{val:.0f} km',40,INK);length=720*(val/(R*rad(10)));d.rectangle((50,y+60,50+length,y+120),fill=G if j==0 else O)
t(d,(425,502),'球面沿纬线距离，不是最短航线',36,INK,'ms')
save(i,'05-arc-length.png','球面模型10°经差在0°/60°真实纬线弧长')
i,d=c(500,'地图把两段经度画成同样长')
for j,lat in enumerate((0,60)):
 y=150+j*145;t(d,(45,y-65),f'北纬{lat}°',36,INK);l(d,[(100,y),(740,y)],G if j==0 else O,10)
 for x in (100,740):l(d,[(x,y-20),(x,y+20)],INK,3)
t(d,(425,455),'x = R × 经度（弧度）',40,G,'ms')
save(i,'06-horizontal.png','墨卡托的x只由经度决定，同经差地图长度相同')
# local square at latitude and scaling
i,d=c(720,'只拉宽不拉高，形状就歪了')
for x,side_x,side_y,caption,col in [(145,96,96,'地面小正方形',G),(425,192,96,'只拉宽',O),(705,192,192,'同时拉高',B)]:
 cy=365;d.rectangle((x-side_x/2,cy-side_y/2,x+side_x/2,cy+side_y/2),fill=LG if col==G else BL,outline=col,width=5);l(d,[(x-side_x/2,cy+side_y/2),(x+side_x/2,cy-side_y/2)],col,5);t(d,(x,510),caption,36,col,'mt')
t(d,(425,650),'北纬60°，局部横、纵都放大2倍',36,INK,'ms')
save(i,'07-local-square.png','局部保角必须等比横纵放大；60°的2倍例子')
# Tissot small circles, local scales Mercator
i,d=c(625,'同样大小的地面圆，越往北越大')
for j,lat in enumerate((0,30,60,75)):
 x=115+j*205;cy=300;radius=25/math.cos(rad(lat));d.ellipse((x-radius,cy-radius,x+radius,cy+radius),fill=LG,outline=G,width=4);t(d,(x,435),f'{lat}°',40,INK,'mt');t(d,(x,492),f'{1/math.cos(rad(lat)):.2f}×',36,G,'mt')
t(d,(425,590),'局部线性比例；圆是无穷小近似',36,INK,'ms')
save(i,'08-local-circle.png','局部同面积地面小圆的Mercator线性形状/比例')
i,d=c(690,'面积的放大倍数是长度倍率的平方')
for j,lat in enumerate((0,30,60,75)):
 k=1/math.cos(rad(lat))**2;y=140+j*125;t(d,(40,y),f'{lat}°',38,INK);d.rectangle((160,y+6,160+475*k/(1/math.cos(rad(75))**2),y+60),fill=G if j<3 else O);t(d,(810,y+74),f'{k:.2f} 倍',36,INK,'rb')
save(i,'09-area-factor.png','Mercator局部面积倍率sec²，0/30/60/75°')
# map grid latitude spacing contrast exact projection normalized x span same on drawing panel
i,d=c(800,'纬线在两种投影上如何排列')
for j,(proj,name) in enumerate(((M,'墨卡托'),(E,'等面积圆柱'))):
 x0=100+j*400;w=280;yu=proj(0,80)[1];h=550;t(d,(x0+w/2,100),name,40,G,'mt')
 d.rectangle((x0,170,x0+w,170+h),fill=OCEAN,outline=INK,width=3)
 for lat in range(-60,61,30):
  y=170+h/2-h/2*proj(0,lat)[1]/yu;l(d,[(x0,y),(x0+w,y)],G,4);t(d,(x0-10,y),f'{lat}°',36,INK,'rm')
 for k in (1,2,3):l(d,[(x0+w*k/4,170),(x0+w*k/4,720)],GRID,2)
t(d,(425,775),'各图纵向独立缩放以比较间隔',36,INK,'ms')
save(i,'10-lat-grids.png','同纬线间隔在两投影上的纵向坐标变化，各面板归一')
i,d=c(610,'接近极点，墨卡托纵坐标无限增大')
xx=110;yy=480;scale=85;px=650/90
l(d,[(xx,yy),(xx+650,yy)],INK,3);l(d,[(xx,yy),(xx,120)],INK,3)
for k in (1,2,3,4):
 y=yy-scale*k;l(d,[(xx,y),(xx+650,y)],GRID,2);t(d,(xx-14,y),str(k),36,INK,'rm')
curve=[(xx+px*lat,yy-scale*math.asinh(math.tan(rad(lat)))) for lat in np.arange(0,88.1,.1)]
l(d,curve,G,6)
for lat in (0,30,60,85):
 x=xx+px*lat;y=yy-scale*math.asinh(math.tan(rad(lat)));d.ellipse((x-7,y-7,x+7,y+7),fill=O);t(d,(x,yy+14),f'{lat}°',36,INK,'mt')
t(d,(125,105),'y/R',36,INK,'lm');t(d,(425,575),'90°处不能得到有限坐标',36,O,'ms')
save(i,'11-pole-limit.png','Mercator归一化y随纬度增长，极限发散')
# rhumb vs great circle on small region
def vec(lon,lat):u=rad(lon);v=rad(lat);return np.array([math.cos(v)*math.cos(u),math.cos(v)*math.sin(u),math.sin(v)])
A0=(-45,20);B0=(30,60);av=vec(*A0);bv=vec(*B0)
omega=math.acos(float(np.dot(av,bv)))
def sph(v):return math.degrees(math.atan2(v[1],v[0])),math.degrees(math.atan2(v[2],math.hypot(v[0],v[1])))
great=[sph(math.sin((1-u)*omega)/math.sin(omega)*av+math.sin(u*omega)/math.sin(omega)*bv) for u in np.linspace(0,1,201)]
ax,ay=M(*A0);bx,by=M(*B0);q=rad(B0[1]-A0[1])/(by-ay);rh=R*math.hypot(rad(B0[1]-A0[1]),q*rad(B0[0]-A0[0]))
i,d=c(700,'直线方向固定，不等于球面最短')
def pm(v):
 x,y=M(*v);return 95+(x-rad(-60))*350,530-(y-M(0,10)[1])*350
for lat in (20,40,60):
 a0=pm((-60,lat));b0=pm((45,lat));l(d,[a0,b0],GRID,3);t(d,(75,a0[1]),f'{lat}°',36,INK,'rm')
l(d,[pm(A0),pm(B0)],O,7);l(d,[pm(v) for v in great],G,7)
for xy,label0 in ((A0,'A'),(B0,'B')):
 p=pm(xy);d.ellipse((p[0]-9,p[1]-9,p[0]+9,p[1]+9),fill=INK);t(d,(p[0]+12,p[1]+12),label0,36,INK)
t(d,(40,575),f'恒向线：{rh:,.0f} km',36,O);t(d,(40,630),f'大圆弧：{R*omega:,.0f} km（球面最短）',36,G)
save(i,'12-routes.png','同球面端点的恒向线直线与大圆弧，实际求距离')
# area and shape equal-area local circle distortion at 60
i,d=c(555,'等面积并不意味着不变形')
for x,rx,ry,col,label0 in [(155,50,50,INK,'地面'),(425,100,100,G,'墨卡托'),(695,50*std/.5,50*.5/std,O,'等面积')]:
 cy=270;d.ellipse((x-rx,cy-ry,x+rx,cy+ry),fill=LG,outline=col,width=5);t(d,(x,420),label0,36,col,'mt')
t(d,(425,515),'北纬60°的局部比例，面积分别1、4、1',36,INK,'ms')
save(i,'13-equal-shape.png','同一地面微圆在两投影的局部比例比较，等面积椭圆')
for name,src,author,role in [('map1569.jpg','Mercator_1569_composite.jpg','Gerardus Mercator','1569地图，法国国家图书馆藏本扫描合成图'),('portrait.jpg','Gerardo_Mercatore_-_Gerardus_Mercator.jpg','Frans Hogenberg','1574刻版墨卡托肖像')]:
 p=P/'originals/photos'/name;im=Image.open(p);meta.append(dict(path=str(p.relative_to(P)),width=im.width,height=im.height,role=role,source='https://commons.wikimedia.org/wiki/File:'+src,author=author,license='Public Domain',sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(P/'experiment.json').write_text(json.dumps(dict(radius_km=R,area_dimensionless=areas,area_equal_km2={g:a*R**2 for g,a in areas['equal'].items()},africa_to_greenland={k:v['a']/v['g'] for k,v in areas.items()},scale={str(lat):{'line':1/math.cos(rad(lat)),'area':1/math.cos(rad(lat))**2} for lat in (0,30,60,75)},route={'A':A0,'B':B0,'rhumb_km':rh,'great_circle_km':R*omega},data_sha256=hashlib.sha256((P/'originals/data/countries.geojson').read_bytes()).hexdigest()),ensure_ascii=False,indent=2)+'\n')
