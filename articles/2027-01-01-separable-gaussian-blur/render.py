from pathlib import Path
import json,numpy as np
from PIL import Image, ImageDraw, ImageFont
P=Path(__file__).parent; out=P/'assets/images';z=np.load(P/'measurements.npz');s=json.loads((P/'measurements.json').read_text())
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bg='#f6f2e8';ink='#163646';blue='#256d85';red='#b74b39';gold='#b67c22'
def canvas(h):im=Image.new('RGB',(960,h),bg);return im,ImageDraw.Draw(im)
def t(d,x,y,v,size=38,c=ink):
 f=ImageFont.truetype(font,size);b=d.textbbox((x,y),v,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(v,b);d.text((x,y),v,font=f,fill=c)
def p(im,a,x,y,w):
 a=np.rint(np.clip(a,0,255)).astype('uint8');img=Image.fromarray(a).convert('RGB');im.paste(img.resize((w,round(w*img.height/img.width)),Image.Resampling.NEAREST),(x,y))
def save(im,n):im.save(out/n,optimize=True)
# opening: actual calculated results
im,d=canvas(1040);t(d,30,18,'两种算法，算出了同一张图',47)
t(d,275,95,'输入：320 × 220 灰度图',39)
p(im,z['original'],240,157,480)
for j,(key,title) in enumerate([('direct','A：25 × 25 直接卷积'),('separable','B：两次 25 点卷积')]):
 x=28+j*465;t(d,x,527,title,36);p(im,z[key],x,593,440)
t(d,35,940,'转为 8 位灰度后，70,400 个像素完全相同。',37)
save(im,'same-result.png')
# simpler exact example
im,d=canvas(815);t(d,30,18,'3 × 3 的小例子：一个乘法表',46)
t(d,35,105,'先用整数权重，最后除以 16。',40)
nums=np.outer([1,2,1],[1,2,1]);x0=300;y0=285;step=133
for j,v in enumerate([1,2,1]):
 t(d,x0+j*step+48,195,str(v),46,blue);t(d,195,y0+j*step+38,str(v),46,gold)
for r in range(3):
 for c in range(3):
  x=x0+step*c;y=y0+step*r;v=nums[r,c];d.rounded_rectangle((x,y,x+115,y+115),radius=7,fill={1:'#d5e7e4',2:'#82b7bb',4:'#32758a'}[v],outline=ink,width=2);t(d,x+43,y+30,str(v),48,'white' if v==4 else ink)
t(d,35,725,'左侧纵向权重 × 上方横向权重 = 格内数值',37)
save(im,'outer-product.png')
# actual 25x25 Gaussian kernel and center row scaled normalized weights 
im,d=canvas(1040);t(d,30,18,'真正的高斯权重也是这样相乘',46)
k=z['k'];a=z['kernel'];sz=25;x0=168;y0=115
for r in range(25):
 for c in range(25):
  f=a[r,c]/a.max();col=tuple(int(248*(1-f)+v*f) for v in (25,91,117));d.rectangle((x0+c*sz,y0+r*sz,x0+(c+1)*sz-1,y0+(r+1)*sz-1),fill=col)
t(d,33,760,'二维权重：',40);t(d,265,760,'K(y,x) = k(y) × k(x)',41)
base=980
for j,f in enumerate(k/k.max()):
 x=80+j*32;d.rectangle((x,base-int(f*115),x+24,base),fill=blue)
t(d,30,995,'25 个一维权重（条高按最大值归一化）',35)
save(im,'gaussian-weights.png')
# intermediate
im,d=canvas(1550);t(d,30,18,'横向模糊后，再让纵向细节扩散',46)
for j,(key,label) in enumerate([('original','原始图：纵线和横线都清晰'),('horizontal','只横向：纵线先变淡，横线仍清楚'),('separable','再纵向：两个方向都变模糊')]):
 y=100+j*480;t(d,30,y,label,38);p(im,z[key],190,y+65,580)
save(im,'two-passes.png')
# operations
im,d=canvas(850);t(d,30,18,'一个输出像素，需要多少权重乘法？',44)
t(d,30,110,'直接二维：25 × 25 = 625',42)
for y in range(25):
 for x in range(25):
  d.rectangle((37+x*19,190+y*19,37+x*19+16,190+y*19+16),fill=blue)
t(d,585,110,'两次一维',41)
t(d,585,170,'25 + 25 = 50',41)
for j in range(25):
 y=260+j*18;d.rectangle((674,y,689,y+15),fill=gold)
for j in range(25):
 x=550+j*14;d.rectangle((x,234,x+11,249),fill=blue)
t(d,40,715,'权重乘法降至原来的 1/12.5；非耗时比。',42)
save(im,'operation-count.png')
# quantization difference map, real computed
im,d=canvas(880);t(d,30,18,'中间结果过早取整，误差就出现了',46)
t(d,30,108,'红色：与全程浮点的最终字节不同',40)
ref=np.rint(z['separable']).astype('uint8');q=np.rint(z['early']).astype('uint8')
m=ref!=q;rgb=np.stack([ref,ref,ref],axis=-1);rgb[m]=[214,65,44];a=Image.fromarray(rgb).resize((880,605),Image.Resampling.NEAREST);im.paste(a,(40,180))
t(d,30,801,f'{s["early_round_different_pixels"]} 个像素不同；最大仅差 1 个灰度级。',38)
save(im,'quantization.png')
# rotated gaussian vs unrotated (anisotropic)
im,d=canvas(760);t(d,30,18,'不是所有二维模糊都能这样拆开',45)
grid=np.arange(-3,4);X,Y=np.meshgrid(grid,grid);axis=np.exp(-.5*(X*X/4+Y*Y/.64));rot=z['rotated']
for j,(a,label) in enumerate([(axis,'沿横轴拉长'),(rot,'旋转 45° 后')]):
 x0=70+j*450;t(d,x0,110,label,43)
 for y in range(7):
  for x in range(7):
   f=a[y,x]/a.max();cl=tuple(int(248*(1-f)+v*f) for v in (25,91,117));d.rectangle((x0+x*54,190+y*54,x0+x*54+51,190+y*54+51),fill=cl)
t(d,30,610,'左：横纵权重可独立相乘。',39)
t(d,30,675,'右：斜向相关，沿横纵两轴分离不再成立。',36)
save(im,'rotated-kernel.png')
