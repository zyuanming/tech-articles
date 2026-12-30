from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).parent;meta=[]
bg='#f3f4f1';ink='#273a4c';R='#b94f48';G='#3b8868';B='#3f72bd';pal=[R,G,B]
def begin(title,h=680):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),bg);d=ImageDraw.Draw(im);tx(450,35,title,43,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def box(x,y,w,h,c,outline=None):d.rectangle((x,y,x+w,y+h),fill=c,outline=outline,width=3)
def save(n,role):
 p=f'assets/{n:02}.png';im.save(root/p);meta.append(dict(path=p,width=900,height=H,min_font_px=34,role=role))
def photo(path,role):
 i=Image.open(root/path);i.load();meta.append(dict(path=path,width=i.width,height=i.height,role=role))
def paste(a,x,y,w,h=None):
 a=np.round(a).clip(0,255).astype('uint8')
 i=Image.fromarray(a); h=h or round(w*i.height/i.width);im.paste(i.resize((w,h),Image.Resampling.NEAREST),(x,y))
def cfa(a):
 h,w,_=a.shape; yy,xx=np.indices((h,w));c=np.where(yy%2==0,np.where(xx%2==0,0,1),np.where(xx%2==0,1,2));m=np.eye(3,dtype=bool)[c];q=np.sum(a*m,axis=2);return m,q
def decode(m,q):
 h,w=q.shape;out=np.empty((h,w,3),float)
 for ch in range(3):
  v=m[:,:,ch]*q;mask=m[:,:,ch];p=np.pad(v,1);wpad=np.pad(mask.astype(float),1)
  k=np.array([[0,1,0],[1,4,1],[0,1,0]]) if ch==1 else np.array([[1,2,1],[2,4,2],[1,2,1]])
  q0=np.zeros((h,w));n0=np.zeros((h,w))
  for dy in range(3):
   for dx in range(3):
    q0+=k[dy,dx]*p[dy:dy+h,dx:dx+w];n0+=k[dy,dx]*wpad[dy:dy+h,dx:dx+w]
  assert n0.min()>0
  out[:,:,ch]=np.where(mask,q,q0/n0)
 return out
def run(a):
 m,q=cfa(a);z=decode(m,q);assert np.array_equal(z[m],a[m])
 return m,q,z
def measure(a,z):
 return {'mae':float(abs(a-z).mean()),'interior_mae':float(abs(a[1:-1,1:-1]-z[1:-1,1:-1]).mean()),'mse':float(((a-z)**2).mean()),'sha256_reconstruction_u8':hashlib.sha256(np.round(z).clip(0,255).astype('uint8').tobytes()).hexdigest()}
orig=np.array(Image.open(root/'originals/photos/butterfly.jpg').convert('RGB').resize((192,194),Image.Resampling.LANCZOS),dtype=float)
m,q,z=run(orig)
yy,xx=np.indices((8,8));grad=np.stack([20+8*xx+4*yy,30+10*xx+6*yy,100+3*xx+4*yy],axis=2).astype(float)
mg,qg,zg=run(grad);assert np.array_equal(zg[1:-1,1:-1],grad[1:-1,1:-1])
yy,xx=np.indices((16,16));checker=np.repeat((255*((xx+yy)%2))[:,:,None],3,axis=2).astype(float);pure=np.zeros_like(checker);pure[:,:,1]=255
mc,qc,zc=run(checker);mp,qp,zp=run(pure);assert np.array_equal(qc,qp) and np.array_equal(zc,zp) and np.array_equal(zc,pure)
blur=(checker+np.roll(checker,1,axis=0)+np.roll(checker,1,axis=1)+np.roll(np.roll(checker,1,axis=0),1,axis=1))/4
mb,qb,zb=run(blur);assert np.array_equal(zb,blur)
photo('originals/photos/butterfly.jpg','真实蝴蝶照片，作为已处理RGB参考图')
photo('originals/photos/sensor.jpg','真实旧相机600万像素CCD传感器')
photo('originals/photos/afm.jpg','真实CCD芯片Bayer滤镜原子力显微图')
begin('一种最常见的2×2颜色排列')
for i in range(8):
 for j in range(8):
  ch=np.argmax(mg[i,j]);box(140+56*j,130+56*i,53,53,pal[ch]);tx(167+56*j,157+56*i,'RGB'[ch],34,'#fff')
for j,(ch,n) in enumerate(zip('RGB',[16,32,16])):
 tx(700,205+j*140,f'{ch}: {n}',40,pal[j])
tx(450,625,'RGGB重复；左上是R；共64个感光点',34);save(4,'8×8实际RGGB采样掩模及计数')
begin('每格只记录一个数字')
# select a region near center
sl=(slice(74,86),slice(74,86))
tx(230,135,'参考RGB局部',36);tx(680,135,'按滤镜保留的分量',36)
paste(orig[sl],55,190,350,350);paste((m*q[:,:,None])[sl],495,190,350,350)
tx(450,615,'彩格是假彩色显示，实际只保存标量',34);save(5,'蝴蝶参考图片12×12实采样彩色可视化')
begin('把同一块的三个色通道拆开')
for ch in range(3):
 x=45+ch*295;tx(x+110,150,'RGB'[ch],43,pal[ch]);a=np.broadcast_to(np.array([29.,53.,113.]),(12,12,3)).copy();vals=q[sl];mask=m[sl][:,:,ch];a[mask]=np.repeat(vals[mask,None],3,axis=1);paste(a,x,230,240,240)
tx(450,570,'灰度为模拟采样值；深蓝色为缺失格',34);save(6,'真实稀疏各颜色通道网格')
begin('红色感光点缺失的绿色怎么补')
# center (2,2), show only known green samples
for i in range(3):
 for j in range(3):
  y,x=1+i,1+j;ch=np.argmax(mg[y,x]);box(285+j*110,145+i*110,104,104,pal[ch])
  if ch==1:tx(337+j*110,197+i*110,int(qg[y,x]),40,'#fff')
  elif i==1 and j==1:tx(337+j*110,197+i*110,'?',42,'#fff')
tx(450,560,'绿色＝(52+72+56+68)÷4＝62',34);tx(450,620,'四个相邻绿格参与估算',34);save(7,'红中心周边四个实际绿通道值')
begin('同一排的红色邻居，补红色')
for i in range(3):
 for j in range(3):
  y,x=1+i,2+j;ch=np.argmax(mg[y,x]);box(285+j*110,145+i*110,104,104,pal[ch])
  if i==1 and j in [0,2]:tx(337+j*110,197+i*110,int(qg[y,x]),40,'#fff')
  if i==1 and j==1:tx(337+j*110,197+i*110,'?',42,'#fff')
tx(450,560,'该绿格的红色＝(44+60)÷2＝52',34);tx(450,620,'另一种绿格需取上下两个红格',34);save(8,'绿中心实际水平红邻居')
begin('蓝色要从红格的四个斜角补')
for i in range(3):
 for j in range(3):
  y,x=1+i,1+j;ch=np.argmax(mg[y,x]);box(285+j*110,145+i*110,104,104,pal[ch])
  if ch==2:tx(337+j*110,197+i*110,int(qg[y,x]),40,'#fff')
  elif i==1 and j==1:tx(337+j*110,197+i*110,'?',42,'#fff')
tx(450,560,'蓝色＝(107+113+115+121)÷4＝114',34);tx(450,620,'同一坐标已有红色 44',34);save(9,'红中心实际四斜蓝邻居')
begin('实际把蝴蝶的颜色重新拼出来')
tx(230,140,'缩小的参考图',34);tx(670,140,'去马赛克结果',34);paste(orig,45,200,380,384);paste(z,475,200,380,384)
for x in (45,475):box(x+75*380/192,200+75*384/194,24*380/192,24*384/194,None,'#fff')
tx(450,635,'192×194；白框是下图放大位置',34);save(10,'真实照片缩小后RGGB模拟恢复的RGB全图')
begin('放大局部，颜色恢复并非原样')
region=(slice(75,99),slice(75,99))
for k,(a,label) in enumerate([(orig,'参考'),(z,'恢复'),(abs(z-orig)*5,'误差×5')]):
 x=40+k*295;tx(x+130,145,label,34);paste(a[region],x,205,260,260)
tx(450,550,'同一24×24局部，最近邻放大',34);tx(450,615,'误差图为RGB绝对差×5、截断255',34);save(11,'实际照片局部RGB恢复及误差')
begin('同一份采样数据，两幅不同的图')
for j,(a,lab) in enumerate([(checker,'黑白棋盘'),(pure,'纯绿色')]):
 x=45+j*430;tx(x+190,140,lab,36);paste(a,x,195,380,380)
tx(450,625,'这两幅图按同一RGGB 掩模采样完全一致',34);save(12,'数学构造的同一CFA数据两种不同源图')
begin('棋盘给出去马赛克程序的样本')
for j,(a,lab) in enumerate([(checker,'真实黑白棋盘'),(mc*qc[:,:,None],'采样值的彩色显示'),(zc,'恢复图')]):
 x=35+j*295;tx(x+125,140,lab,34);paste(a,x,210,250,250)
tx(450,590,'绿采样＋插值，把黑白棋盘变成纯绿',34);save(13,'实际计算黑白棋盘错误输出纯绿')
begin('先让过细的纹理柔和一点')
for i,(a,l) in enumerate([(checker,'原黑白棋盘'),(blur,'2×2均值'),(zb,'采样后恢复')]):
 x=35+i*295;tx(x+125,145,l,34);paste(a,x,210,250,250)
tx(450,565,'平均后全为127.5，各通道一致',34);tx(450,620,'示意低通的取舍，不是精确光学测量',34);save(14,'实际2×2周期边界均值低通合成结果')
begin('四种输入，误差差别很大',740)
metrics={'butterfly':measure(orig,z),'gradient':measure(grad,zg),'checkerboard':measure(checker,zc),'prefiltered_checkerboard':measure(blur,zb)}
for i,(k,l) in enumerate([('butterfly','蝴蝶参考图'),('gradient','平滑梯度'),('checkerboard','黑白棋盘'),('prefiltered_checkerboard','均值后棋盘')]):
 y=175+i*112;tx(150,y,l,34);val=metrics[k]['interior_mae'];
 if val>0:box(315,y-25,400*val/max(1,metrics['checkerboard']['interior_mae']),50,[B,G,R,G][i])
 tx(810,y,f'{val:.2f}',34)
tx(450,645,'内部像素RGB平均绝对差（0–255单位）',34);tx(450,700,'均值后棋盘：与均值后的目标比较',34);save(15,'真实四种输入内部RGB MAE及边缘排除')
(root/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(root/'calculation.json').write_text(json.dumps({'source_size':[192,194],'sample_counts_8x8':mg.sum(axis=(0,1)).tolist(),'sampled_values_preserved':int(m.sum()),'same_samples_checker_green':bool(np.array_equal(qc,qp)),'raw_sha256_checker_u8':hashlib.sha256(qc.astype('uint8').tobytes()).hexdigest(),'gradient_center_rgb':grad[2,2].tolist(),'gradient_green_target_red':float(zg[2,3,0]),'metrics':metrics},indent=2))
print(json.dumps(metrics,indent=2))
