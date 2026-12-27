"""NASA/JPL Horizons 2025 lunar disk centre and equal-area spherical visibility model."""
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
import csv,datetime as dt
rows=list(csv.reader((P/'originals/horizons-2025.txt').read_text().split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()))[:365]
dates=[dt.datetime.strptime(r[0].strip(),'%Y-%b-%d %H:%M') for r in rows];assert dates[0]==dt.datetime(2025,1,1) and dates[-1]==dt.datetime(2025,12,31)
lon=np.array([(float(r[4])+180)%360-180 for r in rows]);lat=np.array([float(r[5]) for r in rows]);phase=np.array([float(r[3]) for r in rows]);dist=np.array([float(r[6])*149597870.7 for r in rows])
def circ(d,x,y,r,col,fill=None,w=5):d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=col,width=w)
def lunar(d,x,y,r,angle=0,col=G):
 circ(d,x,y,r,col,LG);xx=x+r*.74*math.cos(angle);yy=y-r*.74*math.sin(angle);d.ellipse((xx-10,yy-10,xx+10,yy+10),fill=O)
def frame_date(n):return dt.datetime(2025,1,1)+dt.timedelta(hours=n-1)
def pair(title,ns,labels,filename,role,marks=None):
 i,d=c(675,title)
 for j,n in enumerate(ns):
  x=20+j*415;im=Image.open(P/'originals/photos'/f'moon.{n:04d}.jpg').convert('RGB').resize((395,395),Image.Resampling.LANCZOS);i.paste(im,(x,115))
  dat=frame_date(n);k=(dat-dates[0]).days;assert dat==dates[k]
  if marks:
   xx,yy=marks[j];circ(d,x+xx*395,115+yy*395,29,'#f2b84c',None,4)
  t(d,(x+197,525),dat.strftime('%m-%d')+' 00 UTC',36,INK,'mt')
  t(d,(x+197,575),labels[j],36,INK,'mt')
 t(d,(425,651),'NASA SVS 制图；地心视角，不是照片',36,G,'ms')
 save(i,filename,role)
pair('两次接近满月，月面的细节却不同',[337,5977],['中心经度 +5.17°','中心经度 −4.76°'],'01-moon-pair.png','NASA SVS原始帧337/5977并排、黄色圈指危海、JPL数据中心经度，等像素框非等盘面直径',[(.799,.272),(.916,.521)])
def orbitfig(title,rotate,filename,role):
 i,d=c(750,title);x,y=425,365;circ(d,x,y,205,GRID);circ(d,x,y,67,B,BL)
 for j,ang in enumerate([0,math.pi/2,math.pi,3*math.pi/2]):
  xx=x+205*math.cos(ang);yy=y-205*math.sin(ang);lunar(d,xx,yy,53,ang+math.pi if rotate else math.pi);a(d,(xx+62*math.sin(ang),yy+62*math.cos(ang)),(xx+92*math.sin(ang),yy+92*math.cos(ang)),G,5)
 t(d,(425,365),'地球',36,B,'mm')
 t(d,(425,720),'橙点标记同一块月面；图不按比例',36,INK,'ms');save(i,filename,role)
orbitfig('月球每公转一周，也自转一周',True,'02-synchronous.png','圆形轨道四位置，同一标记始终面向地球')
orbitfig('假如月球完全不自转',False,'03-no-rotation.png','同一标记在空间固定方向，绕地球时不同面面向地球')
# Kepler ellipse actual model; visual eccentricity exaggerated separately for shape 
e=.055;n=361;M=np.linspace(0,2*math.pi,n);E=M.copy()
for _ in range(12):E-= (E-e*np.sin(E)-M)/(1-e*np.cos(E))
nu=np.unwrap(np.arctan2(np.sqrt(1-e*e)*np.sin(E),np.cos(E)-e));diff=np.degrees(nu-M)
assert np.max(np.abs(E-e*np.sin(E)-M))<1e-12
i,d=c(850,'椭圆轨道上，月球的公转角速度不恒定')
# exaggerated e=.35 geometry, solve positions per equal mean anomaly interval 
ex=.35;cx,cy=420,430;rx=300;ry=rx*math.sqrt(1-ex*ex);circ(d,cx+rx*ex,cy,45,B,BL);t(d,(cx+rx*ex,cy),'地球',36,B,'mm')
l(d,[(cx+rx*math.cos(q),cy-ry*math.sin(q)) for q in np.linspace(0,2*math.pi,181)],GRID,6)
for mean in np.linspace(0,2*math.pi,12,endpoint=False):
 ecc=mean
 for _ in range(12):ecc-=(ecc-ex*math.sin(ecc)-mean)/(1-ex*math.cos(ecc))
 x=cx+rx*math.cos(ecc);y=cy-ry*math.sin(ecc);circ(d,x,y,17,G,G)
