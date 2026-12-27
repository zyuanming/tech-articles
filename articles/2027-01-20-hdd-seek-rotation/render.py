"""Toy HDD latency and queued seek comparison, not a device benchmark."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fractions import Fraction as F
import math,json,hashlib
P=Path(__file__).parent;A=P/'assets';A.mkdir(exist_ok=True)
W=850;BG='#f5f2e8';INK='#26382f';G='#25795e';O='#bf6433';B='#326f98';GRID='#cedbd2';WHITE='#fffefa';SILVER='#e1e7e5';LG='#daeadf'
def f(s=36):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2)
def t(d,p,s,z=36,col=INK,anchor=None):d.text(p,str(s),font=f(z),fill=col,anchor=anchor)
def c(h,title):
 i=Image.new('RGB',(W,h),BG);d=ImageDraw.Draw(i);t(d,(35,25),title,44,G);return i,d
def l(d,pts,col=INK,w=5):d.line(pts,fill=col,width=w)
def a(d,p,q,col=G,w=5):
 l(d,[p,q],col,w);ang=math.atan2(q[1]-p[1],q[0]-p[0]);d.polygon([q,(q[0]-18*math.cos(ang-.45),q[1]-18*math.sin(ang-.45)),(q[0]-18*math.cos(ang+.45),q[1]-18*math.sin(ang+.45))],fill=col)
def dot(d,p,col=G,r=8):d.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),fill=col)
meta=[]
def save(i,n,role):
 i.save(A/n,optimize=True);meta.append(dict(path='assets/'+n,width=i.width,height=i.height,min_font_px=36,role=role))
rpm=7200;rev=F(60000,rpm);lat=rev/2;seek=F(17,2);transfer=F(4096,100000);total=seek+lat+transfer
# actual manufacturer typical seek, rotational mean theory; assumed transfer
i,d=c(640,'读4 KiB，数据传输反而很短')
x,y,ww=45,153,760;pos=x
for v,col in ((seek,O),(lat,B),(transfer,G)):
 w=float(v/total)*ww;d.rectangle((pos,y,pos+w,y+80),fill=col);pos+=w
l(d,[(x,y+103),(x+ww,y+103)],INK,3)
for j,(v,label,col) in enumerate(((seek,'平均寻道（手册）',O),(lat,'平均旋转（理论）',B),(transfer,'传输（假设速率）',G))):
 yy=290+j*80;d.rectangle((45,yy+4,82,yy+42),fill=col);t(d,(100,yy),label,36);t(d,(800,yy),f'{float(v):.3f} ms',38,col,'rt')
t(d,(425,600),f'合计示意：{float(total):.3f} ms',40,G,'ms')
save(i,'01-latency.png','具体4KiB读的模型时间比例；规格均值、理论和假设区分')
# disk structure top view, sketch
i,d=c(710,'圆形磁道、磁道上的扇区')
cx,cy=320,365
d.ellipse((90,135,550,595),fill=SILVER,outline=INK,width=5)
for r in (80,120,160,200):d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=B,width=4)
# highlight one track segment, ring width 26
pts=[(cx+174*math.cos(math.radians(th)),cy+174*math.sin(math.radians(th))) for th in range(-70,-18)]
pts += [(cx+148*math.cos(math.radians(th)),cy+148*math.sin(math.radians(th))) for th in range(-19,-71,-1)]
d.polygon(pts,fill=O);dot(d,(cx,cy),INK,20)
# arm pivot end relative to track – schematic
l(d,[(720,500),(478,390)],INK,30);dot(d,(720,500),B,30);dot(d,(478,390),G,14)
a(d,(675,188),(420,233),O);t(d,(680,140),'扇区',36,O,'mt')
a(d,(90,620),(132,435),B);t(d,(115,640),'磁道',36,B,'mt')
a(d,(720,630),(478,390),G);t(d,(720,652),'磁头',36,G,'mt');t(d,(720,385),'臂',36,INK,'mt');a(d,(705,430),(653,470),INK)
save(i,'02-platter.png','盘面磁道和扇区区别、磁头与臂粗略位置示意')
# seek axis track movement
i,d=c(525,'磁头必须先寻到目标磁道')
for j,x in enumerate((95,200,305,410,515,620,725)):
 l(d,[(x,135),(x,340)],GRID,4)
dot(d,(200,240),G,22);dot(d,(620,240),O,22);a(d,(225,240),(595,240),G,9)
t(d,(200,370),'起点',40,G,'mt');t(d,(620,370),'目标',40,O,'mt')
t(d,(425,460),'径向移动示意，不是实际机械直线路径',36,INK,'mt')
save(i,'03-seek.png','径向寻道目标与距离；不暗示读写臂直线机械运动')
# rotation target quarter
i,d=c(645,'磁头到了，扇区还没转到')
cx,cy=360,340;r=190
d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=SILVER,outline=INK,width=5)
d.ellipse((cx-145,cy-145,cx+145,cy+145),outline=B,width=4)
dot(d,(cx,cy),INK,18)
# sector starts at left; clockwise 90 degrees => top
dot(d,(cx-145,cy),O,22);dot(d,(cx,cy-145),G,18)
d.arc((cx-145,cy-145,cx+145,cy+145),180,270,fill=O,width=9)
a(d,(cx-40,cy-142),(cx-6,cy-145),O)
t(d,(40,cy-100),'目标扇区',36,O);a(d,(150,cy-52),(cx-160,cy-5),O)
t(d,(585,150),'磁头',36,G);a(d,(575,192),(cx+20,cy-145),G)
t(d,(425,566),'顺时针转 1/4 圈，约 2.083 ms',38,INK,'mt')
save(i,'04-rotation.png','同一磁道顺时针旋转四分之一圈的等待示意')
# rpm values
i,d=c(680,'转速越高，平均旋转等待越短')
speeds=(5400,7200,10000,15000)
for j,n in enumerate(speeds):
 yy=130+j*116;v=F(30000,n);t(d,(35,yy),f'{n} RPM',36)
 d.rectangle((240,yy-1,240+float(v/F(30000,5400))*360,yy+62),fill=B)
 t(d,(800,yy+30),f'{float(v):.2f} ms',38,INK,'rm')
t(d,(425,637),'均匀随机到达：平均半圈',36,INK,'ms')
save(i,'05-rpm.png','不同转速理论平均 rotational latency，不代表各型号实测')
# sequential random model
n=16;seq=seek+lat+n*transfer;rnd=n*total
i,d=c(695,'同样64 KiB，一次定位还是16次')
for j,(caption,v,st,ro,tx) in enumerate((('连续块：一次定位',seq,seek,lat,n*transfer),('分散块：十六次定位',rnd,n*seek,n*lat,n*transfer))):
 y=120+j*230;t(d,(45,y),caption,38);pos=45
 for val,col in ((st,O),(ro,B),(tx,G)):
  ww=float(val/rnd)*745;d.rectangle((pos,y+65,pos+ww,y+127),fill=col);pos+=ww
 t(d,(45,y+151),f'{float(v):.3f} ms',40,INK)
for j,(name,col) in enumerate((('寻道',O),('旋转',B),('传输',G))):
 xx=90+245*j;d.rectangle((xx,610,xx+35,646),fill=col);t(d,(xx+50,604),name,36)
save(i,'06-sequential-random.png','固定假设模型16次4KiB对比连续64KiB，条长同一时间尺度')
# scheduling toy
start=50;req=[130,20,160,55,90,5]
fifo=[start]+req
rem=req.copy();p=start;sstf=[p]
while rem:
 q=min(rem,key=lambda q:(abs(q-p),q));rem.remove(q);p=q;sstf.append(p)
look=[start]+sorted(q for q in req if q>=start)+sorted((q for q in req if q<start),reverse=True)
def distances(s):return [abs(r-l) for l,r in zip(s,s[1:])]
def dist(s):return sum(distances(s))
# queue order
i,d=c(500,'六个请求已经在等待')
for j,r in enumerate(req):
 x=83+j*136;d.rounded_rectangle((x-58,145,x+58,260),radius=12,fill=WHITE,outline=G,width=4);t(d,(x,201),r,44,G,'mm');t(d,(x,278),j+1,36,INK,'mt')
t(d,(425,370),'初始磁道 50，数字是假想磁道编号',36,INK,'mt')
t(d,(425,438),'按到达顺序排队，随后决定服务次序',36,INK,'mt')
save(i,'07-queue.png','固定请求队列与磁头当前编号，不是现实LBA')
def pathfig(seq,name,title,role):
 i,d=c(880,title);lft=70;top=158;pw=490;dy=95
 for v in (0,90,180):
  x=lft+pw*v/180;l(d,[(x,top-12),(x,top+6*dy+15)],GRID,3);t(d,(x,110),v,36,INK,'mt')
 t(d,(645,105),'磁道',36,G,'mt');t(d,(780,105),'移动',36,O,'mt')
 for j,q in enumerate(seq):
  y=top+j*dy
  l(d,[(lft,y),(lft+pw,y)],GRID,2)
  p=(lft+pw*q/180,y)
  if j:
   prev=(lft+pw*seq[j-1]/180,top+(j-1)*dy);a(d,prev,p,B,5)
   t(d,(780,y),f'+{abs(q-seq[j-1])}',36,O,'mm')
  else:t(d,(780,y),'起点',36,INK,'mm')
  dot(d,p,G,9);t(d,(645,y),q,36,INK,'mm')
 t(d,(425,817),f'总移动 = {dist(seq)} 个磁道编号单位',38,G,'mt')
 save(i,name,role)
pathfig(fifo,'08-fifo.png','先到先服务：来回跑','FIFO实际队列路径和每次编号差')
pathfig(sstf,'09-sstf.png','先选当前距离最近的请求','SSTF实际贪心选择（同距挑小号）')
pathfig(look,'10-look.png','先沿一个方向服务，再折返','LOOK实际固定初始方向向大号，当前队列耗尽才折返')
# shortest positioning vs seek
Aseek=F(1,2);Arot=F(15,2);Bseek=F(2);Brot=F(1,10)
i,d=c(655,'最近的磁道未必最快读到')
for j,(lab,sv,rv) in enumerate((('A：较近磁道',Aseek,Arot),('B：较远磁道',Bseek,Brot))):
 y=120+j*230;t(d,(45,y),lab,38);pos=45
 for v,col in ((sv,O),(rv,B)):
  w=float(v/8)*745;d.rectangle((pos,y+65,pos+w,y+135),fill=col);pos+=w
 t(d,(45,y+160),f'{float(sv):.1f} + {float(rv):.1f} = {float(sv+rv):.1f} ms',38,INK)
for j,(name,col) in enumerate((('寻道',O),('旋转',B))):
 xx=230+260*j;d.rectangle((xx,598,xx+36,634),fill=col);t(d,(xx+47,592),name,36)
save(i,'11-positioning.png','具体假设A/B定位时间反例；相同转速、不同角度')
# compare independently all requests retained
assert sorted(fifo[1:])==sorted(sstf[1:])==sorted(look[1:])==sorted(req)
for p in sorted((P/'originals/photos').glob('*')):
 if not p.is_file():continue
 im=Image.open(p);im.verify();meta.append(dict(path=p.relative_to(P).as_posix(),width=im.width,height=im.height,min_font_px=None,role='真实硬件原件/历史照片，实际来源见sources.md',sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
res=dict(rpm=rpm,rotation_ms=float(rev),mean_rotation_ms=float(lat),seek_assumed_from_manual_ms=float(seek),transfer_rate_bytes_s=100000000,block_bytes=4096,transfer_ms=float(transfer),total_ms=float(total),seq16_ms=float(seq),rnd16_ms=float(rnd),requests=req,start=start,fifo=fifo,sstf=sstf,look=look,distances={n:dist(x) for n,x in [('fifo',fifo),('sstf',sstf),('look',look)]},legs={n:distances(x) for n,x in [('fifo',fifo),('sstf',sstf),('look',look)]},positioning_example_ms={'A':[float(Aseek),float(Arot)],'B':[float(Bseek),float(Brot)]})
(P/'experiment.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');print(res)
