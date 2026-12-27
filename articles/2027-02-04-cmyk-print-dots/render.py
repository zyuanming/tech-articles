"""Idealized three-band CMYK/AM halftone model and original illustration; not a calibrated print simulation."""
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
CY='#009cc6';MA='#d22a86';YE='#efd026';BK='#26302d'
def tolin(v):return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def tosrgb(v):return np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,0)**(1/2.4)-.055)
def out(v):return Image.fromarray(np.uint8(np.clip(tosrgb(v),0,1)*255+.5))
def place(i,arr,xy,size=None,nearest=False):
 v=out(arr)
 if size:v=v.resize(size,Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS)
 i.paste(v,xy)
def mixture(c,m,y,k):return np.stack([(1-c)*(1-k),(1-m)*(1-k),(1-y)*(1-k)],axis=-1)
def bar(d,x,y,V):
 for j,(v,col) in enumerate(zip(V,['#db4141','#41aa61','#4077d0'])):
  d.rectangle((x+j*110,y,x+j*110+85,y+75),fill=col if v else '#303531');t(d,(x+j*110+42,y+37),['R','G','B'][j],36,WHITE,'mm')
i,d=c(720,'纸不发光：油墨选择性吸收部分光')
for j,(name,ref,co) in enumerate([('青 C 吸收红光',[0,1,1],CY),('品红 M 吸收绿光',[1,0,1],MA),('黄 Y 吸收蓝光',[1,1,0],YE)]):
 yy=130+j*182;d.rounded_rectangle((45,yy+48,435,yy+128),radius=10,fill=co);t(d,(45,yy),name,36,INK);bar(d,465,yy+48,ref)
t(d,(425,692),'理想三波段示意；暗格表示被吸收',36,INK,'ms');save(i,'01-reflectance.png','理想CMY墨吸收不同RGB波段示意，真实油墨有连续光谱')
i,d=c(680,'色墨重叠，得到更多颜色')
cases=[('C+M',[0,0,1]),('M+Y',[1,0,0]),('C+Y',[0,1,0]),('C+M+Y',[0,0,0]),('K',[0,0,0]),('白纸',[1,1,1])]
for j,(lab,rgb) in enumerate(cases):
 x=50+j%3*260;y=140+j//3*240;d.rectangle((x,y,x+230,y+150),fill=tuple(255*v for v in rgb),outline=GRID,width=4);t(d,(x+115,y+170),lab,36,INK,'mt')
t(d,(425,655),'理想吸收模型；现实CMY叠印不一定纯黑',36,INK,'ms');save(i,'02-overlap.png','理想CMY互相重叠的三原色与黑白，K单独提供黑墨')
# exact coverage round-growing dots in each 20×20 cell
p=20;yy,xx=np.mgrid[:p,:p];order=np.argsort(((xx+.5-p/2)**2+(yy+.5-p/2)**2).ravel(),kind='stable');rank=np.empty(p*p,int);rank[order]=np.arange(p*p);rank=rank.reshape(p,p)
patches=[np.tile(rank<round(c*p*p),(4,4)) for c in [.20,.5,.8]]
i,d=c(600,'网点大小改变了油墨覆盖面积')
for j,(a,co) in enumerate(zip(patches,[.2,.5,.8])):
 x=45+j*265;rgb=np.repeat((~a)[...,None],3,axis=-1).astype(float);place(i,rgb,(x,150),(240,240),True);t(d,(x+120,412),f'{a.mean()*100:.0f}%覆盖',36,INK,'mt')
t(d,(425,550),'每格400采样点，中心向外生长',36,INK,'ms');save(i,'03-area.png','实际周期20像素中心生长阈值，覆盖20/50/80%')
i,d=c(700,'白纸和墨点的面积平均产生浅深')
for j,a in enumerate(patches):
 yy=135+j*150;rgb=np.repeat((~a)[...,None],3,axis=-1).astype(float);place(i,rgb,(45,yy),(130,130),True);avg=rgb.mean(axis=(0,1));place(i,np.broadcast_to(avg,(20,20,3)),(210,yy),(130,130),True);t(d,(375,yy+27),f'覆盖{a.mean()*100:.0f}%',36,INK);t(d,(375,yy+80),f'线性平均反射率 {avg[0]:.1f}',36,G)
