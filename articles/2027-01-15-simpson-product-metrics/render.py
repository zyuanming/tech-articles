from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,math
R=Path(__file__).resolve().parent;OUT=R/'assets/images';J=json.loads((R/'measurements.json').read_text())
BG='#f6f3ea';INK='#183546';A='#326e9e';B='#b95e27';NEW='#82a9c3';OLD='#347d6d';PALE='#e0e7e5';WHITE='#ffffff'
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def t(d,p,s,sz=36,c=INK,anchor=None):d.text(p,str(s),font=ImageFont.truetype(F,sz),fill=c,anchor=anchor)
def new(h,title):
 im=Image.new('RGB',(960,h),BG);d=ImageDraw.Draw(im);t(d,(45,30),title,46);return im,d
def box(d,b,c=WHITE):d.rounded_rectangle(b,18,fill=c,outline='#c5d2d0',width=3)
def save(im,n):im.save(OUT/(n+'.png'),optimize=True)
def bar(d,y,v,col,x=145,w=615):
 d.rounded_rectangle((x,y,x+w,y+43),8,fill=PALE)
 if v>0:d.rounded_rectangle((x,y,x+w*v,y+43),7,fill=col)
 t(d,(x+w+21,y+21),f'{v*100:.2f}%',36,anchor='lm')
im,d=new(1050,'分组 B 更高，汇总 A 更高')
for i,lab in enumerate(['新用户','老用户','汇总']):
 y=140+i*270;t(d,(55,y),lab,43)
 for j,v in enumerate(['A','B']):
  val=J['overall'][v] if lab=='汇总' else J['rates'][v][lab]
  yy=y+67+j*84;t(d,(69,yy+21),v,42,A if j==0 else B,anchor='lm');bar(d,yy,val,A if j==0 else B)
t(d,(480,1003),'全图同一尺度：0%–100% · 人工数据',36,anchor='mm');save(im,'reversal')
im,d=new(850,'先看每组的分子和分母')
for x,l in [(180,'用户类型'),(480,'A 版本'),(790,'B 版本')]:t(d,(x,150),l,40,anchor='mm')
for i,g in enumerate(['新用户','老用户','总计']):
 y=225+i*168;box(d,(55,y,905,y+136),'#fff5e6' if g=='总计' else WHITE)
 t(d,(180,y+68),g,40,anchor='mm')
 for j,v in enumerate(['A','B']):
  n,k=J['totals'][v] if g=='总计' else J['counts'][v][g];p=n/k*100;x=[480,790][j]
  t(d,(x,y+44),f'{n} / {k}',42,A if j==0 else B,anchor='mm')
  t(d,(x,y+98),f'{p:.2f}%',38,anchor='mm')
t(d,(480,800),'完成目标人数 / 曝光人数',38,anchor='mm');save(im,'counts')
im,d=new(770,'1100 人，构成完全不同')
for i,v in enumerate(['A','B']):
 y=180+i*205;t(d,(65,y+42),v,48,A if i==0 else B,anchor='lm')
 n=J['counts'][v]['新用户'][1]//100
 for k in range(11):
  x=147+k*69;d.rounded_rectangle((x,y,x+60,y+86),9,fill=NEW if k<n else OLD)
 t(d,(147,y+117),f'新用户 {n*100} 人 / 老用户 {(11-n)*100} 人',39)
for x,c,l in [(65,NEW,'新用户'),(510,OLD,'老用户')]:
 d.rectangle((x,620,x+37,657),fill=c);t(d,(x+53,639),l,38,anchor='lm')
t(d,(480,728),'每块 = 100 人',36,anchor='mm');save(im,'mix')
im,d=new(960,'A 的整体转化率拆成两项')
for i,g in enumerate(['新用户','老用户']):
 y=160+i*285;n,k=J['counts']['A'][g];p=J['rates']['A'][g];w=J['weights']['A'][g]
 box(d,(55,y,905,y+242));t(d,(85,y+20),g,44,A if i==0 else OLD)
 t(d,(85,y+93),f'占比 {k}/1100 × 组内转化率 {p*100:.0f}%',40)
 t(d,(85,y+164),f'≈ {w*p*100:.2f} 个百分点',42,anchor=None)
t(d,(480,825),'两项相加 ≈ 46.27%',46,anchor='mm');t(d,(480,897),'使用未舍入值计算',36,anchor='mm');save(im,'weighted')
im,d=new(900,'整体转化率由两组共同贡献')
for i,v in enumerate(['A','B']):
 y=190+i*250;x=62;w=830
 parts=[J['weights'][v][g]*J['rates'][v][g] for g in ['新用户','老用户']]
 t(d,(x,y-62),f'{v} 版本  {sum(parts)*100:.2f}%',42,A if i==0 else B)
 d.rectangle((x,y,x+w,y+66),fill=PALE); xx=x
 for val,col in zip(parts,[NEW,OLD]):
  d.rectangle((xx,y,xx+val*w,y+66),fill=col);xx+=val*w
 t(d,(x,y+107),f'新：{parts[0]*100:.2f} 个百分点',37,INK);t(d,(x+420,y+107),f'老：{parts[1]*100:.2f} 个百分点',37,INK)
