from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np, math, json
root=Path(__file__).parent
meta=[]
def begin(title,h=650):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),'#f5f5ef');d=ImageDraw.Draw(im);tx(450,44,title,42,anchor='mt')
def tx(x,y,t,s=34,c='#21384e',anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def box(x,y,w,h,fill='#287f8e',outline=None):d.rectangle((x,y,x+w,y+h),fill=fill,outline=outline,width=3)
def line(a,b,c='#305d78',w=5):d.line([a,b],fill=c,width=w)
def circle(x,y,r,fill=None,outline=None):d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=outline,width=4)
def save(n,role):
 p=f'assets/{n:02}.png';im.save(root/p);meta.append(dict(path=p,width=900,height=H,min_font_px=34,role=role))
def plot(vec,ystart=330,amp=120,col='#326e9b',x0=95,x1=805):
 pts=[(x0+(x1-x0)*i/(len(vec)-1),ystart-amp*v) for i,v in enumerate(vec)]
 d.line(pts,fill=col,width=6)
lam=299792458/2.45e9*100;k=2*math.pi/lam
xx=np.linspace(0,lam*2,721);phase=k*xx
begin('一束波与反射波同处一地')
plot(np.sin(phase),240,80,'#287f8e');plot(np.sin(phase),460,80,'#be664c')
line((95,240),(805,240),'#bec3c4',2);line((95,460),(805,460),'#bec3c4',2)
tx(450,130,'向右传播的入射波（某时刻）',34);tx(450,570,'向左传播的反射波（同一时刻）',34)
save(1,'金属反射导致同一位置两列波，示意相位')
begin('频率与波长：家用常见 2.45 GHz')
line((95,320),(805,320),'#b9b9b9',2)
plot(np.sin(phase),320,125)
line((95,500),(450,500));line((95,480),(95,520));line((450,480),(450,520))
tx(272,550,f'λ ≈ {lam:.2f} cm',38)
tx(712,550,'真空中的波长',34);save(2,'以光速和2.45GHz计算波长')
begin('驻波：位置不变的波节')
for v,c in [(np.sin(phase),'#287f8e'),(-np.sin(phase),'#be664c')]:
 plot(v,340,150,c)
line((95,340),(805,340),'#c0c6c7',2)
for x in [95,272.5,450,627.5,805]:circle(x,340,9,'#1a364d')
tx(450,565,'两条曲线：相隔半周期的电场',34);save(3,'两时刻驻波节点保持不动')
begin('加热看电场均方，不看方向')
plot(np.sin(phase)**2,480,310,'#be664c');line((95,480),(805,480),'#a8ada9',2)
tx(110,140,'强',34);tx(110,530,'弱',34)
line((272,155),(450,155));line((272,145),(272,165));line((450,145),(450,165))
tx(360,120,f'约 {lam/2:.2f} cm',34)
tx(450,577,'相对电场平方（理想一维）',34);save(4,'sin²电场幅度平方的节点和峰间距')
begin('交变电场使有损材料吸收能量',650)
for x,sgn in [(240,1),(660,-1)]:
 circle(x-30*sgn,270,49,'#cc7050');circle(x+48*sgn,230,27,'#5ba4be');circle(x+48*sgn,310,27,'#5ba4be')
 line((x-100*sgn,145),(x+100*sgn,145),'#287f8e');d.polygon([(x+100*sgn,145),(x+73*sgn,130),(x+73*sgn,160)],fill='#287f8e')
tx(240,420,'一个方向的场',34);tx(660,420,'相反方向的场',34)
tx(450,500,'分子极化响应有滞后，能量耗散',34);tx(450,562,'只是偶极示意，不是分子轨迹',34);save(5,'介电损耗的概念图')
# fixed illustrative power map, not actual cavity calculation
def P(x):return .2+.8*np.sin(k*x)**2
ang=np.linspace(0,2*np.pi,720,endpoint=False)
rr=np.linspace(0,8,321);averages=P(rr[:,None]*np.cos(ang)).mean(axis=1)
N=300;axis=np.linspace(-8,8,N);X,Y=np.meshgrid(axis,axis);R=np.hypot(X,Y)
def heat(A):
 low=np.array([40,85,130]);hi=np.array([251,162,66]);a=np.clip(A,0,1);rgb=np.round(low+(hi-low)*a[:,:,None]).astype('uint8');rgb[R>8]=[245,245,239];return Image.fromarray(rgb).resize((460,460),Image.Resampling.NEAREST)
