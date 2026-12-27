"""Generate, decode and measure actual PNG files with controlled filter and zlib settings."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json,hashlib,struct,zlib,sys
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
names=['None','Sub','Up','Average','Paeth','Adaptive']
enc=P/'originals/encoded';enc.mkdir(exist_ok=True)
def paeth(a,b,c):
 p=a+b-c;da=abs(p-a);db=abs(p-b);dc=abs(p-c)
 return np.where((da<=db)&(da<=dc),a,np.where(db<=dc,b,c))
def all_filters(row,prev,bpp):
 a=np.pad(row,(bpp,0))[:-bpp];b=prev;c=np.pad(prev,(bpp,0))[:-bpp]
 pred=[np.zeros_like(row),a,b,(a+b)//2,paeth(a,b,c)]
 return [(row-p)&255 for p in pred]
def score(r):return int(np.minimum(r,256-r).sum())
def chunk(k,contents):return struct.pack('>I',len(contents))+k+contents+struct.pack('>I',zlib.crc32(k+contents)&0xffffffff)
def png(arr,k):
 h,w=arr.shape[:2];bpp=1 if arr.ndim==2 else arr.shape[2];ct=0 if bpp==1 else 2
 rows=arr.reshape(h,w*bpp).astype(np.int32)
 raw=[];res=[];chosen=[];prev=np.zeros(w*bpp,dtype=np.int32)
 for row in rows:
  filt=all_filters(row,prev,bpp);ft=min(range(5),key=lambda k:score(filt[k])) if k==5 else k
  v=filt[ft].astype('uint8');raw.append(bytes([ft])+v.tobytes());res.append(v);chosen.append(ft);prev=row
 un=b''.join(raw);compressed=zlib.compress(un,9)
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,ct,0,0,0))+chunk(b'IDAT',compressed)+chunk(b'IEND',b'')
 return out,np.array(res).reshape(arr.shape),chosen,len(un),len(compressed)
yy,xx=np.mgrid[:256,:256]
gradient=np.clip(np.rint(128+60*np.sin(xx/41)+55*np.cos(yy/39)),0,255).astype('uint8')
vertical=np.tile(np.arange(256,dtype='uint8')[:,None],(1,256))
rng=np.random.default_rng(20261227)
noise=rng.integers(0,256,(256,256),dtype='uint8')
photo=np.array(Image.open(P/'originals/photos/earthrise.jpg').convert('RGB').resize((256,256),Image.Resampling.LANCZOS))
arrs={'gradient':gradient,'vertical':vertical,'noise':noise,'earthrise':photo}
results={};residual={};channels={}
for name,arr in arrs.items():
 results[name]={};residual[name]={};channels[name]={}
 for k,filter_name in enumerate(names):
  pngbytes,res,chosen,raw_count,comp_count=png(arr,k)
  file=enc/f'{name}-{filter_name.lower()}.png';file.write_bytes(pngbytes)
  with Image.open(file) as im:decoded=np.array(im)
  assert np.array_equal(decoded,arr), (name,filter_name)
  results[name][filter_name]=dict(bytes=len(pngbytes),idat_bytes=comp_count,raw_scanline_bytes=raw_count,filter_counts={nm:chosen.count(j) for j,nm in enumerate(names[:5])},png_sha256=hashlib.sha256(pngbytes).hexdigest(),pixel_sha256=hashlib.sha256(arr.tobytes()).hexdigest(),decoded_exact=True)
  residual[name][filter_name]=res
  channels[name][filter_name]=chosen
print({a:{n:r['bytes'] for n,r in z.items()} for a,z in results.items()})
def paste(i,arr,x,y,w,h=None):
 im=Image.fromarray(arr).convert('RGB');im=im.resize((w,h or w),Image.Resampling.NEAREST);i.paste(im,(x,y))
def rview(arr):
 # signed modulo residual: zero=128 gray; direct re-centering byte values into signed convention
 return ((arr.astype(np.int32)+128)%256).astype('uint8')
# actual opening comparison
i,d=c(690,'同一张图片，不同的PNG大小')
best=min(names,key=lambda n:results['gradient'][n]['bytes']);no=results['gradient']['None']['bytes'];small=results['gradient'][best]['bytes']
for x,filter_name in [(45,'None'),(445,best)]:
 p=enc/f'gradient-{filter_name.lower()}.png';decoded=np.array(Image.open(p));paste(i,decoded,x,165,360)
 t(d,(x+180,105),filter_name,40,G,'mt');t(d,(x+180,555),f"{results['gradient'][filter_name]['bytes']:,} 字节",38,INK,'mt')
t(d,(425,650),'两张PNG解码后的65536像素逐一相等',36,G,'ms')
save(i,'01-equal-pixels.png','实际磁盘PNG文件解码并同图比较，总字节数')
i,d=c(720,'PNG先做过滤，然后才压缩')
for y,label,text0,col in [(120,'原始扫描行','65,536 个灰度字节',G),(315,'逐行过滤','65,792 字节（含256类型字节）',B),(510,'DEFLATE + zlib封装','长度随过滤结果改变',O)]:
 d.rounded_rectangle((45,y,805,y+140),radius=15,fill=WHITE,outline=col,width=4);t(d,(425,y+25),label,42,col,'mt');t(d,(425,y+78),text0,36,INK,'mt')
 if y<500:a(d,(425,y+140),(425,y+190),INK)
save(i,'02-pipeline.png','固定尺寸扫描行字节数不减少，过滤类型开销与压缩阶段区分')
def draw_row(d,y,values,color=G,x0=45,step=126):
 for j,v in enumerate(values):
  x=x0+j*step;d.rectangle((x,y,x+step-6,y+78),fill=WHITE,outline=color,width=3);t(d,(x+(step-6)/2,y+39),str(v),40,color,'mm')
example=[100,102,104,106,108,110];sub=[100,2,2,2,2,2]
i,d=c(495,'用与左邻的差代替原始数值')
t(d,(45,105),'原始行',36,G);draw_row(d,160,example)
t(d,(45,280),'Sub过滤后',36,B);draw_row(d,335,sub,B)
save(i,'03-sub.png','6字节单通道示例,首字节左邻按0')
i,d=c(680,'解码时，把差值再加回去')
t(d,(45,100),'收到的过滤行',36,B);draw_row(d,155,sub,B)
for j,k in enumerate(example):
 x=45+j*126+60
 if j:a(d,(x,255),(x,320),O)
t(d,(45,318),'逐字节恢复',36,G);draw_row(d,380,example)
for j in range(5):a(d,(105+j*126+12,490),(105+(j+1)*126-12,490),G,4)
t(d,(425,555),'先恢复左侧，再处理下一字节',36,G,'ms')
t(d,(425,630),'例如：102 + 2 = 104',38,INK,'ms')
save(i,'04-reverse.png','解码依赖已恢复的左字节，不损失信息')
i,d=c(465,'负差值取模后，仍可无损还原')
t(d,(40,120),'原始：从250降到5',42,G)
t(d,(40,210),'(5 − 250) mod 256 = 11',40,O)
t(d,(40,310),'(250 + 11) mod 256 = 5',40,B)
save(i,'05-modulo.png','PNG8位字节模256可逆而非截断')
i,d=c(660,'平滑渐变经过Sub后变成残差')
for x,arr,label in [(45,gradient,'原灰度图'),(445,rview(residual['gradient']['Sub']),'Sub残差显示')]:
 t(d,(x+180,112),label,38,G,'mt');paste(i,arr,x,170,360)
t(d,(425,585),'灰色128表示残差0，非解码后的图片',36,INK,'ms')
save(i,'06-sub-residual.png','实际渐变Sub残差，居中显示且原图不变')
i,d=c(660,'纵向渐变：Up残差只有0或1')
for x,arr,label in [(45,vertical,'原灰度图'),(445,rview(residual['vertical']['Up']),'Up残差显示')]:
 t(d,(x+180,112),label,38,G,'mt');paste(i,arr,x,170,360)
t(d,(425,585),'灰色128表示残差0，非解码后的图片',36,INK,'ms')
save(i,'07-up.png','纵向渐变、上邻差，真实完整残差')
i,d=c(720,'Paeth从三个已知邻居中挑一个')
# a=105,b=110,c=100,x=116,p=115, closest b=110, residual6
for x,y,v,label0,col in [(235,150,100,'左上 c',G),(425,150,110,'上 b',G),(235,340,105,'左 a',G),(425,340,116,'当前 x',O)]:
 d.rectangle((x,y,x+170,y+150),fill=WHITE,outline=col,width=4);t(d,(x+85,y+35),label0,36,col,'mt');t(d,(x+85,y+90),v,44,col,'mt')
t(d,(45,535),'p = 105 + 110 − 100 = 115',38,INK)
t(d,(45,610),'最接近115的是110，残差 = 6',38,O)
save(i,'08-paeth.png','三邻域Paeth预测取离p最近的真实邻居')
i,d=c(720,'RGB过滤处理的是字节，不是像素整体')
t(d,(45,108),'第一像素',36,G);t(d,(455,108),'第二像素',36,G)
for j,(v,c0) in enumerate(zip([10,20,30,12,21,33],['#b94437','#25795e','#326f98']*2)):
 x=45+j*126;d.rectangle((x,165,x+120,275),fill=c0);t(d,(x+60,220),str(v),40,WHITE,'mm')
for j,c0 in enumerate(['#b94437','#25795e','#326f98']):
 x1=105+j*126;x2=x1+378;y=320+j*58;a(d,(x1,y),(x2,y),c0,5)
t(d,(45,530),'Sub残差',38,B);draw_row(d,585,[10,20,30,2,1,3],B)
save(i,'09-rgb.png','8bit RGB bpp=3，按相邻像素对应字节预测')
def bars(name,title,n,role):
 data=results[name];mx=max(v['bytes'] for v in data.values());i,d=c(785,title)
 for j,(nm,val) in enumerate(data.items()):
  y=120+j*104;t(d,(45,y),nm,36,INK)
  d.rectangle((235,y+8,235+385*val['bytes']/mx,y+64),fill=G if val['bytes']==min(x['bytes'] for x in data.values()) else B)
  t(d,(810,y+35),f"{val['bytes']:,} B",36,INK,'rm')
 save(i,n,role)
bars('gradient','渐变图：六种策略的真实文件大小','10-gradient-sizes.png','六种路径实际完整PNG字节数')
bars('vertical','纵向渐变：方向改变，结果也变','11-vertical-sizes.png','纵向样本真实6种PNG大小')
i,d=c(665,'真实照片的输入：256×256 RGB')
paste(i,photo,175,120,500)
save(i,'12-photo-input.png','Earthrise实际256×256输入的最近邻放大，以便看清；原图缩小使用Lanczos')
bars('earthrise','真实照片：六种路径的PNG文件大小','13-photo-sizes.png','真实照片固定与自适应过滤实际完整文件大小')
i,d=c(750,'随机噪声：差分之后仍然杂乱')
paste(i,noise,45,155,360);paste(i,rview(residual['noise']['Sub']),445,155,360)
t(d,(225,108),'原灰度图',36,G,'mt');t(d,(625,108),'Sub残差',36,B,'mt')
t(d,(225,548),'None PNG',36,INK,'mt');t(d,(625,548),'Sub PNG',36,INK,'mt');t(d,(225,600),f"{results['noise']['None']['bytes']:,} B",38,INK,'mt');t(d,(625,600),f"{results['noise']['Sub']['bytes']:,} B",38,INK,'mt')
t(d,(425,718),'固定种子均匀随机样本，实际编码',36,INK,'ms')
save(i,'14-noise.png','噪声原图及实际差值，缺少可利用相关性')
p=P/'originals/photos/earthrise.jpg';im=Image.open(p)
meta.append(dict(path=str(p.relative_to(P)),width=im.width,height=im.height,author='NASA/Bill Anders',license='Public Domain NASA',source='https://commons.wikimedia.org/wiki/File:NASA-Apollo8-Dec24-Earthrise.jpg',sha256=hashlib.sha256(p.read_bytes()).hexdigest(),role='1968年12月24日地出照片，保留Commons发布版；用于实际缩放编码实验'))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(P/'experiment.json').write_text(json.dumps(dict(zlib_version=zlib.ZLIB_RUNTIME_VERSION,python=sys.version.split()[0],seed=20261227,level=9,results=results),ensure_ascii=False,indent=2)+'\n')
