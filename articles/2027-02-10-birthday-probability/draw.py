from pathlib import Path
from fractions import Fraction
from itertools import product
import numpy as np, math,json
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).parent;meta=[]
bg='#f9f4ea';ink='#2b4153';blue='#387c91';orange='#de8951';green='#248d77';light='#cadde1'
def begin(title,h=650):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),bg);d=ImageDraw.Draw(im);tx(450,35,title,43,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2)
 b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b)
 d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def box(x,y,w,h,c=blue,outline=None):d.rectangle((x,y,x+w,y+h),fill=c,outline=outline,width=3)
def ln(a,b,c=ink,w=4):d.line([a,b],fill=c,width=w)
def circ(x,y,rad,c):d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=c)
def save(n,role):
 p=f'assets/{n:02}.png';im.save(r/p);meta.append(dict(path=p,width=900,height=H,min_font_px=34,role=role))
def prob(n,m=365):
 if n>m:return Fraction(1)
 p=Fraction(1)
 for i in range(n):p*=Fraction(m-i,m)
 return 1-p
def fixed(total):return 1-Fraction(364,365)**(total-1)
rng=np.random.default_rng(20261230)
S=rng.integers(1,366,size=(200000,23))
counts=np.sort(S,axis=1)
match=np.any(np.diff(counts,axis=1)==0,axis=1)
pair_counts=np.zeros(len(S),int)
for i in range(23):
 for j in range(i+1,23):pair_counts+=(S[:,i]==S[:,j])
