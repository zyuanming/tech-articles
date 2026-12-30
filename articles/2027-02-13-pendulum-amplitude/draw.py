from pathlib import Path
import numpy as np, math,json
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).parent;meta=[]
bg='#f6f4ee';ink='#253b4d';blue='#277f90';orange='#ce7844';green='#268c68';light='#cdd8d6'
def begin(title,h=690):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),bg);d=ImageDraw.Draw(im);tx(450,35,title,43,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);bb=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert bb[0]>=0 and bb[1]>=0 and bb[2]<=900 and bb[3]<=H,(t,bb);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def ln(a,b,c=ink,w=6):d.line([a,b],fill=c,width=w)
def arrow(a,b,c=orange,w=6):
 ln(a,b,c,w);v=math.atan2(b[1]-a[1],b[0]-a[0]);d.polygon([b,(b[0]-20*math.cos(v-.5),b[1]-20*math.sin(v-.5)),(b[0]-20*math.cos(v+.5),b[1]-20*math.sin(v+.5))],fill=c)
def dot(x,y,n=12,c=orange):d.ellipse((x-n,y-n,x+n,y+n),fill=c)
def box(x,y,w,h,c=blue):d.rectangle((x,y,x+w,y+h),fill=c)
def save(n,role):
 f=f'assets/{n:02}.png';im.save(r/f);meta.append(dict(path=f,width=900,height=H,min_font_px=34,role=role))
def photo(path,role):
 i=Image.open(r/path);i.load();meta.append(dict(path=path,width=i.width,height=i.height,role=role))
g=9.80665;L=g/math.pi**2;T0=2*math.pi*math.sqrt(L/g);nodes,weights=np.polynomial.legendre.leggauss(128)
u=(nodes+1)*math.pi/4
def T(deg):
 k=math.sin(math.radians(deg)/2)
 return float(4*math.sqrt(L/g)*math.pi/4*np.sum(weights/np.sqrt(1-k*k*np.sin(u)**2)))
deg=[1,5,10,15,30,60,90,120]
periods={a:T(a) for a in deg}
def rk(deg,tmax=12,dt=.001,gamma=0):
 n=round(tmax/dt);ts=np.arange(n+1)*dt;Y=np.empty((n+1,2));Y[0]=math.radians(deg),0
 def f(x):return np.array([x[1],-g/L*math.sin(x[0])-gamma*x[1]])
 for i in range(n):
  x=Y[i];a=f(x);b=f(x+a*dt/2);c=f(x+b*dt/2);dd=f(x+c*dt);Y[i+1]=x+dt*(a+2*b+2*c+dd)/6
 crossings=[]
 for i in range(n):
  if Y[i,0]>0 and Y[i+1,0]<=0:crossings.append(float(ts[i]+dt*Y[i,0]/(Y[i,0]-Y[i+1,0])))
 return ts,Y,crossings
runs={n:rk(n) for n in (5,30,60,90,120)}
errors={n:float(max(abs(np.diff(v[2])-periods[n]))) for n,v in runs.items()}
assert max(errors.values())<1e-7,errors
def coords(x,y,theta,length=280):
 a=math.radians(theta);return (x+length*math.sin(a),y+length*math.cos(a))
def pend(x,y,l,angle,c):
 p=coords(x,y,angle,l);ln((x,y),p,c,8);dot(*p,28,c);dot(x,y,8,ink);return p
photo('originals/photos/clock.jpg','真实摆钟实例')
begin('同一根杆，两种起始摆角')
for x,a,c in [(230,10,blue),(670,60,orange)]:
 ln((x,155),(x,435),light,4);pend(x,155,220,a,c);pend(x,155,220,-a,c)
 tx(x,565,f'最大摆角 {a}°',36,c)
