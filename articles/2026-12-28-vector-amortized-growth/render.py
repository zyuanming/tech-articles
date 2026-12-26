from pathlib import Path
import csv
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).parent
rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader((root/'measurements.csv').open())]
normal=[x for x in rows if x['reserved']==0];reserved=[x for x in rows if x['reserved']==1]
assert len(normal)==len(reserved)==32 and normal[-1]['total']==31 and reserved[-1]['total']==0
out=root/'assets/images'
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
bg='#f7f3e8';ink='#1a3342';blue='#1c6d82';red='#bc4d38';gray='#cdd8d8'
def canvas(h):i=Image.new('RGB',(960,h),bg);return i,ImageDraw.Draw(i)
def label(d,x,y,s,size=36,color=ink):
 f=ImageFont.truetype(FONT,size);b=d.textbbox((x,y),s,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(s,b)
 d.text((x,y),s,font=f,fill=color)
def save(i,n):i.save(out/n,optimize=True)
# Capacity and observed relocation events, bars share axis.
i,d=canvas(880);label(d,35,20,'连续追加 32 个元素，实际容量变化',46)
x=lambda v:96+(v-1)*24
y=lambda v:530-12*v
label(d,35,92,'容量（格）',34);label(d,600,92,'蓝：容量',36,blue)
d.line((96,145,96,530,840,530),fill=ink,width=3)
for tick in [0,8,16,24,32]:
 yy=y(tick);d.line((96,yy,840,yy),fill=gray,width=2);label(d,35,yy-20,str(tick),32)
for j,r in enumerate(normal):
 xx=x(r['size']);yy=y(r['capacity'])
 if j:
  py=y(normal[j-1]['capacity']);d.line((x(j),py,xx,py,xx,yy),fill=blue,width=5)
 d.ellipse((xx-4,yy-4,xx+4,yy+4),fill=blue)
 if r['relocations']:d.ellipse((xx-8,yy-8,xx+8,yy+8),fill=red)
for k in [1,8,16,24,32]:
 label(d,x(k)-10,534,str(k),32)
label(d,530,580,'追加次数',36)
label(d,35,640,'红点：本次发生旧元素搬迁',42,red);label(d,35,713,'总搬迁 31 次，集中在 5 次扩容',41)
label(d,35,788,'G++ 14.2 / libstdc++ 实际记录',32)
save(i,'capacity.png')
i,d=canvas(780);label(d,35,16,'第 5 次追加：需要扩大空间',48)
def boxes(d,y,cap,used,new=None):
 for j in range(cap):
  x=75+j*100;fill=blue if j<used else '#e2e6e0'
  if j==new:fill=red
  d.rounded_rectangle((x,y,x+88,y+88),radius=6,fill=fill,outline=ink,width=2)
  if j<used or j==new:label(d,x+30,y+12,str(j+1),43,'white')
label(d,35,110,'原空间：size = 4，capacity = 4',36);boxes(d,170,4,4)
label(d,35,282,'新空间：迁移 4 个旧元素',36)
for j in range(4):
 x=119+j*100;d.line((x,338,x,365),fill=blue,width=4);d.polygon([(x,380),(x-9,362),(x+9,362)],fill=blue)
boxes(d,390,8,4)
label(d,35,530,'完成追加：size = 5，capacity = 8',36);boxes(d,590,8,4,4)
save(i,'move.png')
i,d=canvas(680);label(d,35,25,'只算旧元素搬迁：32 次追加',45)
a=normal[-1]['total'];b=sum(range(32));c=reserved[-1]['total']
for j,(name,v,color) in enumerate([('每次只加 1 格（模型）',b,red),('实际扩容',a,blue),('预留 32 格（实际）',c,blue)]):
 y0=126+j*165;label(d,35,y0,name,36);label(d,815,y0,str(v),36)
 if v: d.rounded_rectangle((35,y0+65,35+int(825*v/max(b,1)),y0+110),radius=4,fill=color)
label(d,35,625,'不含新元素的构造，也不是耗时对比。',35)
save(i,'moves.png')
