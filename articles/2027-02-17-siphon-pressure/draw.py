from pathlib import Path
import math,json,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).parent;meta=[];bg='#f7f4ea';ink='#283e50';blue='#2b8298';orange='#d7804b';green='#3a896c';light='#bdd8e1'
def begin(title,h=690):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),bg);d=ImageDraw.Draw(im);tx(450,35,title,43,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);bb=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert bb[0]>=0 and bb[1]>=0 and bb[2]<=900 and bb[3]<=H,(t,bb);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def box(x,y,w,h,c):d.rectangle((x,y,x+w,y+h),fill=c)
def ln(a,b,c=ink,w=5):d.line([a,b],fill=c,width=w)
def arrow(a,b,c=orange,w=6):
 ln(a,b,c,w);v=math.atan2(b[1]-a[1],b[0]-a[0]);d.polygon([b,(b[0]-18*math.cos(v-.5),b[1]-18*math.sin(v-.5)),(b[0]-18*math.cos(v+.5),b[1]-18*math.sin(v+.5))],fill=c)
def save(n,role):
 p=f'assets/{n:02}.png';im.save(r/p);meta.append(dict(path=p,width=900,height=H,min_font_px=34,role=role))
def photo(path,role):
 i=Image.open(r/path);i.load();meta.append(dict(path=path,width=i.width,height=i.height,role=role))
rho=997.;g=9.80665;P=101325.;Pv=3150.;H0=.4;h0=1.5;v=math.sqrt(2*g*H0)
def speed(H):return math.sqrt(2*g*H)
def ptop(p,h,H):return p-rho*g*(h+H)
def max_h(p,H):return (p-Pv)/(rho*g)-H
photo('originals/photos/siphoning.jpg','真实将液体从较高容器转移到较低容器的虹吸照片')
def tank(x,y,w,h,fill_top):
 box(x,fill_top,w,y+h-fill_top,light);ln((x,y),(x,y+h),ink);ln((x,y+h),(x+w,y+h),ink);ln((x+w,y+h),(x+w,y),ink)
def tube(path,water=True):
 d.line(path,fill=ink,width=20,joint='curve')
 if water:d.line(path,fill=blue,width=12,joint='curve')
begin('一条连续的水柱翻过更高的管顶')
tank(60,315,260,255,350);tank(590,460,250,145,535)
path=[(180,490),(180,150),(650,150),(650,460)]
tube(path);arrow((180,310),(180,210),orange);arrow((350,150),(470,150),orange);arrow((650,330),(650,445),orange)
ln((320,350),(555,350),ink,3);ln((555,460),(650,460),ink,3)
arrow((550,350),(550,460),ink,4);tx(492,405,'H',42)
arrow((400,350),(400,150),ink,4);tx(435,250,'h',42)
tx(745,407,'自由出口',34);ln((695,425),(650,460),ink,3);tx(450,635,'h：管顶高于水面；H：出口低于水面',34);save(2,'虹吸模型几何，两高度相互独立')
begin('从上游水面到自由出口，净高度降低')
# simplified elevation graph
linepts=[(130,370),(250,180),(500,180),(750,490)]
d.line(linepts,fill=blue,width=14);arrow((130,370),(250,180),orange);arrow((500,180),(750,490),orange)
ln((110,370),(805,370),light,4);ln((110,490),(805,490),light,4)
tx(170,420,'起点',34);tx(750,550,'出口',34);tx(450,140,'先升高，再降低',36)
tx(450,620,'每千克水净释放的重力势能＝gH',34);save(3,'虹吸重力净势能落差')
begin('上游水面与出口同高，无持续驱动力')
tank(70,320,270,250,365);tank(580,410,245,160,490)
tube([(190,470),(190,170),(660,170),(660,365)]);ln((340,365),(660,365),orange,4)
tx(450,300,'水面与自由出口同高',38);tx(450,635,'忽略瞬态与损耗时，H＝0 对应稳态v＝0',34);save(4,'同高自由出口的稳态无驱动反例')
begin('净落差决定理想流出速度')
for i,dH in enumerate([.1,.4,.8,1.6]):
 y=155+i*115;tx(130,y,f'{dH:g} m',34);box(240,y-25,435*speed(dH)/speed(1.6),50,blue);tx(800,y,f'{speed(dH):.2f} m/s',34)
tx(450,635,'自由出口、无黏性损耗：v＝√(2gH)',34);save(5,'实际四种落差的理想伯努利流速')
begin('同样落差，管顶提高后静压降低')
for i,h in enumerate([.5,1.5,5,9]):
 y=160+i*115;tx(135,y,f'{h:g} m',34);q=ptop(P,h,H0)/1000
 box(250,y-25,435*q/(P/1000),50,blue);tx(800,y,f'{q:.1f}kPa',34)
tx(450,635,'H固定0.4米，理想流速始终2.80 m/s',34);save(6,'固定下落差时改变管顶静压的实际计算')
begin('管道中静压随高度变化')
# tube height relative upper surface, plotted vs traveled sample coordinate (not length)
z=[-.25,0,0.5,1.5,1.5,.5,0,-.4];ps=[P-rho*g*x-rho*g*H0 for x in z]
for i,(a,p) in enumerate(zip(z,ps)):
 x=120+i*94;height=175*(p/1000)/105;box(x,595-height,62,height,blue);tx(x+31,595-height-27,f'{p/1000:.1f}',34);tx(x+31,640,f'{a:g}',34)