def legend():
 for i in range(100):box(750,210+i*3,35,3,tuple(np.round(np.array([40,85,130])+(np.array([251,162,66])-np.array([40,85,130]))*(1-i/99)).astype(int)))
 tx(820,212,'1.0',34);tx(820,510,'0.0',34)
begin('假设固定条纹功率分布',740);im.paste(heat(P(X)),(190,130));legend();tx(450,650,'圆形食物截面，颜色为相对功率',34);save(6,'明确假设的二维条纹功率图')
begin('同一块食物上的点怎样移动',740);im.paste(heat(P(X)),(190,130))
circle(420,360,170,None,'white');circle(420,360,7,'white')
for th in [0,math.pi/2,math.pi,math.pi*1.5]:circle(420+170*math.cos(th),360+170*math.sin(th),10,'white')
tx(450,650,'圆心不动，偏心点走过冷热条纹',34);save(7,'相对炉腔坐标的旋转路径')
begin('半径不同，采样曲线也不同',650)
for r,col in [(0,'#287f8e'),(3,'#ac7047'),(6,'#b5484b')]:plot(P(r*np.cos(ang)),480,320,col)
line((95,480),(805,480),'#bcbcbc',2)
tx(46,416,'0.2',34);tx(43,160,'1.0',34);tx(450,110,'相对功率',34)
tx(95,535,'0°');tx(450,535,'180°');tx(800,535,'360°')
tx(220,578,'0 cm',34,'#287f8e');tx(450,578,'3 cm',34,'#ac7047');tx(680,578,'6 cm',34,'#b5484b');save(8,'720个角样本三条功率轨迹')
A=np.interp(R,rr,averages)
begin('一整圈的时间平均功率',740);im.paste(heat(A),(190,130));legend();tx(450,650,'转动使条纹变成同心分布',34);save(9,'按半径角平均而非真实炉内温度')
begin('各半径的平均功率不相同',650)
plot(averages,480,320,'#b5484b');line((95,480),(805,480),'#bec3c4',2)
for i in range(5):tx(95+177.5*i,525,str(2*i),34)
tx(450,580,'半径（cm）',38);tx(450,115,'整圈平均相对功率',34);tx(60,160,'1',34);tx(60,480,'0',34)
save(10,'321个半径的精确离散积分结果')
# toy diffusion discrete cyclic graph, no physical seconds
v=np.array([0,0,1,1,0,0,1,1],float);w=v.copy()
for _ in range(6):w=.5*w+.25*np.roll(w,1)+.25*np.roll(w,-1)
begin('热传导会进一步平滑温差',640)
for j,(vals,col) in enumerate([(v,'#be664c'),(w,'#287f8e')]):
 for i,z in enumerate(vals):
  x=100+i*91+j*31;box(x,420-250*z,26,250*z,col)
line((90,420),(815,420),'#b9b9b9',3);tx(56,170,'1',34);tx(52,295,'0.5',34);tx(55,420,'0',34);tx(450,495,'橙：初始；青：6次数值平滑',34)
tx(450,570,'无量纲扩散示意，不是实际温度',34);save(11,'循环网格热扩散的独立边界模型')
for name,role in [('oven.jpg','真实微波炉外观'),('interior.jpg','真实微波炉内腔与转盘'),('thermal.png','论文实测热像和照片 Figure 8'),('slices.png','论文样本真实切面照片 Figure 7')]:
 p='originals/photos/'+name
 with Image.open(root/p) as img:
  img.load();meta.append(dict(path=p,width=img.width,height=img.height,role=role))
(root/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(root/'calculation.json').write_text(json.dumps({'wavelength_cm':lam,'half_cm':lam/2,'rotation_samples':720,'radius_samples':321,'mean_r0_3_6':[float(P(r*np.cos(ang)).mean()) for r in [0,3,6]],'average_min_max':[float(averages.min()),float(averages.max())],'initial_diffusion':v.tolist(),'diffusion6':w.tolist()},indent=2))
