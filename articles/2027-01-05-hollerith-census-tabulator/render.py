from pathlib import Path
import json,shutil
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).parent;out=P/'assets/images';r=json.loads((P/'measurements.json').read_text())
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bg='#f5efdf';ink='#1b3947';blue='#226d83';gold='#ac762c';red='#b54b39'
def canvas(h):i=Image.new('RGB',(960,h),bg);return i,ImageDraw.Draw(i)
def t(d,x,y,s,size=38,c=ink):
 f=ImageFont.truetype(font,size);b=d.textbbox((x,y),s,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(s,b);d.text((x,y),s,font=f,fill=c)
def save(i,n):i.save(out/n,optimize=True)
# Historical original images copied / resized; no AI alteration or upscaling
for p in (P/'originals/photos').glob('*.jpg'):
 i=Image.open(p)
 if i.width<=1200 and i.height<=1280:shutil.copyfile(p,out/p.name)
 else:i.thumbnail((1200,1280));i.save(out/p.name,quality=94)
# Simplified historical sensing principle, not construction diagram.
im,d=canvas(900);t(d,30,18,'有孔与无孔，决定触点能否接通',46)
for j,(title,contact,col) in enumerate([('有孔：针可下落',True,blue),('无孔：纸挡住针',False,red)]):
 x=32+j*464;t(d,x,105,title,40,col)
 d.rounded_rectangle((x+185,195,x+240,340 if contact else 265),radius=10,fill='#726954',outline=ink,width=3)
 # Spring symbolic zigzag
 pts=[(x+212,155)]
 for k in range(6):pts.append((x+212+(17 if k%2==0 else -17),160+k*13))
 d.line(pts,fill=ink,width=5)
 # Paper card with a slit beneath pin or intact
 if contact:
  d.rectangle((x+35,300,x+178,342),fill='#d4aa72');d.rectangle((x+247,300,x+405,342),fill='#d4aa72')
 else:d.rectangle((x+35,300,x+405,342),fill='#d4aa72')
 # actual simplified mercury contact
 d.rounded_rectangle((x+145,383,x+279,485),radius=12,fill='#b5b6af',outline=ink,width=4)
 d.rectangle((x+159,407,x+265,463),fill='#84a8ac')
 if contact:d.line((x+212,340,x+212,429),fill=blue,width=12)
 t(d,x+42,510,'下方导电接点',37,col);t(d,x+42,575,'接通' if contact else '断开',47,col)
 d.rounded_rectangle((x+42,660,x+396,760),radius=12,fill=col)
 t(d,x+72,681,'相应计数器 +1' if contact else '计数器保持原值',38,'white')
t(d,35,830,'教学原理示意：未画出实际整机继电线路与联锁。',36)
save(im,'read-hole.png')
# paper encoding and sample data
im,d=canvas(995);t(d,30,18,'一张卡片的孔位，可以同时代表两项数据',45)
t(d,35,100,'虚构例子：某人来自 A 区、年龄为成人。',40)
labels=['A 区','B 区','成人','未成年']
d.rounded_rectangle((60,200,900,515),radius=12,fill='#dfc58e',outline=ink,width=3)
for j,lab in enumerate(labels):
 x=135+j*213;t(d,x-8 if j==3 else x,240,lab,41)
 cx=x+55;cy=400;d.ellipse((cx-45,cy-45,cx+45,cy+45),fill=ink if r['card_bits'][0][j] else '#eee0bb',outline=ink,width=4)
t(d,35,565,'深色圆：已打孔  /  浅色圆：未打孔',40)
t(d,35,656,'位置是约定好的，孔不必带文字。',40)
t(d,35,738,'同一张卡片换到相同约定的读卡器，',40)
t(d,35,798,'机器就能按位置读出这两个特征。',40)
t(d,35,920,'虚构教学布局，非1890年普查原卡格式。',37)
save(im,'card-encoding.png')
# fictional example actual count grid
im,d=canvas(1300);t(d,30,18,'七张虚构的卡片，变成一张交叉计数表',44)
for i,row in enumerate(r['records']):
 y=120+i*85;t(d,40,y+10,f'{i+1}',37);t(d,132,y+10,row[0]+' 区',38);t(d,365,y+10,'成人' if row[1]=='adult' else '未成年',38)
 d.rounded_rectangle((650,y,908,y+64),radius=7,fill='#dfc58e')
 for j,v in enumerate(r['card_bits'][i]):
  x=678+j*57;d.ellipse((x,y+12,x+35,y+47),fill=ink if v else '#eee0bb',outline=ink,width=2)
t(d,35,780,'交叉统计：',44)
for x,lab in [(350,'成人'),(550,'未成年'),(750,'合计')]:t(d,x,850,lab,39)
for j,(lab,vals) in enumerate([('A 区',r['cross'][0]+[r['marginal'][0]]),('B 区',r['cross'][1]+[r['marginal'][1]]),('合计',r['marginal'][2:]+[len(r['records'])])]):
 y=925+j*90;t(d,40,y,lab,40)
 for k,v in enumerate(vals):
  x=357+k*200;d.rounded_rectangle((x-15,y-5,x+130,y+65),radius=8,fill=blue if j==0 and k==0 else '#e1e6db');t(d,x+35,y+3,str(v),43,'white' if j==0 and k==0 else ink)
t(d,35,1220,'实际运行原创7条模型记录；非历史普查数据。',36)
save(im,'cross-count.png')
# historical official test results
im,d=canvas(950);t(d,30,18,'1888 年，人口普查局竞赛记录',46)
t(d,35,100,'四个圣路易斯区域的1880年数据（小时）',37)
cols=[35,365,665];heads=['参赛者','资料录入','统计准备']
for x,h in zip(cols,heads):t(d,x,190,h,41)
for j,(lab,a,b) in enumerate([('其他方法 1','144.5','44.5'),('其他方法 2','100.5','55.5'),('霍列瑞斯','72.5','5.5')]):
 y=280+j*162;d.rounded_rectangle((20,y,940,y+130),radius=10,fill=blue if j==2 else '#e2e5d9');c='white' if j==2 else ink
 t(d,35,y+30,lab,43,c);t(d,390,y+30,a,53,c);t(d,690,y+30,b,53,c)
t(d,35,805,'数据源：美国 Census Bureau 官方机器史。',37)
t(d,35,870,'这是竞赛样本耗时，并非全国普查总耗时。',36)
save(im,'competition.png')
