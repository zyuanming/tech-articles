from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np,json,math
R=Path(__file__).resolve().parent;OUT=R/'assets/images'
J=json.loads((R/'measurements.json').read_text())
BG='#f6f2e9';INK='#162f44';LINE=(35,35,35);WHITE=(255,255,255);FILL=(237,152,50);TEAL='#19836c';BLUE='#316f9a';MUTED='#d8e2e4';LIGHT='#ffffff'
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def t(d,p,s,sz=36,c=INK,anchor=None):d.text(p,str(s),font=ImageFont.truetype(F,sz),fill=c,anchor=anchor)
def new(h,title):
 im=Image.new('RGB',(960,h),BG);d=ImageDraw.Draw(im);t(d,(42,32),title,46);return im,d
def rgb(which,case=None,dist=None):
 a=np.array(J['images'][which]);b=np.repeat(a[...,None],3,axis=2).astype(np.uint8)
 if case:
  ds=np.array(J['cases'][case]['distances']);m=ds>=0
  if dist is not None:m&=ds<=dist
  b[m]=FILL
 return b
def paste(im,a,x,y,s):
 img=Image.fromarray(a).resize((a.shape[1]*s,a.shape[0]*s),Image.Resampling.NEAREST);im.paste(img,(x,y));return img.size
def box(d,b,c=LIGHT):d.rounded_rectangle(b,18,fill=c,outline=INK,width=2)
def save(im,n):im.save(OUT/(n+'.png'),optimize=True)
def foot(d,label,y=620):t(d,(480,y),label,36,anchor='mm')
def compare(title,cases,labels,fn):
 im,d=new(730,title)
 for i,(case,lab) in enumerate(zip(cases,labels)):
  x=55+i*480;y=205;t(d,(x+186,148),lab,40,anchor='mm');a=rgb(J['cases'][case]['image'],case);w,h=paste(im,a,x,y,12)
  d.rectangle((x-2,y-2,x+w+1,y+h+1),outline=INK,width=2)
  t(d,(x+186,624),f'{J["cases"][case]["count"]} 格',44,TEAL if i==0 else BLUE,anchor='mm')
 foot(d,'橙色 = 实际访问并填充的像素',690);save(im,fn)
compare('同一菱形，填色结果不同',['diamond4','diamond8'],['四连通','八连通'],'results')
im,d=new(630,'怎样定义一个像素的邻居？')
for i,n in enumerate([4,8]):
 x=75+i*480;y=180;t(d,(x+150,133),f'{n} 邻域',44,anchor='mm')
 for row in range(3):
  for col in range(3):
   center=(row,col)==(1,1);ok=(abs(row-1)+abs(col-1)==1 if n==4 else not center)
   xx=x+102*col;yy=y+102*row
   d.rectangle((xx,yy,xx+99,yy+99),fill=INK if center else TEAL if ok else MUTED,outline=LIGHT,width=3)
   if center:t(d,(xx+50,yy+50),'起',40,LIGHT,anchor='mm')
foot(d,'绿色目标格 · 允许一步走到',575);save(im,'neighbors')
im,d=new(840,'斜边的一个真实 2×2 像素块')
a=rgb('diamond')[10:12,9:11];x0=310;y0=150;past=paste(im,a,x0,y0,170)
for i in range(3):
 d.line((x0+i*170,y0,x0+i*170,y0+340),fill=INK,width=4)
 d.line((x0,y0+i*170,x0+340,y0+i*170),fill=INK,width=4)
