from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,json,random
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'assets/images'; OUT.mkdir(exist_ok=True,parents=True)
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BG='#f6f3e9'; INK='#173448'; BLUE='#306d9c'; ORANGE='#bd5d24'; SOFT='#dce7ec'; PALE='#f5c99e'; GREEN='#227b68'
def new(h,title):
 im=Image.new('RGB',(960,h),BG); d=ImageDraw.Draw(im); t(d,(48,38),title,47,INK); return im,d
def t(d,p,s,sz=36,c=INK,anchor=None): d.text(p,s,font=ImageFont.truetype(FONT,sz),fill=c,anchor=anchor)
def box(d,b,c=SOFT,r=20):d.rounded_rectangle(b,r,fill=c,outline=INK,width=3)
def arrow(d,a,b,c=INK):
 d.line([a,b],fill=c,width=6); ang=math.atan2(b[1]-a[1],b[0]-a[0]); d.polygon([b,(b[0]-20*math.cos(ang-.5),b[1]-20*math.sin(ang-.5)),(b[0]-20*math.cos(ang+.5),b[1]-20*math.sin(ang+.5))],fill=c)
def save(im,n):im.save(OUT/(n+'.png'),optimize=True)
im,d=new(780,'电荷留下的位置，才是内存')
# schematic CRT silhouette and sensing
d.polygon([(105,340),(300,340),(520,180),(700,180),(700,520),(520,520),(300,380),(105,380)],fill='#e0e8e8',outline=INK,width=5)
d.rectangle((700,180,725,520),fill=ORANGE)
d.rectangle((755,180,777,520),fill=BLUE)
arrow(d,(170,359),(690,359),GREEN)
t(d,(145,420),'电子束',40,GREEN)
t(d,(555,130),'荧光屏',36,ORANGE);arrow(d,(643,165),(708,205),ORANGE)
t(d,(865,552),'拾取板',36,BLUE,anchor='rm');arrow(d,(800,540),(768,503),BLUE)
t(d,(480,629),'局部电荷变化 → 电信号',42,INK,anchor='mm')
t(d,(480,699),'概念剖面 · 非真实结构比例',36,INK,anchor='mm')
save(im,'structure')
im,d=new(990,'同一起点，两种写入结果')
for y,kind in [(155,0),(565,1)]:
 box(d,(55,y,905,y+347),'#ffffff')
 t(d,(85,y+22),f'写入 {kind}：'+('只打一处' if kind==0 else '继续扫出短划'),42)
 d.line((290,y+168,800,y+168),fill=INK,width=5)
 d.ellipse((282,y+125,368,y+211),fill=ORANGE if kind==0 else BLUE,outline=INK,width=4)
 t(d,(325,y+168),'+' if kind==0 else '低',36,'white',anchor='mm')
 if kind:
  for x in [415,490,565]:
   d.ellipse((x-35,y+133,x+35,y+203),fill=PALE,outline=ORANGE,width=3)
  arrow(d,(560,y+239),(355,y+239),BLUE)
  t(d,(600,y+242),'二次电子回填',36,BLUE,anchor='lm')
 t(d,(325,y+293),'起点较高电势' if kind==0 else '起点正电势降低',38,ORANGE if kind==0 else BLUE,anchor='mm')
save(im,'write')
im,d=new(1230,'读取会改变原本的 1')
for y,kind in [(148,0),(675,1)]:
 box(d,(45,y,915,y+480),'#ffffff')
 t(d,(85,y+16),f'原来存 {kind}',43)
 xs=[170,480,790]; labs=['轰击前','再次轰击','恢复原值']
 for x,l in zip(xs,labs): t(d,(x,y+111),l,36,anchor='mm')
 for i,x in enumerate(xs):
  cc=ORANGE if kind==0 or i==1 else BLUE
  d.ellipse((x-55,y+175,x+55,y+285),fill=cc,outline=INK,width=4)
  t(d,(x,y+230),'+' if cc==ORANGE else '低',40,'white',anchor='mm')
  if kind and i!=1:
   d.line((x+50,y+230,x+94,y+230),fill=ORANGE,width=15)
 for a,b in zip(xs,xs[1:]):arrow(d,(a+100,y+230),(b-72,y+230),GREEN)
 t(d,(480,y+346),'没有明显局部电势变化' if kind==0 else '局部电势升高，识别出 1',39,INK,anchor='mm')
 t(d,(480,y+414),'保留点' if kind==0 else '重新延伸为短划',39,GREEN,anchor='mm')
save(im,'read-restore')
im,d=new(1180,'32 行 × 32 位 = 1024 位')
rng=random.Random(1948); a=[[rng.getrandbits(1) for i in range(32)] for j in range(32)]
x0,y0,step=110,176,23
d.rectangle((x0-13,y0+12*step-4,x0+32*step+7,y0+13*step+4),fill='#ebc79e',outline=ORANGE,width=4)
for i,row in enumerate(a):
 for j,b in enumerate(row):
  x,y=x0+j*step,y0+i*step
  d.rounded_rectangle((x,y,x+(17 if b else 8),y+12),4,fill=INK)
t(d,(90,y0+12*step+6),'12',36,ORANGE,anchor='rm')
t(d,(480,126),'← 每行 32 位 →',42,anchor='mm')
t(d,(480,968),'一行是一个 32 位字',43,anchor='mm')
t(d,(480,1038),'1024 ÷ 8 = 128 字节',44,GREEN,anchor='mm')
t(d,(480,1102),'教学数据 · 非历史程序',36,anchor='mm')
save(im,'array')
im,d=new(1200,'普通指令内，刷新穿插进行')
for i,(a,b,c) in enumerate([('第一拍','刷新第 0 行、地址推进',GREEN),('第二拍','取指令',BLUE),('第三拍','刷新第 1 行、译码',GREEN),('第四拍','按需访问、完成指令',BLUE)]):
 y=145+i*130; box(d,(54,y,906,y+105),'#ffffff')
 t(d,(83,y+53),a,39,c,anchor='lm'); t(d,(285,y+53),b,39,INK,anchor='lm')
t(d,(480,715),'随后刷新第 2、3 行……',40,anchor='mm')
for i,y in enumerate([800,906]):
 for j in range(16):
  x=93+j*49; d.rounded_rectangle((x,y,x+41,y+68),6,fill=GREEN if y==800 else BLUE)
  t(d,(x+20,y+33),str(i*16+j),34,'white',anchor='mm')
t(d,(480,1035),'32 行 ÷ 每条 2 行 = 16 条',40,GREEN,anchor='mm')
t(d,(480,1110),'约 19.2 ms / 轮（历史规格推算）',36,anchor='mm')
save(im,'refresh')
data=[]
for p in sorted(OUT.iterdir()):
 with Image.open(p) as i:
  i.load(); e=dict(path='assets/images/'+p.name,width=i.width,height=i.height,identity='未修改的历史设备/复制品照片，详见来源' if p.suffix=='.jpg' else '原创教学原理示意，非硬件测量')
  if p.suffix=='.png':e['min_font_px']=34 if p.name=='refresh.png' else 36
  data.append(e)
(ROOT/'figure-metadata.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
