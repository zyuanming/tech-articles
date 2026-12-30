import math,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).parent;meta=[]
def begin(title,h=680):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),'#f5f6f1');d=ImageDraw.Draw(im);tx(450,43,title,42,anchor='mt')
def tx(x,y,t,s=34,c='#253c4f',anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def line(a,b,c='#326378',w=5):d.line([a,b],fill=c,width=w)
def arrow(a,b,c='#326378',w=5):
 line(a,b,c,w);ang=math.atan2(b[1]-a[1],b[0]-a[0]);d.polygon([b,(b[0]-22*math.cos(ang-.48),b[1]-22*math.sin(ang-.48)),(b[0]-22*math.cos(ang+.48),b[1]-22*math.sin(ang+.48))],fill=c)
def circ(x,y,r,fill=None,outline=None):d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=outline,width=4)
def save(n,role):
 p=f'assets/{n:02}.png';im.save(root/p);meta.append(dict(path=p,width=900,height=H,min_font_px=34,role=role))
red,blue='#c04439','#6856a5'
ns={'red':1.331,'violet':1.344}
def alpha(i,n,p):
 r=np.arcsin(np.sin(i)/n)
 return (4*r-2*i) if p==1 else (np.pi+2*i-6*r)
def stationary(n,p):return math.acos(math.sqrt((n*n-1)/((p+1)**2-1)))
def path(n,p,i):
 v=np.array([1.,0.]);q=np.array([-math.cos(i),math.sin(i)])
 def refr(v,N,eta):
  ci=-np.dot(N,v);return eta*v+(eta*ci-math.sqrt(1-eta*eta*(1-ci*ci)))*N
 pts=[q.copy()];v=refr(v,q,1/n)
 for _ in range(p):
  q=q-2*np.dot(q,v)*v;pts.append(q.copy());v=v-2*np.dot(q,v)*q
 q=q-2*np.dot(q,v)*v;pts.append(q.copy());v=refr(v,-q,n)
 return pts,v
vals={str(p):{nm:math.degrees(alpha(stationary(n,p),n,p)) for nm,n in ns.items()} for p in (1,2)}
for p in (1,2):
 for nm,n in ns.items():
  pts,v=path(n,p,stationary(n,p));assert abs(math.degrees(math.acos(-v[0]))-vals[str(p)][nm])<1e-9
begin('背向太阳，看向雨滴')
circ(110,300,60,'#f6b849');circ(405,300,38,'#426980');circ(760,135,14,'#7dbcca');circ(760,465,14,'#7dbcca')
arrow((175,300),(360,300),'#ba921d');line((445,300),(820,300),'#687d80',4);line((440,280),(746,140));line((440,320),(746,460))
tx(110,400,'太阳');tx(405,390,'观察者');tx(760,520,'雨滴')
tx(650,335,'反太阳方向',34);tx(450,604,'彩虹半径相对该方向（非比例）',34);save(1,'太阳与反太阳方向、观察者和雨滴')
begin('折射角从表面法线量起')
line((70,300),(830,300),'#4d8a9a',6);line((450,135),(450,530),'#a4a4a1',4);tx(450,120,'法线',34)
i=math.radians(45);r=math.asin(math.sin(i)/ns['red'])
arrow((450-160*math.tan(i),140),(450,300),red,6);arrow((450,300),(450+160*math.tan(r),460),red,6)
tx(275,240,'空气：45°',35);tx(635,440,f'水：{math.degrees(r):.1f}°',35);d.arc((400,250,500,350),start=225,end=270,fill=red,width=4);d.arc((400,250,500,350),start=58,end=90,fill=red,width=4);tx(450,595,'sin i = n × sin r',38);save(2,'Snell定律一次入射示范')
def ray_panel(n,p,color,others=None):
 circ(450,330,155,None,'#8cb6c0')
 def mp(a):return (450+155*a[0],330-155*a[1])
 for n0,c in ([(n,color)]+(others or [])):
  pts,v=path(n0,p,stationary(n0,p))
  first=mp(pts[0]);arrow((95,first[1]),first,c,6)
  for a,b in zip(pts[:-1],pts[1:]):arrow(mp(a),mp(b),c,6)
  last=mp(pts[-1]);q=pts[-1]+.68*v;arrow(last,mp(q),c,6)
begin('主虹：一次内反射')
ray_panel(ns['red'],1,red)
tx(450,590,'进入 → 反射一次 → 离开',38);save(3,'向量实算主虹一次内反射')
begin('不同波长的折射率稍有不同',940)
ray_panel(ns['red'],1,red,[(ns['violet'],blue)])
tx(260,570,'红：n=1.331',34,red);tx(640,570,'紫：n=1.344',34,blue)
diff=vals['1']['red']-vals['1']['violet'];ang=math.radians(diff*4);arrow((725,790),(725-500*math.cos(ang),790+500*math.sin(ang)),red,7);arrow((725,790),(725-500*math.cos(ang),790-500*math.sin(ang)),blue,7);tx(450,670,f'方向差 {diff:.2f}°（夹角放大8倍）',34);save(4,'红紫光对应各自驻点的路径')
I=np.linspace(0,math.pi/2,901)
def plot(i,a,lo,hi,c):
 x=100+700*i/(math.pi/2);y=490-330*(np.array(a)-lo)/(hi-lo)
 d.line([(float(xi),float(yi)) for xi,yi in zip(x,y)],fill=c,width=6)
