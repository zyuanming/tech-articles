"""Integral image experiments; all arithmetic uses exact integer summed areas."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,json,hashlib
P=Path(__file__).parent;A=P/'assets';A.mkdir(exist_ok=True);W=850
BG='#f6f3e9';INK='#24362d';G='#27745b';O='#b8562e';B='#326f99';LIGHT='#d9e7de';GRID='#c6d4ca';WHITE='#fffefa';FO='#f6ddcb';FB='#dce9f2'
def font(s=36):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2)
def c(h,title):
 i=Image.new('RGB',(W,h),BG);d=ImageDraw.Draw(i);t(d,(35,25),title,44,G);return i,d
def t(d,p,s,z=36,col=INK,anchor=None):d.text(p,str(s),font=font(z),fill=col,anchor=anchor)
def line(d,pts,col=INK,width=5):d.line(pts,fill=col,width=width)
def arrow(d,p,q,col=G):
 line(d,[p,q],col,5);a=math.atan2(q[1]-p[1],q[0]-p[0]);d.polygon([q,(q[0]-18*math.cos(a-.45),q[1]-18*math.sin(a-.45)),(q[0]-18*math.cos(a+.45),q[1]-18*math.sin(a+.45))],fill=col)
meta=[]
def save(i,name,role):
 i.save(A/name,optimize=True);meta.append(dict(path='assets/'+name,width=i.width,height=i.height,min_font_px=36,role=role))
def paste(i,a,x,y,w,h):
 i.paste(Image.fromarray(np.uint8(np.clip(a,0,255))).resize((w,h),Image.Resampling.NEAREST),(x,y))
def sat(a):return np.pad(a.astype(np.int64).cumsum(0).cumsum(1),((1,0),(1,0)))
def query(s,x0,y0,x1,y1):return s[y1,x1]-s[y0,x1]-s[y1,x0]+s[y0,x0]
def mean(a,k):
 h,w=a.shape;s=sat(a);r=k//2
 x0=np.maximum(0,np.arange(w)-r);x1=np.minimum(w,np.arange(w)+r+1)
 y0=np.maximum(0,np.arange(h)-r);y1=np.minimum(h,np.arange(h)+r+1)
 return (s[y1[:,None],x1]-s[y0[:,None],x1]-s[y1[:,None],x0]+s[y0[:,None],x0])/((y1-y0)[:,None]*(x1-x0))
raw=np.asarray(Image.open(P/'originals/photos/principia.jpg').convert('L'))
# Controlled illumination attenuation; not a physical exposure or measurement.
im=np.rint(raw*np.linspace(.42,1,raw.shape[1])).astype(np.uint8)
m41=mean(im,41);m5=mean(im,5);m101=mean(im,101)
global_bw=np.where(im<128,0,255)
local_bw=np.where(im<.86*m41,0,255)
small_bw=np.where(im<.86*m5,0,255)
crop=np.s_[45:260,28:390]
# 01 real original-derived actual results
i,d=c(1680,'一张书页，两种二值化')
for j,(ar,lbl) in enumerate(((im,'人为加上光照渐变的输入'),(global_bw,'全图统一阈值 128'),(local_bw,'阈值 = 附近均值 × 0.86'))):
 y=94+j*510;t(d,(35,y),lbl,38);paste(i,ar[crop],75,y+62,700,416)
save(i,'01-threshold-comparison.png','同一原书页带受控渐变；全局与局部阈值实算比较')
# 02 illumination windows samples
i,d=c(660,'左右两块纸，亮度差很多')
paste(i,im[crop],50,100,750,445)
# choose patches explicitly in blank band y=145..167? actual letters PRINCIPIA y170, blank 135? use y145:160, x42..62 vs 350..370.
boxes=[(38,140,68,160),(345,140,375,160)]
for j,(x0,y0,x1,y1) in enumerate(boxes):
 xx=50+(x0-28)*750/362;yy=100+(y0-45)*445/215
 d.rectangle((xx,yy,xx+(x1-x0)*750/362,yy+(y1-y0)*445/215),outline=[O,G][j],width=6)
 t(d,(50+440*j,570),f'均值 {im[y0:y1,x0:x1].mean():.1f}',38,[O,G][j])
save(i,'02-two-windows.png','输入两处空白纸面的矩形平均值实测')
# small teaching grid exact
ar=np.array([[1,3,2,4,2],[5,1,4,2,3],[2,6,3,1,5],[4,2,1,5,2]])
S=sat(ar);rect=(1,1,4,3);v=int(query(S,*rect))
def grid(d,a,x,y,cell=100,high=None,colors=None):
 for yy,row in enumerate(a):
  for xx,z in enumerate(row):
   fill=WHITE
   if high and high(xx,yy):fill=LIGHT
   if colors and (xx,yy) in colors:fill=colors[(xx,yy)]
   d.rectangle((x+xx*cell,y+yy*cell,x+(xx+1)*cell,y+(yy+1)*cell),fill=fill,outline=GRID,width=3)
   t(d,(x+(xx+.5)*cell,y+(yy+.5)*cell),z,40 if cell>=85 else 36,INK,'mm')
# 03 direct sum rectangle
i,d=c(660,'直接累加矩形内的六个数')
grid(d,ar,140,110,110,lambda x,y:1<=x<4 and 1<=y<3)
t(d,(425,585),'1 + 4 + 2 + 6 + 3 + 1 = '+str(v),40,G,'mt')
save(i,'03-direct-sum.png','固定4×5示例内六格求和与目标')
# 04 1D prefix
i,d=c(515,'先看一行的前缀和')
row=ar[1];pr=np.r_[0,np.cumsum(row)]
grid(d,row[None,:],175,105,100)
grid(d,pr[None,:],125,275,100,colors={(1,0):FO,(4,0):LIGHT})
t(d,(100,152),'值',36,INK,'mm');t(d,(62,325),'和',36,INK,'mm')
arrow(d,(275,215),(275,268),G);t(d,(425,438),'第 2 至 4 格：'+str(pr[4])+' − '+str(pr[1])+' = '+str(pr[4]-pr[1]),38,G,'mt')
save(i,'04-prefix-row.png','从同一示例的第二行理解一维边界前缀')
# 05 prefixes meaning
i,d=c(610,'从一行扩展到左上角矩形')
grid(d,ar,140,105,105,lambda x,y:x<3 and y<2)
d.rectangle((140,105,455,315),outline=G,width=7)
t(d,(425,555),'S[2,3] = '+str(S[2,3])+'（前两行、前三列）',36,G,'mt')
save(i,'05-prefix-area.png','前缀积累区域的几何定义')
# 06 recurrence overlap using shaded regions
i,d=c(600,'计算右下扩展时，别重复算角落')
# draw previous 2x2 + 3rd row/col target; use 3×3 cells colored overlap, strip, new
colors={(x,y):FB if x<2 and y<2 else LIGHT if y<2 else FO if x<2 else '#f5d789' for y in range(3) for x in range(3)}
grid(d,ar[:3,:3],90,114,120,colors=colors)
for j,(label,col) in enumerate((('重叠部分',FB),('仅属上方矩形',LIGHT),('仅属左方矩形',FO),('新的一格','#f5d789'))):
 y=132+83*j;d.rectangle((500,y,540,y+40),fill=col,outline=GRID);t(d,(551,y-3),label,36)
t(d,(425,515),f'{S[2,3]} + {S[3,2]} − {S[2,2]} + {ar[2,2]} = {S[3,3]}',42,G,'mt')
save(i,'06-recurrence.png','构造前缀表时重叠与新增像素的数值示例')
# 07 full padded SAT
i,d=c(715,'多出的一行一列，全部写零')
x,y,cell=130,145,96
grid(d,S,x,y,cell,colors={(xx,0):FB for xx in range(6)}|{(0,yy):FB for yy in range(5)})
for xx in range(6):t(d,(x+(xx+.5)*cell,111),xx,36,G,'mm')
for yy in range(5):t(d,(85,y+(yy+.5)*cell),yy,36,G,'mm')
t(d,(425,665),'S[y,x]：前 y 行、前 x 列',36,G,'mt')
save(i,'07-full-table.png','全部数值及前缀表零边界索引')
# 08 four areas inclusion-exclusion: colored rectangles visible as 4 separate mini grids 2×2
i,d=c(790,'四个前缀矩形，做加减')
for j,(xx,yy,sgn) in enumerate(((4,3,'+'),(4,1,'−'),(1,3,'−'),(1,1,'+'))):
 ox=50+390*(j%2);oy=120+325*(j//2)
 grid(d,np.full(ar.shape,'·'),ox,oy+58,58,lambda x,y:x<xx and y<yy)
 d.rectangle((ox,oy+58,ox+xx*58,oy+58+yy*58),outline=G if sgn=='+' else O,width=5)
 t(d,(ox,oy),f'{sgn} S[{yy},{xx}] = {S[yy,xx]}',36,G if sgn=='+' else O)
save(i,'08-four-regions.png','查询容斥四块区域，各自边界及正负号')
# 09 query four values directly table marked
i,d=c(740,'查表只读这四个位置')
colors={(4,3):LIGHT,(4,1):FO,(1,3):FO,(1,1):LIGHT}
grid(d,S,130,145,96,colors=colors)
for xx in range(6):t(d,(130+(xx+.5)*96,111),xx,36,G,"mm")
for yy in range(5):t(d,(85,145+(yy+.5)*96),yy,36,G,"mm")
t(d,(425,668),f'{S[3,4]} − {S[1,4]} − {S[3,1]} + {S[1,1]} = {v}',42,G,'mt')
save(i,'09-lookups.png','实算四表格数值抵消得到目标17')
# 10 clipping short edge
i,d=c(665,'贴着图像边缘，窗口要裁剪')
grid(d,ar,145,130,108,lambda x,y:x<2 and y<2)
# center top-left pixel original array
d.rectangle((145,130,253,238),outline=O,width=7)
d.rectangle((145,130,361,346),outline=G,width=7)
t(d,(425,590),'左上角半径1：4格，不是9格',38,G,'mt')
save(i,'10-clipped-window.png','边缘窗口截断与真实除数处理')
# 11 local mean maps actual, selected crop and same width
i,d=c(1120,'局部平均值就是一幅模糊的图')
for j,(a,l) in enumerate(((m41,'41 × 41 均值'),(m101,'101 × 101 均值'))):
 y=100+510*j;t(d,(35,y),l,38);paste(i,a[crop],75,y+60,700,416)
save(i,'11-mean-maps.png','两种窗口的实际局部平均响应')
# 12 one actual row intensity vs local threshold, zoom
i,d=c(650,'阈值随附近的纸面亮度变化')
l,t0,pw,ph=100,125,710,335
for val in (0,128,255):
 y=t0+ph*(1-val/255);line(d,[(l,y),(l+pw,y)],GRID,3);t(d,(l-10,y),val,36,INK,'rm')
xs=np.arange(im.shape[1]);rowid=181
for arr,col in ((im[rowid],INK),(.86*m41[rowid],G),(np.full(im.shape[1],128),O)):
 line(d,[(l+pw*x/(len(xs)-1),t0+ph*(1-v/255)) for x,v in zip(xs,arr)],col,5)
t(d,(425,490),'x：该书页第182行',36,INK,'mt')
for j,(name,col) in enumerate((('原灰度',INK),('局部阈值',G),('全局阈值',O))):
 xx=30+280*j;line(d,[(xx,585),(xx+40,585)],col,6);t(d,(xx+47,562),name,36,col)
save(i,'12-threshold-profile.png','第182行实际原灰度、局部阈值与全局128对比')
# 13 failure mode
i,d=c(1120,'窗口过小，粗笔画内部会漏掉')
for j,(out,label) in enumerate(((small_bw,'5 × 5 窗口'),(local_bw,'41 × 41 窗口'))):
 y=96+j*510;t(d,(35,y),label,38);paste(i,out[crop],75,y+64,700,416)
save(i,'13-small-window.png','同输入同阈值系数下局部窗口不足的实际反例')
# 14 cost: exact operations, not timings; log-free compare two rows and table.
i,d=c(625,'直接读取像素 vs 查前缀表')
t(d,(35,112),'完整窗口',36);t(d,(350,112),'直接读取',36);t(d,(665,112),'表项读取',36,INK,'mt')
for j,k in enumerate((3,15,41,101)):
 y=180+j*90
 line(d,[(35,y-10),(815,y-10)],GRID,3)
 t(d,(35,y),f'{k} × {k}',39);t(d,(430,y),f'{k*k:,}',39,O,'mt');t(d,(665,y),'4',39,G,'mt')
t(d,(425,575),'已建表，仅比较单次求和读取数',36,INK,'mt')
save(i,'14-read-count.png','窗口变大时直接读取数平方增长，前缀读取数不变')
# 15 numeric range
i,d=c(570,'积分表可能比像素大得多')
for j,(name,n,col) in enumerate((('1920 × 1080',1920*1080*255,G),('3840 × 2160',3840*2160*255,G),('7680 × 4320',7680*4320*255,O))):
 y=115+j*118;t(d,(36,y),name,38)
 t(d,(790,y+48),f'{n:,}',38,col,'rt')
 line(d,[(35,y+98),(815,y+98)],GRID,3)
t(d,(425,505),'32位有符号最大值 2,147,483,647',36,INK,'mt')
save(i,'15-integer-range.png','全白图前缀最大累加值与整数范围')
# verify every rectangle in tiny A (number: C(H+1,2)*C(W+1,2))
cases=0
for y0 in range(ar.shape[0]):
 for y1 in range(y0+1,ar.shape[0]+1):
  for x0 in range(ar.shape[1]):
   for x1 in range(x0+1,ar.shape[1]+1):
    assert query(S,x0,y0,x1,y1)==ar[y0:y1,x0:x1].sum();cases+=1
# Verify image mean direct at sample points; cross-check entirety against scipy convolution.
from scipy.signal import convolve2d
ones=np.ones_like(im,dtype=np.int64)
checks={}
for k,computed in ((5,m5),(41,m41),(101,m101)):
 ref=convolve2d(im.astype(np.int64),np.ones((k,k),dtype=np.int64),mode='same',boundary='fill')/convolve2d(ones,np.ones((k,k),dtype=np.int64),mode='same',boundary='fill')
 checks[str(k)]=float(np.max(abs(ref-computed)));assert checks[str(k)]==0
p=P/'originals/photos/principia.jpg';j=Image.open(p);meta.append(dict(path=p.relative_to(P).as_posix(),width=j.width,height=j.height,min_font_px=None,role='1687原书扉页数字扫描，公有领域，原文件',sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
res=dict(grid=ar.tolist(),prefix=S.tolist(),query=rect,sum=v,all_rect_checks=cases,direct_convolution_max_diff=checks,source_size=raw.shape[::-1],global_cut=128,local_factor=.86,blank_patches=[float(im[y0:y1,x0:x1].mean()) for x0,y0,x1,y1 in boxes],black_pixel_counts={"global":int((global_bw==0).sum()),"local41":int((local_bw==0).sum()),"local5":int((small_bw==0).sum())},numpy=np.__version__)
(P/'experiment.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');print(res)
