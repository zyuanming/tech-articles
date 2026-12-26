from pathlib import Path
import json,numpy as np
from PIL import Image, ImageDraw, ImageFont
P=Path(__file__).parent;out=P/'assets/images';z=np.load(P/'measurements.npz');r=json.loads((P/'measurements.json').read_text())
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bg='#f6f2e8';ink='#163646';blue='#196c85';red='#b64b39';gold='#b47a27'
def canvas(h):im=Image.new('RGB',(960,h),bg);return im,ImageDraw.Draw(im)
def t(d,x,y,v,size=38,c=ink):
 f=ImageFont.truetype(F,size);b=d.textbbox((x,y),v,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(v,b);d.text((x,y),v,font=f,fill=c)
def pix(im,a,x,y,cell):
 p=Image.fromarray(a.astype('uint8')).convert('RGB').resize((a.shape[1]*cell,a.shape[0]*cell),Image.Resampling.NEAREST);im.paste(p,(x,y))
def box(d,x,y,width,height,c):d.rectangle((x,y,x+width-1,y+height-1),outline=c,width=6)
def arrow(d,x,y,xx,yy,c,width=8):
 import math
 d.line((x,y,xx,yy),fill=c,width=width);ang=math.atan2(yy-y,xx-x);L=25
 d.polygon([(xx,yy),(xx-L*math.cos(ang-.47),yy-L*math.sin(ang-.47)),(xx-L*math.cos(ang+.47),yy-L*math.sin(ang+.47))],fill=c)
def save(im,n):im.save(out/n,optimize=True)
# Original physical cross section, not an actual technical drawing.
im,d=canvas(800);t(d,30,18,'照亮表面，让细小纹理进入传感器',46)
d.rounded_rectangle((60,125,895,510),radius=54,fill='#ddd9ce',outline=ink,width=4)
d.rounded_rectangle((130,205,285,315),radius=10,fill='#d98264',outline=ink,width=3)
t(d,135,155,'LED',37,red)
d.rounded_rectangle((610,210,810,290),radius=12,fill=blue,outline=ink,width=3)
t(d,613,148,'图像传感器',38)
d.ellipse((645,340,775,400),fill='#b4d9d9',outline=blue,width=4);t(d,780,344,'透镜',36)
d.rectangle((40,605,920,655),fill='#baaa8b')
for j,x in enumerate(range(45,915,28)):
 d.ellipse((x,598-((j*7)%9),x+17,612+((j*11)%10)),fill='#6e6151')
arrow(d,240,315,525,598,red);arrow(d,525,598,695,370,blue);arrow(d,695,370,710,290,blue)
t(d,50,690,'红：照射方向；蓝：反射光进入传感器',39)
t(d,50,746,'原理示意，光学布局不是某个型号的拆机图。',35)
save(im,'light-path.png')
# Actual matching frames sequential, assumed direct upright imaging
im,d=canvas(1060);t(d,30,18,'鼠标右下移动，桌面纹理在视野中左上移',44)
t(d,30,100,'第一帧：10 × 10 模板',37);t(d,495,100,'第二帧：同一纹理',37)
for x,a in [(34,z['a']),(498,z['b'])]:pix(im,a,x,170,23)
box(d,34+4*23,170+4*23,230,230,gold);box(d,498+1*23,170+2*23,230,230,blue)
t(d,34,620,'桌面模型中的鼠标位移：',40)
arrow(d,125,720,280,825,red)
t(d,325,740,'向右 3，向下 2',45,red)
t(d,34,905,'匹配到的纹理位移：向左 3，向上 2',41,blue)
t(d,34,1000,'18 × 18 模拟帧，不是实物采集；单位为模型像素。',35)
save(im,'two-frames.png')
# compare candidates
im,d=canvas(1060);t(d,30,18,'把同一块纹理，与不同位置逐像素比较',43)
a=z['a'][4:14,4:14];b=z['b'];tpl=a.astype('int16')
t(d,35,100,'第一帧的 10 × 10 模板',39);pix(im,a,335,165,28)
for j,(dx,dy,col) in enumerate([(0,0,red),(-3,-2,blue)]):
 x=36+j*464;c=b[4+dy:14+dy,4+dx:14+dx];sad=int(np.abs(tpl-c.astype('int16')).sum())
 t(d,x,490,'候选：(%d, %d)'%(dx,dy),40,col)
 pix(im,c,x+78,565,29)
 t(d,x,885,'差值绝对值之和',36)
 t(d,x,946,str(sad),57,col)
save(im,'candidate-match.png')
# actual search scores with axes and best cell
im,d=canvas(900);t(d,30,18,'81 种位移候选，哪一个误差最小？',46)
scores=z['scores'];x0=220;y0=145;step=65
t(d,38,110,'dy ↓',35)
for j,v in enumerate(range(-4,5)):
 t(d,x0+j*step+16,85,str(v),35);t(d,128,y0+j*step+13,str(v),35)
t(d,820,85,'dx →',35)
mx=scores.max()
for y in range(9):
 for x in range(9):
  v=scores[y,x];f=v/mx;col=tuple(int((1-f)*v1+f*v2) for v1,v2 in zip((20,106,125),(248,239,213)))
  xx=x0+x*step;yy=y0+y*step;d.rectangle((xx,yy,xx+59,yy+59),fill=col)
  if v==0:d.rectangle((xx,yy,xx+59,yy+59),outline=red,width=6);t(d,xx+20,yy+11,'0',37,'white')
t(d,40,765,'深色：误差较小   最小值在 (−3, −2)',39)
t(d,40,830,'格子来自真实 SAD 数值；红框标唯一零误差。',35)
save(im,'search-score.png')
# ambiguity cases actual models both
im,d=canvas(1050);t(d,30,18,'纹理太少，或者纹理不断重复，都会有歧义',43)
for j,(a,sc,txt,num) in enumerate([(z['uniform_a'],z['uniform_scores'],'均匀灰色',r['uniform_minima']),(z['stripe_a'],z['stripe_scores'],'重复竖纹',r['stripe_minima'])]):
 x=44+j*464;t(d,x,110,txt,42);pix(im,a,x,190,23)
 for y in range(9):
  for q in range(9):
   xx=x+34+q*38;yy=698+y*25;d.rectangle((xx,yy,xx+33,yy+20),fill=blue if sc[y,q]==sc.min() else '#e5dccc')
 t(d,x,625,f'{num} 个最低误差位置',37)
t(d,35,970,'蓝色标每个取得最低误差的候选；实际模型结果。',36)
save(im,'ambiguity.png')
# Physical photos are separately licensed; resize only, retaining the source originals.
for n in ['optical-mouse','maussensor']:
 im=Image.open(P/'originals/photos'/f'{n}.jpg');im.thumbnail((960,1120));im.save(out/f'{n}.jpg',quality=92)