t(d,(710,470),'近',36,G,'mm');t(d,(120,470),'远',36,G,'mm')
t(d,(425,805),'等时间位置：近处更疏；偏心率夸大',36,INK,'ms');save(i,'04-ellipse.png','e=.35夸张形状；12个等时间Kepler位置，近地点弧段疏')
def graph(d,ys,x0,y0,w,h,minv,maxv,col,xlabels=[],yticks=[]):
 for v in yticks:
  y=y0+h*(maxv-v)/(maxv-minv);l(d,[(x0,y),(x0+w,y)],GRID if v else INK,3);t(d,(x0-13,y),str(v),36,INK,'rm')
 l(d,[(x0,y0),(x0,y0+h)],INK,3)
 l(d,[(x0+w*j/(len(ys)-1),y0+h*(maxv-v)/(maxv-minv)) for j,v in enumerate(ys)],col,6)
 for frac,label in xlabels:t(d,(x0+w*frac,y0+h+15),label,36,INK,'mt')
i,d=c(625,'均匀自转遇上不均匀公转')
graph(d,diff,100,145,665,340,-8,8,G,[(0,'0'),(.25,'¼周'),(.5,'½周'),(.75,'¾周'),(1,'1周')],[-8,-4,0,4,8])
t(d,(425,100),'真实公转方位 − 平均方位（度）',36,G,'mt');t(d,(425,600),'e=0.055简化模型，不是实际星历',36,INK,'ms');save(i,'05-longitude-model.png','实际数值求解Kepler方程，真实方位ν减平均方位M的差')
i,d=c(735,'视线偏一点，就能露出原本边缘之外')
# equatorial top-view sphere, center from fixed subEarth direction; colored sector add 
x,y=420,350;r=205;circ(d,x,y,r,INK,LG);d.pieslice((x-r,y-r,x+r,y+r),start=270,end=90,fill=BL)
# arcs represent baseline visible right half + new direction rotated up by angle 16 exaggerated.
d.pieslice((x-r,y-r,x+r,y+r),start=254,end=270,fill=O);d.pieslice((x-r,y-r,x+r,y+r),start=74,end=90,fill='#b1a3bd')
l(d,[(x,y-r),(x,y+r)],INK,4);l(d,[(x-r*math.sin(math.radians(16)),y-r*math.cos(math.radians(16))),(x+r*math.sin(math.radians(16)),y+r*math.cos(math.radians(16)))],O,4)
a(d,(x,y),(760,y),B,5);a(d,(x,y),(740,y-92),O,5)
t(d,(625,390),'原视线',36,B);t(d,(610,205),'偏移后',36,O)
t(d,(425,637),'蓝：共同可见；橙：新增；紫：退失',36,INK,'ms');t(d,(425,699),'赤道截面，观察角度夸大',36,INK,'ms');save(i,'06-wedge.png','赤道截面示意，从赤道原观察方向与偏移观察方向所得新增窄区')
i,d=c(630,'实际星历：盘面中心经度在变化')
graph(d,lon[:61],100,135,665,350,-9,9,G,[(0,'1/1'),(.5,'1/31'),(1,'3/2')],[-8,-4,0,4,8])
t(d,(425,100),'东经为正，西经为负（度）',36,G,'mt');t(d,(425,600),'2025逐日00 UTC，JPL Horizons',36,INK,'ms');save(i,'07-longitude-data.png','2025前61天JPL地心盘面中心经度')
pair('南北方向也会多看见一点',[3889,8113],['中心纬度 +6.53°','中心纬度 −6.51°'],'08-latitude-pair.png','NASA SVS接近满月帧3889/8113并排，中心纬度与盘面大小/朝向同时变化')
i,d=c(680,'轨道平面与月球赤道并不重合')
# edge-on schematic Earth and moon, incline exaggerated 6.68->20
x,y=425,360;l(d,[(55,y),(795,y)],B,5);angle=math.radians(20)
l(d,[(75,y+350*math.tan(angle)),(775,y-350*math.tan(angle))],G,6)
circ(d,x,y,58,B,BL);t(d,(x,y),'地球',36,B,'mm')
for px,py in [(135,y+290*math.tan(angle)),(715,y-290*math.tan(angle))]:
 circ(d,px,py,42,G,LG);l(d,[(px-48,py),(px+48,py)],O,5)
