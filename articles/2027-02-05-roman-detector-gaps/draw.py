from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
root=Path(__file__).parent
meta=[]
def begin(title,h=760):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),'#f6f7f9');d=ImageDraw.Draw(im);tx(450,45,title,44,'#112239',anchor='mt')
def tx(x,y,t,s=34,c='#142a3d',anchor='mm'):
 f=ImageFont.truetype(FONT,s,index=2);b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def box(x,y,w,h,fill='#267f8e',outline=None):
 d.rectangle((x,y,x+w,y+h),fill=fill,outline=outline,width=2)
def line(a,b,c='#244d60',w=5):d.line([a,b],fill=c,width=w)
def save(n,role):
 p=f'assets/{n:02}.png';im.save(root/p);meta.append(dict(path=p,width=900,height=H,min_font_px=34,role=role))
def mask(dx,dy):
 return {(x,y) for x in range(1,9) for y in range(1,9) if 0<=x-dx<=8 and 0<=y-dy<=8 and x-dx!=4 and y-dy!=4}
shifts=[(0,0),(1,0),(0,1),(1,1)]
ms=[mask(*q) for q in shifts];unions=[set.union(*ms[:i]) for i in range(1,5)]
assert [len(u) for u in unions]==[49,56,63,64]
def grid(cells,x0,y0,step=56):
 for y in range(1,9):
  for x in range(1,9):box(x0+(x-1)*step,y0+(y-1)*step,step-3,step-3,'#267f8e' if (x,y) in cells else '#df9b68')
begin('探测器与空隙（结构简图）',620)
for r in range(3):
 for c in range(6):box(92+c*119,150+r*112,100,95)
tx(450,530,'绿色：可感光区域；白缝：无测量',34);save(1,'18块探测器的抽象示意，不代表真实排列')
begin('天空坐标不随相机移动',680)
for x,y in [(275,320),(420,191),(660,350)]: d.ellipse((x-12,y-12,x+12,y+12),fill='#ca6b23')
box(120,155,450,330,None,'#267f8e');box(320,155,450,330,None,'#a65d27')
tx(225,450,'位置 A',34,'#267f8e');tx(665,450,'位置 B',34,'#a65d27')
tx(450,545,'在天空坐标里，星的位置先固定',34);tx(450,600,'移动的是相机的覆盖范围',34);save(2,'固定天空与探测器边界的坐标示意')
begin('第一张：十字形无测量区',720);grid(ms[0],225,135);tx(450,635,'49 格已观测，15 格未观测',38);save(3,'固定8×8目标区第一次实算掩膜')
begin('水平移动：竖缝被补齐',720);grid(unions[1],225,135);tx(450,635,'56 格已观测，横缝仍在',38);save(4,'水平偏移的实际覆盖并集')
begin('再垂直移动：只漏一点',720);grid(unions[2],225,135);tx(450,635,'63 格已观测；交叉点仍缺',38);save(5,'第三次曝光仍有交叉点空缺的负例')
begin('斜向移动补上最后一格',720);grid(unions[3],225,135);tx(450,635,'64 格都有真实测量',38);save(6,'二维偏移求并集终值')
begin('覆盖率：取并集而非计数相加',620)
for i,u in enumerate(unions):
 y=145+i*100;tx(110,y+25,f'第{i+1}次',34);box(228,y,425*len(u)/64,50);tx(760,y+25,f'{len(u)}/64',34)
save(7,'实算覆盖格数及共同尺度')
begin('全覆盖并不等于曝光均匀',760)
colors=['#f1c9a1','#df9b68','#75beba','#267f8e']
hist={}
for y in range(1,9):
 for x in range(1,9):
  n=sum((x,y) in m for m in ms);hist[n]=hist.get(n,0)+1
  x0=225+(x-1)*56;y0=135+(y-1)*56;box(x0,y0,53,53,colors[n-1]);tx(x0+26,y0+26,n,34,'white' if n==4 else '#142a3d')
tx(450,635,'数字：此处被观测的次数',34);tx(450,686,'不是像素亮度',34);save(8,'实际曝光深度图')
begin('两张图必须先对齐天空坐标',660)
for origin in (90,520):
 box(origin,155,280,290,'#243950')
 for x,y in [(40,50),(120,135),(230,205)]:
  shift=20 if origin==520 else 0
  d.ellipse((origin+x+shift-9,y+145,origin+x+shift+9,y+163),fill='#ffe0a2')
tx(230,490,'第一幅局部',34);tx(660,490,'第二幅局部',34)
line((210,289),(400,130),'#ca6b23');line((660,289),(500,130),'#ca6b23');tx(450,120,'同一星',34,'#a65d27')
tx(450,575,'用同一颗星对齐，而不是拼接边框',34);save(9,'同一星在不同相机坐标的配准示意')
begin('相邻视场要重叠（示意）',610)
box(120,155,385,290,'#8bc0c0');box(395,155,385,290,'#9aafb8');box(395,155,110,290,'#405e72')
tx(260,300,'视场 A',36);tx(640,300,'视场 B',36);tx(450,485,'重叠带用来连接相邻的天区',34)
save(10,'大尺度铺砖重叠与小尺度补缝不同')
begin('同一位置可以有多波段测量',640)
for i,(v,col) in enumerate(zip(['F062','F106','F146','F158','F213'],['#597fbd','#419b62','#d8d8d8','#999999','#b94c52'])):
 x=95+i*146;box(x,175,125,170,col);tx(x+62,385,v,34)
tx(450,474,'蓝、绿、亮度、仅档案、红',34);tx(450,540,'F158 未用于公开彩色图',34);save(11,'档案五波段与四波段发布图区别')
begin('一次曝光 294 秒，共 120 次',620)
for i in range(8):
 for j in range(15):box(100+j*47,150+i*36,39,27)
tx(450,490,'120 × 294 秒 = 35,280 秒',34);tx(450,552,'累计曝光 9.8 小时',38);save(12,'实际档案曝光总时长，非观测窗口')
for name,role in [('orion.jpg','真实罗曼猎户星云展示影像'),('footprints.png','档案实际曝光位置图'),('f158.png','真实档案F158灰度图')]:
 p='originals/photos/'+name
 with Image.open(root/p) as a:
  a.load();meta.append(dict(path=p,width=a.width,height=a.height,role=role))
(root/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(root/'calculation.json').write_text(json.dumps({'shifts':shifts,'counts':[len(u) for u in unions],'depth_histogram':hist},indent=2))
