from pathlib import Path
import json,math
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).parent;out=P/'assets/images';r=json.loads((P/'measurements.json').read_text())
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bg='#f6f1e8';ink='#173746';blue='#226f84';red='#b74a3c';gold='#ab7726'
def canvas(h):i=Image.new('RGB',(960,h),bg);return i,ImageDraw.Draw(i)
def t(d,x,y,v,size=38,c=ink):
 f=ImageFont.truetype(font,size);b=d.textbbox((x,y),v,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(v,b);d.text((x,y),v,font=f,fill=c)
def save(i,n):i.save(out/n,optimize=True)
v=r['main_float32'];a=r['small_float32']
im,d=canvas(850);t(d,35,18,'三个有限分数，直接算 Softmax 却变成 NaN',43)
t(d,35,110,'输入：1000，1001，1002（float32）',43)
for j,(label,col,vals) in enumerate([('直接计算',red,v['naive']),('先减最大值',blue,v['stable'])]):
 y=225+j*245;t(d,35,y,label,45,col)
 for k,p in enumerate(vals):
  x=35+k*300;d.rounded_rectangle((x,y+80,x+280,y+183),radius=10,fill='#e4e8df')
  s=p if isinstance(p,str) else f'{100*p:.1f}%'
  t(d,x+22,y+100,s,52,col)
t(d,35,765,'同一输入，两种实现的真实数值结果。',38)
save(im,'actual-result.png')
# ordinary scores to exp to probability
im,d=canvas(910);t(d,30,20,'先做指数运算，再除以全部指数之和',44)
for j,(lab,x) in enumerate(zip(['分数','指数权重','归一化后'],[45,330,655])):t(d,x,115,lab,41)
for j,(x,y) in enumerate(zip(a['input'],a['exp'])):
 yy=200+j*185;d.rounded_rectangle((30,yy,930,yy+140),radius=12,fill='#e8e9dd')
 t(d,55,yy+25,str(int(x)),54)
 t(d,330,yy+25,f'{y:.3f}',50,gold)
 t(d,655,yy+25,f'{a["stable"][j]*100:.1f}%',50,blue)
t(d,35,795,'权重相加约 11.107；概率之和约为 1。',38)
save(im,'normal-softmax.png')
# actual overflow samples table, incl sum overflow
im,d=canvas(1030);t(d,30,18,'指数增长到什么程度，会超出浮点范围？',43)
for j,(dtype,lo,hi) in enumerate([('float32',88,89),('float64',709,710)]):
 y=120+j*253;vals={v['x']:v['exp']for v in r['exp_samples'][dtype]};t(d,35,y,dtype,42)
 t(d,42,y+77,'exp('+str(lo)+')',40);t(d,350,y+77,format(vals[lo],'.3e'),40,blue)
 t(d,42,y+146,'exp('+str(hi)+')',40);t(d,350,y+146,vals[hi],40,red)
d.rounded_rectangle((30,620,930,928),radius=14,fill='#e5e9df')
t(d,50,640,'另一个实测：float32 的 [88, 88, 88]',38)
t(d,50,710,'单个指数约 1.652 × 10^38（有限）',37)
t(d,50,775,'3 个相加成为 +Inf，直接归一化输出 0。',37,red)
t(d,50,850,'即使单个指数有限，分母也可能溢出。',38)
save(im,'overflow.png')
# shift sample, relative gaps constant
im,d=canvas(720);t(d,30,18,'统一减去 1002，三个分数的差值不变',45)
for j,(scores,y,label) in enumerate([(v['input'],150,'原分数'),(v['shift'],412,'平移之后')]):
 t(d,45,y+3,label,43)
 for k,score in enumerate(scores):
  x=275+k*216;d.rounded_rectangle((x,y,x+184,y+122),radius=12,fill=blue if k==2 else '#dce6e2');t(d,x+35,y+28,str(int(score)),49,'white' if k==2 else ink)
 if j==0:t(d,275,y+148,'相邻分差 1，1',39)
t(d,275,565,'相邻分差仍然是 1，1。',40)
save(im,'shift.png')
# shifted exponents bounded
im,d=canvas(800);t(d,30,18,'最大分数对应 exp(0)=1，其余都不超过 1',43)
for j,(score,e) in enumerate(zip(v['shift'],v['shift_exp'])):
 y=120+j*160;t(d,35,y+20,'exp('+str(int(score))+')',44)
 d.rounded_rectangle((320,y,320+int(e*430),y+81),radius=6,fill=blue);t(d,780,y+15,f'{e:.3f}',39)
t(d,35,630,'分母 = 0.135… + 0.368… + 1 ≈ 1.503',39)
t(d,35,701,'再除以分母，得到第一图的三个概率。',38)
save(im,'bounded-weight.png')
# log probability underflow actual
im,d=canvas(820);t(d,30,18,'先算概率再取对数，可能把信息丢掉',45)
t(d,35,110,'float64 输入：[0, −1000]',43)
for j,(lab,pair,col) in enumerate([('先算 Softmax',[1,0],gold),('再求自然对数',['0','−Inf'],red),('直接算 log_softmax',['0','−1000'],blue)]):
 y=200+j*170;t(d,35,y+22,lab,41,col)
 for k,el in enumerate(pair):
  x=480+k*220;d.rounded_rectangle((x,y,x+199,y+100),radius=9,fill='#e3e7de');t(d,x+20,y+20,str(el),44,col)
t(d,35,748,'实际SciPy结果；极小概率先被舍入为0。',37)
save(im,'log-probability.png')
# float32 loses initial input precision
im,d=canvas(770);t(d,30,18,'原始差异已经丢失，平移救不回来',45)
for j,(title,vals,col) in enumerate([('希望表示的三个整数',['100000000','100000001','100000002'],blue),('float32 实际保存的数',['100000000']*3,red)]):
 y=120+j*200;t(d,30,y,title,40,col)
 for k,xv in enumerate(vals):
  x=30+k*310;d.rounded_rectangle((x,y+77,x+288,y+160),radius=9,fill='#e5e8de');t(d,x+22,y+89,xv,37,col)
t(d,30,585,'稳定 Softmax 仍然给出约：',39)
t(d,30,655,'33.3%       33.3%       33.3%',52,blue)
save(im,'precision-lost.png')
# group normalization axis
im,d=canvas(800);t(d,30,18,'两张图片的分类结果，不能混在一起归一化',43)
t(d,35,105,'输入示例： [0,1,2] 和 [2,1,0]',40)
for j,(label,vals,col) in enumerate([('各行归一化',r['batch']['axis_1'],blue),('整个数组归一化',r['batch']['axis_none'],red)]):
 y=205+j*255;t(d,35,y,label,43,col)
 for row,p in enumerate(vals):
  yy=y+77+row*72;t(d,40,yy,'图 '+str(row+1),37)
  for k,pv in enumerate(p):t(d,180+k*174,yy,f'{100*pv:.1f}%',39,col)
  t(d,750,yy,'和 '+('100%' if j==0 else '50%'),37,col)
t(d,35,725,'实际 SciPy axis=1 与 axis=None 的结果。',36)
save(im,'batch-axis.png')
