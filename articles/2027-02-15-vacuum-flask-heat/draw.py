from pathlib import Path
import numpy as np,math,json
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).parent;meta=[];bg='#f7f3e9';ink='#283e50';red='#ce6f48';blue='#287f95';green='#399878';light='#cadae0'
def begin(title,h=690):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),bg);d=ImageDraw.Draw(im);tx(450,35,title,43,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);bb=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert bb[0]>=0 and bb[1]>=0 and bb[2]<=900 and bb[3]<=H,(t,bb);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def ln(a,b,c=ink,w=5):d.line([a,b],fill=c,width=w)
def arrow(a,b,c=red,w=6):
 ln(a,b,c,w);v=math.atan2(b[1]-a[1],b[0]-a[0]);d.polygon([b,(b[0]-20*math.cos(v-.5),b[1]-20*math.sin(v-.5)),(b[0]-20*math.cos(v+.5),b[1]-20*math.sin(v+.5))],fill=c)
def box(x,y,w,h,c=blue):d.rectangle((x,y,x+w,y+h),fill=c)
def dot(x,y,n=9,c=blue):d.ellipse((x-n,y-n,x+n,y+n),fill=c)
def save(n,role):
 p=f'assets/{n:02}.png';im.save(r/p);meta.append(dict(path=p,width=900,height=H,min_font_px=34,role=role))
def photo(path,role):
 i=Image.open(r/path);i.load();meta.append(dict(path=path,width=i.width,height=i.height,role=role))
# Illustrative thermal network, not calibrated to a commercial flask.
sigma=5.670374419e-8; area=.04; Ta=293.15; hot=363.15;c=4180.;mass=.5; C=mass*c;kair=.026;gap=.005
cases={'air_shiny':(kair*area/gap,.05,.015),'vacuum_high_e':(0.,.9,.015),'vacuum_shiny':(0.,.05,.015),'improved_neck':(0.,.05,.0075)}
def parts(T,case):
 Ggas,e,Gneck=case
 return np.array([Ggas*(T-Ta),area*sigma*(T**4-Ta**4)/(2/e-1),Gneck*(T-Ta)])
def integrate(case,initial,dt=30,hrs=12):
 n=round(hrs*3600/dt);times=np.arange(n+1)*dt;y=np.zeros((n+1,4));y[0,0]=initial
 def f(z):
  p=parts(z[0],case);return np.array([-sum(p)/C,*p])
 for i in range(n):
  z=y[i];a=f(z);b=f(z+dt*a/2);cc=f(z+dt*b/2);dd=f(z+dt*cc);y[i+1]=z+dt*(a+2*b+2*cc+dd)/6
 assert np.max(abs(C*(initial-y[:,0])-y[:,1:].sum(axis=1)))<1e-7
 return times,y
runs={k:integrate(case,hot) for k,case in cases.items()}
cold=integrate(cases['vacuum_shiny'],278.15)
photo('originals/photos/glass.jpg','真实拆解旧式玻璃真空瓶与完整外壳')
begin('内外两层中间有一个很窄的空间')
# cutaway schematic
box(265,150,370,430,'#a3b5c0');box(288,165,324,390,'#f8efd6')
box(340,135,220,355,'#718c9c');box(357,150,186,322,'#db9670')
box(340,126,220,35,'#718c9c');box(370,120,160,65,'#98a2a6')
tx(450,325,'热水',42,'#fff');tx(145,150,'瓶颈连接',34);ln((225,150),(300,150),ink,4);tx(145,250,'外壁',34);ln((194,250),(265,250),ink);tx(145,355,'真空间隙',34);ln((220,355),(315,355),ink);tx(740,250,'内壁',34);ln((692,250),(560,250),ink);tx(740,170,'瓶塞',34);ln((690,170),(529,170),ink)
tx(450,640,'概念剖面，非比例；图中瓶颈连接内外壁',34);ln((265,150),(340,150),ink,8);ln((560,150),(635,150),ink,8);save(2,'双层真空瓶示意及各部件')
begin('空气夹层和理想真空不同')
for i,nm in enumerate(('有空气','理想真空')):
 x=75+i*430;box(x,165,320,360,light);box(x,165,45,360,red);box(x+275,165,45,360,blue);tx(x+160,120,nm,36); 
 if not i:
  rng=np.random.default_rng(21)
  for a,b in rng.uniform([x+65,185],[x+258,510],(37,2)):dot(a,b,5,ink)
  for y in (245,345,445):arrow((x+48,y),(x+265,y),red)
 else:tx(x+160,345,'无气体导热',34)
