from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json,numpy as np
from scipy.special import erf
p=Path(__file__).parent;meta=[];ink='#273f52';bg='#f8f4e9';blue='#3b819d';wood='#c78a4a';red='#cc5b47';warm='#efc2a6';gray='#c1cdd2';green='#33886f'
materials={'skin':(.37,1109,3391),'steel':(15,7900,500),'wood':(.14,600,1600)}
vals={k:dict(k=v[0],rho=v[1],c=v[2],alpha=v[0]/(v[1]*v[2]),e=math.sqrt(math.prod(v))) for k,v in materials.items()}
e0=vals['skin']['e'];T0=32;T1=22
def model(k,t=1,T=T1):
 e=vals[k]['e'];ts=(e0*T0+e*T)/(e0+e);ef=e0*e/(e0+e);return dict(ts=ts,flux=ef*(T0-T)/math.sqrt(math.pi*t),energy=2*ef*(T0-T)*math.sqrt(t/math.pi))
def begin(t,h=650):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),bg);d=ImageDraw.Draw(im);tx(450,32,t,42,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def rect(x,y,w,h,c):d.rectangle((x,y,x+w,y+h),fill=c)
def ln(a,b,c=ink,w=4):d.line([a,b],fill=c,width=w)
def arrow(a,b,c=red,w=6):
 ln(a,b,c,w);ang=math.atan2(b[1]-a[1],b[0]-a[0]);d.polygon([b,(b[0]-20*math.cos(ang-.5),b[1]-20*math.sin(ang-.5)),(b[0]-20*math.cos(ang+.5),b[1]-20*math.sin(ang+.5))],fill=c)
def save(i,role):
 f=f'assets/{i:02}.png';im.save(p/f);meta.append(dict(path=f,width=900,height=H,min_font_px=34,role=role))
begin('放在同一间屋子，温度可以相同')
for x,c,label in [(98,blue,'钢'),(535,wood,'木')]:
 rect(x,220,270,220,c);tx(x+135,329,label,48,'white');tx(x+135,493,'22°C',42)
tx(450,600,'这里设为同温热平衡，并非实物测温照片',34);save(1,'两个材料同初始温度的实验假设')
begin('手指不是一个不受影响的温度计')
rect(125,164,650,160,warm);tx(450,245,'手指初温：32°C',40)
rect(125,365,650,160,blue);tx(450,443,'物体初温：22°C',40,'white');arrow((450,309),(450,381))
tx(450,600,'一接触，热量从较暖的手指流向较冷物体',34);save(2,'接触温差推动传热方向')
begin('木的表面升温更多',720)
for x,c,label in [(75,blue,'钢'),(485,wood,'木')]:
 rect(x,159,340,155,warm);rect(x,314,340,180,c)
 if label=='钢':
  for j,cc in enumerate(['#97babf','#80a9b6','#6699ac','#4e8ba5']):
   rect(x,314+j*34,340,34,cc)
  rect(x,285,340,29,'#97babf')
 else:
  for j,cc in enumerate(['#f5cc9b','#dead74','#d19964']):
   rect(x,314+j*11,340,11,cc)
  rect(x,285,340,29,'#e5ad8d')
 tx(x+170,534,label,38)
 for j in range(3 if label=='钢' else 1):arrow((x+100+j*70,252),(x+100+j*70,456 if label=='钢' else 346),red,5)
tx(450,601,'钢中暖区较深但升温小；木表面暖色更明显',34)
tx(450,665,'颜色与箭头只表示定性升温、传热，不定量',34);save(3,'钢木近表层升温幅度与热传播深度定性比较')
begin('三个材料的热物性输入',740)
for x,t in [(98,'材料'),(310,'导热率'),(540,'密度'),(751,'比热')]:tx(x,125,t,34)
for x,t in [(310,'W/(m·K)'),(540,'kg/m³'),(751,'J/(kg·K)')]:tx(x,169,t,34)
for i,(key,label) in enumerate([('skin','皮肤'),('steel','钢'),('wood','木')]):
 y=260+i*133;v=materials[key];tx(98,y,label,36);tx(310,y,v[0],36);tx(540,y,v[1],36);tx(751,y,v[2],36);ln((65,y+55),(835,y+55),gray,2)
tx(450,700,'皮肤/304钢参考资料；木为代表性示范参数',34);save(4,'皮肤与钢及木材模型热物性输入')
begin('热感受率＝√(导热率×密度×比热)',680)
for i,(key,label,c) in enumerate([('wood','木',wood),('skin','皮肤',red),('steel','钢',blue)]):
 y=180+i*130;tx(100,y+21,label,36);v=vals[key]['e'];rect(210,y,490*v/vals['steel']['e'],45,c);tx(804,y+23,f'{v:.0f}',34)
tx(450,622,'单位 J/(m²·K·√s)，统一线性比例',34);save(5,'热感受率模型实际值三材料比较')
begin('接触面温度不一定是两个温度的中点',690)
for i,(k,label,c) in enumerate([('steel','钢',blue),('wood','木',wood)]):
 y=210+i*195;v=model(k)['ts'];x=175+(v-22)*55;ln((175,y),(725,y),gray,6)
 for temp in [22,27,32]:
  xx=175+(temp-22)*55;ln((xx,y-15),(xx,y+15),ink,3);tx(xx,y+50,f'{temp}°C',34)
 d.ellipse((x-15,y-15,x+15,y+15),fill=c);tx(x,y-57,f'{v:.2f}°C',40,c);tx(73,y,label,36)
tx(450,650,'完美接触的半无限体模型结果',34);save(6,'界面温度钢木对比及中点参照')
def profile(x,k,t):
 m=vals[k];ts=model(k)['ts'];return ts+(T1-ts)*erf(x/(2*math.sqrt(m['alpha']*t)))
def skinprofile(x,k,t):
 ts=model(k)['ts'];return ts+(T0-ts)*erf(-x/(2*math.sqrt(vals['skin']['alpha']*t)))
def chart_profile(i,t):
 begin(f'接触{t:g}秒后的温度分布',745)
 X=lambda mm:430+mm*65;Y=lambda T:550-(T-22)*34
 for T in [22,24,26,28,30,32]:
  yy=Y(T);ln((105,yy),(820,yy),gray,2);tx(56,yy,str(T),34)
 for mm in [-4,-2,0,2,4,6]:
  xx=X(mm);ln((xx,550),(xx,563),ink,3);tx(xx,604,str(mm),34)
 ln((X(0),210),(X(0),550),ink,4)
 for k,c in [('steel',blue),('wood',wood)]:
  xx=np.linspace(-4,6,501);yy=[skinprofile(v/1000,k,t) if v<0 else profile(v/1000,k,t) for v in xx]
  d.line([(X(v),Y(T)) for v,T in zip(xx,yy)],fill=c,width=5)
 tx(270,137,'皮肤内部',34);tx(650,137,'物体内部',34);tx(93,185,'°C',34);tx(450,646,'离接触面的距离（mm）',34);tx(246,699,'蓝：钢模型',34,blue);tx(653,699,'橙：木模型',34,wood);save(i,f'{t}秒计算温度剖面')
chart_profile(7,.1);chart_profile(8,1)
def lineplot(i,title,func,ymax,yticks,ytext,tmin,tmax,role):
 begin(title,760);X=lambda t:125+(t-tmin)/(tmax-tmin)*670;Y=lambda v:555-v/ymax*390
 for v in yticks:
  yy=Y(v);ln((125,yy),(795,yy),gray,2);tx(70,yy,f'{v:g}',34)
 for t in [tmin,.25,.5,.75,1]:
  if t>=tmin:tx(X(t),597,f'{t:g}',34)
 for k,c in [('steel',blue),('wood',wood)]:
  ts=np.linspace(tmin,tmax,251);d.line([(X(t),Y(func(k,t))) for t in ts],fill=c,width=5)
 tx(125,120,ytext,34,anchor='lm');tx(450,644,'时间（秒）',34);tx(245,710,'蓝：钢模型',34,blue);tx(653,710,'橙：木模型',34,wood);save(i,role)
lineplot(9,'刚接触时热流最大（从0.05秒起）',lambda k,t:model(k,t)['flux']/1000,30,[0,10,20,30],'kW/m²',.05,1,'理想模型热流密度随时间衰减')
lineplot(10,'热量不会停止累计',lambda k,t:0 if t==0 else model(k,t)['energy']/10000,1.4,[0,.35,.7,1.05,1.4],'J/cm²',0,1,'理想模型每平方厘米累计热量')
begin('1秒内，每平方厘米流出的热量',670)
maxv=model('steel')['energy']/10000
for i,(k,c,label) in enumerate([('steel',blue,'钢'),('wood',wood,'木')]):
 y=210+i*175;v=model(k)['energy']/10000;tx(105,y+25,label,38);rect(210,y,500*v/maxv,50,c);tx(800,y+25,f'{v:.3f}',34)
tx(450,620,'单位 J/cm²；接触面积相同、理想半无限体',34);save(11,'一秒相同面积的真实累计热量对比')
begin('物体和手初始同温，就没有净热流')
rect(120,160,660,150,warm);tx(450,237,'32°C手指初温',40)
rect(120,335,660,150,blue);tx(450,412,'32°C钢初温',40,'white')
ln((120,322),(780,322),green,6);tx(450,570,'初始温差为零，公式给出净热流为零',34);save(12,'相同初温的零热流反例')
begin('如果物体更暖，热流方向会倒过来',700)
for i,(k,c,label) in enumerate([('steel',blue,'钢'),('wood',wood,'木')]):
 x=70+i*450;rect(x,157,310,145,warm);rect(x,335,310,160,c);tx(x+155,226,'手指初温32°C');tx(x+155,417,f'{label}初温40°C',34,'white');arrow((x+155,347),(x+155,288));tx(x+155,552,f'界面{model(k,1,40)["ts"]:.2f}°C',36,c)
tx(450,645,'仅模型反向热流；无需用热物体在皮肤上试验',34);save(13,'40°C物体与32°C手指初温的反向界面温度')
for fn,role in [('steel.jpg','真实不锈钢汤匙'),('wood.jpg','真实木匙')]:
 q=p/'originals/photos'/fn;im=Image.open(q);meta.append(dict(path=str(q.relative_to(p)),width=im.width,height=im.height,role=role))
(p/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(p/'calculation.json').write_text(json.dumps(dict(materials=vals,Tskin=T0,Tobject=T1,model={k:{str(t):model(k,t) for t in [.05,.1,.25,.5,.75,1.0]} for k in ['steel','wood']},warm={k:model(k,1,40) for k in ['steel','wood']},profiles={k:{str(t):[dict(mm=x,temperature=float(skinprofile(x/1000,k,t) if x<0 else profile(x/1000,k,t))) for x in [-4,-2,-1,-.5,0,.5,1,2,4,6]] for t in [.1,1]} for k in ['steel','wood']}),indent=2)+'\n')