sample=S[np.flatnonzero(match)[0]]; repeat=[int(x) for x in np.unique(sample) if np.count_nonzero(sample==x)>1]
# exact finite model distribution of n=3 six equally likely dates vs weighted (3 likely dates weight 2 and 3 less likely weight 1)
weights=[2,2,2,1,1,1]
u=sum(Fraction(1,216) for s in product(range(6),repeat=3) if len(set(s))<3)
v=sum(Fraction(math.prod(weights[i] for i in s),9**3) for s in product(range(6),repeat=3) if len(set(s))<3)
begin('一次随机样本，三对撞生日')
for i,x in enumerate(sample):
 xx=32+(i%6)*145;yy=125+(i//6)*105
 box(xx,yy,125,76,orange if x in repeat else light);tx(xx+62,yy+38,int(x),36)
tx(450,590,'每格是一天编号，橙色表示重复',34);save(1,'固定种子200000次样本中第一组发生重复的23个日期')
begin('和谁比，问题就不同')
for i in range(8):
 x=450+240*math.cos(i*2*math.pi/8);y=330+190*math.sin(i*2*math.pi/8)
 if i:ln((690,330),(x,y),blue,3)
for i in range(8):
 x=450+240*math.cos(i*2*math.pi/8);y=330+190*math.sin(i*2*math.pi/8);circ(x,y,23,orange if i==0 else blue)
tx(450,585,'固定一个人：8人中只有7种配对',34);save(2,'固定目标生日比较的七条边')
begin('任意两个人都可以成为一对')
for i in range(8):
 for j in range(i+1,8):
  a=(450+240*math.cos(i*2*math.pi/8),330+190*math.sin(i*2*math.pi/8));b=(450+240*math.cos(j*2*math.pi/8),330+190*math.sin(j*2*math.pi/8));ln(a,b,blue,3)
for i in range(8):circ(450+240*math.cos(i*2*math.pi/8),330+190*math.sin(i*2*math.pi/8),23,orange)
tx(450,585,'8个人之间一共有28种配对',34);save(3,'任意两人的28条边')
begin('23人究竟有多少对？')
for i in range(23):
 for j in range(23):
  if i<j:box(170+j*24,125+i*18,21,15,blue)
  elif i==j:box(170+j*24,125+i*18,21,15,orange)
tx(450,580,'只数蓝色上三角：23×22÷2＝253',34);save(4,'实际23乘23配对上三角')
begin('只有3个日期，先枚举两个人')
for i in range(3):
 for j in range(3):
  box(250+j*140,165+i*115,120,90,orange if i==j else light);tx(310+j*140,210+i*115,f'{i+1},{j+1}')
tx(450,570,'9种等可能结果，3种重复',34);save(5,'3日2人9种等概率结果')
begin('再进来第3个人')
for x,n,lab in [(190,3,'第1人'),(450,2,'第2人'),(710,1,'第3人')]:
 tx(x,180,lab,36)
 for i in range(3):box(x-84+i*60,260,49,70,blue if i<n else orange);tx(x-60+i*60,295,'√' if i<n else '×',34,'#ffffff')
 tx(x,385,f'{n}/3',44)
tx(450,530,'互不重复：3/3×2/3×1/3＝2/9',38);save(6,'三个人三天条件概率模型')
begin('365天也是同样的乘法')
for j,(n,label) in enumerate([(1,'第1人'),(2,'第2人'),(3,'第3人'),(23,'第23人')]):
 y=150+j*105;tx(110,y,label,34);box(210,y-23,500,47,orange);box(210,y-23,500*(366-n)/365,47,blue);tx(790,y,f'{366-n}/365',34)
tx(450,600,'蓝：尚未使用的日期；橙：已使用',34);save(7,'无重复条件下第1/2/3/23人可接受日期比例')
def chart(title,series,limit=60,cap=None):
 begin(title,690)
 for tick in [0,.25,.5,.75,1]:
  y=540-370*tick;ln((125,y),(795,y),'#cbd7d9',2);tx(51,y,f'{tick*100:.0f}%',34)
 for n in [1,20,40,60]:
  x=125+(n-1)/(limit-1)*670;tx(x,590,n,34)
 for arr,c in series:
  pts=[(125+(i)/(limit-1)*670,540-370*float(p)) for i,p in enumerate(arr)]
  d.line(pts,fill=c,width=7)
 if cap:tx(450,650,cap,34)
chart('任意一对重复的概率',[( [prob(n) for n in range(1,61)],blue)],cap='横轴：总人数')
for n in (22,23):
 x=125+(n-1)/59*670;y=540-370*float(prob(n));circ(x,y,9,orange)
tx(560,465,'22人 47.57%',34,orange);ln((500,445),(125+21/59*670,540-370*float(prob(22))),orange,3)
tx(560,330,'23人 50.73%',34,green);ln((493,330),(125+22/59*670,540-370*float(prob(23))),green,3)
save(8,'精确重复概率曲线和22/23临界点')
chart('固定目标与任意配对的差距',[( [prob(n) for n in range(1,61)],blue),([fixed(n) for n in range(1,61)],orange)],cap='总人数｜蓝：任意一对；橙：固定一人');save(9,'两个不同事件的精确概率')
begin('200000次真实模拟')
for i,(v0,c,l) in enumerate([(float(prob(23)),blue,'精确公式'),(float(match.mean()),orange,'模拟频率')]):
 y=210+i*180;tx(140,y,l,34);box(250,y-35,500*v0,70,c);tx(765,y,f'{v0:.3%}',34)
tx(450,580,'每次独立抽取23个日期',34);save(10,'真实随机实验与精确概率')
begin('一组里可能出现不止一对')
hist=[int(np.count_nonzero(pair_counts==i)) for i in range(5)]+[int(np.count_nonzero(pair_counts>=5))]
for i,v0 in enumerate(hist):
 x=120+i*115;box(x,460-v0/max(hist)*300,70,v0/max(hist)*300,blue if i==0 else orange);tx(x+35,505,str(i) if i<5 else '≥5');tx(x+35,435-v0/max(hist)*300,v0,34)
tx(450,98,'模拟200000组，标出各柱实际组数',34);tx(450,590,'横轴：同生日的人对数量',34);save(11,'实际样本每组匹配人对数直方图')
begin('三个人同一天，也是三对')
for i,(x,y) in enumerate([(450,150),(230,400),(670,400)]):
 for xx,yy in [(450,150),(230,400),(670,400)]:ln((x,y),(xx,yy),blue)
for x,y in [(450,150),(230,400),(670,400)]:circ(x,y,50,orange);tx(x,y,'8日',34)
tx(450,570,'有重复是一个事件；匹配对数是3',34);save(12,'三人同生日产生三配对的具体反例')
ap=[1-math.exp(-n*(n-1)/730) for n in range(1,61)]
chart('指数近似与精确值很接近',[( [prob(n) for n in range(1,61)],blue),(ap,orange)],cap='总人数｜蓝：精确；橙：指数近似');tx(540,385,'23人精确 50.73%',34,blue);tx(540,435,'近似 50.0002%',34,orange);save(13,'精确生日概率与指数近似比较')
begin('日期不均匀，重复也会改变',780)
for i,(weights0,label,z,c) in enumerate([([1]*6,'六天等概率',u,blue),(weights,'前三天权重2',v,orange)]):
 yy=145+i*230;tx(180,yy,label,34)
 for j,w in enumerate(weights0):box(95+j*100,yy+140-42*w,70,42*w,c);tx(130+j*100,yy+178,str(j+1),34)
 tx(787,yy+110,f'{float(z):.1%}',34)
tx(450,650,'每行相对权重；右侧是撞日概率',34);tx(450,730,'3个人抽6个日期，枚举216种结果',34);save(14,'六日期非均匀概率的精确216项枚举')
begin('366个人，365个日期')
# each date represented structurally, final marker shows pigeonhole limit
for k in range(365):
 x=40+(k%25)*32;y=120+(k//25)*29;box(x,y,26,22,light)
box(40,120,26,22,orange);circ(60,130,12,blue)
tx(450,570,'橙格：已占日期；蓝点：第366人',34);tx(450,620,'365格各有一人，再来一个只能重复',34);save(15,'365日366人的鸽巢必然重复边界')
(r/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(r/'calculation.json').write_text(json.dumps({'seed':20261230,'first_repeated_sample':sample.tolist(),'repeated_days':repeat,'trials':len(S),'match_count':int(match.sum()),'pair_histogram_0_1_2_3_4_ge5':hist,'pair_average':float(pair_counts.mean()),'exact_probability':{str(n):str(prob(n)) for n in [1,2,22,23,40,57,60,365,366]},'fixed_target_at_23':str(fixed(23)),'approx_23':ap[22],'weighted6_uniform':str(u),'weighted6_nonuniform':str(v)},indent=2))
print((r/'calculation.json').read_text()[:1600])