tx(450,635,'质量和摆长相同；从静止释放',34);save(2,'两种同长度释放振幅几何示意')
begin('把重力分成两个方向')
p0=pend(420,130,290,40,blue);ln((420,130),(420,495),light,4)
arrow(p0,(p0[0],p0[1]+185),orange)
a=math.radians(40);mag=185*math.sin(a);pt=(p0[0]-mag*math.cos(a),p0[1]+mag*math.sin(a));arrow(p0,pt,green)
pr=(p0[0]+185*math.cos(a)*math.sin(a),p0[1]+185*math.cos(a)*math.cos(a));arrow(p0,pr,blue)
ln(pt,(p0[0],p0[1]+185),'#b2c0c1',3);ln(pr,(p0[0],p0[1]+185),'#b2c0c1',3)
d.arc((340,50,500,210),start=50,end=90,fill=ink,width=4);tx(480,220,'θ',34);tx(300,455,'切向 mg sinθ',34,green);tx(735,415,'径向',34,blue);tx(735,455,'mg cosθ',34,blue);tx(730,520,'重力 mg',34,orange);tx(450,635,'切向分量让摆锤向最低点运动',34);save(3,'重力切向和杆方向的真实向量分解')
begin('小角度时，两条曲线几乎重合')
def chart_axes(x0=115,y0=540,x1=805,y1=140):ln((x0,y0),(x1,y0),ink,3);ln((x0,y0),(x0,y1),ink,3)
chart_axes()
for i,x in enumerate([0,30,60,90]):
 tx(115+690*x/90,590,x,34)
for y in [0,.5,1,1.5]:
 tx(59,540-400*y/1.6,str(y),34)
A=np.linspace(0,math.pi/2,201)
for val,c in [(A,orange),(np.sin(A),blue)]:
 d.line([(115+690*x/(math.pi/2),540-400*y/1.6) for x,y in zip(A,val)],fill=c,width=7)
tx(470,125,'横轴：角度（°）',34);tx(280,645,'蓝 sinθ',34,blue);tx(640,645,'橙 θ（弧度）',34,orange);save(4,'实际sin theta 与小角度线性曲线')
begin('角度大时，恢复力相对变弱')
for i,a in enumerate([5,30,60,90]):
 y=155+i*115;tx(130,y,f'{a}°',36);k=math.sin(math.radians(a))/math.radians(a);box(250,y-23,475*k,46,blue);tx(815,y,f'{k:.3f}',34)
tx(450,650,'真实切向重力 ÷ 线性近似的值',34);save(5,'实际恢复力与线性预测比值 sinθ/θ')
begin('摆得更高，初始势能也更高')
for x,a,c in [(220,30,blue),(600,60,orange)]:
 y=150;ln((x,y),(x,y+320),light,3);pt=pend(x,y,280,a,c);ln((x-60,y+280),(x+130,y+280),light,4)
 h=1-math.cos(math.radians(a));tx(x,505,f'{a}°',34,c);tx(x,560,f'高度 {h:.3f} L',34,c);hx=pt[0]-45;arrow((hx,y+280),(hx,pt[1]),green,4);ln((hx,pt[1]),pt,green,3)
tx(450,630,'从最高点释放，最低点速度会更快',34);save(6,'相同摆长两个起始角度的实际势能高度')
begin('实际积分：更大的摆幅需要更久')
# normalize each by its own initial amplitude to separate amplitude effect from phase
for y,l in [(140,'+1'),(340,'0'),(540,'−1')]:ln((115,y),(805,y),light,3);tx(60,y,l,34)
for n,c in [(5,blue),(60,orange)]:
 ts,Y,_=runs[n];idx=(ts<=5.5)[::10];xx=ts[::10][idx];ang=Y[::10][idx,0]/math.radians(n)
 d.line([(115+x/5.5*690,340-y*200) for x,y in zip(xx,ang)],fill=c,width=6)
for x in [0,1,2,3,4,5]:tx(115+x/5.5*690,590,x,34)
tx(450,113,'相对位移角 θ/初始角',34);tx(450,645,'时间（秒）｜蓝5°，橙60°',34);save(7,'真实RK4归一化角位移时间曲线')
begin('最低点速度更快，却不是先到')
for i,n in enumerate([5,30,60,90]):
 y=145+i*115;tt=runs[n][2][0];speed=math.sqrt(2*g*L*(1-math.cos(math.radians(n))))
 tx(130,y,f'{n}°',36);box(230,y-25,380*tt/(periods[90]/4),50,blue);tx(720,y,f'{tt:.3f}s',34)
 tx(450,y+45,f'最低点速度 {speed:.2f} m/s',34)
tx(450,650,'蓝条为释放到最低点的实际积分时间',34);save(8,'RK4首个过零时间与能量法最低点速度')
begin('摆角越大，完整周期越长')
chart_axes()
for n in [0,30,60,90,120]:tx(115+690*n/120,590,n,34)
for y in [2,2.2,2.4,2.6,2.8]:
 tx(55,540-400*(y-2)/.8,f'{y:.1f}',34)
