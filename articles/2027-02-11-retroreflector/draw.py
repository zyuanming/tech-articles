from pathlib import Path
import math,json,hashlib
from PIL import Image,ImageDraw,ImageFont
import numpy as np
root=Path(__file__).parent;meta=[]
bg='#f3f4f1';ink='#243a4d';b='#217c8e';o='#db8350';p='#8e5ca8';light='#b9d3d5'
def begin(title,h=690):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),bg);d=ImageDraw.Draw(im);tx(450,35,title,43,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);bb=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert bb[0]>=0 and bb[1]>=0 and bb[2]<=900 and bb[3]<=H,(t,bb)
 d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def ln(a,z,c=ink,w=6):d.line([a,z],fill=c,width=w)
def arrow(a,z,c=b,w=7):
 ln(a,z,c,w);aa=math.atan2(z[1]-a[1],z[0]-a[0]);d.polygon([z,(z[0]-22*math.cos(aa-.5),z[1]-22*math.sin(aa-.5)),(z[0]-22*math.cos(aa+.5),z[1]-22*math.sin(aa+.5))],fill=c)
def dot(x,y,r=10,c=o):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def box(x,y,w,h,c=light):d.rectangle((x,y,x+w,y+h),fill=c)
def save(n,role):
 f=f'assets/{n:02}.png';im.save(root/f);meta.append(dict(path=f,width=900,height=H,min_font_px=34,role=role))
def photo(n,path,role):
 im=Image.open(root/path);im.load();meta.append(dict(path=path,width=im.width,height=im.height,role=role))
def reflect(v,n):return v-2*np.dot(v,n)*n
def trace(start,vector,total):
 x=np.array(start,dtype=float);v=np.array(vector,dtype=float);hits=[];vectors=[v.tolist()]
 # triangular or tetrahedral aperture sum(x)=total, open top. mirrors coordinate planes x_i=0.
 for _ in range(5):
  ts=[(-x[i]/v[i],i) for i in range(len(x)) if v[i]<-1e-12]
  vs=v.sum()
  if vs>1e-12:ts.append(((total-x.sum())/vs,-1))
  t,k=min((t,i) for t,i in ts if t>1e-10);x=x+t*v;hits.append((k,x.tolist()))
  if k==-1:break
  v[k]*=-1;vectors.append(v.tolist())
 return hits,vectors
R2,V2=trace([3,4],[-1,-2],7)
R3,V3=trace([3,4,5],[-1,-2,-3],12)
F3,FV3=trace([10,1,1],[-1,-2,-3],12)
assert [a for a,_ in R2]==[1,0,-1] and [a for a,_ in R3]==[2,1,0,-1] and [a for a,_ in F3]==[2,1,-1]
rng=np.random.default_rng(20261231)
v=rng.normal(size=(1000,3));res=np.array([reflect(reflect(reflect(x,np.eye(3)[0]),np.eye(3)[1]),np.eye(3)[2]) for x in v]);assert np.array_equal(res,-v)
angles=[10,25,40,60]
photo(1,'originals/photos/bicycle.jpg','真实自行车闪光灯反光安全装置')
begin('普通反射与回归反射')
for i,(name,x) in enumerate([('漫反射',170),('镜面反射',450),('回归反射',730)]):
 tx(x,145,name,36);ln((x-100,400),(x+100,400),ink,9);arrow((x-80,205),(x,397),o)
 if i==0:
  for a in [-55,-20,30,60]:arrow((x,395),(x+125*math.sin(math.radians(a)),395-125*math.cos(math.radians(a))),b,4)
 elif i==1:arrow((x,395),(x+80,205),b)
 else:arrow((x+8,395),(x-72,205),b)
