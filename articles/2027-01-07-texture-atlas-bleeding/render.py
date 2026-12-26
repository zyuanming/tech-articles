from pathlib import Path
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).parent;out=P/'assets/images';z=np.load(P/'measurements.npz');r=json.loads((P/'measurements.json').read_text());F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
bg='#f6f1e8';ink='#173746';blue='#226f84';red='#b74a3c';gold='#a67727'
def canvas(h):im=Image.new('RGB',(960,h),bg);return im,ImageDraw.Draw(im)
def t(d,x,y,v,size=38,c=ink):
 f=ImageFont.truetype(F,size);b=d.textbbox((x,y),v,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(v,b);d.text((x,y),v,font=f,fill=c)
def pix(im,a,x,y,w,h=None):
 a=np.rint(np.clip(a,0,255)).astype('uint8');p=Image.fromarray(a);im.paste(p.resize((w,h or round(w*a.shape[0]/a.shape[1])),Image.Resampling.NEAREST),(x,y))
def save(im,n):im.save(out/n,optimize=True)
# Actual render comparison
im,d=canvas(1000);t(d,30,18,'同一个星形图标，右边为什么出现紫边？',44)
for j,(lab,key) in enumerate([('紧挨着蓝色图标','p0_render0'),('复制两列边缘再放置','p2_render0')]):
 x=30+j*465;t(d,x,115,lab,39);pix(im,z[key],x,181,438,438)
 # enlarged strip of right edge center, showing sampled pixels
 pix(im,z[key][72:120,-12:],x,705,438,150)
t(d,35,640,'下方：右边缘12列采样点的放大（实际数值图）',35)
t(d,35,915,'两边取样参数相同，仅图集布局不同。',38)
save(im,'actual-artifact.png')
# original textures & atlas
im,d=canvas(1140);t(d,30,18,'把两张精灵纹理，塞进同一张大纹理',46)
for j,(key,lab) in enumerate([('source_a','A：橙红星形'),('source_b','B：蓝色圆形')]):
 x=105+j*455;t(d,x,110,lab,40);pix(im,z[key],x,185,340,320)
t(d,35,555,'图集左侧两张精灵紧挨；橙红右边就是蓝色。',38)
pix(im,z['p0_level0'][:,:34],35,635,890,419)
d.rectangle((35,635,35+445-1,1053),outline='white',width=4)
d.rectangle((480,635,924,1053),outline='white',width=4)
t(d,35,1075,'实际图集左侧34列（总宽64列）。',36)
save(im,'atlas-layout.png')
# coordinates and real RGB average
im,d=canvas(900);t(d,30,18,'采样点在两个纹素中心之间',46)
for j,(x,color,lab) in enumerate([(100,r['source']['red'],'A 最右纹素'),(500,r['source']['blue'],'B 最左纹素')]):
 d.rectangle((x,190,x+360,490),fill=tuple(map(int,color)),outline=ink,width=3);t(d,x,105,lab,42)
 t(d,x+106,530,['x = 16.5','x = 17.5'][j],42)
 d.ellipse((x+164,325,x+196,357),fill='white')
d.line((480,150,480,570),fill=ink,width=7);d.ellipse((463,325,497,359),fill='white',outline=ink,width=4)
t(d,360,610,'x = 17（各取 1/2）',39)
v=r['0']['edge'][0];d.rounded_rectangle((38,720,225,824),radius=8,fill=tuple(map(int,v)))
t(d,257,735,'实际混合 RGB：(132, 94, 133)',42)
save(im,'edge-sampling.png')
# full texture clamp address range
im,d=canvas(700);t(d,30,18,'Clamp-to-edge 认识的是整个图集的边界',43)
t(d,35,105,'真实64纹素宽的图集（颜色按原纹素显示）',37)
pix(im,z['p0_level0'][7:9,:,:],32,195,896,133)
d.rectangle((32,185,928,338),outline=blue,width=5)
x=32+round(896*17/64);d.line((x,175,x,355),fill=ink,width=6)
t(d,35,390,'外边界 x=0',38,blue);t(d,675,390,'x=64',38,blue)
t(d,35,488,'A 的右边界 x=17 却在整张纹理内部。',42)
t(d,35,570,'整图 clamp 不会阻止采到 B。',43,red)
save(im,'whole-clamp.png')
# compare blank and edge extrusion at same alignment
im,d=canvas(860);t(d,30,18,'单纯留空白，不等于复制边缘',46)
for j,(lab,key,pal) in enumerate([('黑色间隔','blank_render',r['blank_control']['edge']),('复制橙红边','p2_render0',r['2']['edge'][0])]):
 x=29+j*465;t(d,x,115,lab,42);pix(im,z[key],x,181,440,440)
 d.rounded_rectangle((x,660,x+118,755),radius=8,fill=tuple(round(v)for v in pal));t(d,x+132,685,'边界RGB',37)
 t(d,x,778,('112.5 / 38.5 / 24' if j==0 else '225 / 77 / 48'),40)
save(im,'padding-control.png')
# actual MIP1 mixed block
im,d=canvas(850);t(d,30,18,'缩成 mip 1 时，相邻两列会先被平均',46)
t(d,35,110,'原图集：未加间隔，边界 x=17',40)
row=z['p0_level0'][7,14:20];xp=110;step=123
for j,color in enumerate(row):
 x=xp+j*step;d.rectangle((x,185,x+117,305),fill=tuple(map(int,color)),outline=ink,width=2);t(d,x+30,320,str(14+j),40)
# outline box original 16,17
d.rectangle((xp+2*step-6,176,xp+4*step-1,313),outline=gold,width=7)
t(d,35,410,'每两列及相邻两行平均（2×2盒式下采样）：',40)
mip=z['p0_level1'][3,7:10]
for j,color in enumerate(mip):
 x=110+j*246;d.rectangle((x,505,x+235,650),fill=tuple(round(v)for v in color),outline=ink,width=2);t(d,x+70,663,str(7+j),41)
t(d,35,780,'下标8的纹素混色已写入 mip 1。',38)
save(im,'mip-bake.png')
# paired neighbor experiment result; separate total effect from own details
im,d=canvas(990);t(d,30,18,'只换邻图颜色，A 的边界会不会变？',46)
t(d,35,105,'实际同一采样位置的最大RGB通道差',40)
for j,(head,x) in enumerate(zip(['每侧间距','mip 0','mip 1','mip 2','mip 3'],[35,260,445,625,805])):t(d,x,200,head,36)
for j,p in enumerate(['0','2','8']):
 y=280+j*155;t(d,40,y+15,p+' 纹素',43)
 for i,dv in enumerate(r[p]['neighbor_delta_max_channel']):
  x=230+i*180;d.rounded_rectangle((x,y,x+166,y+100),radius=9,fill='#dce6df' if dv==0 else '#efd4c6');t(d,x+18,y+23,f'{dv:.1f}',42,blue if dv==0 else red)
t(d,35,790,'0：本次蓝→绿色邻图切换未影响这个采样点。',36)
t(d,35,866,'边界本身仍可能因 A 自己的图案平均而改变。',36)
save(im,'neighbor-control.png')
# actual mip render comparison p2 vs p8, shows coarse both blur own icon
im,d=canvas(840);t(d,30,18,'更粗的 mip 3：同一个图标，两种间隔',45)
for j,(lab,key) in enumerate([('每侧复制 2 列','p2_render3'),('每侧复制 8 列','p8_render3')]):
 x=30+j*465;t(d,x,115,lab,40);pix(im,z[key],x,188,438,438)
t(d,35,700,'蓝色邻图影响随间隔改变；星形本身也被平均。',36)
t(d,35,766,'仅此盒式下采样与取样坐标的实际结果。',36)
save(im,'coarse-mip.png')
