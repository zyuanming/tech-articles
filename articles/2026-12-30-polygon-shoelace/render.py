from pathlib import Path
from fractions import Fraction as F
from PIL import Image,ImageDraw,ImageFont
import numpy as np, json, math
out=Path(__file__).parent/'assets/images';FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
p=[(1,1),(5,1),(6,4),(3,3),(1,5)]
pairs=list(zip(p,p[1:]+p[:1]))
terms=[x*v-u*y for (x,y),(u,v) in pairs]
trap=[F((x-u)*(y+v),2) for (x,y),(u,v) in pairs]
area=F(sum(terms),2)
assert area==sum(trap)==12 and sum(t for t in trap if t>0)==F(37,2) and sum(t for t in trap if t<0)==F(-13,2)
bg='#f7f3e8';ink='#1a3342';blue='#1c6d82';red='#bc4d38';gray='#cdd8d8';light='#b8d7dc';pink='#e7b6a7'
def canvas(h):i=Image.new('RGB',(960,h),bg);return i,ImageDraw.Draw(i)
def label(d,x,y,s,size=38,color=ink):
 f=ImageFont.truetype(FONT,size);b=d.textbbox((x,y),s,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(s,b)
 d.text((x,y),s,font=f,fill=color)
def save(i,n):i.save(out/n,optimize=True)
def grid(d,ox,oy,step):
 def t(pt):return (ox+pt[0]*step,oy-pt[1]*step)
 for j in range(7):
  d.line((t((j,0)),t((j,6))),fill=gray,width=2)
  d.line((t((0,j)),t((6,j))),fill=gray,width=2)
 d.line((t((0,0)),t((6.5,0))),fill=ink,width=3)
 d.line((t((0,0)),t((0,6.2))),fill=ink,width=3)
 return t
def outline(d,t,pts,fill=None,color=blue):
 if fill:d.polygon([t(q) for q in pts],fill=fill)
 d.line([t(q) for q in pts+[pts[0]]],fill=color,width=5,joint='curve')
def arrow(d,a,b,color=blue,fraction=.5):
 dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy);x=a[0]+dx*fraction;y=a[1]+dy*fraction;ux=dx/L;uy=dy/L
 d.polygon([(x+13*ux,y+13*uy),(x-13*ux-9*uy,y-13*uy+9*ux),(x-13*ux+9*uy,y-13*uy-9*ux)],fill=color)
i,d=canvas(760);label(d,35,20,'用五个顶点，算出凹多边形的面积',46)
t=grid(d,155,630,82);outline(d,t,p,light)
for a,b in pairs:arrow(d,t(a),t(b),ink)
off=[(-76,13),(10,12),(8,-55),(8,12),(-20,-68)]
for j,q in enumerate(p):
 x,y=t(q);d.ellipse((x-8,y-8,x+8,y+8),fill=red)
 label(d,x+off[j][0],y+off[j][1],chr(65+j)+f'({q[0]},{q[1]})',36)
label(d,715,598,'x',40);label(d,105,92,'y',40);label(d,97,635,'0',35)
label(d,35,684,'每一格边长为 1；沿箭头回到 A。',35)
save(i,'polygon.png')
# two trapezoid examples with axis
i,d=canvas(1120);label(d,30,20,'每条边和 x 轴围出一个梯形',46)
for k,(idx,title) in enumerate([(0,'A → B：向右走，记负面积'),(2,'C → D：向左走，记正面积')]):
 y=110+k*500;label(d,35,y,title,40,red if idx==0 else blue)
 t=grid(d,175,y+430,56);a,b=pairs[idx];sh=[a,b,(b[0],0),(a[0],0)]
 d.polygon([t(q) for q in sh],fill=pink if idx==0 else light)
 outline(d,t,p,None,ink);d.line((t(a),t(b)),fill=red if idx==0 else blue,width=9);arrow(d,t(a),t(b),red if idx==0 else blue)
 for j,q in enumerate([a,b]):xq,yq=t(q);label(d,xq-40 if j==0 and idx==0 else xq+8,yq-52,chr(65+(idx+j)%5),35)
 label(d,570,y+160,f'宽 {abs(b[0]-a[0])}',38)
 label(d,570,y+220,f'高 {a[1]}、{b[1]}',38)
 label(d,570,y+280,f'面积项 {float(trap[idx]):+g}',38,red if idx==0 else blue)