tx(450,565,'橙：入射方向；蓝：离开方向',34);save(2,'三类反射方向概念区别')
photo(3,'originals/photos/road-marker.jpg','真实道路导向柱上的反射器')
begin('一面镜子只能翻转一个方向')
x,y=430,420
ln((85,y),(815,y),ink,8);ln((x,130),(x,530),'#a2b2b9',3)
a=math.radians(40);q=(x-245*math.sin(a),y-245*math.cos(a));z=(x+245*math.sin(a),y-245*math.cos(a))
arrow(q,(x,y-4),o);arrow((x,y-4),z,b)
tx(300,280,'40°',34);tx(560,280,'40°',34);tx(450,565,'水平分量不变，竖直分量反号',34);save(4,'平镜40度入射反射与法向')
begin('两面垂直镜子的第一次反射')
def xy(x):return (170+x[0]*75,525-x[1]*75)
ln(xy([0,0]),xy([7,0]),ink,8);ln(xy([0,0]),xy([0,5.3]),ink,8)
seq=[[3,4]]+[x[1] for x in R2]
arrow(xy(seq[0]),xy(seq[1]),o);arrow(xy(seq[1]),xy(seq[2]),b)
dot(*xy(seq[1]));tx(300,550,'(1,0)',34);tx(590,205,'入射 (−1, −2)',34,o);tx(595,395,'反射 (−1, +2)',34,b)
tx(450,625,'先遇到水平镜：只翻转竖直方向',34);save(5,'二维光线首次真实反射')
begin('第二次反射使方向完全反过来')
ln(xy([0,0]),xy([7,0]),ink,8);ln(xy([0,0]),xy([0,5.3]),ink,8)
for a,z,c in zip(seq,seq[1:],[o,p,b]):arrow(xy(a),xy(z),c)
for coord in seq[1:3]:dot(*xy(coord))
ln(xy([1.6,5.4]),xy([7,0]),'#a4b5bd',3);tx(550,285,'开口 x+y=7',34);tx(120,375,'(0,2)',34);tx(290,550,'(1,0)',34);tx(620,185,'离开 (+1, +2)',34,b);tx(450,615,'出口与入口可以错开，方向反平行',34);save(6,'二维实际光线第二反射与偏移出口')
begin('镜面夹角不是90°会怎样')
# direction angle chosen 15 degrees relative horizontal; line-reflection maps alpha→2phi−alpha.
for i,alpha in enumerate([90,80]):
 x=215+i*440;y=370
 ln((x-145,y),(x+145,y),ink,7)
 aa=math.radians(alpha);ln((x,y),(x+145*math.cos(aa),y-145*math.sin(aa)),ink,7)
 tx(x,170,f'{alpha}° 夹角',36)
 # use directions only, not a path: vector orientations 15 and 15+2alpha.
 for ang,c,yy in [(15,o,480),(15+2*alpha,b,550)]:
  ang=math.radians(ang);arrow((x,yy),(x+100*math.cos(ang),yy-100*math.sin(ang)),c,6)
 tx(x,625,'反向' if alpha==90 else '偏离反向20°',34)
tx(450,115,'橙：入射；蓝：出射（只画方向）',34);save(7,'反射变换合成得到2倍镜面夹角，箭头只表示方向')
photo(8,'originals/photos/corner-cube.jpg','真实三面金色角反射镜')
begin('三次反射，各翻转一个分量')
for i,V in enumerate(V3):
 y=150+i*115
 tx(150,y,['入射','碰 z 面','碰 y 面','碰 x 面'][i],34)
 for j,w in enumerate(V):
  box(300+j*170,y-39,135,78,b if w>0 else o);tx(367+j*170,y,f'{int(w):+d}',42,'#ffffff')
tx(450,640,'依次列出x、y、z分量',34);save(9,'三维光线真实反射向量顺序')
begin('三面角里的真实路径投影',850)
def iso(x):
 return (460+(x[0]-x[1])*45,530-(x[0]+x[1])*24-x[2]*43)
# aperture vertices on coordinate axes; geometric path projected from 3D.
O=[0,0,0];A=[12,0,0];B=[0,12,0];C=[0,0,12]
# smaller projected scale to keep within bounds
def iso(x):return (450+(x[0]-x[1])*30,545-(x[0]+x[1])*17-x[2]*34)
for a,z in [(O,A),(O,B),(O,C),(A,B),(B,C),(C,A)]:ln(iso(a),iso(z),'#95adb3',4)
s=[[3,4,5]]+[x[1] for x in R3]
for i,(a,z) in enumerate(zip(s,s[1:])):arrow(iso(a),iso(z),[o,p,p,b][i],7)
for j,x in enumerate(s[1:4]):dot(*iso(x),9)
for j,(px,py) in enumerate([(260,235),(580,350),(260,460)]):
 ln(iso(s[j+1]),(px,py),'#708d99',3);dot(px,py,19,ink);tx(px,py,j+1,34,'#ffffff')
