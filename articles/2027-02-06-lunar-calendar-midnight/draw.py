from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from datetime import datetime,timedelta,timezone,date
import json
root=Path(__file__).parent
meta=[]
def begin(title,h=640):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),'#f8f5ee');d=ImageDraw.Draw(im);tx(450,44,title,43,'#26384b',anchor='mt')
def tx(x,y,t,s=34,c='#26384b',anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def box(x,y,w,h,fill='#287f8e',outline=None):
 d.rectangle((x,y,x+w,y+h),fill=fill,outline=outline,width=3)
def line(a,b,c='#335872',w=5):d.line([a,b],fill=c,width=w)
def circle(x,y,r,fill):d.ellipse((x-r,y-r,x+r,y+r),fill=fill)
def save(n,role):
 p=f'assets/{n:02}.png';im.save(root/p);meta.append(dict(path=p,width=900,height=H,min_font_px=34,role=role))
tz=timezone(timedelta(hours=8));utc=timezone.utc
a=datetime(2027,1,8,4,24,tzinfo=tz);b=datetime(2027,2,6,23,56,tzinfo=tz)
e=datetime(2027,2,6,15,59,35,700000,tzinfo=utc);mid=datetime(2027,2,7,tzinfo=tz)
rounded=(e+timedelta(seconds=30)).replace(second=0,microsecond=0)
assert (b.date()-a.date()).days==29 and (b-a)==timedelta(days=29,hours=19,minutes=32)
assert (mid-e).total_seconds()==24.3 and rounded.astimezone(tz).date()==date(2027,2,7)
begin('2027 年春节的三天',580)
for i,(day,lunar,color) in enumerate([('2月5日','腊月廿九','#c5cbd1'),('2月6日','正月初一','#c85e42'),('2月7日','正月初二','#e6ad7e')]):
 x=55+i*270;box(x,160,250,290,color);tx(x+125,231,day,44);tx(x+125,350,lunar,36,'white' if i==1 else '#26384b')
tx(450,515,'初一整天都属于新月所在日期',34);save(1,'真实历表日期和农历日')
begin('初一从零点开始，而不是朔时',580)
line((95,330),(805,330));box(95,315,710,30,'#d7986e')
for x,t in [(95,'0:00'),(450,'12:00'),(805,'24:00')]:line((x,300),(x,355));tx(x,395,t)
x=95+710*(23*60+56)/1440;line((x,215),(x,330),'#a24131');tx(700,175,'23:56 朔',38,'#a24131')
tx(450,500,'2 月 6 日（北京时间）',37);save(2,'整日坐标标注朔在接近午夜')
begin('朔的黄经方向投影',600)
circle(110,300,73,'#e8aa3c');circle(420,300,37,'#666a73');circle(730,300,74,'#408eb1')
for y in (255,300,345):line((190,y),(328,y),'#d69b35',4)
tx(110,410,'太阳');tx(420,410,'月球');tx(730,410,'地球');tx(450,505,'示意：从地球看日月黄经相同',34);save(3,'新月方向而非精确共线')
begin('朔望周期由相对方向决定',650)
circle(450,330,48,'#408eb1')
d.ellipse((195,150,705,550),outline='#587c86',width=5)
for x,y,t in [(195,330,'朔'),(450,150,'上弦'),(705,330,'望'),(450,550,'下弦')]:
 circle(x,y,30,'#777d84');tx(x+(-75 if x==195 else 70 if x==705 else 100),y,t)
line((235,235),(298,180),'#287f8e',6);d.polygon([(298,180),(273,187),(289,204)],fill='#287f8e');tx(110,190,'日光 →',34);tx(450,615,'从黄道南侧看，顺时针',34);save(4,'月球相对太阳方向周期示意')
begin('大多数朔并不发生日食',620)
line((70,300),(825,300),'#dda745',5);line((175,430),(725,130),'#287f8e',6)
circle(450,300,35,'#405b77');circle(600,213,28,'#88888a')
tx(255,250,'黄道面截线',34);tx(650,115,'月轨平面截线',34);tx(450,360,'地球',34);tx(660,210,'月球',34);tx(450,540,'只在接近轨道交点时才可能日食',34);save(5,'轨道倾斜与交点示意')
begin('同样是日食：视直径大小不同',630)
for x,r,txt in [(245,104,'日全食'),(655,75,'日环食')]:
 circle(x,280,95,'#e7a436');circle(x,280,r,'#343b47');tx(x,445,txt,40)
tx(450,545,'太阳和月球的视圆盘示意',34);save(6,'全食与环食的视大小对照')
begin('腊月长度按两个朔日算',620)
for x,day,time,label in [(120,'1月8日','4:24','腊月初一'),(780,'2月6日','23:56','正月初一')]:
 line((x,170),(x,410));tx(x,140,day,36);tx(x,451,time,38);tx(x,510,label,34)
line((120,300),(780,300),'#287f8e',8);tx(450,245,'日期相差 29 日',40);tx(450,365,'两次朔间隔 29日19时32分',34);save(7,'HKO真实月长和天文间隔不同')
begin('数日历格，而不是给月相四舍五入',690)
for i in range(29):
 x=80+(i%7)*105;y=140+(i//7)*85;box(x,y,93,70,'#e7be9e');tx(x+46,y+35,i+1,34)
box(185,480,93,70,'#bf523a');tx(231,515,'初一',34,'white')
tx(450,616,'前月第29日后直接是新月初一',34);save(8,'29日历月与初一的实际计数')
begin('为何另一个月有 30 天',640)
for i,(label,days) in enumerate([('例 A：2027 腊月',29),('例 B：2030 腊月',30)]):
 y=175+i*190
 tx(450,y-28,label,34)
 for j in range(days):box(165+j*19,y,15,61,'#287f8e')
 tx(450,y+102,f'{days} 个日历日',38)
tx(450,560,'HKO：两例朔望时长都不足30日',34);save(9,'两个实际月反例')
begin('同一时刻，两种日期表示',610)
line((80,275),(820,275));line((80,410),(820,410))
for y,t1,t2 in [(275,'15:59:35.7','16:00:00'),(410,'23:59:35.7','00:00:00')]:
 tx(290,y-45,t1,38);tx(720,y-45,t2,38)
 line((290,y-10),(290,y+15),'#bb6342',8);line((720,y-10),(720,y+15),'#26384b',8)
tx(110,220,'UT',34);tx(115,355,'北京',34)
tx(450,530,'相同事件，加 8 小时转换',34);save(10,'精确时刻的两个日期边界表示')
begin('离午夜还差 24.3 秒',560)
line((100,290),(800,290));line((100,260),(100,320));line((800,240),(800,340))
x=100+700*(60-24.3)/60
line((x,200),(x,315),'#bf523a',8);tx(x,165,'23:59:35.7',40)
tx(100,365,'23:59:00',34);tx(800,365,'00:00',34)
tx(640,435,'24.3秒',38,'#bf523a');line((x,400),(800,400),'#bf523a',4)
save(11,'分钟内按真实比例绘制午夜前精确预测')
begin('四舍五入造成了日期跨界',640)
box(70,180,760,98,'#e6bd9b');tx(450,230,'原时刻：2月6日 23:59:35.7',40)
line((450,280),(450,375),'#be513b',6);tx(615,330,'显示到分钟',34)
box(70,380,760,98,'#bf523a');tx(450,430,'显示：2月7日 00:00',40,'white')
tx(450,560,'先截取日期，再独立格式化时间',34);save(12,'日期分类和显示舍入的反例')
begin('日期函数的两条边界测试',650)
for i,(v,t,color) in enumerate([('15:59:59 UTC','2月6日','#e6bd9b'),('16:00:00 UTC','2月7日','#bf523a')]):
 y=150+190*i;box(70,y,760,145,color);tx(450,y+45,v,40,'white' if i else '#26384b');tx(450,y+104,t,36,'white' if i else '#26384b')
tx(450,565,'都按 UTC+8 处理，不先舍入',34);save(13,'秒级边界测试')
for name,role in [('eclipse-2023.jpg','2023年真实环食照片'),('path.gif','2027年NASA预测地理范围')]:
 p='originals/photos/'+name
 with Image.open(root/p) as photo:
  photo.load();meta.append(dict(path=p,width=photo.width,height=photo.height,role=role))
(root/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(root/'calculation.json').write_text(json.dumps({'month_days':(b.date()-a.date()).days,'synodic_minutes':(b-a).total_seconds()/60,'before_midnight_seconds':(mid-e).total_seconds(),'rounded_beijing':rounded.astimezone(tz).isoformat(),'exact_beijing':e.astimezone(tz).isoformat()},indent=2))