tx(450,140,'同速管内：绝对压强（kPa）',34);tx(450,210,'越接近管顶，压强越低',36)
tx(450,285,'沿流路选8个位置，横轴不是距离',34);tx(450,335,'下方数字：相对于上游水面高度（米）',34);save(7,'实际各位置静压与几何高度计算')
begin('大气压降低时，顶部压强也降低',750)
for i,p in enumerate([101325,50000,20000,17870]):
 y=145+i*120;x=ptop(p,h0,H0)/1000;tx(145,y,f'{p/1000:.1f}kPa',34)
 if x>0:box(285,y-26,375*x/(ptop(P,h0,H0)/1000),52,blue if x>Pv/1000 else orange)
 tx(790,y,f'{x:.2f}',34,orange if x<Pv/1000 else ink)
tx(450,635,'理想连续水柱计算；右列绝对压强kPa',34);tx(450,690,'低于蒸气压3.15kPa：普通水容易气穴',34);save(8,'不同环境压力的理想顶部压力计算，负压仅模型延伸')
begin('压力足够低时，连续水柱容易断裂')
for p in [101325,75000,50000,25000]:
 i=[101325,75000,50000,25000].index(p);y=155+i*110;hh=max_h(p,H0);tx(140,y,f'{p/1000:g}kPa',34);box(290,y-23,405*hh/max_h(P,H0),46,blue);tx(810,y,f'{hh:.2f}m',34)
tx(450,630,'25°C水蒸气压3.15kPa；H固定0.4米',34);save(9,'普通含气水蒸气压判据最大管顶高度计算')
photo('originals/photos/s3-24s.png','2014实验视频s3 24秒真实低压瀑布现象帧')
photo('originals/photos/s4-34s.png','2014实验视频s4 34秒真实恢复现象帧')
begin('研究论文中的实测流量')
# values reported in paper, not used to fit ideal model
vals=[5.6,5.24,4.11,5.32];labs=['开始（地面）','39000英尺','40000英尺','返回地面']
for i,(q,label) in enumerate(zip(vals,labs)):
 y=150+i*115;tx(170,y,label,34);box(335,y-25,390*q/max(vals),50,blue if i!=2 else orange);tx(820,y,f'{q:.2f}',34)
tx(450,635,'2014年压力舱实测平均流量（升/分钟）',34);save(12,'根据2014论文实测报告绘制四状态流量')
begin('水柱断开，成为两个独立柱状液体')
tank(55,350,255,220,385);tank(600,440,245,160,475)
# outline pipe empty above two column levels, connected open reservoirs
path=[(160,495),(160,140),(715,140),(715,550)];tube(path,False)
d.line([(160,495),(160,205)],fill=blue,width=12);d.line([(715,550),(715,295)],fill=blue,width=12)
ln((160,205),(715,205),light,3);ln((715,295),(860,295),light,3);arrow((795,205),(795,295),orange,5);tx(790,175,'约40cm',34);arrow((500,385),(500,475),orange,5);tx(570,430,'约40cm',34)
tx(435,225,'顶部液柱不再连通',34);tx(450,630,'两柱分离，研究报告顶部高差约40厘米',34);save(13,'2014试验观察解说示意，并非逐帧测量')
begin('约10米并不是液体连续性的绝对极限')
for i,(h,lab,c) in enumerate([(9.94,'普通气穴判据*',blue),(15,'脱气实验',orange)]):
 y=230+i*185;tx(153,y,lab,34);box(275,y-33,455*h/15,66,c);tx(800,y,f'{h:g}m',34)
tx(450,550,'* 当地气压下估算，忽略流速；非实测断点',34);tx(450,615,'该实验经过专门脱气；非日常条件',34);save(14,'2015年论文报告当地普通判据9.94与脱气15m实测比较')
begin('虹吸的能量来自整体下落')
for i,dh in enumerate([.1,.4,.8,1.6]):
 y=155+i*115;tx(130,y,f'H={dh:g}m',34);box(300,y-25,400*dh/1.6,50,green);tx(810,y,f'{g*dh:.2f}J',34)
tx(450,635,'1千克水的重力势能释放（未扣损耗）',34);save(15,'各净高度差每千克水实际能量守恒')
(r/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(r/'calculation.json').write_text(json.dumps({'rho_kg_m3':rho,'g':g,'ambient_Pa':P,'vapor_pressure_Pa':Pv,'H_m':H0,'h_m':h0,'v_m_s':v,'speed_examples':{x:speed(x) for x in [.1,.4,.8,1.6]},'top_by_height_Pa':{x:ptop(P,x,H0) for x in [.5,1.5,5,9]},'positions_m':z,'pressure_along_Pa':ps,'top_by_ambient_Pa':{p:ptop(p,h0,H0) for p in [101325,50000,20000,17870]},'max_h_by_ambient_m':{p:max_h(p,H0) for p in [101325,75000,50000,25000]},'research_reported_flow_l_min':[5.6,5.24,4.11,5.32],'reported_flow_stage': ['sea level initial','39000 ft','40000 ft waterfall','sea level final'],'reported_height_2015_m':[9.94,15]},indent=2))
print(v,ptop(P,h0,H0),max_h(P,H0))
