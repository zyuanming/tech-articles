from pathlib import Path
import csv, math
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).parent;out=root/'assets/images'
rs=[{k:int(v) for k,v in r.items()} for r in csv.DictReader((root/'measurements.csv').open())];normal=[x for x in rs if not x['reserved']];reserved=[x for x in rs if x['reserved']]
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
bg='#f7f3e8';ink='#1a3342';blue='#1c6d82';red='#bc4d38';gray='#cdd8d8'
def canvas(h):i=Image.new('RGB',(960,h),bg);return i,ImageDraw.Draw(i)
def label(d,x,y,s,size=38,color=ink):
 f=ImageFont.truetype(FONT,size);b=d.textbbox((x,y),s,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(s,b)
 d.text((x,y),s,font=f,fill=color)
def save(i,n):i.save(out/n,optimize=True)
# actual relocation per event, horizontal bar lengths exactly computed
i,d=canvas(800);label(d,35,18,'发生搬迁的 5 次扩容，各搬多少？',46)
events=[r for r in normal if r['relocations']];assert [r['relocations'] for r in events]==[1,2,4,8,16]
for j,r in enumerate(events):
 y=120+j*110;label(d,35,y,f"第 {r['size']} 次",39)
 v=r['relocations'];width=round(v/16*540)
 d.rectangle((270,y+9,270+width,y+62),fill=blue)
 label(d,280+width,y,f'{v}',38)
label(d,35,705,'另 27 次追加，旧元素搬迁计数为 0。',38,red)
save(i,'per-event.png')
i,d=canvas(810);label(d,35,20,'预留空间的代价：早期有更多空位',45)
# observed capacity minus size, bar values of unused slots in both trials
for j,n in enumerate([1,5,17,32]):
 y=126+j*145;r=normal[n-1];s=reserved[n-1]
 vals=[r['capacity']-n,s['capacity']-n]
 label(d,35,y,f'追加 {n} 次',38)
 for k,(v,color) in enumerate(zip(vals,[blue,red])):
  yy=y+k*46
  if v:d.rectangle((290,yy+6,290+round(v/31*520),yy+35),fill=color)
  label(d,310+round(v/31*520),yy-6,str(v),34,color)
label(d,35,730,'蓝：普通扩容空位   红：预留 32 的空位',36)
save(i,'reserved-unused.png')
# memory address schematic illustrative, not actual address
i,d=canvas(730);label(d,35,18,'同一个元素，重新分配前后地址不同',44)
def boxes(d,y,n,vals,color):
 for j in range(n):
  x=75+j*100
  d.rounded_rectangle((x,y,x+88,y+88),radius=6,outline=ink,width=2,fill=color if j<len(vals) else '#e2e6e0')
  if j<len(vals):label(d,x+29,y+13,str(vals[j]),43,'white')
label(d,35,105,'旧空间（4 格）',40);boxes(d,170,4,[1,2,3,4],blue)
d.line((119,258,119,320),fill=red,width=6);label(d,140,283,'旧指针 p（之后失效）',38,red)
label(d,35,380,'新空间（8 格）',40);boxes(d,440,8,[1,2,3,4,5],blue)
d.line((119,528,119,580),fill=blue,width=6);label(d,140,550,'重新按下标取得元素 1',38,blue)
label(d,35,650,'地址位置为示意，不表示真实内存地址。',35)
save(i,'address.png')
