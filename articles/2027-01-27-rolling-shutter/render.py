"""Ideal row-by-row image exposure simulations; not phone-specific measurements."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json,hashlib
import numpy as np
P=Path(__file__).parent;A=P/'assets';A.mkdir(exist_ok=True)
W=850;BG='#f5f2e8';INK='#26382f';G='#25795e';O='#bf6433';B='#326f98';GRID='#cedbd2';WHITE='#fffefa';LG='#daeadf';BL='#d3e7f3'
def f(s=36):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2)
def t(d,p,s,z=36,col=INK,anchor=None):d.text(p,str(s),font=f(z),fill=col,anchor=anchor)
def c(h,title):
 i=Image.new('RGB',(W,h),BG);d=ImageDraw.Draw(i);t(d,(35,25),title,44,G);return i,d
def l(d,pts,col=INK,w=5):d.line(pts,fill=col,width=w)
def a(d,p,q,col=G,w=5):
 l(d,[p,q],col,w);ang=math.atan2(q[1]-p[1],q[0]-p[0]);d.polygon([q,(q[0]-18*math.cos(ang-.45),q[1]-18*math.sin(ang-.45)),(q[0]-18*math.cos(ang+.45),q[1]-18*math.sin(ang+.45))],fill=col)
meta=[]
def save(i,n,role):
 i.save(A/n,optimize=True);meta.append(dict(path='assets/'+n,width=i.width,height=i.height,min_font_px=36,role=role))
H=240;M=360;Y,X=np.mgrid[:H,:M];T=.020;V=5000.;dt=T/(H-1);E=.001
def starts(T0,reverse=False):
 y=np.arange(H)/(H-1)
 return (1-y if reverse else y)*T0
def sample_rows(obj,ts,exposure,samples=41):
 return np.mean([obj(ts[:,None]+(i+.5)*exposure/samples) for i in range(samples)],axis=0)
def barobj(t,v=V):return np.abs(X-(80+v*t))<12
def bar(t=T,e=E,reverse=False,v=V,glob=False):return sample_rows(lambda ti:barobj(ti,v),np.full(H,t/2) if glob else starts(t,reverse),e)
def rotorobj(t,hz=20):
 xx=X-180;yy=120-Y;radius=np.hypot(xx,yy);angle=np.arctan2(yy,xx);theta=2*np.pi*hz*t
 dist=(angle-theta+np.pi/3)%(2*np.pi/3)-np.pi/3
 return ((radius<100)&(radius>18)&(np.abs(dist)<.13))|(radius<=18)
def rotor(t=T,e=E,hz=20,glob=False):return sample_rows(lambda ti:rotorobj(ti,hz),np.full(H,t/2) if glob else starts(t),e)
def paste(i,mask,x,y,w,h=None):
 bg=np.array([239,244,241]);fg=np.array([39,81,110]);im=Image.fromarray(np.uint8(bg[None,None,:]*(1-mask[:,:,None])+fg[None,None,:]*mask[:,:,None]+.5));im=im.resize((w,h or int(w*H/M)),Image.Resampling.BILINEAR);i.paste(im,(x,y))
def pair(title,left,right,l1,l2,name,role,footer):
 i,d=c(555,title);t(d,(225,105),l1,36,G,'mt');t(d,(625,105),l2,36,G,'mt');paste(i,left,45,165,360);paste(i,right,445,165,360);d.rectangle((45,165,405,405),outline=GRID,width=3);d.rectangle((445,165,805,405),outline=GRID,width=3);t(d,(425,520),footer,36,INK,'ms');save(i,name,role)
g=bar(glob=True);rr=bar()
pair('同一根横移的竖条，会被拍斜吗？',g,rr,'全局同时曝光','逐行错时曝光','01-moving-bar.png','同速度同曝光，实际global与rolling模型','模拟：首末行起曝间隔20 ms，每行曝光1 ms')
# timelines: selected 0, middle, last row time. x time 0..22ms.
i,d=c(795,'曝光时长相同，开始时刻可以不同')
x0=165;scale=26
for j,label in enumerate(('全局快门','卷帘快门')):
 y0=127+j*280;t(d,(45,y0),label,42,G)
 for k,(nm,t0) in enumerate(zip(('顶','中','底'),(10,10,10) if j==0 else (0,10,20))):
  y=y0+65+k*58;t(d,(60,y+21),nm,36,INK,'lm');l(d,[(x0,y+20),(x0+22*scale,y+20)],GRID,3);d.rectangle((x0+t0*scale,y,x0+(t0+1)*scale,y+42),fill=G if j==0 else O)
 for k in (0,5,10,15,20):t(d,(x0+k*scale,y0+246),str(k),36,INK,'mt')
t(d,(425,760),'横轴毫秒；每条彩色段长度均1 ms',36,INK,'ms')
save(i,'02-timing.png','选择顶中底三行的曝光起始不同但曝光时长一致；全局同起始')
i,d=c(745,'最后一行记录的位置已向右移100 px')
# actual midpoint geometric centers, not quantized display
x0=180;scale=4.0
for j,k in enumerate((0,60,120,180,239)):
 y=135+j*90;value=80+V*(k*dt+E/2)
 t(d,(35,y),str(k)+'行',36,INK);l(d,[(x0,y+27),(x0+450,y+27)],GRID,3);d.ellipse((x0+(value-80)*scale-10,y+17,x0+(value-80)*scale+10,y+37),fill=O);t(d,(790,y+20),f'{value:.1f}',36,INK,'rm')
t(d,(425,650),'点位置：相对初始 x=80 的位移',36,INK,'ms');t(d,(425,715),'右侧数字：曝光中点的绝对 x（px）',36,INK,'ms')
save(i,'03-row-centers.png','用精确行时间和运动速度计算五行位置，首末差100px')
pair('缩短曝光时间，形变依然存在',bar(e=.010),rr,'每行曝光10 ms','每行曝光1 ms','04-exposure.png','保持扫描起始差20ms与速度5000px/s，曝光导致不同模糊','曝光期间移动50 / 5 px；斜率不变')
pair('扫描更快，歪斜自然减轻',rr,bar(t=.005),'首末行起曝间隔20 ms','首末行起曝间隔5 ms','05-readout.png','相同运动和曝光，T变化导致首末行100/25px位移','模拟：首末行位置差100 px / 25 px')
pair('只反转扫描方向，倾斜也会反过来',rr,bar(reverse=True),'从上到下','从下到上','06-reverse.png','同一横向移动，反转逐行扫描后斜率反号','模拟：同一速度、曝光、20 ms时差')
fg=rotor(glob=True);fr=rotor()
pair('真正笔直的三片叶，逐行拍成曲线',fg,fr,'全局同时曝光','逐行错时曝光','07-rotor.png','同一理想三叶旋转体的全局及逐行曝光实算','20圈/秒；首末行起曝间隔20 ms，曝光1 ms')
i,d=c(645,'不同时刻的叶片，被不同扫描行记录')
for j,k in enumerate((60,120,180)):
 x=45+j*260;t(d,(x+120,110),f'第{k}行',36,G,'mt');tm=k*dt+E/2
 im=rotorobj(np.full((H,1),tm)).astype(float);paste(i,im,x,165,245)
 y=165+k/H*(245*H/M);l(d,[(x,y),(x+245,y)],O,4)
 t(d,(x+120,355),f'{tm*1000:.1f} ms',36,INK,'mt')
t(d,(425,455),'橙线：在这一时刻取相应图像行',36,INK,'mt');t(d,(425,540),'实际模拟对每行积分，不是只拼三张图',36,G,'mt')
save(i,'08-row-samples.png','三行准确曝光中点的完整旋转对象快照与选中行')
pair('速度变了，叶片变形也不同',rotor(hz=5),fr,'5圈/秒','20圈/秒','09-speed.png','仅改变角速度，首末行角度差36/144度','模拟：首末行曝光中点相差36° / 144°')
# flash model: exposure intervals containing time 12ms, half-open
flash=.012;fe=.004;s=starts(T);hit=(s<=flash)&(flash<s+fe);fl=np.tile(hit[:,None],(1,M)).astype(float)
glob_hit=np.full((H,M),1.,dtype=float)
i,d=c(745,'短促的闪光只落进部分行的曝光窗口')
for j,k in enumerate((0,60,120,180,239)):
 y=128+j*94;x0=170;scale=25;start=s[k]*1000;t(d,(40,y+20),f'{k}行',36,INK,'lm');l(d,[(x0,y+20),(x0+24*scale,y+20)],GRID,3);d.rectangle((x0+start*scale,y,x0+(start+4)*scale,y+40),fill=G if hit[k] else B)
l(d,[(170+12*25,119),(170+12*25,128+4*94+42)],O,5);
for k in (0,4,8,12,16,20,24):t(d,(170+k*25,570),str(k),36,INK,'mt')
t(d,(470,680),'闪光时刻 12 ms',36,O,'mt')
save(i,'10-flash-timing.png','4ms各行曝光窗口与12ms瞬间闪光的时间关系')
# brighter when light hit, invert mask so fg dark in missed rows
pair('一次闪光，为什么只亮了一截画面？',1-glob_hit,1-fl,'全局4 ms包住闪光','逐行曝光4 ms','11-flash.png','同一个瞬时闪光，全局全亮，卷帘仅48行','模拟：逐行第96–143行（共48行）记录闪光')
photos={'fan.jpg':('Rolling_shutter.jpg','Arjot','CC BY-SA 4.0','2020手机拍吊扇的卷帘快门变形例'),
'propeller.jpg':('Turboprop_Rolling_Shutter.jpg','Richmilliron','CC BY-SA 3.0','2011手机照片螺旋桨弯曲；EXIF 1/1335 s'),
'fence.jpg':('Rolling_Shutter_Effect_at_Afton_Down,_21_August_2018.jpg','BrayLockBoy','CC BY-SA 4.0','2018车窗近景栅栏倾斜，距离较远景物变化不明显'),
'lightning.jpg':('Lightning_rolling_shutter.jpg','Kalleboo','CC BY-SA 3.0','闪电影像横向亮度断层，2006年EXIF')}
for name,(src,author,license,role0) in photos.items():
 p=P/'originals/photos'/name;im=Image.open(p);meta.append(dict(path=str(p.relative_to(P)),width=im.width,height=im.height,role=role0,source='https://commons.wikimedia.org/wiki/File:'+src,author=author,license=license,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
models={'bar_global':g,'bar_rolling':rr,'bar_long_exposure':bar(e=.010),'bar_fast_scan':bar(t=.005),'bar_reverse':bar(reverse=True),'rotor_global':fg,'rotor_rolling':fr,'rotor_slow':rotor(hz=5),'flash_rolling':fl}
(P/'experiment.json').write_text(json.dumps(dict(rows=H,width=M,row_start_span_s=T,row_interval_s=dt,speed_px_s=V,exposure_s=E,centers={str(k):80+V*(k*dt+E/2) for k in (0,60,120,180,239)},row_shift_px=V*T,fast_scan_shift_px=V*.005,blur_span_px=[V*.001,V*.010],rotation_delta_deg=[360*5*T,360*20*T],flash_s=flash,flash_exposure_s=fe,flash_hit_rows=np.flatnonzero(hit).tolist(),samples=41,arrays={k:{'float64_sha256':hashlib.sha256(np.ascontiguousarray(v,dtype='<f8').tobytes()).hexdigest(),'sum':float(v.sum())} for k,v in models.items()}),ensure_ascii=False,indent=2)+'\n')
