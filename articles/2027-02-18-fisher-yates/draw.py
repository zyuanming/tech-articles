from itertools import product, permutations
from collections import Counter
from pathlib import Path
import random,math,json
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).parent
meta=[]
def begin(t,h=650):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),'#f9f5ea');d=ImageDraw.Draw(im);tx(450,32,t,43,anchor='mt')
ink='#20394d';teal='#337d8b';gold='#db9150';light='#d6e5e5';muted='#bdcbd0'
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2)
 b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),fill=c,font=f,anchor=anchor)
def line(a,b,c=ink,w=4):d.line([a,b],fill=c,width=w)
def rect(x,y,w,h,c):d.rounded_rectangle((x,y,x+w,y+h),radius=8,fill=c)
def cards(s,x,y,mini=False,locked=0):
 w=57 if mini else 88; h=68 if mini else 105;gap=8 if mini else 13
 for i,ch in enumerate(s):
  xx=x+i*(w+gap); rect(xx,y,w,h,teal if i>=len(s)-locked else ['#ebc68a','#d4e3ec','#b5d9c9','#dfbddb','#f3ceca','#c8d6a9'][ord(ch)-65]);tx(xx+w/2,y+h/2,ch,36 if mini else 48,'white' if i>=len(s)-locked else ink)
def save(n,role):
 f=f'assets/{n:02}.png';im.save(p/f);meta.append(dict(path=f,width=900,height=H,min_font_px=34,role=role))
def run(n,js,bad=True):
 a=list('ABCDEF'[:n]);states=[''.join(a)]
 for i,j in zip(range(n) if bad else range(n-1,0,-1),js):
  a[i],a[j]=a[j],a[i];states.append(''.join(a))
 return states
def enumerate_(n,bad):
 return Counter(run(n,j,bad)[-1] for j in (product(range(n),repeat=n) if bad else product(*(range(i+1) for i in range(n-1,0,-1)))))
bad={n:enumerate_(n,True) for n in range(3,7)};good={n:enumerate_(n,False) for n in range(3,7)}
rng=random.Random(20261230);N=120000
sim_bad=Counter(run(3,[rng.randrange(3) for _ in range(3)])[-1] for _ in range(N))
sim_good=Counter(run(3,[rng.randrange(3),rng.randrange(2)],False)[-1] for _ in range(N))
keys=sorted(bad[3])
def bars(title,counts,den,ref=None,role='',n=1):
 begin(title,690);mx=max(counts.values());scale=390/(24000 if ref else mx)
 for i,k in enumerate(keys):
  x=99+i*137;v=counts[k];h=v*scale
  rect(x,560-h,91,h,teal if ref is None or v<=ref else gold);tx(x+45,604,k,34)
 if ref:
  y=560-ref*scale;line((52,y),(860,y),'#603f81',4);tx(450,104,'紫线：均匀期望20000次',34,'#603f81')
 for i,k in enumerate(keys):
  x=99+i*137;v=counts[k];h=v*scale
  if ref:rect(x-14,560-h-51,119,43,'#f9f5ea')
  tx(x+45,560-h-27,f'{v}',34)
 tx(450,659,f'合计 {den} 条等概率路径' if den<1000 else f'合计 {den} 次实际抽样',34);save(n,role)
bars('每次随机交换，不代表结果均匀',bad[3],27,None,'逐条穷举27条路径得到6种排列的频数',1)
begin('一种看上去很自然的洗牌',740)
js=(2,0,1);states=run(3,js)
for k,s in enumerate(states):
 y=112+k*145;tx(135,y+43,'开始' if k==0 else f'{k} ↔ {js[k-1]+1}',36);cards(s,310,y)
 
tx(450,708,'位置编号从1开始，允许与自己交换',34);save(2,'三次交换真实示例')
begin('第一轮的3个分支')
for i in range(3):
 y=125+i*145;tx(125,y+50,f'j＝{i+1}');cards(run(3,[i])[1],310,y)
tx(450,600,'每个分支概率都是1/3',34);save(3,'第一步交换三种实际状态')
begin('27条随机路径：每格一个终点',790)
for i in range(3):
 for j in range(3):
  y=125+(i*3+j)*66
  tx(125,y+23,f'{i+1} / {j+1}',34)
  for k in range(3):
   x=258+k*190;ss=run(3,[i,j,k])[-1];rect(x,y,160,46,gold if ss=='ACB' else light);tx(x+80,y+23,ss,34)
