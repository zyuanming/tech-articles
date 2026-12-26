from pathlib import Path
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).parent;out=P/'assets/images';z=np.load(P/'measurements.npz');s=json.loads((P/'measurements.json').read_text());g=json.loads((P/'godot-measurements.json').read_text())
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bg='#f6f1e6';ink='#153747';blue='#226f84';red='#b74b3a';gold='#ae792a';panel_bg='#0e1c28'
def canvas(h):im=Image.new('RGB',(960,h),bg);return im,ImageDraw.Draw(im)
def t(d,x,y,v,size=38,c=ink):
 f=ImageFont.truetype(F,size);b=d.textbbox((x,y),v,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(v,b);d.text((x,y),v,font=f,fill=c)
def p(im,a,x,y,scale):
 j=Image.fromarray(a);j=j.resize((round(j.width*scale),round(j.height*scale)),Image.Resampling.NEAREST)
 base=Image.new('RGB',j.size,panel_bg);base.paste(j,(0,0),j);im.paste(base,(x,y))
def save(im,n):im.save(out/n,optimize=True)
# Opening actual UI visual. 3x output each, same target.
im,d=canvas(1320);t(d,30,18,'同样的面板素材，放大后四角变了吗？',45)
t(d,34,105,'原图 64 × 48',42);p(im,z['source'],650,80,3)
for j,(lab,key) in enumerate([('整张图拉伸到 240 × 100','wide_whole'),('九切扩展到 240 × 100','wide_nine')]):
 y=330+j*420;t(d,35,y,lab,42,red if j==0 else blue);p(im,z[key],120,y+74,3)
t(d,35,1210,'相同素材、相同输出尺寸；实际软件渲染。',38)
save(im,'opening-panel.png')
# Source grid
im,d=canvas(1010);t(d,30,18,'原图分成九块：固定边距16纹素',46)
x,y,scale=160,170,10; p(im,z['source'],x,y,scale)
for xx in [16,48]:d.line((x+xx*scale,y,x+xx*scale,y+480),fill='#6cf3ee',width=6)
for yy in [16,32]:d.line((x,y+yy*scale,x+640,y+yy*scale),fill='#6cf3ee',width=6)
for xx,val in [(x+40,'16'),(x+270,'32'),(x+520,'16')]:t(d,xx,100,val,43)
for yy,val in [(y+55,'16'),(y+220,'16'),(y+380,'16')]:t(d,45,yy,val,43)
t(d,35,720,'四角：16 × 16，保持宽高。',43)
t(d,35,805,'上下边：只改变宽度；左右边：只改变高度。',37)
t(d,35,890,'中心：原始 32 × 16，可双轴缩放。',39)
save(im,'source-grid.png')
# destination mapping
im,d=canvas(780);t(d,30,18,'目标尺寸变化时，只重新分配中间区域',45)
x,y,scale=120,150,3;p(im,z['wide_nine'],x,y,scale)
for xx in [16,224]:d.line((x+xx*scale,y,x+xx*scale,y+300),fill='#6cf3ee',width=5)
for yy in [16,84]:d.line((x,y+yy*scale,x+720,y+yy*scale),fill='#6cf3ee',width=5)
for xx,val in [(x,'16'),(x+315,'208'),(x+666,'16')]:t(d,xx,93,val,40)
for yy,val in [(y,'16'),(y+130,'68'),(y+250,'16')]:t(d,35,yy,val,40)
t(d,35,520,'中心宽 = 240 − 16 − 16 = 208',44)
t(d,35,600,'中心高 = 100 − 16 − 16 = 68',44)
t(d,35,710,'四角还是原始的16×16；坐标按输出像素计。',36)
save(im,'target-grid.png')
# pixel equality actual
im,d=canvas(840);t(d,30,20,'取三个同样大小的左上角，逐像素比较',45)
for j,(lab,key,c) in enumerate([('原始','source',ink),('整图拉伸','wide_whole',red),('九切拉伸','wide_nine',blue)]):
 x=32+j*310;t(d,x,130,lab,42,c);p(im,z[key][:16,:16],x,220,17)
 diff=0 if j==0 else (s['cases'][0]['whole_stretch_corner_diff'][0] if j==1 else s['cases'][0]['nine_slice_corner_diff'][0])
 if j==0:t(d,x,530,'比较基准',38)
 else:t(d,x,530,'不同像素',38,c);t(d,x,605,f'{diff} / 256',50,c)
t(d,30,755,'每个角16×16=256像素；按RGBA四通道比较。',38)
save(im,'corner-pixels.png')
# multiple output dimensions same scaling
im,d=canvas(1200);t(d,30,18,'同一张64×48小图，适应三种面板尺寸',45)
t(d,35,105,'96×64',43);p(im,z['small_nine'],35,175,3)
t(d,510,105,'130×180',43);p(im,z['tall_nine'],510,175,3)
t(d,35,735,'240×100',41)
p(im,z['wide_nine'],120,790,3)
t(d,35,1128,'三个面板以相同3倍显示，各自四角完全相同。',37)
save(im,'multiple-panels.png')
# Pattern variants
im,d=canvas(1120);t(d,30,18,'有花纹的中间区域，也可以选择平铺',45)
for j,(lab,key) in enumerate([('九切拉伸：小点被拉宽拉高','pattern_stretch'),('九切平铺：重复原始小点','pattern_tile')]):
 y=115+j*485;t(d,35,y,lab,42);p(im,z[key],120,y+80,3)
t(d,35,1060,'实际软件模型；目标区域不整除时最后一块裁切。',36)
save(im,'stretch-vs-tile.png')
# native engine geometry
im,d=canvas(1050);t(d,30,18,'目标太小，四角就没有足够空间',46)
t(d,35,115,'四边固定16：最少横向需32，纵向也需32。',37)
d.rounded_rectangle((80,215,880,350),radius=8,fill='#e0e9e2')
d.rectangle((80,215,80+400,350),fill=blue);d.rectangle((480,215,880,350),fill=gold)
t(d,215,255,'16',52,'white');t(d,610,255,'16',52,'white')
t(d,35,402,'Godot 4.8 原生 NinePatchRect 布局实测',41)
t(d,35,480,'请求宽×高',39);t(d,545,480,'引擎实际宽×高',39)
for j,item in enumerate(g['cases']):
 y=555+j*95;d.rounded_rectangle((30,y,930,y+76),radius=6,fill='#e7e9df');t(d,45,y+10,'×'.join(map(str,item['requested'])),41);t(d,565,y+10,'×'.join(map(str,item['actual'])),41,red if item['requested']!=item['actual'] else blue)
t(d,35,965,'无头布局实测；未进行原生引擎像素截图。',37)
save(im,'minimum-size.png')
