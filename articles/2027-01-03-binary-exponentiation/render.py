from pathlib import Path
import json, math
from PIL import Image, ImageDraw, ImageFont
P=Path(__file__).parent;out=P/'assets/images';r=json.loads((P/'measurements.json').read_text())
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bg='#f6f1e5';ink='#173747';blue='#1a7487';red='#b94d38';gold='#b77b24'
def canvas(h):i=Image.new('RGB',(960,h),bg);return i,ImageDraw.Draw(i)
def t(d,x,y,v,size=38,c=ink):
 f=ImageFont.truetype(font,size);b=d.textbbox((x,y),v,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(v,b);d.text((x,y),v,font=f,fill=c)
def save(i,n):i.save(out/n,optimize=True)
# real calculated quantities
im,d=canvas(820);t(d,30,18,'同一道余数题，两段程序实际运行',46)
t(d,38,105,'7 的 1,000,000 次方除以 97，余数是？',40)
for j,(title,count,col) in enumerate([('逐次乘 7 并取余','1,000,000',red),('重复平方并取余','26',blue)]):
 x=32+j*464;d.rounded_rectangle((x,205,x+438,552),radius=18,fill='#e7e9dd');t(d,x+20,232,title,37);t(d,x+20,340,count,66,col);t(d,x+20,435,'次乘法（含平方）',37)
t(d,38,625,'两个程序所得余数均为 61。',48,blue)
t(d,38,735,'实际运算计数，不代表耗时倍率。',37)
save(im,'actual-count.png')
# repeated squaring visual (ordinary powers)
im,d=canvas(785);t(d,30,20,'平方：把已经算过的结果成倍复制',45)
for j,num in enumerate([1,2,4,8]):
 y=120+j*155;t(d,34,y+25,'7^'+str(num),42)
 for i in range(num):
  x=240+i*84;d.rounded_rectangle((x,y+20,x+69,y+93),radius=6,fill=blue if i<num/2 else gold);t(d,x+22,y+35,'7',40,'white')
 if j>0:t(d,125,y+31,'=',39)
 if j==0:t(d,450,y+26,'起点，不用乘法',36)
t(d,33,725,'从 7 到 7^8：三个平方，而不是连续乘七次。',36)
save(im,'doubling-power.png')
# bits 13
im,d=canvas(720);t(d,30,18,'13 不是 2 的幂：把指数拆成 8 + 4 + 1',43)
for j,(exp,bit) in enumerate(zip([8,4,2,1],[1,1,0,1])):
 x=42+j*224;t(d,x+40,124,'权重 '+str(exp),40)
 d.rounded_rectangle((x,205,x+188,370),radius=11,fill=blue if bit else '#d9ddd8');t(d,x+66,234,str(bit),76,'white' if bit else ink)
 t(d,x+31,405,'7^'+str(exp),47,blue if bit else '#646f73')
t(d,40,525,'选中 7^8、7^4、7^1；不选 7^2。',42)
t(d,40,610,'7^13 = 7^8 × 7^4 × 7^1',48)
save(im,'binary-thirteen.png')
# modular identity / actual numbers
im,d=canvas(820);t(d,30,18,'只关心余数，就可以边乘边取余',46)
t(d,30,100,'例如 7^8 可以由 7^4 × 7^4 得到：',39)
for j,(title,line,answer,col) in enumerate([('不提前取余','2401 × 2401 = 5,764,801','÷ 97 余 91',red),('先取余再乘','73 × 73 = 5,329','÷ 97 余 91',blue)]):
 y=190+j*265;d.rounded_rectangle((30,y,930,y+220),radius=15,fill='#e4e8dc');t(d,50,y+15,title,40,col);t(d,50,y+85,line,44);t(d,50,y+148,answer,42,col)
t(d,30,755,'2401 除以 97 的余数是 73。',37)
save(im,'modular-reduction.png')
# four real rows
im,d=canvas(880);t(d,30,18,'用真实计算走完 7^13 除以 97',46)
columns=[36,210,390,680];titles=['指数位权','二进制位','当前余数','累计余数']
for x,title in zip(columns,titles):t(d,x,117,title,37)
for j,s in enumerate(r['small']['steps']):
 y=190+j*130;col=blue if s['bit'] else '#dce0da'
 d.rounded_rectangle((30,y,930,y+100),radius=8,fill='#e6ebe4')
 for i,v in enumerate([str(s['exponent']),str(s['bit']),str(s['power']),str(s['result_after'])]):
  t(d,columns[i]+25,y+16,v,52,blue if s['bit'] else ink)
 if s['bit']==0:d.rectangle((208,y+5,350,y+95),outline=gold,width=4)
t(d,35,735,'位为 0：累计余数不变，仍要准备下一权重。',37)
t(d,35,805,'3 次平方 + 3 次累计乘法 = 6 次乘法。',39)
save(im,'actual-small-steps.png')
# big binary bits represented from MSB to LSB, 2 rows with explicit direction.
im,d=canvas(790);t(d,30,18,'一百万写成二进制，只有 20 位',46)
bits=bin(r['big']['n'])[2:];t(d,35,100,'高位 → 低位；格子下方标指数位 i（位权 2^i）',36)
for j,b in enumerate(bits):
 row,col=divmod(j,10);x=32+90*col;y=200+205*row
 d.rounded_rectangle((x,y,x+82,y+94),radius=6,fill=blue if b=='1' else '#d9ddd7')
 t(d,x+25,y+10,b,52,'white' if b=='1' else ink)
 t(d,x+20,y+105,str(19-j),37)
t(d,35,625,'7 个 1 → 7 次累计乘法',42,blue)
t(d,35,695,'从 2^0 到 2^19 → 19 次平方',42)
save(im,'million-bits.png')
# comprehensive measured count table, no actual runtime
im,d=canvas(1120);t(d,30,18,'指数变长时，乘法数量怎样增长？',46)
t(d,40,116,'指数 n',41);t(d,352,116,'逐次乘法',41,red);t(d,678,116,'重复平方',41,blue)
for j,c in enumerate(r['counts']):
 y=190+j*118;d.rounded_rectangle((30,y,930,y+93),radius=6,fill='#e8e9dc')
 t(d,40,y+14,f"{c['n']:,}",44);t(d,365,y+14,f"{c['naive']:,}",44,red);t(d,720,y+14,str(c['squaring']),46,blue)
t(d,30,1040,'同一模 97 的实验计数；包括初始累计乘法。',37)
save(im,'growth-counts.png')