tx(450,600,'真空阻断气体传热，不等于阻断所有传热',34);save(3,'有气体分子传热与理想真空缺失气体的概念图')
begin('空气层的导热功率，可以先估算')
qgas=kair*area/gap*70
box(120,180,75,320,red);box(615,180,75,320,blue)
for y in (240,340,440):arrow((205,y),(605,y),red,6)
tx(160,130,'90°C',34,red);tx(650,130,'20°C',34,blue);tx(405,540,'空气厚5毫米；传热面积0.04 m²',34);tx(405,285,'温差70 K',36,ink)
tx(450,585,'k = 0.026 W/(m·K)',34);tx(450,645,f'估算气体导热：{qgas:.2f} W（未计对流）',38);save(4,'实际假设空气静态导热计算')
begin('真空里仍可通过热辐射交换能量')
box(130,195,80,320,red);box(690,195,80,320,blue)
for i,y in enumerate([240,305,370,435,490]):
 arrow((230,y),(660,y),red,5)
for y in [275,400]:arrow((670,y),(240,y),blue,5)
tx(170,140,'热侧',34,red);tx(730,140,'冷侧',34,blue);tx(450,575,'两侧都辐射，净能量从高温流向低温',34);tx(450,635,'箭头数量仅示意，并非实测光通量',34);save(5,'真空两表面双向辐射与净热流概念')
begin('低发射率表面如何减少净辐射')
v=[parts(hot,cases[k])[1] for k in ('vacuum_high_e','vacuum_shiny')]
for i,(q,e) in enumerate(zip(v,[.9,.05])):
 y=220+i*180;tx(140,y,f'ε={e:g}',34);box(250,y-32,440*q/max(v),64,red if i==0 else green);tx(810,y,f'{q:.2f}W',34)
tx(450,600,'两个面对面灰表面：90°C和20°C',34);save(6,'真实平行灰表面模型两种发射率初始辐射功率')
photo('originals/photos/steel.jpg','真实不锈钢保温瓶开盖和瓶塞')
begin('瓶口与连接处仍保留固体热路')
# three parallel branches between water and ambient
box(45,160,145,390,red);box(710,160,145,390,blue)
tx(117,355,'热水',36,'#fff');tx(782,355,'环境',36,'#fff')
for y,label,c in [(230,'气体导热',green),(350,'净热辐射',red),(475,'瓶颈/瓶塞热路',ink)]:
 arrow((190,y),(710,y),c,6);box(310,y-30,280,60,bg);tx(450,y,label,34,c)
tx(450,630,'并行泄漏路径：总热流为各路之和',34);save(8,'合并热路热平衡模型')
begin('初始90°C时，各条热路有多大')
cols=[blue,red,green];labels=['有空气+低ε','真空+高ε','真空+低ε','减半颈热路']
vals=np.array([parts(hot,ca) for ca in cases.values()]);m=vals.sum(axis=1).max()
for i,(lab,vs) in enumerate(zip(labels,vals)):
 y=140+i*110;tx(180,y,lab,34);x=330
 for j,v in enumerate(vs):
  if v>0:box(x,y-25,380*v/m,50,cols[j]);x+=380*v/m
 tx(805,y,f'{sum(vs):.2f}W',34)
tx(450,635,'蓝气体；红辐射；绿瓶颈/瓶塞',34);save(9,'四组假设结构的初始实际分项热功率')
begin('半升水，实际计算12小时温度',760)
for t in [20,40,60,80,90]:
 y=530-(t-20)*370/70;ln((115,y),(800,y),light,3);tx(55,y,t,34)
for h0 in [0,3,6,9,12]:tx(115+685*h0/12,580,h0,34)
for k,c in zip(cases,[blue,red,green,'#8662a2']):
 ts,yy=runs[k];d.line([(115+t/43200*685,530-(v-273.15-20)*370/70) for t,v in zip(ts[::10],yy[::10,0])],fill=c,width=7)
