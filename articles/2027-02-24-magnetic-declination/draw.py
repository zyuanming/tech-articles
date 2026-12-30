from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json,numpy as np
p=Path(__file__).parent;meta=[];ink='#253d50';bg='#f8f4e9';blue='#377b96';orange='#dc8c48';red='#bb5046';gray='#bacbd0';green='#23876f'
def begin(t,h=650):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),bg);d=ImageDraw.Draw(im);tx(450,32,t,42,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def ln(a,b,c=ink,w=4):d.line([a,b],fill=c,width=w)
def arrow(a,b,c=blue,w=6):
 ln(a,b,c,w);ang=math.atan2(b[1]-a[1],b[0]-a[0]);d.polygon([b,(b[0]-20*math.cos(ang-.5),b[1]-20*math.sin(ang-.5)),(b[0]-20*math.cos(ang+.5),b[1]-20*math.sin(ang+.5))],fill=c)
def disc(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def save(i,role):
 f=f'assets/{i:02}.png';im.save(p/f);meta.append(dict(path=f,width=900,height=H,min_font_px=34,role=role))
raw=[]
for l in (p/'originals/data/WMM2025_TEST_VALUES.txt').read_text().splitlines():
 if not l.strip() or l.startswith('#'):continue
 a=list(map(float,l.split()));t,h,lat,lon,X,Y,Z,H0,F0,I0,D0,GV,*sv=a
 HH=math.hypot(X,Y);FF=math.hypot(HH,Z);I=math.degrees(math.atan2(Z,HH));D=math.degrees(math.atan2(Y,X))
 raw.append(dict(year=t,alt=h,lat=lat,lon=lon,X=X,Y=Y,Z=Z,H_ref=H0,F_ref=F0,I_ref=I0,D_ref=D0,H=HH,F=FF,I=I,D=D))
def row(t,h,lat):return next(x for x in raw if x['year']==t and x['alt']==h and x['lat']==lat)
rows=[row(2025,0,l) for l in [80,0,-80]]
def vpoint(x,y,length,theta):return (x+length*math.sin(math.radians(theta)),y-length*math.cos(math.radians(theta)))
begin('地图的正北，可能和指南针方向不同')
O=(450,450);arrow(O,(450,145),ink);arrow(O,vpoint(*O,305,30),blue);d.arc((350,350,550,550),270,300,fill=orange,width=7)
tx(450,105,'地理北');tx(710,177,'磁北方向',34,blue);tx(332,367,'D=+30°',36,red)
tx(450,585,'角度示意；向东偏为正，向西偏为负',34);save(1,'地理北与磁北方向及正偏角')
begin('地理北来自地球自转的坐标系')
O=(450,333);d.ellipse((215,98,685,568),fill='#dbe9ea',outline=blue,width=4)
ln((450,98),(450,568),gray,3);d.ellipse((335,98,565,568),outline=gray,width=4);ln((215,333),(685,333),gray,3)
arrow((450,112),(450,75),ink);tx(650,108,'北极',38)
P=(553,392);disc(*P,10,orange);arrow(P,(520,269),ink,6);tx(723,362,'当地地理北',34);tx(450,612,'沿本地经线朝北极；不等于屏幕上方',34);save(2,'经线方向定义地理北')
begin('指南针主要响应磁场的水平投影',700)
O=(360,230);E=(650,310);N=(290,120);Z=(360,555)
poly=[(150,175),(505,111),(770,290),(414,354)];d.polygon(poly,fill='#dce9e9',outline=gray)
P=(E[0]+N[0]-O[0],E[1]+N[1]-O[1]);B=(P[0],P[1]+Z[1]-O[1])
ln(N,P,gray,3);ln(E,P,gray,3);ln(P,B,gray,5)
arrow(O,E,orange);tx(730,330,'东 Y',34,orange);arrow(O,N,ink);tx(211,121,'北 X');arrow(O,Z,red);tx(306,574,'向下 Z',34,red)
arrow(O,P,blue);arrow(O,B,green)
tx(590,160,'水平 H',34,blue);tx(655,488,'总场 F',34,green)
tx(450,651,'针平放时主要跟随H；磁场本身是三维的',34);save(3,'N/E/Down三维磁场的水平投影')
begin('偏角可由北向和东向分量求出',690)
v=rows[2];O=(237,455);scale=.027;P=(O[0]+v['Y']*scale,O[1]-v['X']*scale)
arrow(O,(O[0],P[1]),ink);arrow((O[0],P[1]),P,orange);arrow(O,P,blue);ln(O,(O[0]+510,O[1]),gray,3)
tx(145,(O[1]+P[1])/2,f'X={v["X"]:.1f}',34);tx((O[0]+P[0])/2,P[1]-38,f'Y={v["Y"]:.1f}',34);d.arc((O[0]-95,O[1]-95,O[0]+95,O[1]+95),270,270+v['D'],fill=red,width=6);tx(390,348,f'{v["D_ref"]:.2f}°',40,red)
tx(450,570,'2025.0，80°S，120°W；X/Y单位nT',34);tx(450,632,'D＝atan2(Y, X)，从地理北顺时针计角',34);save(4,'南纬80度实际WMM测试值向量计算')
begin('同一年三个地点，针指向各不相同',750)
for i,(r,label) in enumerate(zip(rows,['80°N, 0°','0°, 120°E','80°S, 120°W'])):
 x=154+i*295;y=365;d.ellipse((x-121,y-121,x+121,y+121),outline=gray,width=3)
 arrow((x,y),(x,y-107),ink,5);arrow((x,y),vpoint(x,y,107,r['D']),blue,7)
 tx(x,215,'北',34);tx(x,535,label,34);tx(x,585,f'D={r["D_ref"]:+.2f}°',36,blue)
tx(450,699,'方向均归一化为等长箭头，非磁场强度',34);save(5,'2025.0三个WMM公开测试点偏角比较')
begin('水平磁场强度也相差很多',690)
maxh=max(x['H'] for x in rows)
for i,(r,label) in enumerate(zip(rows,['80°N, 0°','0°, 120°E','80°S, 120°W'])):
 y=170+i*140;tx(141,y+25,label,34);d.rectangle((275,y,275+400*r['H']/maxh,y+50),fill=blue);tx(796,y+25,f'{r["H"]:.1f}',34)
tx(450,622,'单位 nT；2025.0，椭球高0 km',34);save(6,'三地点水平磁场真实计算强度')
begin('总磁场很强，不代表水平分量也强',700)
for i,(r,label) in enumerate(zip(rows,['80°N','赤道','80°S'])):
 y=160+i*151;tx(105,y+41,label,34)
 for j,(k,c) in enumerate([('F',gray),('H',blue)]):
  yy=y+j*48;d.rectangle((205,yy,205+410*r[k]/60000,yy+40),fill=c);tx(790,yy+20,f'{r[k]:.1f}',34)
tx(270,644,'灰：总场F',34);tx(650,644,'蓝：水平H（nT）',34,blue);save(7,'三测试点总场与水平场比较')
begin('磁倾角：磁场向上或向下的程度',760)
for i,r in enumerate(rows):
 x=155+i*295;y=348;a=math.radians(r['I']);ln((x-115,y),(x+115,y),gray,3);arrow((x,y),(x+118*math.cos(a),y+118*math.sin(a)),blue)
 tx(x,198,['80°N','赤道','80°S'][i],36);tx(x,521,f'{r["I_ref"]:+.2f}°',38);tx(x,576,'向下' if r['I']>0 else '向上',34)
tx(450,700,'正倾角向下、负倾角向上；箭头等长',34);save(8,'WMM三地点真实磁倾角侧视')
begin('同一地点，年份变化时偏角也变',770)
for i,lat in enumerate([80,0,-80]):
 a=row(2025,0,lat);b=row(2027.5,0,lat);y=155+i*166
 tx(113,y+29,['80°N','赤道','80°S'][i],34);tx(340,y+29,f'{a["D_ref"]:+.2f}°',40);arrow((455,y+29),(536,y+29),green);tx(690,y+29,f'{b["D_ref"]:+.2f}°',40);tx(450,y+97,f'变化 {b["D_ref"]-a["D_ref"]:+.2f}°',34)
tx(340,105,'2025.0',34);tx(690,105,'2027.5',34);tx(450,718,'同图05经纬度，椭球高0 km；为预测值',34);save(9,'WMM测试点时间变化比较')
# Dipole ideal example: m points toward northern magnetic dip pole, projected in local EN plane
def dipole(lat,lon):
 a,b,t=map(math.radians,[lat,lon,10]);m=np.array([math.sin(t),0,math.cos(t)]);n=np.array([-math.sin(a)*math.cos(b),-math.sin(a)*math.sin(b),math.cos(a)]);e=np.array([-math.sin(b),math.cos(b),0]);return math.degrees(math.atan2(m@e,m@n))
toy=[dict(lat=45,lon=lon,D=dipole(45,lon)) for lon in [0,90,180,270]]
begin('简单模型：偶极轴与自转轴有夹角')
O=(450,335);d.ellipse((232,117,668,553),fill='#dbe9e9',outline=gray,width=4)
ln((450,88),(450,581),ink,5);P=vpoint(*O,246,10);Q=vpoint(*O,246,190);ln(P,Q,orange,7)
tx(271,119,'自转轴',36);tx(700,118,'偶极轴',36,orange)
d.arc((384,269,516,401),270,280,fill=red,width=7);tx(600,265,'10°',38,red)
tx(450,612,'这只是倾斜10°的理想偶极，非实际地球参数',34);save(10,'倾斜磁偶极轴与地理轴模型')
begin('同在北纬45°，经度不同，偏角也不同',730)
for i,r in enumerate(toy):
 x=120+i*222;y=360;d.ellipse((x-94,y-94,x+94,y+94),outline=gray,width=3);arrow((x,y),(x,y-80),ink,5);arrow((x,y),vpoint(x,y,80,r['D']),blue,7)
 tx(x,235,['0°','90°E','180°','90°W'][i],34);tx(x,510,f'{0 if abs(r["D"])<1e-9 else r["D"]:+.2f}°',34)
tx(450,648,'同一倾斜偶极模型的四条经线；非WMM',34);save(11,'四经度倾斜偶极的当地水平偏角计算')
begin('水平场越弱，同样附加磁场转角越大')
for i,H0 in enumerate([10000,1000]):
 x=232+i*435;y=385;D=math.degrees(math.atan2(100,H0))
 arrow((x,y),(x,y-180),ink,6);arrow((x,y),vpoint(x,y,180,D),blue,6)
 tx(x,140,f'X={H0} nT',36);tx(x,478,'增加Y=100 nT',34);tx(x,530,f'偏转{D:.2f}°',38,blue)
tx(450,608,'同加东向100 nT；箭头等长，非真实大小',34);save(12,'同样东向扰动对强弱水平场的角误差')
begin('高度变化同样改变磁场模型输出',770)
for i,lat in enumerate([80,0,-80]):
 a=row(2025,0,lat);b=row(2025,100,lat);y=155+i*166
 tx(113,y+29,['80°N','赤道','80°S'][i],34);tx(340,y+29,f'{a["D_ref"]:+.2f}°',40);arrow((455,y+29),(536,y+29),green);tx(690,y+29,f'{b["D_ref"]:+.2f}°',40);tx(450,y+97,f'变化 {b["D_ref"]-a["D_ref"]:+.2f}°',34)
tx(340,105,'0 km',34);tx(690,105,'100 km',34);tx(450,718,'2025.0同图05三经纬度；高度参考WGS84',34);save(13,'同一时刻WMM公开点不同高度偏角')
for fn,role in [('compass.jpg','真实指南针特写'),('map.jpg','NOAA NCEI发布的WMM2025 2025.0磁偏角图')]:
 q=p/'originals/photos'/fn;im=Image.open(q);meta.append(dict(path=str(q.relative_to(p)),width=im.width,height=im.height,role=role))
(p/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(p/'calculation.json').write_text(json.dumps(dict(wmm_test_values=raw,tilted_dipole=toy,perturbations=[dict(X=X,Y=100,D=math.degrees(math.atan2(100,X))) for X in [10000,1000]]),indent=2)+'\n')
