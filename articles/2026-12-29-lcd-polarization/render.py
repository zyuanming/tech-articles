from pathlib import Path
import math
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).parent
out=root/'assets/images';orig=root/'originals/photos'
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
bg='#f7f3e8';ink='#172d40';blue='#1d6685';ochre='#af5c22';muted='#c4d0d1'
def canvas(h):i=Image.new('RGB',(960,h),bg);return i,ImageDraw.Draw(i)
def label(d,x,y,s,size=38,color=ink):
 f=ImageFont.truetype(FONT,size);b=d.textbbox((x,y),s,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(s,b)
 d.text((x,y),s,font=f,fill=color)
def save(i,n):i.save(out/n,optimize=True)
i,d=canvas(880);label(d,35,20,'同一组平面显示器偏振实验照片',43)
for k in range(5):
 p=orig/f'Polariseur{k+1}.JPG';im=Image.open(p).convert('RGB');im.thumbnail((260,261))
 x=35+(k%3)*307 if k<3 else 181+(k-3)*307;y=122 if k<3 else 462
 i.paste(im,(x,y));label(d,x+95,y+267,str(k+1),42)
label(d,35,817,'Fffred~commonswiki · 2006 · 公有领域',35)
save(i,'real-polarizer.png')
i,d=canvas(720);label(d,35,20,'偏振片只保留一个方向的电场分量',44)
# front-view arrow from origin, diagonal input decomposed into x/y
ox,oy=290,420;end=(ox+190,oy-190)
d.line((ox-40,oy,ox+205,oy),fill=blue,width=4);d.line((ox,oy+60,ox,oy-240),fill=muted,width=4)
d.line((ox,oy,*end),fill=ochre,width=12);d.polygon([(end[0],end[1]),(end[0]-30,end[1]+13),(end[0]-13,end[1]+30)],fill=ochre)
d.line((end[0],end[1],end[0],oy),fill=muted,width=4)
d.line((ox,oy,end[0],oy),fill=blue,width=11);d.polygon([(end[0],oy),(end[0]-30,oy-12),(end[0]-30,oy+12)],fill=blue)
label(d,36,112,'沿着光传播方向看',38);label(d,510,178,'入射电场 E',42,ochre);label(d,530,382,'透过分量',42,blue)
label(d,530,441,'E × cos θ',42,blue);label(d,336,350,'θ',42)
label(d,37,565,'蓝色横轴是偏振片的透光方向。',39)
label(d,37,620,'橙色斜箭头是入射光的电场方向。',39)
save(i,'projection.png')
i,d=canvas(640);label(d,35,20,'理想偏振片：角度和透过光强',46)
# three horizontal relative output bars
for k,deg in enumerate([0,45,90]):
 y=135+k*150;v=math.cos(math.radians(deg))**2
 if v<1e-12:v=0
 label(d,35,y,f'{deg}°',42);label(d,766,y,f'{v*100:.0f}%',42)
 d.rectangle((198,y+10,726,y+65),outline=ink,width=3)
 if v:d.rectangle((198,y+10,198+round(528*v),y+65),fill=blue)
label(d,36,592,'100% 指已经线偏振的入射光强。',34)
save(i,'malus.png')
# TN ideal schematic two rows, three director orientations projected along beam
i,d=canvas(910);label(d,35,20,'液晶把光的偏振方向变成可控变量',45)
def disc(cx,cy,deg,kind='axis'):
 d.ellipse((cx-43,cy-43,cx+43,cy+43),outline=ink,width=3,fill='#ffffff')
 if kind=='dot':d.ellipse((cx-9,cy-9,cx+9,cy+9),fill=ochre)
 else:
  a=math.radians(deg)
  d.line((cx-32*math.cos(a),cy-32*math.sin(a),cx+32*math.cos(a),cy+32*math.sin(a)),fill=blue if kind=='axis' else ochre,width=8)
for row,(state,orient,output) in enumerate([('无电场：扭转约 90°',[0,45,90],'亮'),('强电场：多数分子趋向光路方向',[None,None,None],'暗')]):
 y=110+row*380;label(d,35,y,state,41)
 # light beam direction arrow horizontal, symbols front-on
 d.line((45,y+140,904,y+140),fill=muted,width=4);d.polygon([(904,y+140),(884,y+132),(884,y+148)],fill=muted)
 disc(113,y+140,0);disc(308,y+140,orient[0] or 0,'dot' if orient[0] is None else 'rod');disc(449,y+140,orient[1] or 0,'dot' if orient[1] is None else 'rod');disc(590,y+140,orient[2] or 0,'dot' if orient[2] is None else 'rod');disc(805,y+140,90)
 label(d,45,y+208,'偏振片',36);label(d,330,y+208,'液晶层',36);label(d,749,y+208,'偏振片',36)
 label(d,230,y+273,'光的偏振方向：',36);label(d,540,y+273,'水平 → 竖直' if row==0 else '仍近于水平',36,blue)
 label(d,813,y+265,output,42,ochre)
label(d,35,855,'蓝线：透光轴；橙线/点：分子主轴投影。',35)
save(i,'tn.png')
# optional middle polarizer experiment (not modeled as lossless TN rotation)
i,d=canvas(840);label(d,35,20,'交叉偏振片中间，再放一片会怎样？',45)
def polar(cx,cy,deg):
 d.ellipse((cx-76,cy-76,cx+76,cy+76),fill='white',outline=ink,width=5)
 a=math.radians(deg);d.line((cx-60*math.cos(a),cy-60*math.sin(a),cx+60*math.cos(a),cy+60*math.sin(a)),fill=blue,width=12)
for k,(state,angles,outpct) in enumerate([('两片互相垂直',[0,90],0),('增加 45° 的第三片',[0,45,90],25)]):
 y=115+k*335;label(d,35,y,state,42)
 for j,ang in enumerate(angles):
  x=150+j*270 if k else 150+j*540;polar(x,y+145,ang)
  label(d,x-30,y+230,f'{ang}°',38)
 label(d,790,y+125,f'{outpct}%',43,ochre)
label(d,35,780,'光强以通过第一片后的光强为 100%。',35)
save(i,'third-polarizer.png')
