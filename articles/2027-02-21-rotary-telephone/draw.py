from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json,itertools
p=Path(__file__).parent;meta=[];bg='#f8f4e9';ink='#263e50';blue='#337e94';orange='#e59b56';green='#2d8a72';gray='#bccbd2'
def begin(t,h=650):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),bg);d=ImageDraw.Draw(im);tx(450,32,t,42,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),fill=c,font=f,anchor=anchor)
def ln(a,b,c=ink,w=4):d.line([a,b],fill=c,width=w)
def rect(x,y,w,h,c):d.rounded_rectangle((x,y,x+w,y+h),radius=6,fill=c)
def disc(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def save(i,role):
 f=f'assets/{i:02}.png';im.save(p/f);meta.append(dict(path=f,width=900,height=H,min_font_px=34,role=role))
def pulses(d):return 10 if d==0 else d
def encode(ds,gap=600):
 seq=[]
 for i,d in enumerate(ds):
  for _ in range(pulses(d)):seq.extend([(0,60),(1,40)])
  if i!=len(ds)-1:seq[-1]=(1,40+gap)
 return seq
def merge(seq):
 out=[]
 for val,t in seq:
  if out and out[-1][0]==val:out[-1]=(val,out[-1][1]+t)
  else:out.append((val,t))
 return out
def decode(seq):
 ds=[];n=0
 for val,t in merge(seq):
  if not val:n+=1
  elif t>300 and n:ds.append(0 if n==10 else n);n=0
 if n:ds.append(0 if n==10 else n)
 return ds
all_ok=all(decode(encode(ds))==list(ds) for ds in itertools.product(range(10),repeat=3))
assert all_ok
ds=(2,0,7);seq=encode(ds);total=sum(t for _,t in seq)
begin('回程驱动的脉冲次数由数字决定')
for i,n in enumerate([1,3,7,10]):
 y=142+i*105
 tx(100,y+25,f'{n if n<10 else 0}')
 for j in range(10):
  rect(180+60*j,y,49,49,orange if j<n else gray)
 tx(830,y+25,f'{n}次',34)
tx(450,607,'这里只画机械行程的相对级数，不是角度实测',34);save(1,'拨1、3、7、0的相对回程差异')
begin('闭合时有电流，断开时没有',690)
for i,closed in enumerate([True,False]):
 y=190+i*250;x=190
 ln((x,y-55),(x+520,y-55),ink,4);ln((x,y-55),(x,y+60),ink,4);ln((x+520,y-55),(x+520,y+60),ink,4)
 ln((x,y+60),(x+200,y+60),ink,4);ln((x+320,y+60),(x+520,y+60),ink,4);disc(x+200,y+60,8,blue);disc(x+320,y+60,8,blue)
 ln((x+200,y+60),(x+320,y+60 if closed else y-2),orange,6)
 rect(x+40,y-82,130,52,blue);tx(x+105,y-56,'电源',34,'white');rect(x+360,y-82,125,52,green);tx(x+422,y-56,'检测',34,'white')
 tx(450,y+113,'闭合：电流存在' if closed else '断开：回路被切断',36)
tx(450,662,'纯概念回路，不是电话机实际接线图',34);save(2,'闭合/断开电流状态概念')
def stepwave(seq,x,y,scale,amp=95):
 pos=x;last=1
 for v,t in seq:
  if last!=v:ln((pos,y-amp*last),(pos,y-amp*v),blue,5)
  ln((pos,y-amp*v),(pos+scale*t,y-amp*v),blue,5);pos+=scale*t;last=v
 return pos
begin('回程中产生断开与闭合的周期')
stepwave(encode([3]),122,405,2.15,95)
tx(60,310,'通',34);tx(60,405,'断',34)
for i in range(4):tx(122+215*i,475,f'{i*100}',34)
tx(450,526,'时间（毫秒）',34)
tx(450,600,'数字3：三次断开；每次断60 ms、通40 ms',34);save(3,'数字3的300ms理想波形')
begin('一整个周期是100毫秒')
stepwave([(0,60),(1,40)],142,400,6,150)
for t in [0,60,100]:
 xx=142+6*t;ln((xx,410),(xx,435),gray);tx(xx,475,str(t),34)
tx(78,250,'通');tx(78,400,'断');tx(322,343,'60 ms',38);tx(622,190,'40 ms',38)
tx(450,580,'一秒能容纳10个这样的周期',34);save(4,'单脉冲断开闭合时序及占空')
begin('0不能没有任何脉冲')
for i,n in enumerate([1,9,10]):
 y=150+i*143;tx(100,y+25,str(n%10),40)
 for j in range(n):rect(177+j*62,y,45,51,orange)
 tx(830,y+25,f'{n}',36)
tx(450,610,'用10次断开代表0；没有脉冲不表示数字',34);save(5,'1/9/0的脉冲数明确差异')
begin('三个数字，必须分成三组',690)
x=93;y=480;scale=0.235
stepwave(seq,x,y,scale,95)
tx(52,385,'通');tx(52,480,'断')
for t in [0,800,2400,3100]:
 xx=x+t*scale
 if xx<899:tx(min(xx,857),536,str(t),34)
for t,n in [(100,'2'),(1300,'0'),(2750,'7')]:tx(x+t*scale,287,n,42)
# pulse groups visually bracket
for a,b in [(0,200),(800,1800),(2400,3100)]:
 ln((x+a*scale,327),(x+b*scale,327),orange,6)
tx(450,630,'示例：组间额外保持600 ms闭合；横轴为毫秒',34);save(6,'207三组连续数字实际模拟时序')
begin('只有脉冲总数，不知道数字如何分组')
for y,ns,label in [(190,[3,4],'3,4'),(385,[7],'7')]:
 pos=170
 for i,n in enumerate(ns):
  for _ in range(n):rect(pos,y,49,75,orange);pos+=58
  if i<len(ns)-1:pos+=63
 tx(102,y+37,label,34)
tx(450,608,'两种情况都断开七次，区别在组间停顿',34);save(7,'3、4与单个7的分组歧义')
begin('0的名义脉冲时长是1的10倍')
for i,n in enumerate([1,5,10]):
 y=173+i*136;tx(102,y+25,str(n%10),38);rect(205,y,n*50,50,blue);tx(810,y+25,f'{n*100} ms',34)
tx(450,619,'仅计算脉冲周期，未计手拨、失动与组间停顿',34);save(8,'以10pps计算数字1/5/0的名义脉冲时间')
begin('计数结果可以变成机械位置',695)
for i in range(10):
 yy=159+i*43;disc(555,yy,13,orange if i==6 else gray);tx(622,yy,f'{(i+1)%10}',34)
ln((230,159),(230,546),ink,5)
for i in range(7):ln((230,159+i*43),(265,159+i*43),green,5)
ln((265,159+6*43),(555,159+6*43),orange,9)
tx(210,113,'7次步进',36);tx(598,112,'十个位置',36)
tx(450,655,'一维教学模型；脉冲数变成相应接点位置',34);save(9,'脉冲计数转为机械选位一维示意')
begin('两级选择：先选一行，再选一列',740)
for i in range(10):
 for j in range(10):
  xx=260+j*42;yy=140+i*42;disc(xx,yy,11,orange if i==1 and j==6 else gray)
for i in range(10):tx(209,140+i*42,f'{(i+1)%10}',34)
for j in range(10):tx(260+j*42,103,f'{(j+1)%10}',34)
ln((242,182),(255,182),orange,7);ln((512,122),(512,138),orange,7);tx(95,182,'先选行',34,orange);tx(745,103,'后选列',34,orange)
tx(450,620,'模型数字27：第二行、第七列',36)
tx(450,689,'示意二维地址选择，不是实际交换局布线',34);save(10,'两运动选择器二维地址模型')
begin('207的脉冲时间账本',690)
for i,(n,label) in enumerate([(200,'2'),(600,'间隔'),(1000,'0'),(600,'间隔'),(700,'7')]):
 y=130+i*88;tx(120,y+20,label,34);rect(262,y,0.45*n,42,blue if label!='间隔' else gray);tx(810,y+20,f'{n} ms',34)
tx(450,626,f'脉冲19个，两个额外停顿，总长{total/1000:.1f}秒',34);save(11,'207时间组成实际计算')
for fn,role in [('phone.jpg','转盘电话整机'),('mechanics.jpg','转盘实际机械和触点'),('selector.jpg','斯特罗格升降旋转选择器'),('rack.jpg','1989年Lords交换局真实选择器机架')]:
 q=p/'originals/photos'/fn;im=Image.open(q);meta.append(dict(path=str(q.relative_to(p)),width=im.width,height=im.height,role=role))
(p/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(p/'calculation.json').write_text(json.dumps(dict(pulses_per_second=10,break_ms=60,make_ms=40,model_extra_gap_ms=600,example_digits=list(ds),example_sequence=seq,total_ms=total,pulse_count=sum(pulses(x) for x in ds),all_three_digit_sequences_tested=1000,all_roundtrip_ok=all_ok),indent=2)+'\n')