A=np.linspace(0,120,121)
for arr,c in [(np.array([T(x) for x in A]),blue),(T0*(1+np.radians(A)**2/16),orange)]:
 d.line([(115+690*x/120,540-400*(y-2)/.8) for x,y in zip(A,arr)],fill=c,width=6)
tx(450,113,'周期（秒）',34);tx(450,645,'摆角（°）｜蓝数值积分，橙二阶近似',34);save(9,'精确周期数值积分曲线与二阶近似')
begin('若在5°标定，摆幅改变后一天慢多少')
drifts={n:86400*(1-periods[5]/periods[n]) for n in (10,15,30,60)}
for i,(n,l) in enumerate(drifts.items()):
 y=155+i*115;tx(130,y,f'{n}°',34);box(245,y-22,410*l/max(drifts.values()),44,orange);tx(800,y,f'{l:.0f}s',34)
tx(450,650,'假设全天振幅不变，无其他误差',34);save(10,'校准于5度的理想钟一日累计走慢')
photo('originals/photos/escapement.jpg','真实19世纪末摆钟擒纵机构锚与擒纵轮')
begin('如果不补充能量，摆幅会慢慢缩小')
ts,YY,cross=rk(30,20,.001,.12)
# actual damping run trace
for y,l in [(140,'30°'),(340,'0°'),(540,'−30°')]:ln((115,y),(805,y),light,3);tx(52,y,l,34)
d.line([(115+x/20*690,340-math.degrees(z)*200/30) for x,z in zip(ts[::10],YY[::10,0])],fill=blue,width=5)
for x in (0,5,10,15,20):tx(115+690*x/20,590,x,34)
tx(450,650,'时间（秒），阻尼模型，非现场实测',34);save(12,'RK4阻尼摆幅衰减真实模拟')
photo('originals/photos/huygens.png','惠更斯1673年摆钟原始历史绘图公开领域版本')
begin('圆弧与摆线，走的路径不同')
a=L/4
# original scaled coordinates normalized L, same radius at bottom
u=np.linspace(-math.pi,math.pi,301)
X=a*(u+np.sin(u));Y=a*(1-np.cos(u))
th=np.linspace(-math.asin(math.pi/4),math.asin(math.pi/4),301)
x=L*np.sin(th);y=L*(1-np.cos(th))
p=lambda x,y:(450+x/L*400,510-y/L*400)
d.line([p(a,b) for a,b in zip(x,y)],fill=orange,width=7);d.line([p(a,b) for a,b in zip(X,Y)],fill=blue,width=7)
dot(450,510,9,ink);ln(p(-L*math.pi/4,0),p(L*math.pi/4,0),light,3);tx(136,552,'−0.785L',34);tx(450,552,'0',34);tx(764,552,'+0.785L',34);tx(450,604,'蓝：摆线；橙：圆弧；底部曲率相同',34);tx(450,651,'相同横坐标范围；非机械装置图',34);save(14,'原始绘制同底部曲率半径的摆线和圆弧')
begin('摆线上的弧长真的服从简谐运动')
# s=4a sin(u/2), potential y=s²/(8a), acceleration −g*s/(4a)
Tcyc=4*math.pi*math.sqrt(a/g)
for x,l in [(115,0),(345,1),(575,2),(805,3)]:tx(x,590,l,34)
for y,l in [(140,'1'),(340,'0'),(540,'−1')]:ln((115,y),(805,y),light,3);tx(55,y,l,34)
t=np.linspace(0,3,601)
for frac,c in [(0.75,orange),(.25,blue)]:
 d.line([(115+x/3*690,340-frac*math.cos(math.sqrt(g/(4*a))*x)*200) for x in t],fill=c,width=7)
tx(450,110,'弧长 s/(4a)，两种释放距离',34);tx(450,645,'时间（秒）｜蓝0.25，橙0.75；周期2秒',34);save(15,'摆线实际简谐解析曲线，两不同初始弧长周期相同')
(r/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(r/'calculation.json').write_text(json.dumps({'g':g,'L':L,'T0':T0,'periods_s':periods,'rk4_crossings':{n:x[2] for n,x in runs.items()},'rk4_max_period_abs_error':errors,'clock_loss_s_at_86400_calibrated_at_5deg':drifts,'cycloid_a':a,'cycloid_period_s':Tcyc,'damped_angle_end_deg':math.degrees(YY[-1,0])},indent=2))
print(periods,drifts,errors)