tx(450,100,'水温（°C），环境保持20°C',34)
tx(450,615,'时间（小时）',34);tx(220,665,'蓝空气+低ε',34,blue);tx(650,665,'红真空+高ε',34,red)
tx(220,715,'绿真空+低ε',34,green);tx(650,715,'紫减半颈热路',34,'#8662a2')
# increase canvas after title: 670 text exceeds default 690? bbox up to 691.
save(10,'RK4四条真实12h模型温度曲线')
begin('6小时之后，四个模型水温')
for i,(k,lab,c) in enumerate(zip(cases,labels,[blue,red,green,'#8662a2'])):
 T=runs[k][1][720,0]-273.15;y=155+i*115;tx(175,y,lab,34);box(330,y-25,390*(T-20)/70,50,c);tx(810,y,f'{T:.1f}°C',34)
tx(450,635,'条长仅表示相对环境20°C的温差',34);save(11,'四种模型6小时实际RK4温度')
begin('水变凉时，漏热功率也会下降')
ts,yy=runs['vacuum_shiny'];power=np.array([parts(T,cases['vacuum_shiny']) for T in yy[:,0]])
for v in [0,.5,1,1.5,2]:
 y=540-370*v/2;ln((115,y),(805,y),light,3);tx(55,y,f'{v:g}',34)
for c,arr in [(red,power[:,1]),(green,power[:,2]),(blue,power.sum(axis=1))]:
 d.line([(115+t/43200*690,540-370*p/2) for t,p in zip(ts[::10],arr[::10])],fill=c,width=6)
for h0 in [0,3,6,9,12]:tx(115+690*h0/12,585,h0,34)
tx(450,115,'漏热功率（W）',34);tx(450,645,'小时｜蓝总热流；红辐射；绿颈热路',34);save(12,'真空低ε模型实际分支功率随时间')
begin('保冷也是同一条规律')
for t in (5,10,15,20):
 y=540-(t-5)*370/15;ln((115,y),(805,y),light,3);tx(55,y,t,34)
tc,zc=cold
d.line([(115+t/43200*690,540-(v-273.15-5)*370/15) for t,v in zip(tc[::10],zc[::10,0])],fill=blue,width=7)
for h0 in [0,3,6,9,12]:tx(115+690*h0/12,585,h0,34)
tx(450,115,'水温（°C），环境20°C',34);tx(450,645,'同一真空低ε模型，初始5°C；横轴小时',34);save(13,'同一模型冷水实际12h升温趋势')
photo('originals/photos/dewar.jpg','真实实验室Dewar容器')
begin('6小时的漏热走了哪条路？')
# energy loss partition after 6h real simulated data
y=runs['vacuum_shiny'][1][720];E=y[1:]
for j,(v,l,c) in enumerate(zip(E,['气体导热','净热辐射','瓶颈/瓶塞'],[blue,red,green])):
 row=180+j*140;tx(185,row,l,34)
 if v>0:box(330,row-28,380*v/E.max(),56,c)
 tx(810,row,f'{v/1000:.3f} kJ',34)
tx(450,640,f'6小时，总失热 {sum(E)/1000:.3f} kJ',34);save(15,'实际模型六小时分项累计失热与能量守恒')
res={k:{'initial_parts_w':parts(hot,cases[k]).tolist(),'6h_C':float(y[720,0]-273.15),'12h_C':float(y[-1,0]-273.15),'6h_energy_j':y[720,1:].tolist(),'12h_energy_j':y[-1,1:].tolist(),'max_energy_balance_abs_j':float(np.max(abs(C*(hot-y[:,0])-y[:,1:].sum(axis=1))))} for k,(ts,y) in runs.items()}
(r/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(r/'calculation.json').write_text(json.dumps({'sigma':sigma,'area_m2':area,'environment_K':Ta,'initial_K':hot,'water_mass_kg':mass,'specific_heat':c,'air_k':kair,'gap_m':gap,'cases':cases,'results':res,'cold_6h_C':float(cold[1][720,0]-273.15),'cold_12h_C':float(cold[1][-1,0]-273.15),'integration_step_s':30},indent=2))
print(json.dumps(res,indent=2))