save(i,'trapezoids.png')
# separate accumulated positive and negative areas
i,d=canvas(810);label(d,35,20,'上边的面积减去下边的面积',48)
for k,(sg,total,title) in enumerate([(1,F(37,2),'向左梯形合计 +18.5'),(-1,F(-13,2),'向右梯形合计 -6.5')]):
 ox=60+k*475;label(d,ox,120,title,35,blue if sg>0 else red)
 t=grid(d,ox+5,540,61)
 for (a,b),aarea in zip(pairs,trap):
  if aarea*sg>0:
   d.polygon([t(a),t(b),t((b[0],0)),t((a[0],0))],fill=light if sg>0 else pink)
 outline(d,t,p,None,ink)
label(d,35,625,'相减以后，剩下的就是凹多边形。',42)
label(d,35,700,'18.5 − 6.5 = 12 平方单位',44,blue)
save(i,'cancellation.png')
i,d=canvas(850);label(d,35,20,'鞋带公式：每条边只做两次乘法',46)
headers=[('边',42),('起x×终y',240),('终x×起y',455),('相减',705)]
for s,x in headers:label(d,x,115,s,40)
for j,((x,y),(u,v)) in enumerate(pairs):
 yy=202+j*90;d.rectangle((30,yy-7,930,yy+68),fill='#ffffff' if j%2==0 else '#e8ece8')
 for s,xx in [(chr(65+j)+'→'+chr(65+(j+1)%len(p)),42),(str(x*v),260),(str(u*y),470),(str(terms[j]),705)]:label(d,xx,yy,s,40,blue if xx==705 else ink)
label(d,35,720,'总和 24，面积 = 24 ÷ 2 = 12',44,blue)
save(i,'shoelace-table.png')
# reversal comparison
i,d=canvas(790);label(d,35,20,'顶点倒着走，有向面积会变号',47)
for k,pts in enumerate([p,[p[0]]+p[:0:-1]]):
 t=grid(d,75+k*465,560,58);outline(d,t,pts,light)
 for a,b in zip(pts,pts[1:]+pts[:1]):arrow(d,t(a),t(b),ink)
 label(d,65+k*465,110,'逆时针' if k==0 else '顺时针',42)
 label(d,65+k*465,615,'+12' if k==0 else '−12',48,blue if not k else red)
label(d,35,725,'形状没有变化，普通面积都为 12。',38)
save(i,'orientation.png')
# bowtie sign cancel (explicit input)
b=[(1,1),(5,5),(1,5),(5,1)];assert sum(x*v-u*y for (x,y),(u,v) in zip(b,b[1:]+b[:1]))==0
i,d=canvas(740);label(d,35,20,'交叉的路径，不能直接当普通面积',46)
t=grid(d,155,620,82);d.polygon([t((3,3)),t((5,5)),t((1,5))],fill=light);d.polygon([t((3,3)),t((5,1)),t((1,1))],fill=pink)
outline(d,t,b,None,ink)
for a,v in zip(b,b[1:]+b[:1]):arrow(d,t(a),t(v),ink,.33)
label(d,595,260,'+4',45,blue);label(d,595,490,'−4',45,red)
label(d,35,676,'有向面积 0；两块三角形各为 4。',40)
save(i,'bowtie.png')
# pixel sampling independent ray crossing for same polygon
def mask(n):
 Y,X=np.mgrid[:6*n,:7*n];x=(X+.5)/n;y=(Y+.5)/n;m=np.zeros(x.shape,dtype=bool)
 for (a,c),(b,d) in pairs:
  if c!=d:m^=((c>y)!=(d>y))&(x < (b-a)*(y-c)/(d-c)+a)
 return m
i,d=canvas(800);label(d,35,20,'图形面积，不等于粗糙的像素计数',45)
records={}
for k,n in enumerate([1,8]):
 m=mask(n);a=m.sum()/n**2;records[n]=a
 ox=40+k*465;label(d,ox,110,f'每格采样 {n}×{n}',40)
 im=Image.fromarray(np.uint8(np.flipud(m)*175+80),'L').convert('RGB').resize((420,360),Image.Resampling.NEAREST)
 i.paste(im,(ox,190));label(d,ox,590,f'估计面积 {a:g}',39)
label(d,35,705,'同一顶点公式的几何面积始终为 12。',38)
save(i,'raster.png')
(root:=Path(__file__).parent/'measurements.json').write_text(json.dumps({'vertices':p,'shoelace_terms':terms,'signed_area':int(area),'trapezoids':[str(v) for v in trap],'grid_area_estimates':{str(k):v for k,v in records.items()}},ensure_ascii=False,indent=2)+'\n')