for x,l in [(65,'0%'),(480,'50%'),(895,'100%')]:t(d,(x,718),l,37,anchor='mm')
d.line((65,685,895,685),fill=INK,width=4)
for x,c,l in [(65,NEW,'新用户贡献'),(475,OLD,'老用户贡献')]:
 d.rectangle((x,800,x+35,835),fill=c);t(d,(x+50,817),l,37,anchor='lm')
save(im,'contributions')
im,d=new(840,'把两版放到同一目标人群')
t(d,(480,139),'50% 新用户 + 50% 老用户',44,anchor='mm')
d.rectangle((80,210,480,270),fill=NEW);d.rectangle((480,210,880,270),fill=OLD)
for i,v in enumerate(['A','B']):
 y=345+i*195;box(d,(55,y,905,y+171));t(d,(83,y+20),v,43,A if i==0 else B)
 r=J['rates'][v];std=J['standardized'][v]
 t(d,(160,y+25),f'0.5×{r["新用户"]*100:.0f}% + 0.5×{r["老用户"]*100:.0f}%',42)
 t(d,(160,y+90),f'= {std*100:.1f}%',44,A if i==0 else B)
t(d,(480,797),'保持原组内比例 · 非新实验',38,anchor='mm');save(im,'standardization')
im,d=new(900,'共同构成下，B 始终在 A 上面')
l,top,w,h=95,190,790,510;bottom=top+h
t(d,(55,117),'── A',38,A);t(d,(335,117),'── B',38,B);t(d,(600,117),'转化率 / %',38)
for y in range(0,61,10):
 yy=bottom-h*y/60;d.line((l,yy,l+w,yy),fill=PALE,width=3);t(d,(l-18,yy),y,36,anchor='rm')
for x in range(0,101,20):
 xx=l+w*x/100;t(d,(xx,bottom+48),x,36,anchor='mm')
d.line((l,top,l,bottom,l+w,bottom),fill=INK,width=4)
for v,col in [('A',A),('B',B)]:
 pts=[(l+w*z['old_share']/100,bottom-h*z[v]*100/60) for z in J['scan']]
 d.line(pts,fill=col,width=8)
 for p in [0,50,100]:
  x,y=pts[p];d.ellipse((x-6,y-6,x+6,y+6),fill=col)
t(d,(480,811),'共同目标老用户占比 / %',39,anchor='mm')
t(d,(480,866),'保持四个组内比例不变',36,anchor='mm');save(im,'target')
im,d=new(1080,'先问组别是在什么时候确定的')
def arrow(d,a,b,c=INK):
 d.line((a,b),fill=c,width=6);ang=math.atan2(b[1]-a[1],b[0]-a[0]);d.polygon([b,(b[0]-20*math.cos(ang-.5),b[1]-20*math.sin(ang-.5)),(b[0]-20*math.cos(ang+.5),b[1]-20*math.sin(ang+.5))],fill=c)
for i in range(2):
 y=140+i*440;box(d,(45,y,915,y+385))
 if i==0:
  t(d,(73,y+22),'曝光前的用户类型',41)
  nodes=[((315,y+96,645,y+170),'新/老用户'),((80,y+250,410,y+324),'分配版本'),((550,y+250,880,y+324),'完成目标')]
  arrow(d,(405,y+172),(245,y+247),OLD);arrow(d,(555,y+172),(715,y+247),OLD);arrow(d,(412,y+287),(548,y+287),A)
 else:
  t(d,(73,y+22),'曝光后才产生的行为',41)
  nodes=[((70,y+120,350,y+200),'分配版本'),((570,y+120,885,y+200),'打开新功能'),((570,y+265,885,y+345),'完成目标')]
  arrow(d,(353,y+160),(567,y+160),A);arrow(d,(710,y+202),(710,y+262),A);arrow(d,(270,y+205),(567,y+303),A)
 for rect,label in nodes:
  box(d,rect,'#e0eae6');t(d,((rect[0]+rect[2])/2,(rect[1]+rect[3])/2),label,36,anchor='mm')
t(d,(480,1030),'箭头是假想影响，不是数据证明',37,anchor='mm');save(im,'causal')
meta=[]
for p in sorted(OUT.glob('*.png')):
 with Image.open(p) as im:im.load();meta.append(dict(path='assets/images/'+p.name,width=im.width,height=im.height,min_font_px=36,identity='原创实际人工案例计算数据图' if p.stem!='causal' else '假设因果关系教学图，非实际推断'))
(R/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
