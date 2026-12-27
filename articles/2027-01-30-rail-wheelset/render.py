"""Idealized conical wheelset geometry, dimensionless toy units; not a real train simulation."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json,hashlib
import numpy as np
P=Path(__file__).parent;A=P/'assets';A.mkdir(exist_ok=True)
W=850;BG='#f5f2e8';INK='#26382f';G='#25795e';O='#bf6433';B='#326f98';GRID='#cedbd2';WHITE='#fffefa';LG='#daeadf';BL='#d3e7f3'
def f(s=36):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2)
def t(d,p,s,z=36,col=INK,anchor=None):d.text(p,str(s),font=f(z),fill=col,anchor=anchor)
def c(h,title):
 i=Image.new('RGB',(W,h),BG);d=ImageDraw.Draw(i);t(d,(35,25),title,44,G);return i,d
def l(d,pts,col=INK,w=5):d.line(pts,fill=col,width=w)
def a(d,p,q,col=G,w=5):
 l(d,[p,q],col,w);ang=math.atan2(q[1]-p[1],q[0]-p[0]);d.polygon([q,(q[0]-18*math.cos(ang-.45),q[1]-18*math.sin(ang-.45)),(q[0]-18*math.cos(ang+.45),q[1]-18*math.sin(ang+.45))],fill=col)
meta=[]
def save(i,n,role):
 i.save(A/n,optimize=True);meta.append(dict(path='assets/'+n,width=i.width,height=i.height,min_font_px=36,role=role))
from fractions import Fraction as F
r0=F(1);b=F(2);k=F(1,5);R=F(40);y=r0*b/(k*R);rout=r0+k*y;rin=r0-k*y
assert rout/(R+b)==rin/(R-b)==r0/R
theta=math.pi/2;outer=float(R+b)*theta;inner=float(R-b)*theta;turns=outer/(2*math.pi*float(rout));assert math.isclose(turns,inner/(2*math.pi*float(rin)))
def circ(d,x,y,r,col,fill=None):
 d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=col,width=6)
def arc(d,center,r,start,end,col,w=8):
 x,y=center;pts=[(x+r*math.cos(math.radians(th)),y-r*math.sin(math.radians(th))) for th in np.linspace(start,end,180)]
 l(d,pts,col,w)
def badge(d,x,y,txt,col=INK):t(d,(x,y),txt,36,col,'mm')
# Arc exaggerated for visual contrast
i,d=c(690,'同一处转弯，两条轨道长度不同')
center=(150,580);arc(d,center,455,12,82,B,12);arc(d,center,306,12,82,G,12)
for th in [12,82]:
 rad=math.radians(th);l(d,[center,(center[0]+455*math.cos(rad),center[1]-455*math.sin(rad))],GRID,4)
t(d,(585,93),'外轨：更长',36,B);l(d,[(580,137),(150+455*math.cos(math.radians(50)),580-455*math.sin(math.radians(50)))],B,4);t(d,(95,198),'内轨：更短',36,G);l(d,[(243,245),(250,291)],G,4)
d.ellipse((141,571,159,589),fill=INK);t(d,(95,610),'圆心',36,INK)
t(d,(425,660),'示意：两条同心圆弧扫过相同角度',36,INK,'ms');save(i,'01-curve.png','内外轨同心圆弧走相同角度，外轨路径长（间距夸张）')
i,d=c(620,'同一根车轴，两边同时转动')
l(d,[(220,290),(630,290)],INK,24)
for x in (220,630):
 circ(d,x,290,145,G,LG);l(d,[(x,290),(x+100,190)],O,9);d.ellipse((x-12,278,x+12,302),fill=INK)
t(d,(425,465),'两只轮都转过同一个角度',36,INK,'mm');t(d,(425,545),'展开示意，不表示车轴空间朝向',36,INK,'mm')
save(i,'02-axle.png','刚性轮对左右轮角位移相等，轮面为示意展开')
i,d=c(650,'相同半径，每转一圈走一样远')
for j,col in enumerate([G,B]):
 y0=205+j*218;circ(d,145,y0,85,col,LG);l(d,[(145,y0),(145,y0-85)],col,5);badge(d,150,y0,'r',col)
 a(d,(245,y0),(760,y0),col,8);t(d,(505,y0-58),'周长 = 2πr',40,col,'mm')
t(d,(425,610),'两轮若都是圆柱：没有滚动距离差',36,INK,'ms')
save(i,'03-cylinder.png','等半径等转角，纯滚动路程完全相同')
i,d=c(640,'将踏面画成两个相反的斜坡')
# radius by lateral position, not actual mounted section; symmetric
for j,(x0,flip) in enumerate([(95,1),(475,-1)]):
 y0=270;l(d,[(x0,y0),(x0+280,y0)],INK,6)
 pts=[(x0,y0+95-55*flip),(x0+280,y0+95+55*flip)];l(d,pts,G,14)
 d.polygon([(x0,y0),(x0+280,y0),pts[1],pts[0]],fill=LG);l(d,pts,G,10)
 t(d,(x0+140,195),'左轮' if not j else '右轮',36,INK,'mm')
 for xx in [x0+65,x0+215]:
  yy=y0+95+55*flip*(2*(xx-x0)/280-1);l(d,[(xx,y0),(xx,yy)],B,4)
t(d,(425,320),'轴线',36,INK,'mm');t(d,(425,490),'靠近车轴中间的一侧，半径较大',36,INK,'mm');t(d,(425,560),'斜率夸张，只示意轮面半径分布',36,INK,'mm')
save(i,'04-taper.png','两个相对锥形踏面，内侧较大外侧较小，非真实剖面比例')
def profiles(d,offset):
 # x= relative positions on wheel, contact on each at -offset; graph slope outward
 for j,x0 in enumerate([65,465]):
  y0=310;flip=1 if j==0 else -1
  l(d,[(x0,y0),(x0+320,y0)],INK,6)
  d.polygon([(x0,y0),(x0+320,y0),(x0+320,y0+140+flip*60),(x0,y0+140-flip*60)],fill=LG)
  l(d,[(x0,y0+140-flip*60),(x0+320,y0+140+flip*60)],G,9)
  xx=x0+160-offset*200;yy=y0+140-flip*60*offset*200/160
  l(d,[(xx,y0),(xx,yy)],B,8);d.ellipse((xx-10,yy-10,xx+10,yy+10),fill=O)
  badge(d,x0+160,210,'左轮（内轨）' if not j else '右轮（外轨）')
  t(d,(x0+160,590),f'r = {float(r0+(-1 if j==0 else 1)*k*F(str(offset))):.2f}',40,B,'mm')
i,d=c(755,'居中时，两只轮的接触半径相同')
profiles(d,0);t(d,(425,654),'蓝：接触点到轴线的示意半径',36,INK,'ms');t(d,(425,714),'只示半径分布，非真实共面姿态',36,INK,'ms');save(i,'05-centered.png','接触点居中，两个有效滚动半径皆为1')
i,d=c(755,'向外侧偏移，接触位置同时左移')
profiles(d,float(y));a(d,(360,270),(490,270),O,7);t(d,(425,235),'轮对',36,O,'mm');t(d,(425,654),'橙：轮对右移；接触点相对轮面左移',36,INK,'ms');t(d,(425,714),'只示半径分布，非真实共面姿态',36,INK,'ms');save(i,'06-offset.png','右偏0.25，左轮半径0.95右轮1.05，接触位置相对于轮面左移')
i,d=c(580,'同转一圈，两个周长不再相等')
for j,(v,col,label) in enumerate([(rin,G,'内轮'),(rout,B,'外轮')]):
 yy=160+j*180;t(d,(45,yy),f'{label}：r={float(v):.2f}',36,col)
 d.rectangle((45,yy+55,45+100*2*math.pi*float(v),yy+110),fill=col)
 t(d,(45+100*2*math.pi*float(v),yy+120),f'{2*math.pi*float(v):.2f}',36,col,'rt')
t(d,(425,550),'同一长度单位；蓝色比绿色多约0.63',36,INK,'ms');save(i,'07-circumference.png','同尺度两周长条，实际差0.2π≈0.6283')
i,d=c(640,'滚动半径差随横向位移增加')
# graph -0.5..0.5 and -0.2..0.2
x0,y0=130,340
l(d,[(x0,530),(x0,125)],INK,4);l(d,[(x0,340),(770,340)],INK,4)
for xx in [-.5,-.25,0,.25,.5]:
 xp=x0+(xx+.5)*640;l(d,[(xp,125),(xp,530)],GRID,2);t(d,(xp,550),f'{xx:g}',36,INK,'mt')
for yy in [-.2,0,.2]:
 yp=y0-yy*850;t(d,(110,yp),f'{yy:g}',36,INK,'rm')
l(d,[(130,510),(770,170)],G,7);d.ellipse((600,245,620,265),fill=O)
t(d,(455,95),'外轮半径 − 内轮半径（模型单位）',36,G,'mt');t(d,(420,620),'横移 y（模型单位）',36,INK,'ms');save(i,'08-delta.png','线性锥度模型 Δr=2ky=0.4y，y=0.25时Δr=0.1')
i,d=c(745,'同一角度：弧长比等于路径半径比')
for yy,lab,value,col in [(150,'外轨：R+b',float(R+b),B),(300,'内轨：R−b',float(R-b),G)]:
 t(d,(45,yy),f'{lab} = {value:g}（模型单位）',36,col);d.rectangle((45,yy+55,45+value*17,yy+105),fill=col)
t(d,(425,495),'外轨 / 内轨 = 42 / 38',40,INK,'mm');t(d,(425,560),'外轮 / 内轮 = 1.05 / 0.95',40,INK,'mm');t(d,(425,695),'两者相等，便能以同样转角前进',36,G,'ms');save(i,'09-ratio.png','弧长比=滚动半径比，42/38=1.05/.95')
i,d=c(635,'走过90°弯道，各要转多少圈？')
for j,(label,vals) in enumerate([('假设两轮半径都为1',[10.5,9.5]),('有效半径变成1.05与0.95',[10.,10.])]):
 yy=130+j*230;t(d,(40,yy),label,36,INK)
 for jj,(v,col) in enumerate(zip(vals,[B,G])):
  yy2=yy+60+65*jj;d.rectangle((40,yy2,40+v*56,yy2+45),fill=col);t(d,(780,yy2+22),f'{v:g}圈',36,col,'rm')
t(d,(425,610),'蓝：外轮；绿：内轮；模型计算',36,INK,'ms')
save(i,'10-turns.png','90度同心弧实际计算：等半径10.5/9.5圈，锥形条件均10圈')
i,d=c(640,'弯越急，需要的横移越大')
xs=np.linspace(20,100,161);ys=10/xs
l(d,[(125,530),(125,125)],INK,4);l(d,[(125,530),(765,530)],INK,4)
for rr in [20,40,60,80,100]:
 xx=125+(rr-20)*8;t(d,(xx,548),rr,36,INK,'mt')
for yy in [0,.25,.5]:
 yp=530-yy*750;l(d,[(125,yp),(765,yp)],GRID,2);t(d,(110,yp),f'{yy:g}',36,INK,'rm')
l(d,[(125+(xx-20)*8,530-yy*750) for xx,yy in zip(xs,ys)],G,8)
t(d,(460,100),'所需横移 y = 10 / R（模型单位）',36,G,'mt');t(d,(440,625),'弯道半径 R（模型单位）',36,INK,'ms');save(i,'11-shift-curve.png','模型理想所需横移随R的反比曲线；非真实轮轨尺寸')
i,d=c(610,'横移空间有限，急弯不一定能匹配')
for j,(lab,val,col) in enumerate([('R=40 所需0.25',.25,G),('R=20 所需0.50',.5,O)]):
 yy=145+j*165;t(d,(45,yy),lab,36,col);d.rectangle((45,yy+55,45+val*1400,yy+110),fill=col)
xx=45+.35*1400;l(d,[(xx,180),(xx,490)],B,7);t(d,(xx,515),'假设横移限0.35',36,B,'mt');t(d,(425,595),'只是设定的模型边界，不是铁路规范',36,INK,'ms');save(i,'12-limit.png','相同玩具几何的横移需求对照任意模型界限')
photos=[('wheelsets.jpg','Railway_wheels_in_Tampere_Aug2008_001.jpg','Methem (Mikko J. Putkonen)','Public domain','芬兰维修场轮对'),('curve.jpg','Curve_on_Matheran_Hill_railway.JPG','G Karunakar','CC BY-SA 3.0','印度山地铁路曲线'),('freight.jpg','Train_wheels_IMG_1161.jpg','Juhani Pirttilahti','CC BY 4.0','货车轮对端面')]
for name,src,author,license,role in photos:
 p=P/'originals/photos'/name;im=Image.open(p);meta.append(dict(path=str(p.relative_to(P)),width=im.width,height=im.height,role=role,source='https://commons.wikimedia.org/wiki/File:'+src,author=author,license=license,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(P/'experiment.json').write_text(json.dumps(dict(model_units='arbitrary geometric units',r0=str(r0),b=str(b),k=str(k),R=str(R),y=str(y),rout=str(rout),rin=str(rin),outer_arc=outer,inner_arc=inner,turns_outer_cylinder=outer/(2*math.pi),turns_inner_cylinder=inner/(2*math.pi),turns_both_tapered=turns,delta_circumference=2*math.pi*float(rout-rin),required_shift_by_R={str(R):float(r0*b/(k*R)) for R in [20,40,60,80,100]},assumed_limit=.35),ensure_ascii=False,indent=2)+'\n')