t(d,(105,160),'蓝：平行于月球赤道',36,B);t(d,(105,213),'绿：轨道平面',36,G);t(d,(105,266),'橙：月球赤道平面',36,O)
t(d,(425,620),'实际两平面夹角约6.68°；图夸大',36,INK,'ms');save(i,'09-tilt.png','从月球赤道平面侧看轨道平面略倾斜，月球南北纬方向观察变化')
i,d=c(630,'实际星历：盘面中心纬度也有周期')
graph(d,lat[:61],100,135,665,350,-8,8,B,[(0,'1/1'),(.5,'1/31'),(1,'3/2')],[-8,-4,0,4,8])
t(d,(425,100),'北纬为正，南纬为负（度）',36,B,'mt');t(d,(425,600),'2025逐日00 UTC，JPL Horizons',36,INK,'ms');save(i,'10-latitude-data.png','前61天的JPL地心盘面中心纬度')
i,d=c(670,'一年里的盘面中心：并不只走一条线')
x0,y0,w,h=110,125,650,430
for v in [-8,-4,0,4,8]:
 x=x0+(v+9)/18*w;y=y0+(8-v)/16*h;l(d,[(x,y0),(x,y0+h)],GRID if v else INK,3);l(d,[(x0,y),(x0+w,y)],GRID if v else INK,3);t(d,(x,y0+h+15),v,36,INK,'mt');t(d,(x0-15,y),v,36,INK,'rm')
for u,v in zip(lon,lat):
 x=x0+(u+9)/18*w;y=y0+(8-v)/16*h;d.ellipse((x-4,y-4,x+4,y+4),fill=G)
t(d,(425,642),'经度（横）与纬度（纵），单位：度',36,INK,'ms');save(i,'11-scatter.png','365个地心盘面中心经纬度，展示二维取值不覆盖所有组合')
# equal-area sphere cells, actual finite observer distance. 
nx,ny=720,360;z=1-(np.arange(ny)+.5)*2/ny;lam=-np.pi+(np.arange(nx)+.5)*2*np.pi/nx;Z,L=np.meshgrid(z,lam,indexing='ij');X=np.sqrt(1-Z*Z)*np.cos(L);Y=np.sqrt(1-Z*Z)*np.sin(L)
base=X>0;seen=np.zeros_like(base);fractions=[];first=None
for j in range(365):
 lo,la=np.radians([lon[j],lat[j]]);dot=X*np.cos(la)*np.cos(lo)+Y*np.cos(la)*np.sin(lo)+Z*np.sin(la);vis=dot>1737.4/dist[j]
 if j==0:first=vis.copy()
 seen|=vis;fractions.append(float(seen.mean()))