t(d,(425,675),'理想白纸1、黑墨0；非实测纸墨',36,INK,'ms');save(i,'04-average.png','真实黑白网点数组线性面积平均0.8/0.5/0.2，再转sRGB显示')
# Original illustration generated from shapes and gradients in sRGB, then convert to linear.
IW,IH=720,480;Y,X=np.mgrid[:IH,:IW];v=Y/(IH-1);top=np.array([52,113,170]);bot=np.array([232,181,123]);rgb=np.broadcast_to((top[None,None,:]*(1-v[...,None])+bot[None,None,:]*v[...,None]),(IH,IW,3)).copy()
sun=(X-520)**2+(Y-145)**2<76**2;rgb[sun]=[245,138,38]
horizon=310+22*np.sin(X/70)+13*np.sin(X/31)
lower=Y>horizon;rgb[lower]=np.array([37,130,116])
water=Y>365+12*np.sin(X/35);rgb[water]=np.array([26,89,130])
image=Image.fromarray(np.uint8(rgb+.5));dr=ImageDraw.Draw(image);dr.polygon([(275,355),(275,185),(390,355)],fill='#f6e3b3');dr.polygon([(265,350),(265,236),(196,350)],fill='#e0664d');dr.rectangle((266,190,274,372),fill='#473834');dr.polygon([(185,371),(415,371),(383,399),(220,399)],fill='#653b30')
source=tolin(np.array(image)/255.)
K=1-source.max(axis=2);den=np.maximum(1-K,1e-20);C=np.where(den>1e-10,(1-source[:,:,0]-K)/den,0);M=np.where(den>1e-10,(1-source[:,:,1]-K)/den,0);VY=np.where(den>1e-10,(1-source[:,:,2]-K)/den,0)
cov=np.clip(np.stack([C,M,VY,K]),0,1);assert np.max(abs(mixture(*cov)-source))<1e-12
i,d=c(690,'先设计一张用于实验的彩色图')
i.paste(image,(65,125));t(d,(425,660),'原创数字插画，不是印刷照片',36,INK,'ms');save(i,'05-original.png','实际720×480原创图形插画与渐变，用于四色分解')
i,d=c(800,'同一张图拆成四张油墨覆盖程度图')
for j,name in enumerate(['青 C','品红 M','黄 Y','黑 K']):
 x=45+j%2*390;y=126+j//2*310;t(d,(x,y),name,36,[CY,MA,O,BK][j]);arr=np.repeat((1-cov[j])[...,None],3,axis=2);place(i,arr,(x,y+52),(365,243))
t(d,(425,760),'黑表示此版覆盖多，白表示少（理想分色）',36,INK,'ms');save(i,'06-separations.png','由线性RGB实际变换得到4张CMYK覆盖率灰度图')
# AM radial ranks in fractional grid; only coverage at dot centre is used.
N=256;gy,gx=np.mgrid[:N,:N];ranks=np.empty(N*N,int);order=np.argsort(((gx+.5-N/2)**2+(gy+.5-N/2)**2).ravel(),kind='stable');ranks[order]=np.arange(N*N);ranks=(ranks.reshape(N,N)+.5)/N**2
def screen(cover,angle,period=12,shift=(0,0)):
 H,W=cover.shape;yy,xx=np.mgrid[:H,:W];xx=xx+.5-shift[0];yy=yy+.5-shift[1];theta=np.radians(angle);ct=np.cos(theta);st=np.sin(theta)
 a=(ct*xx+st*yy)/period;b=(-st*xx+ct*yy)/period
 ai=np.floor(a);bi=np.floor(b);cx=period*((ai+.5)*ct-(bi+.5)*st);cy=period*((ai+.5)*st+(bi+.5)*ct)
 ci=np.clip(np.floor(cx).astype(int),0,W-1);cj=np.clip(np.floor(cy).astype(int),0,H-1)
 ax=np.clip(((a-ai)*N).astype(int),0,N-1);by=np.clip(((b-bi)*N).astype(int),0,N-1)
 return ranks[by,ax]<cover[cj,ci]
angles=[15,75,0,45]
masks=np.stack([screen(c,a) for c,a in zip(cov,angles)])
i,d=c(820,'四个网版将覆盖率变成二值网点')
# same crop region
crop=(slice(205,301),slice(280,424))
for j,a in enumerate(angles):
 x=45+j%2*390;y=125+j//2*300;t(d,(x,y),f'{"CMYK"[j]}：{a}°',36,[CY,MA,O,BK][j]);arr=np.repeat((~masks[j][crop])[...,None],3,axis=2).astype(float);place(i,arr,(x,y+58),(365,243),True)
t(d,(425,788),'同一区域，黑=该层将印墨；点距12像素',36,INK,'ms');save(i,'07-screens.png','同一图像区域的四色实际二值AM网点分色，角度15/75/0/45')
def combine(m):
 c,m,y,k=m
 return mixture(c.astype(float),m.astype(float),y.astype(float),k.astype(float))
