"""ITA2 teaching subset; rows are code elements 1 through 5, not a tape mounting guide."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,json,hashlib
P=Path(__file__).parent;A=P/'assets';A.mkdir(exist_ok=True)
W=850;BG='#f4f0e5';INK='#273a30';G='#267359';O='#b65d30';B='#346e9d';PAPER='#dfc58d';GRID='#cdd5cb';WHITE='#fffdf6';LG='#dce8df';LB='#d9e8f3'
def f(s=36):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2)
def t(d,p,s,z=36,col=INK,anchor=None):d.text(p,str(s),font=f(z),fill=col,anchor=anchor)
def c(h,title):
 i=Image.new('RGB',(W,h),BG);d=ImageDraw.Draw(i);t(d,(35,25),title,44,G);return i,d
def l(d,pts,col=INK,w=5):d.line(pts,fill=col,width=w)
def a(d,p,q,col=G):
 l(d,[p,q],col,5);ang=math.atan2(q[1]-p[1],q[0]-p[0]);d.polygon([q,(q[0]-18*math.cos(ang-.4),q[1]-18*math.sin(ang-.4)),(q[0]-18*math.cos(ang+.4),q[1]-18*math.sin(ang+.4))],fill=col)
meta=[]
def save(i,n,role):
 i.save(A/n,optimize=True);meta.append(dict(path='assets/'+n,width=i.width,height=i.height,min_font_px=36,role=role))
letters={'A':3,'R':10,'O':24,'M':28,'Q':23,'W':19}
figures={'-':3,'4':10,'9':24,'.':28,'1':23,'2':19}
LTRS=31;FIGS=27
def enc(s):
 out=[LTRS];state='L'
 for char in s:
  target='L' if char in letters else 'F'
  if target!=state:out.append(LTRS if target=='L' else FIGS);state=target
  out.append((letters if state=='L' else figures)[char])
 return out
def dec(codes):
 state='L';out=''
 for x in codes:
  if x in (LTRS,FIGS):state='L' if x==LTRS else 'F'
  else:out+=next(k for k,v in (letters if state=='L' else figures).items() if v==x)
 return out
def bits(x):return [(x>>i)&1 for i in range(5)]
msg='ROOM12A';codes=enc(msg);assert dec(codes)==msg
bad=codes[:8]+codes[9:];assert dec(bad)=='ROOM12-'
lostfig=codes[:5]+codes[6:];assert dec(lostfig)=='ROOMQWA'
# tape diagram separate physical layout explanatory only: logical tracks 1-5, feed between 2 and 3.
def strip(d,codes,x,y,step=100,r=14,row=46,labels=False):
 # centers relative, fixed feed gap
 ys=[y+38,y+38+row,y+38+3*row,y+38+4*row,y+38+5*row];fy=y+38+2*row
 d.rounded_rectangle((x,y,x+len(codes)*step,y+76+5*row),radius=10,fill=PAPER,outline='#b69b62',width=3)
 for j,code in enumerate(codes):
  cx=x+(j+.5)*step
  for yy,b in zip(ys,bits(code)):
   d.ellipse((cx-r,yy-r,cx+r,yy+r),fill=INK if b else PAPER,outline='#b69962',width=2)
  d.ellipse((cx-6,fy-6,cx+6,fy+6),fill=INK)
 if labels:
  for k,yy in enumerate(ys,1):t(d,(x-14,yy),k,36,INK,'rm')
  t(d,(x-14,fy),'导',36,INK,'rm')
 return ys,fy
# 01 structural
i,d=c(560,'一列有五个数据孔位')
ys,fy=strip(d,[23,3,27],210,108,130,17,55,True)
a(d,(685,fy),(535,fy),O);t(d,(685,fy-48),'导孔',36,O,'mt')
t(d,(425,488),'深色圆点 = 有孔；浅圆点 = 无孔',36,INK,'mt')
save(i,'01-hole-structure.png','单列五个数据孔位与单独的导孔，逻辑行编号示意')
# 02 combinations (choice tree in two first levels plus count)
i,d=c(585,'每多一个孔位，组合数翻一倍')
t(d,(425,111),'1 个孔位：2 种',40,INK,'mt')
for j,v in enumerate((0,1)):
 x=290+j*270;d.ellipse((x-24,185,x+24,233),fill=INK if v else PAPER,outline=INK,width=4)
 t(d,(x,245),v,36,INK,'mt')
for j in range(4):
 x=130+j*195; parent=290+(j//2)*270;a(d,(parent,285),(x,350),G)
 t(d,(x,366),f'{j:02b}',44,INK,'mt')
t(d,(425,440),'2 个：4 种  →  5 个：32 种',40,G,'mt')
t(d,(425,515),'五个位的总组合为 2×2×2×2×2 = 32',36,INK,'mt') # replace misleading wording below
save(i,'02-combinations.png','孔位二元选择与指数增长的组合数')
# 03 actual same Q/1 bits; one strip and branches to letters figures
i,d=c(625,'同样的孔，能够表示 Q 或 1')
strip(d,[23],350,105,150,16,45,True)
a(d,(400,430),(240,480),G);a(d,(450,430),(610,480),O)
t(d,(235,490),'字母档：Q',42,G,'mt');t(d,(610,490),'数字档：1',42,O,'mt')
t(d,(425,572),'码元1→5：'+''.join(map(str,bits(23))),36,INK,'mt')
save(i,'03-same-code.png','真实ITA2子集Q与1共用数据组合')
# 04 switch state diagram
i,d=c(530,'接收端记住当前解释方式')
for x,lab,col in ((180,'字母档',G),(670,'数字档',O)):
 d.rounded_rectangle((x-120,210,x+120,330),radius=25,fill=WHITE,outline=col,width=6);t(d,(x,270),lab,44,col,'mm')
a(d,(300,233),(550,233),O);t(d,(425,175),'FIGS',40,O,'mt')
a(d,(550,307),(300,307),G);t(d,(425,345),'LTRS',40,G,'mt')
t(d,(425,450),'切换状态，不打印普通字符',36,INK,'mt')
save(i,'04-state.png','两个档位及FIGS/LTRS状态转换')
# 05 code tape full 10 columns split into two strips each 5; clearly sequence
i,d=c(1130,'把 ROOM12A 打成十列')
labels=['LTRS','R','O','O','M','FIGS','1','2','LTRS','A']
for rownum in range(2):
 y=190+rownum*465;part=codes[rownum*5:rownum*5+5]
 strip(d,part,50,y,150,14,42)
 for j,name in enumerate(labels[rownum*5:rownum*5+5]):
  x=50+(j+.5)*150;t(d,(x,y-49),name,36,G if name in ('LTRS','FIGS') else INK,'mt')
  t(d,(x,y+306),str(rownum*5+j+1),36,INK,'mt')
t(d,(425,1090),'顺序：第一条从左到右，再读第二条',36,INK,'ms')
save(i,'05-room-tape.png','实际编码十组码元，逻辑孔位与读序')
# 06 actual state run length visible rows
i,d=c(650,'基础模型只留下普通字符')
for j,(ctrl,chars,out,col) in enumerate((('LTRS','R O O M','ROOM',G),('FIGS','Q W 的码','12',O),('LTRS','A 的码','A',G))):
 y=120+j*150;d.rounded_rectangle((45,y,805,y+120),radius=16,fill=WHITE)
 t(d,(65,y+20),ctrl,40,col);a(d,(230,y+60),(315,y+60),col);t(d,(340,y+39),chars,40);a(d,(560,y+60),(625,y+60),col);t(d,(705,y+62),out,40,col,'mm')
t(d,(425,602),'合并打印：'+dec(codes),40,G,'ms')
save(i,'06-receiver.png','接收端逐段状态、数据解释、输出文本')
# 07 missing shift exact corruption
i,d=c(625,'少掉一次换档，影响后续解释')
for j,(tag,seq,out,col) in enumerate((('完整','… 1  2   LTRS   A',dec(codes),G),('丢失','… 1  2     ×      A',dec(bad),O))):
 y=130+j*218; t(d,(50,y),tag,40,col);t(d,(180,y+4),seq,40)
 a(d,(425,y+75),(425,y+135),col);t(d,(425,y+142),out,52,col,'mt')
t(d,(425,590),'A 的孔型没变，接收端还停在数字档',36,INK,'ms')
save(i,'07-missing-shift.png','删去最后一个LTRS码的实际解码反例')
# 08 groups vs alternating overhead actual encode counts
s1='AAA111';s2='A1A1A1';p1=enc(s1);p2=enc(s2)
i,d=c(700,'内容一样多，切换次数不同')
for j,(s,p) in enumerate(((s1,p1),(s2,p2))):
 y=135+j*220;t(d,(40,y-10),s,44,INK)
 for k,z in enumerate(p):
  x=40+k*63;d.rounded_rectangle((x,y+65,x+51,y+130),radius=7,fill=O if z in (LTRS,FIGS) else G)
 t(d,(40,y+143),f'{len(s)} 字符，{len(p)-len(s)} 控制码，共 {len(p)} 列',38,INK)
t(d,(425,662),'绿色：字符    橙色：换档控制码',36,INK,'ms')
save(i,'08-overhead.png','两种顺序的实际换档开销对比，包含初始化')
# 09 data elements vs framing not scale
i,d=c(460,'电线上的数据还要有字符边界')
labs=['起始','1','1','1','0','1','停止'];cols=[O,G,G,G,G,G,O]
for j,(lab,col) in enumerate(zip(labs,cols)):
 x=35+j*111;d.rounded_rectangle((x,170,x+103,300),radius=10,fill=WHITE,outline=col,width=5);t(d,(x+51,235),lab,36,col,'mm')
a(d,(45,340),(805,340),INK);t(d,(425,390),'时间方向 →（不按实际持续时间绘制）',36,INK,'mt')
save(i,'09-serial-frame.png','串行开始/数据/停止边界概念，Q的五个数据单位顺序正确')
# 10 capacity vs wider tape
i,d=c(545,'五位与八位，可能组合相差八倍')
for j,(n,col) in enumerate(((5,G),(8,B))):
 y=143+j*155;t(d,(45,y),f'{n} 位',40,col)
 for k in range(n):
  x=205+k*52;d.rectangle((x,y-4,x+40,y+42),fill=col)
 t(d,(805,y+22),str(2**n),44,col,'rm')
t(d,(425,470),'每位两种状态；数字是理论组合数',36,INK,'mt')
save(i,'10-five-eight.png','5/8数据位的理论组合容量比较，不等于可印字符数')
for p in sorted((P/'originals/photos').glob('*.jpg')):
 im=Image.open(p);im.verify();meta.append(dict(path=p.relative_to(P).as_posix(),width=im.width,height=im.height,min_font_px=None,role='真实设备/历史原图或扫描，原文件未改',sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
result=dict(letters=letters,figures=figures,ltrs=LTRS,figs=FIGS,room_code=codes,room_code_elements=[bits(x) for x in codes],original=dec(codes),missing_ltrs=dec(bad),missing_figs=dec(lostfig),grouped=dict(text=s1,codes=p1),alternating=dict(text=s2,codes=p2))
(P/'experiment.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result)