tx(450,590,'灰三角：开口 x+y+z=12；投影非实际角度',34);tx(450,655,'① z面 (4/3, 2/3, 0)',34);tx(450,710,'② y面 (1, 0, 1)',34);tx(450,765,'③ x面 (0, 2, 4)；出口 (1,4,7)',34);save(10,'实际三维反射交点的等轴投影')
begin('有限开口：不一定能碰到三面',850)
for a,z in [(O,A),(O,B),(O,C),(A,B),(B,C),(C,A)]:ln(iso(a),iso(z),'#95adb3',4)
s=[[10,1,1]]+[x[1] for x in F3]
for i,(a,z) in enumerate(zip(s,s[1:])):arrow(iso(a),iso(z),[o,p,b][i],7)
for x in s[1:3]:dot(*iso(x),9)
# additional magnified path in left enclosed region; same projection scale times 3.5.
base0=np.array(iso(s[0]));magn=lambda x:tuple(np.array([220,220])+(np.array(iso(x))-base0)*3.5)
d.rectangle((65,150,370,500),outline='#9eb3ba',width=4)
for i,(a,z) in enumerate(zip(s,s[1:])):arrow(magn(a),magn(z),[o,p,b][i],6)
for j,(px,py) in enumerate([magn(s[1]),magn(s[2])]):dot(px,py,10);tx(px-35,py+25,j+1,34)
tx(220,465,'局部放大3.5倍',34);tx(450,590,'灰三角：同一开口；x分量仍为负',34);tx(450,655,'① z面 (29/3, 1/3, 0)',34);tx(450,710,'② y面 (19/2, 0, 1/2)',34);tx(450,765,'出口 (9,1,2)；没有碰到x面',34);save(11,'三维有限孔径真实未完成第三次反射反例')
begin('灯与人眼通常不在同一点')
# illustrative spread, not actual material transmission.
box(70,230,115,190,'#b4c6c9');dot(175,255,17,o);dot(175,395,17,b);dot(755,315,30,'#d8b45a')
arrow((190,255),(725,310),o)
for end in [(190,115),(190,185),(190,255),(190,325),(190,395)]:arrow((725,315),end,b,4)
tx(142,185,'灯',34,o);tx(142,475,'眼睛',34,b);tx(730,230,'反光片',34)
tx(450,580,'蓝线是示意回返角度分布，不是实测',34);save(12,'回返光有实际有限角宽，使近旁眼睛能看到')
begin('观察角会随距离改变')
D=[10,50,100];angs=[math.degrees(math.atan(.7/x)) for x in D]
for j,(dist,ang) in enumerate(zip(D,angs)):
 y=190+j*140;tx(145,y,f'{dist}米',34);box(250,y-25,450*ang/angs[0],50,b);tx(785,y,f'{ang:.2f}°',34)
tx(450,630,'示例：灯与眼睛横向相隔0.7米',34);save(13,'假设灯眼距0.7米精确观察角随距离变化')
photo(14,'originals/photos/apollo11.jpg','Apollo11真实月面反射器装置')
begin('月球反光也可以变成距离')
dist=385000000;c=299792458;t=2*dist/c
dot(160,320,72,b);dot(750,320,45,'#8c9396')
arrow((240,280),(694,280),o);arrow((694,365),(240,365),b)
tx(160,435,'地球',34);tx(750,435,'月球',34);tx(465,165,'往返约2.57秒',42)
tx(450,590,'平均距离385000公里，示意图不按比例',34);save(15,'地月平均距离实际光速往返时间计算')
(root/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(root/'calculation.json').write_text(json.dumps({'ray2_hits':R2,'ray2_vectors':V2,'ray3_hits':R3,'ray3_vectors':V3,'miss3_hits':F3,'miss3_vectors':FV3,'orthogonal_random_vectors_exactly_reversed':int(len(v)),'observer_offset_m':.7,'observer_distance_m':D,'observer_angle_deg':angs,'light_speed_m_s':c,'mean_moon_distance_m':dist,'roundtrip_s':t},indent=2))
print(R2,R3,F3,angs,t)