for k in range(3):tx(338+k*190,101,f'j={k+1}',34)
tx(450,758,'左列：前两次j；其余三列：第三次j的结果',34);save(4,'27路径矩阵显示所有终点')
begin('ACB怎样从ABC产生？',790)
paths=[j for j in product(range(3),repeat=3) if run(3,j)[-1]=='ACB']
for i,j in enumerate(paths):
 y=145+i*110;tx(175,y,','.join(str(v+1) for v in j),34);tx(520,y,' → '.join(run(3,j)),34)
tx(450,751,'5条等概率路径，全都到达ACB',34);save(5,'同一个排列的五条随机决策序列')
begin('四张牌：24个终点，频数仍不相同',730)
hist=Counter(bad[4].values())
for i,count in enumerate(range(8,16)):
 num=hist[count];x=73+i*104
 if num:rect(x,555-num*50,75,num*50,gold if count>=14 else teal)
 tx(x+37,555-num*50-25,num);tx(x+37,595,count)
tx(450,673,'横轴：路径数；柱高：拥有该路径数的排列数',34);save(6,'4张牌完整256条路径频数分布')
begin('正确的做法：每次固定最后一张',740)
js=[0,1,0];states=run(4,js,False)
for i,s in enumerate(states):
 y=112+i*140;tx(113,y+48,'开始' if not i else f'第{i}步');cards(s,252,y,locked=i)
tx(450,708,'蓝色已固定；以后不再交换这些位置',34);save(7,'4张牌Fisher-Yates一步步收缩')
begin('3张牌只需要3×2种选择',790)
tx(124,105,'第一步结果',34);tx(367,105,'第2次 j=1',34);tx(655,105,'第2次 j=2',34)
for j in range(3):
 y=j*195+155;s=run(3,[j],False)[1];cards(s,33,y,True,1)
 for k in range(2):
  ss=run(3,[j,k],False)[-1];cards(ss,273+k*288,y,True,2)
 line((35,y+112),(865,y+112),muted,2)
tx(450,751,'三行各两个终点，恰好六种不同排列',34);save(8,'两级分支穷举六种排列')
bars('正确算法每个排列恰有1条路径',good[3],6,None,'Fisher-Yates六种排列各出现一次',9)
begin('先选末尾，再选倒数第二位',630)
for i,n in enumerate([4,3,2,1]):
 x=135+i*210;tx(x,160,['末位','倒数第2','倒数第3','首位'][i],36)
 for j in range(n):rect(x-52,230+j*61,104,48,teal);tx(x,254+j*61,j+1,34,'white')
 tx(x,505,f'{n}种',38)
tx(450,590,'4×3×2×1＝24，刚好4!个排列',34);save(10,'固定末位构造唯一选择序列')
begin('逐一枚举，而不靠运气',690)
for i,n in enumerate(range(3,7)):
 y=123+i*125;tx(130,y+42,f'{n}张牌');tx(420,y+42,f'{math.factorial(n)} 个排列');tx(745,y+42,'每种1次',36,teal);line((50,y+91),(850,y+91),muted,2)
tx(450,655,'从3张到6张，所有正确路径都已枚举',34);save(11,'3到6张牌完整穷举验证')
bars('错误算法：12万次随机洗牌',sim_bad,N,N/6,'实际随机抽样错误算法六排列频数',12)
bars('正确算法：12万次随机洗牌',sim_good,N,N/6,'实际随机抽样正确算法六排列频数',13)
begin('随机整数本身也可能有偏',650)
for i in range(8):
 x=52+i*104;rect(x,180,91,105,'#ead2d2' if i>=6 else (gold if i%3<2 else light));tx(x+45,232,i,40);tx(x+45,344,i%3,40)
 if i>=6:tx(x+45,388,'拒绝',34,'#993737')
tx(450,127,'三个随机位共有8个整数',34)
tx(450,432,'直接取余：0出现3次；1出现3次；2出现2次',34)
tx(450,540,'拒绝6、7再抽：余下每个结果恰好2次',34);save(14,'整数模3偏差与拒绝采样')
begin('固定的位置选完，结果便不可改变',650)
cards('ABCDEF',148,220,False,3);tx(290,157,'尚未固定',36);tx(592,157,'已固定',36)
line((450,193),(450,362),gold,7);tx(450,439,'下一次只在前3个位置选',38);tx(450,560,'交换5次，额外只需一个临时变量',34);save(15,'六张牌中间状态的不变式与空间开销')
(p/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(p/'calculation.json').write_text(json.dumps(dict(bad=bad,good=good,seed=20261230,N=N,sim_bad=sim_bad,sim_good=sim_good),indent=2)+'\n')
