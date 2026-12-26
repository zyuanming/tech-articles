from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt,map_coordinates
root=Path(__file__).parent;out=root/'assets/images';FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
bg='#f7f4ec';ink='#172a38';blue='#1c6d82';red='#b13f2f'
def canvas(h):
 i=Image.new('RGB',(960,h),bg);return i,ImageDraw.Draw(i)
def label(d,x,y,s,size=40,fill=ink):
 f=ImageFont.truetype(FONT,size);b=d.textbbox((x,y),s,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(s,b)
 d.text((x,y),s,font=f,fill=fill)
def save(i,n):i.save(out/n,optimize=True)
def output(mask):
 a=np.clip(mask,0,1)[...,None]
 return Image.fromarray(np.uint8(np.round((1-a)*255+a*np.array([20,60,75]))),'RGB')
# Original, local Noto font glyph rasterized at 576px canvas, then sample 24x24.
n=24;scale=24;N=n*scale
raw=Image.new('L',(N,N),0);dr=ImageDraw.Draw(raw)
f=ImageFont.truetype(FONT,480);bbox=dr.textbbox((0,0),'文',font=f)
dr.text(((N-(bbox[2]-bbox[0]))/2-bbox[0],(N-(bbox[3]-bbox[1]))/2-bbox[1]),'文',font=f,fill=255)
a=np.asarray(raw)/255;binary=a>=.5
d=(distance_transform_edt(binary)-distance_transform_edt(~binary))/scale
# Distance sampled at nearest high-resolution pixel centre, approximate signed distance.
idx=np.arange(n)*scale+scale//2
s=d[np.ix_(idx,idx)];encode=np.round(np.clip(.5+s/6,0,1)*255)/255
alpha=np.round(a.reshape(n,scale,n,scale).mean((1,3))*255)/255
zoom=16;M=n*zoom;Y,X=np.mgrid[:M,:M];coords=[(Y+.5)/zoom-.5,(X+.5)/zoom-.5]
linear=map_coordinates(alpha,coords,order=1,mode='nearest')
field=(map_coordinates(encode,coords,order=1,mode='nearest')-.5)*6
sdf=np.clip(.5+field*zoom,0,1)
truth=np.asarray(raw.resize((M,M),Image.Resampling.LANCZOS))/255
i,dr=canvas(1020);label(dr,35,18,'真实字体字形：24 × 24 格纹理放大',43)
for k,(title,data) in enumerate([('覆盖率插值',linear),('距离场重建',sdf),('高分辨率字形参考',truth),('覆盖率硬阈值',linear>=.5)]):
 x=45+(k%2)*460;y=100+(k//2)*435
 label(dr,x,y,title,39);i.paste(output(data).resize((360,360),Image.Resampling.LANCZOS),(x+25,y+55))
label(dr,35,965,'Noto Sans CJK · 实际程序计算',35)
save(i,'font-example.png')
# one-dimensional ideal model with exact boundary and interpolated coverage zero
i,dr=canvas(700);label(dr,30,17,'覆盖率阈值与距离零点，不在同一处',43)
x0=115;x1=875;y=300;w=x1-x0
dr.rectangle((x0,y-60,x1,y+60),fill='#d8e0df');dr.rectangle((x0+round(.2*w),y-60,x1,y+60),fill='#80b4be')
dr.line((x0,y,x1,y),fill=ink,width=5)
for xx,lab in [(x0,'左中心'),(x1,'右中心')]:
 dr.ellipse((xx-9,y-9,xx+9,y+9),fill=ink);label(dr,xx-90 if xx==x1 else xx-50,y+85,lab,40)
actual=x0+round(.2*w);estimated=x0+round((2/7)*w)
dr.line((actual,y-80,actual,y-15),fill=blue,width=6);dr.line((estimated,y+14,estimated,y+95),fill=red,width=6)
label(dr,actual-130,120,'距离零点：20%',40,blue);label(dr,estimated-40,485,'覆盖率阈值：28.6%',40,red)
dr.line((actual,y-83,actual,205),fill=blue,width=4);dr.line((estimated,y+95,estimated,485),fill=red,width=4)
label(dr,36,600,'示意：放大 24 倍，偏差约 2.1 个屏幕像素。',35)
save(i,'coverage-error.png')
i,dr=canvas(700);label(dr,30,16,'细笔画夹在两个采样点中间',47)
x0,x1=100,860;y=260
left=x0+.4*(x1-x0);right=x0+.6*(x1-x0)
dr.rectangle((left,y-90,right,y+90),fill=blue)
dr.line((x0,y,x1,y),fill=ink,width=5)
for x in [x0,x1]:
 dr.ellipse((x-12,y-12,x+12,y+12),fill=red)
label(dr,35,115,'真实细笔画（宽 0.2 格）',38,blue)
label(dr,35,385,'左距 -0.4 格',37,red);label(dr,570,385,'右距 -0.4 格',37,red)
label(dr,35,479,'插值仍为负，找不到内部的正值。',42)
label(dr,35,582,'结果：细笔画在重建时消失。',42)
save(i,'thin-stroke.png')