t(d,(395,235),'外',50,anchor='mm');t(d,(565,405),'内',50,anchor='mm')
d.line((540,380,420,260),fill='#e58926',width=10)
d.polygon([(420,260),(420,291),(451,260)],fill='#e58926')
t(d,(480,548),'斜箭头：八连通的一步',43,anchor='mm')
t(d,(480,620),'四连通不能用这条路径',40,BLUE,anchor='mm')
t(d,(480,700),'横 9–10 · 纵 10–11',37,anchor='mm')
t(d,(480,770),'深色：不可访问的边界',37,anchor='mm');save(im,'corner')
im,d=new(1130,'从中心出发，已访问区逐层扩张')
for i,step in enumerate([0,3,6,9]):
 x=64+(i%2)*448;y=210+(i//2)*425;ds=np.array(J['cases']['diamond4']['distances'])
 t(d,(x+155,y-45),f'{step} 步以内：{int(((ds>=0)&(ds<=step)).sum())} 格',38,anchor='mm')
 paste(im,rgb('diamond','diamond4',step),x,y,10);d.rectangle((x-2,y-2,x+311,y+311),outline=INK,width=2)
foot(d,'同一份实际 BFS 最短访问距离',1080);save(im,'waves')
im,d=new(900,'每个像素都算进 961 格')
a=np.array(J['images']['diamond']);inside=np.array(J['cases']['diamond4']['distances'])>=0;wall=a<255;outside=~(inside|wall)
b=np.zeros((*a.shape,3),np.uint8);b[inside]=FILL;b[wall]=LINE;b[outside]=[175,211,224]
paste(im,b,232,135,16);d.rectangle((230,133,730,633),outline=INK,width=2)
for i,(mask,name,col) in enumerate([(inside,'内部','#ed9832'),(wall,'边界','#232323'),(outside,'外部','#afd3e0')]):
 x=67+i*300;d.rectangle((x,686,x+36,722),fill=col,outline=INK,width=2);t(d,(x+48,704),f'{name}{int(mask.sum())}',40,anchor='lm')
t(d,(480,817),'181 + 40 + 740 = 961',44,anchor='mm');save(im,'account')
compare('加一层边界，阻挡对角通行',['diamond8','thick8'],['单层 · 八连通','双层 · 八连通'],'thick')
im,d=new(1110,'只少一个像素，四连通也漏色')
for i,(case,lab) in enumerate([('diamond4','无缺口'),('gap4','顶端缺一格')]):
 x=55+i*480;y=205;t(d,(x+186,148),lab,40,anchor='mm')
 a=rgb(J['cases'][case]['image'],case);w,h=paste(im,a,x,y,12)
 d.rectangle((x-2,y-2,x+w+1,y+h+1),outline=INK,width=2)
 t(d,(x+186,624),f'{J["cases"][case]["count"]} 格',44,TEAL if i==0 else BLUE,anchor='mm')
 # crop actual row 5..7 and columns 13..17; the missing pixel is on top row center
 x0=x+61;y0=810;crop=a[5:8,13:18];paste(im,crop,x0,y0,50)
 for k in range(6):d.line((x0+k*50,y0,x0+k*50,y0+150),fill=INK,width=1)
 for k in range(4):d.line((x0,y0+k*50,x0+250,y0+k*50),fill=INK,width=1)
 d.rectangle((x0-1,y0-1,x0+250,y0+150),outline=INK,width=2)
 if i==1:
  xx=x0+125;d.line((xx,y0-50,xx,y0-7),fill=BLUE,width=6)
  d.polygon([(xx,y0-3),(xx-13,y0-22),(xx+13,y0-22)],fill=BLUE)
  t(d,(xx+32,y0-42),'缺口',37,BLUE,anchor='lm')
t(d,(480,702),'顶端原位置的局部放大',39,anchor='mm')
foot(d,'橙色 = 实际访问并填充的像素',1060);save(im,'gap')
im,d=new(1200,'容差决定允许走过哪些格子')
a=np.array(J['images']['gray'])[0];x0=70;step=75
t(d,(51,126),'初始灰度值（种子 235）',40)
for j,v in enumerate(a):
 x=x0+j*step;d.rectangle((x,205,x+64,287),fill=(int(v),)*3,outline=INK,width=2);t(d,(x+32,330),int(v),36,anchor='mm')
for i,tol in enumerate([0,20,65]):
 y=435+i*230;case=J['cases'][f'gray{tol}'];m=np.array(case['distances'])[0]>=0
 t(d,(55,y),f'容差 {tol}：{case["count"]} 格',42)
 for j,v in enumerate(a):
  x=x0+j*step;d.rectangle((x,y+75,x+64,y+157),fill=TEAL if m[j] else (int(v),)*3,outline=INK,width=2)
  if m[j]:t(d,(x+32,y+116),'✓',36,LIGHT,anchor='mm')
foot(d,'绿色：从种子连续可达且符合容差',1155);save(im,'tolerance')
meta=[]
for p in sorted(OUT.glob('*.png')):
 with Image.open(p) as im:im.load();meta.append(dict(path='assets/images/'+p.name,width=im.width,height=im.height,min_font_px=36,identity='原创教学示意/实际计算像素结果，不是编辑器实拍'))
(R/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
