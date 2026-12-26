from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,math
R=Path(__file__).resolve().parent;OUT=R/'assets/images';J=json.loads((R/'measurements.json').read_text())
BG='#f6f2e7';INK='#173246';BLUE='#326f9a';TEAL='#1a846d';ORANGE='#be6026';PALE='#e3eae4';WHITE='#ffffff'
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def t(d,p,s,sz=36,c=INK,anchor=None):d.text(p,str(s),font=ImageFont.truetype(F,sz),fill=c,anchor=anchor)
def new(h,title):
 im=Image.new('RGB',(960,h),BG);d=ImageDraw.Draw(im);t(d,(45,30),title,46);return im,d
def box(d,b,c=WHITE):d.rounded_rectangle(b,18,fill=c,outline='#bfcaca',width=3)
def arrow(d,a,b,c=INK):
 d.line([a,b],fill=c,width=6);ang=math.atan2(b[1]-a[1],b[0]-a[0]);d.polygon([b,(b[0]-18*math.cos(ang-.5),b[1]-18*math.sin(ang-.5)),(b[0]-18*math.cos(ang+.5),b[1]-18*math.sin(ang+.5))],fill=c)
def center(i,j):return (64+(i-j)*64,32+(i+j)*32)
def proj(p,offset=(480,185),s=1.65):return (offset[0]+(p[0]-64)*s,offset[1]+(p[1]-32)*s)
def diamond(d,c,fill,s=1.65,outline=INK):
 x,y=c;d.polygon([(x,y-32*s),(x+64*s,y),(x,y+32*s),(x-64*s,y)],fill=fill,outline=outline,width=3)
def save(im,n):im.save(OUT/(n+'.png'),optimize=True)
im,d=new(830,'两个点击，命中不同的田地')
for i in range(4):
 for j in range(4):
  c=(i,j);p=proj(center(*c));color='#a9c79b' if (i+j)%2 else '#bfd5aa'
  if c==(2,1):color='#8fd4be'
  elif c==(3,1):color='#f5cda3'
  diamond(d,p,color);t(d,(p[0]-17,p[1]-10),f'{i},{j}',36,anchor='rm')
for k,z in enumerate(J['examples'][:2]):
 x,y=proj(z['local']);col=TEAL if k==0 else ORANGE;d.ellipse((x-13,y-13,x+13,y+13),fill=col,outline=WHITE,width=4)
 t(d,(x+21,y-18),['A','B'][k],40,col,anchor='lm')
for i,z in enumerate(J['examples'][:2]):
 y=642+i*74;t(d,(70,y),f'{chr(65+i)} 点击 {tuple(map(int,z["local"]))} → 格 {tuple(z["cell"])}',42,TEAL if i==0 else ORANGE)
t(d,(480,793),'原生坐标结果 · 原创地砖示意',36,anchor='mm');save(im,'map')
im,d=new(920,'一块格子，两种坐标视图')
t(d,(480,118),'逻辑地图：整数格子编号',39,anchor='mm')
for i in range(3):
 for j in range(3):
  x=310+i*110;y=170+j*110;d.rectangle((x,y,x+107,y+107),fill='#c7dbb8',outline=INK,width=3);t(d,(x+53,y+53),f'{i},{j}',36,anchor='mm')
arrow(d,(310,155),(615,155),TEAL);t(d,(655,155),'i',40,TEAL,anchor='mm')
arrow(d,(295,170),(295,340),BLUE);t(d,(260,340),'j',40,BLUE)
t(d,(480,563),'菱形地图：同一编号',39,anchor='mm')
for i in range(3):
 for j in range(3):
  p=proj(center(i,j),(480,660),1.27);diamond(d,p,'#c8ddb9',1.27);t(d,p,f'{i},{j}',36,anchor='mm')
arrow(d,(698,658),(770,697),TEAL);t(d,(795,704),'i',40,TEAL)
arrow(d,(265,655),(193,694),BLUE);t(d,(155,704),'j',40,BLUE)
save(im,'axes')
im,d=new(810,'从零号格走到 (2,1)')
for i in range(3):
 for j in range(2):
  p=proj(center(i,j),(440,190),2);diamond(d,p,'#c9dfbb',2);t(d,(p[0],p[1]-28),f'{i},{j}',36,anchor='mm')
path=[(0,0),(1,0),(2,0),(2,1)]
for k,(a,b) in enumerate(zip(path,path[1:])):
 arrow(d,proj(center(*a),(440,190),2),proj(center(*b),(440,190),2),TEAL if k<2 else BLUE)
for c in [path[0],path[-1]]:
 p=proj(center(*c),(440,190),2);d.ellipse((p[0]-9,p[1]-9,p[0]+9,p[1]+9),fill=ORANGE)