printed=combine(masks)
i,d=c(690,'叠印四层之后，彩色画面重新出现')
place(i,printed,(65,125),None);t(d,(425,660),'理想墨层：逐像素叠印，不是现实照片',36,INK,'ms');save(i,'08-composite.png','四色二值mask按理想反射模型实际合成')
def pool(a,p=24):
 h,w,_=a.shape;assert h%p==0 and w%p==0
 return a.reshape(h//p,p,w//p,p,3).mean((1,3))
avg=pool(printed);orig_avg=pool(source)
i,d=c(1150,'模拟近看网点、远看局部平均')
# deliberate same crop x=240..480, y=240..384 multiple24
zz=(slice(240,384),slice(240,480));zz2=(slice(10,16),slice(10,20))
for j,(a,lab,nearest) in enumerate([(printed[zz],'近看：网点局部放大',True),(avg[zz2],'24×24线性块平均（6×10格）',True)]):
 yy=125+j*475;t(d,(45,yy-28),lab,36,INK);place(i,a,(75,yy+26),(700,420),nearest)
t(d,(425,1120),'同一区域；平均转sRGB后按最近邻放大',36,INK,'ms');save(i,'09-pooling.png','实际合成图同一裁切的点阵与24×24线性平均对照')
i,d=c(590,'网点同角度叠加与不同角度叠加')
flat=np.full((192,256),.38);z=np.zeros_like(flat)
mc=screen(flat,0);mm=screen(flat,0);same=combine(np.stack([mc,mm,z,z]));mc2=screen(flat,15);mm2=screen(flat,75);rot=combine(np.stack([mc2,mm2,z,z]))
for j,(a,lab) in enumerate([(same,'同为0°、同相位'),(rot,'15° 与75°')]):
 x=45+j*390;t(d,(x,130),lab,36,INK);place(i,a,(x,190),(365,274),True)
t(d,(425,550),'相同目标覆盖38%；不同组合形态',36,INK,'ms');save(i,'10-angle.png','实际恒定覆盖C/M相同网角同相位vs不同网角形态；非真实印刷最优性比较')
# misregistration on high contrast K+M border, actual shifting layer spatially with zero padding
shifted=masks.copy();shifted[1,:,:5]=False;shifted[1,:,5:]=masks[1,:,:-5]
bad=combine(shifted)
i,d=c(1080,'某一色版错位，边缘会出现彩色偏差')
# crop including boat edge and mainsail
crop2=(slice(180,420),slice(175,415))
for j,(a,lab) in enumerate([(printed,'原来位置'),(bad,'品红版整体右移5像素')]):
 x=45+j*390;t(d,(x,120),lab,36,INK);place(i,a[crop2],(x,180),(365,365),True)
t(d,(45,585),'下图橙色：同一局部发生变化的像素',36,O);mask=np.any(printed!=bad,axis=-1)[crop2];rgb=np.zeros((*mask.shape,3),dtype=np.uint8);rgb[:]=[245,242,232];rgb[mask]=[191,100,51];i.paste(Image.fromarray(rgb).resize((365,365),Image.Resampling.NEAREST),(242,642));t(d,(425,1045),'数字模型，不是印刷机实拍；非人眼可见阈值',36,INK,'ms');save(i,'11-register.png','实际同一图中M层横移5像素，边缘套印与网点关系改变')
photos=[('closeup.jpg','CMYK_closeup.jpg','Psiĥedelisto','CC0 1.0','真实CMYK照片放大'),('micro.jpg','CMYK_under_a_microscope.jpg','Psiĥedelisto','CC0 1.0','同一CMYK印刷照片更高倍率显微图'),('ink.jpg','CMYK_process_ink.jpg','vv_lebelie','CC BY 2.0','四种印刷油墨实物'),('raster.jpg','CMYK_raster_print.jpg','Hankwang','CC BY 2.5','报纸天气图套印错位近拍，作者已增强对比')]
for name,src,author,license,role in photos:
 p=P/'originals/photos'/name;im=Image.open(p);meta.append(dict(path=str(p.relative_to(P)),width=im.width,height=im.height,role=role,source='https://commons.wikimedia.org/wiki/File:'+src,author=author,license=license,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(P/'experiment.json').write_text(json.dumps(dict(model='ideal three bands/white paper, binary full dots, no ink dot gain/spectral calibration',source_pixels=[IW,IH],angles=angles,period_px=12,area_test_20_50_80=[dict(dot_pixels=int(a[:20,:20].sum()),cell_pixels=400,coverage=float(a.mean()),linear_reflectance=float((~a).mean()),sRGB8=int(tosrgb((~a).mean())*255+.5)) for a in patches],continuous_separation_max_error=float(np.max(abs(mixture(*cov)-source))),coverage_mean= cov.mean(axis=(1,2)).tolist(),binary_mask_mean=masks.mean(axis=(1,2)).tolist(),original_block_mean=orig_avg.mean(axis=(0,1)).tolist(),halftone_block_mean=avg.mean(axis=(0,1)).tolist(),avg_abs_linear_error=float(np.mean(abs(avg-orig_avg))),same_angle_actual_coverage=[float(mc.mean()),float(mm.mean())],rotated_actual_coverage=[float(mc2.mean()),float(mm2.mean())],same_angle_overlap=float((mc&mm).mean()),rotated_overlap=float((mc2&mm2).mean()),M_shift_pixels=5,shift_changed_pixels=int(np.any(printed!=bad,axis=-1).sum())),ensure_ascii=False,indent=2)+'\n')