def axis(lo,hi):
 line((100,160),(100,490),'#263c50',3);line((100,490),(800,490),'#263c50',3)
 for t in [0,30,60,90]:tx(100+700*t/90,535,str(t),34)
 tx(53,162,str(hi),34);tx(55,485,str(lo),34);tx(450,600,'入射角 i（度）',36)
begin('主虹半径有一个最大值')
axis(0,50)
for nm,c in [('red',red),('violet',blue)]:plot(I,np.degrees(alpha(I,ns[nm],1)),0,50,c)
tx(450,120,'反太阳夹角（度）',34);tx(680,210,'红约42°',34,red);tx(690,280,'紫',34,blue);save(5,'主虹角随入射角变化，出现极大值')
# parallel rays sampled in impact parameter b rather than i
bb=np.linspace(.00005,.99995,10000);A=np.degrees(alpha(np.arcsin(bb),ns['red'],1));h,edges=np.histogram(A,bins=np.arange(0,46,2));assert h.sum()==10000
begin('许多入射光线聚集在边界附近')
for j,v in enumerate(h):
 x=108+j*29;bar=330*v/max(h);d.rectangle((x,480-bar,x+25,480),fill='#c75e42')
line((100,480),(800,480),'#2a5464',3)
for v in [0,10,20,30,40]:tx(108+29*v/2,535,str(v),34)
tx(450,120,'每2°内的样本数，相对最大柱',34);tx(450,645,'最高箱1134条；最后一箱724条',34);tx(450,600,'主虹夹角（度），10000条平行截面射线',34);save(6,'均匀impact parameter样本角度直方图，非光强')
begin('副虹：两次内反射')
ray_panel(ns['red'],2,red)
tx(450,590,'进入 → 反射两次 → 离开',38);save(7,'向量实算副虹两次内反射')
begin('副虹半径有一个最小值')
axis(45,180)
for nm,c in [('red',red),('violet',blue)]:plot(I,np.degrees(alpha(I,ns[nm],2)),45,180,c)
tx(450,120,'反太阳方向夹角（度）',34);tx(695,400,'红约50°起',34,red);tx(695,365,'紫',34,blue);save(8,'副虹角随入射角变化，出现极小值')
begin('两道虹的红紫边缘顺序反转')
for nm,p,c,y in [('red',1,red,210),('violet',1,blue,285),('red',2,red,420),('violet',2,blue,495)]:
 a=vals[str(p)][nm];x=100+(a-38)*700/19
 line((100,y),(x,y),'#bbb',3);circ(x,y,10,c);tx(x+(-110 if x>690 else 110),y,f'{a:.2f}°',36,c)
tx(450,125,'由反太阳方向量角半径',34);tx(450,610,'主虹红在外；副虹红在内',36);save(9,'实算四个边缘半径，直接比较色序')
begin('彩虹是视线构成的圆锥')
circ(125,330,28,'#436780')
line((155,330),(755,330),'#8e9d9b',4)
for p,c,R in [(1,red,130),(2,blue,180)]:
 d.ellipse((755-25,330-R,755+25,330+R),outline=c,width=5)
 line((155,330),(755,330-R),c,5);line((155,330),(755,330+R),c,5)
tx(125,410,'眼睛');tx(450,365,'反太阳方向',34);tx(450,570,'圆环是方向截面，不是固定实体',34);tx(450,620,'开角示意，非比例',34);save(10,'两道圆锥截面形成圆环的示意')
begin('移动观察者，换了一批参与的水滴')
for x,c in [(220,red),(380,blue)]:
 circ(x,340,26,c)
 line((x,340),(x+300,120),c,5);line((x,340),(x+300,560),c,5)
 for k in [-1,1]:circ(x+300,340+k*220,13,'#78b8c8')
tx(220,400,'A',36,red);tx(380,400,'B',36,blue);tx(450,630,'两人参与的水滴通常不完全相同',34);save(11,'两个观察位置的光路几何')
begin('太阳越高，主虹顶端通常越低')
line((90,480),(810,480),'#7e938e',5)
for x,hgt,c in [(250,10,red),(640,30,blue)]:
 a=vals['1']['red']-hgt;px=230*(a/42.37);tx(x,530,'地平线',34);line((x,480),(x,480-px),c,6);tx(x,450-px,f'{a:.1f}°',36,c);tx(x,595,f'太阳 {hgt}°',36,c)
tx(450,120,'主虹最上缘高度：角半径 − 太阳高度',34);save(12,'同一主虹角下的顶端高度对照')
for name,role in [('double.jpg','真实双虹和暗带'),('mist.jpg','真实人工水雾彩虹'),('halo.jpg','22°日晕真实反例，不是虹')]:
 p='originals/photos/'+name
 with Image.open(root/p) as pic:
  pic.load();meta.append(dict(path=p,width=pic.width,height=pic.height,role=role))
(root/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(root/'calculation.json').write_text(json.dumps({'indices':ns,'angles_deg':vals,'incident_deg':{str(p):{nm:math.degrees(stationary(n,p)) for nm,n in ns.items()} for p in [1,2]},'bins_2deg':h.tolist(),'rays':10000},indent=2))