t(d,(55,520),'零号格中心 = (64,32)',40)
t(d,(55,599),'i 方向一步：(+64,+32)',40,TEAL)
t(d,(55,669),'j 方向一步：(−64,+32)',40,BLUE)
t(d,(55,741),'最终中心：(128,128)',44,ORANGE);save(im,'forward')
im,d=new(920,'逆向还原一次鼠标点击')
z=J['examples'][0];x,y=z['local'];u,v=z['continuous'];a=u-v;b=u+v
for i,(head,line1,line2) in enumerate([('① 减去零号格中心','x：143 − 64 = 79','y：130 − 32 = 98'),('② 除以半宽、半高',f'a = 79 / 64 ≈ {a:.3f}',f'b = 98 / 32 ≈ {b:.3f}'),('③ 相加相减，各除以 2',f'i ≈ {u:.3f}',f'j ≈ {v:.3f}')]):
 yy=140+i*211;box(d,(56,yy,905,yy+185));t(d,(84,yy+19),head,40)
 t(d,(84,yy+79),line1,39,TEAL);t(d,(530,yy+79),line2,39,BLUE)
t(d,(480,810),'命中格编号：(2,1)',46,ORANGE,anchor='mm')
t(d,(480,873),'用 floor(连续坐标 + 0.5)',36,anchor='mm');save(im,'inverse')
im,d=new(860,'外接矩形比菱形多出四个角')
# center on canvas near center, show two diamonds; map coords centered at 128,128
def p2(v):return (480+(v[0]-128)*3.2,350+(v[1]-128)*3.2)
for c,col in [((1,1),'#e1e9de'),((2,0),'#e1e9de'),((3,1),'#f2c99d'),((2,2),'#e1e9de'),((2,1),'#9ed6c1')]:
 diamond(d,p2(center(*c)),col,3.2)
d.rectangle((275,248,685,452),outline=BLUE,width=6)
for i,z in enumerate(J['examples'][:2]):
 p=p2(z['local']);col=TEAL if i==0 else ORANGE;d.ellipse((p[0]-13,p[1]-13,p[0]+13,p[1]+13),fill=col,outline=WHITE,width=4);t(d,(p[0]+18,p[1]-12) if i==0 else (p[0]-22,p[1]),chr(65+i),42,col,anchor='lm' if i==0 else 'rm')
t(d,(480,290),'2,1',42,anchor='mm');t(d,(731,477),'3,1',42,anchor='mm')
t(d,(50,643),'蓝框：格(2,1)的外接矩形',38,BLUE)
t(d,(50,716),'A 命中 (2,1)；B 命中 (3,1)',42)
t(d,(50,790),'两点都在蓝框内，却不是同一格',36)
save(im,'bbox')
im,d=new(920,'引擎和数学反算的实际核对')
t(d,(55,117),J['engine']+' · headless',42)
for i,(v,lab) in enumerate([(J['checked_centers'],'中心位置及反查'),(J['checked_points'],'不同格内偏移点')]):
 y=200+i*148;box(d,(55,y,905,y+120));t(d,(83,y+60),lab,40,anchor='lm');t(d,(872,y+60),f'{v} / {v}',47,TEAL,anchor='rm')
for i,z in enumerate(J['examples']):
 y=530+i*76;t(d,(65,y),f'局部 {tuple(map(int,z["local"]))} → {tuple(z["cell"])}',40)
t(d,(480,858),'未测共享边界；非渲染截图',36,anchor='mm');save(im,'engine')
im,d=new(1090,'全局坐标要先转成局部坐标')
tr=J['transform']
t(d,(55,120),'地图层位置 (200,100)，缩放 2 倍',39)
box(d,(185,210,775,335));t(d,(480,272),f'全局点 {tuple(map(int,tr["global"]))}',45,anchor='mm')
arrow(d,(385,337),(270,425),TEAL);arrow(d,(580,337),(710,670),ORANGE)
box(d,(55,438,482,565));t(d,(268,477),'to_local()',42,TEAL,anchor='mm');t(d,(268,530),f'{tuple(map(int,tr["local"]))}',40,anchor='mm')
arrow(d,(268,565),(268,670),TEAL)
for i,k in enumerate(['correct','wrong']):
 x=55+i*480;box(d,(x,690,x+370,815));t(d,(x+185,724),'local_to_map()',36,anchor='mm')
 t(d,(x+185,782),f'格 {tuple(tr[k])}',45,TEAL if i==0 else ORANGE,anchor='mm')
t(d,(240,865),'正确：先转局部',39,TEAL,anchor='mm');t(d,(720,865),'错误：直接使用全局',37,ORANGE,anchor='mm')
t(d,(480,989),'数据来自实际 Godot 节点变换',38,anchor='mm');save(im,'transform')
meta=[]
for p in sorted(OUT.glob('*.png')):
 with Image.open(p) as im:im.load();meta.append(dict(path='assets/images/'+p.name,width=im.width,height=im.height,min_font_px=36,identity='原创坐标几何可视化与原生实验数据图，非游戏或GPU截图'))
(R/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
