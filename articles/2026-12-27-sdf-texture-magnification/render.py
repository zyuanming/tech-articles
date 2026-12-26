from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates
out=Path(__file__).parent/'assets/images';out.mkdir(parents=True,exist_ok=True)
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def font(s):return ImageFont.truetype(FONT,s)
bg='#f7f4ec';ink='#172a38';accent='#b13f2f'
def canvas(h):
    img=Image.new('RGB',(960,h),bg);return img,ImageDraw.Draw(img)
def label(d,x,y,s,size=42,fill=ink):
    f=font(size);b=d.textbbox((x,y),s,font=f)
    assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(s,b)
    d.text((x,y),s,font=f,fill=fill)
def save(img,n):img.save(out/n,optimize=True)
def distance(x,y):return 4.5-np.hypot(x-8.2,y-7.65)
def output(mask):
    a=np.clip(mask,0,1)[...,None]
    return Image.fromarray(np.uint8(np.round((1-a)*255+a*np.array([20,60,75]))),'RGB')
n=16;zoom=24;N=n*zoom
Y,X=np.mgrid[:n*32,:n*32];high=distance((X+.5)/32,(Y+.5)/32)>=0
alpha=np.round(high.reshape(n,32,n,32).mean((1,3))*255)/255
y,x=np.mgrid[:n,:n];signed=distance(x+.5,y+.5)
encode=np.round(np.clip(.5+signed/6,0,1)*255)/255
Y,X=np.mgrid[:N,:N];xx=(X+.5)/zoom;yy=(Y+.5)/zoom
coords=[yy-.5,xx-.5]
linear=map_coordinates(alpha,coords,order=1,mode='nearest')
field=map_coordinates(encode,coords,order=1,mode='nearest')
d=(field-.5)*6;smooth=np.clip(.5+d*zoom,0,1)
truth=np.clip(.5+distance(xx,yy)*zoom,0,1)
img,dr=canvas(960)
label(dr,35,16,'同一枚圆形图标，放大 24 倍',50)
for k,(title,data) in enumerate([('普通 Alpha（双线性）',linear),('距离场（双线性后重建）',smooth),('原始形状（公式参考）',truth),('普通 Alpha（阈值）',linear>=.5)]):
    col=k%2;row=k//2;ox=36+col*460;oy=100+row*425
    label(dr,ox,oy,title,35);img.paste(output(data).resize((350,350),Image.Resampling.LANCZOS),(ox+25,oy+50))
save(img,'comparison.png')
img,dr=canvas(790);label(dr,30,20,'16 × 16：存的是两种不同的数据',45)
for j,(title,val) in enumerate([('覆盖率 Alpha',alpha),('编码后的距离',encode)]):
    ox=40+j*470;oy=140;label(dr,ox,85,title,40)
    panel=Image.fromarray(np.uint8(np.round(val*255)),'L').resize((384,384),Image.Resampling.NEAREST).convert('RGB');img.paste(panel,(ox,oy))
    for i in range(17):
        dr.line((ox+i*24,oy,ox+i*24,oy+384),fill='#999999')
        dr.line((ox,oy+i*24,ox+384,oy+i*24),fill='#999999')
label(dr,35,555,'左：黑色 = 完全空白',40);label(dr,35,610,'右：中灰 ≈ 边界',40)
label(dr,35,680,'两图均为真实实验数据，不是模糊滤镜。',36)
save(img,'textures.png')
img,dr=canvas(660);label(dr,32,16,'一维例子：边界在哪里？',48)
x0=90;x1=870;y0=300;dr.line((x0,y0,x1,y0),fill=ink,width=5)
for x,s in [(x0,'-0.2 像素'),(x1,'+0.8 像素')]:
    dr.ellipse((x-12,y0-12,x+12,y0+12),fill=ink);label(dr,x-40 if x==x0 else x-180,y0+30,s,36)
b=int(x0+.2*(x1-x0));dr.line((b,y0-110,b,y0+105),fill=accent,width=6);label(dr,b+15,y0-110,'距离为 0',44,accent)
label(dr,x0,120,'外侧',42);label(dr,x1-100,120,'内侧',42);label(dr,40,500,'两点间插值 20% 就能碰到边界。',42)
save(img,'zero-crossing.png')
img,dr=canvas(620);label(dr,35,18,'移动阈值：边缘可以向两侧移动',45)
for k,(title,data) in enumerate([('收缩',np.clip(.5+(d-.7)*zoom,0,1)),('原边缘',smooth),('扩张',np.clip(.5+(d+.7)*zoom,0,1))]):
    ox=30+k*310;label(dr,ox+50,100,title,43);img.paste(output(data).resize((290,290),Image.Resampling.LANCZOS),(ox,170))
label(dr,36,495,'阈值分别为 +0.7、0、-0.7 个纹理像素',36)
save(img,'thresholds.png')