i,d=c(715,'把365次可见的球面区域叠起来')
rgb=np.zeros((ny,nx,3),dtype=np.uint8);rgb[:]=[219,218,208];rgb[base]=[189,211,199];rgb[seen&base]=[37,121,94];rgb[seen&~base]=[191,100,51]
im=Image.fromarray(rgb).resize((680,360),Image.Resampling.NEAREST);i.paste(im,(105,140));t(d,(95,142),'+1',36,INK,'rm');t(d,(95,320),'0',36,INK,'rm');t(d,(95,498),'−1',36,INK,'rm');t(d,(425,100),'球面等面积网格：横经度，纵sin(纬度)',36,G,'mt')
for x,lab in [(105,'−180°'),(275,'−90°'),(445,'0°'),(615,'90°'),(785,'180°')]:t(d,(x,515),lab,36,INK,'mt')
t(d,(425,575),'绿：累计可见的正面；橙：额外边缘',36,INK,'mm');t(d,(425,632),'灰/浅绿：本模型中未被累计看见',36,INK,'mm')
save(i,'12-visible-map.png','全年365地心方向，有限距离球面可见判据，720×360等面积格；正面0经度为参照')
i,d=c(660,'累计看见的面积，并非一天就能达到')
graph(d,np.array(fractions)*100,125,145,635,350,48.5,58,G,[(0,'1天'),(.25,'92天'),(.5,'183天'),(.75,'274天'),(1,'365天')],[49,52,54,56,58])
t(d,(425,100),'几何可见球面面积（%）',36,G,'mt');t(d,(425,580),f'第一天 {fractions[0]*100:.2f}%  →  全年 {fractions[-1]*100:.2f}%',40,G,'mm');t(d,(425,640),'每日地心取样；不要求太阳照亮',36,INK,'ms');save(i,'13-cumulative.png','有限距离球面等面积累积：首日49.78%，365日56.61%')
i,d=c(1050,'月相和天平动，是两种不同的变化')
graph(d,phase[:61],130,150,620,275,0,100,O,[(0,'1/1'),(.5,'1/31'),(1,'3/2')],[0,50,100])
t(d,(425,100),'月盘被太阳照亮的比例（%）',36,O,'mt')
graph(d,lon[:61],130,650,620,275,-9,9,G,[(0,'1/1'),(.5,'1/31'),(1,'3/2')],[-8,-4,0,4,8])
t(d,(425,595),'视线中心经度（度）',36,G,'mt');t(d,(425,1020),'同一组日期，不能把相位当作天平动',36,INK,'ms');save(i,'14-phase.png','相同日期的照明比例和中心经度对比，两个不同观测量')
for n in [337,5977,3889,8113]:
 p=P/'originals/photos'/f'moon.{n:04d}.jpg';im=Image.open(p);meta.append(dict(path=str(p.relative_to(P)),width=im.width,height=im.height,role='原始科学可视化帧（生成拼图）',source=f'https://assets.science.nasa.gov/content/dam/science/cds/svs/a000000/a005400/a005415/frames/730x730_1x1_30p.jpg/_jcr_content/items/{p.name}',author='NASA SVS: Ernie Wright, Noah Petro, James Tralie',license='Public domain USGov',sha256=hashlib.sha256(p.read_bytes()).hexdigest(),timestamp=str(frame_date(n))))
p=P/'originals/photos/apollo16.jpg';im=Image.open(p);meta.append(dict(path=str(p.relative_to(P)),width=im.width,height=im.height,role='Apollo16月背真实照片',source='https://commons.wikimedia.org/wiki/File:Back_side_of_the_Moon_AS16-3021.jpg',author='NASA Apollo 16',license='Public domain USGov',sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(P/'experiment.json').write_text(json.dumps(dict(source='NASA/JPL Horizons DE441, geocentric Moon 301, daily midnight UT, 365 days, ObsSub-LON/LAT and delta',source_sha256=hashlib.sha256((P/'originals/horizons-2025.txt').read_bytes()).hexdigest(),crisium_ephemeris_sha256=hashlib.sha256((P/'originals/horizons-crisium.txt').read_bytes()).hexdigest(),crisium_latlon=[16.18,59.10],crisium_pole_angles=[14.4182,339.9975],crisium_normalized_centers=[[.799,.272],[.916,.521]],libration_longitude_min=float(lon.min()),libration_longitude_max=float(lon.max()),libration_latitude_min=float(lat.min()),libration_latitude_max=float(lat.max()),model_eccentricity=e,model_max_deviation_deg=float(abs(diff).max()),moon_radius_km=1737.4,au_km=149597870.7,grid=[nx,ny],first_day_fraction=fractions[0],year_fraction=fractions[-1],daily_cumulative=fractions,frames=[dict(number=n,date=str(frame_date(n)),lon=float(lon[(frame_date(n)-dates[0]).days]),lat=float(lat[(frame_date(n)-dates[0]).days]),illum=float(phase[(frame_date(n)-dates[0]).days])) for n in [337,5977,3889,8113]]),ensure_ascii=False,indent=2)+'\n')
