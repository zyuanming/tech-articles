"""Original 2D circular water cross-section Snell ray model; omitted glass thickness and vertical perspective."""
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
from math import sin,cos,asin,sqrt,pi
R=1.;EYE=8.;NW=4/3
def norm(v):return v/np.linalg.norm(v)
def intersect(o,v):
 B=o@v;C=o@o-R*R;h=B*B-C
 if h<0:return None
 ts=[t for t in [-B-sqrt(h),-B+sqrt(h)] if t>1e-7]
 return o+min(ts)*v if ts else None
def refract(v,n,eta):
 k=-v@n;d=1-eta*eta*(1-k*k)
 if d<0:return None
 return norm(eta*v+(eta*k-sqrt(d))*n)
def ray(o,v):
 p=intersect(o,v);assert p is not None;v2=refract(v,p/R,1/NW);q=intersect(p,v2);v3=refract(v2,-q/R,NW);assert v3 is not None
 return p,q,v2,v3
def backward(u,s):
 o=np.array([EYE,0.]);v=norm(np.array([-EYE,u]));p,q,v2,v3=ray(o,v);target=q+(-s-q[0])/v3[0]*v3
 return o,p,q,target
def mapping(u,s):return backward(u,s)[-1][1]
def forward(h):
 o=np.array([-5.,h]);p,q,v2,v3=ray(o,np.array([1.,0.]));focus=q[0]-q[1]*v3[0]/v3[1]
 return o,p,q,v3,focus
# independently verify numerical Snell relation and surface contact
for u in np.linspace(-.8,.8,81):
 o,p,q,target=backward(float(u),6);v1=norm(p-o);v2=norm(q-p);v3=norm(target-q)
 assert abs(np.linalg.norm(p)-1)<1e-10 and abs(np.linalg.norm(q)-1)<1e-10
 assert abs((p[0]*v1[1]-p[1]*v1[0])-NW*(p[0]*v2[1]-p[1]*v2[0]))<1e-10 and abs(NW*(q[0]*v2[1]-q[1]*v2[0])-(q[0]*v3[1]-q[1]*v3[0]))<1e-10
def circle(d,x,y,r,col,fill=None,w=5):d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=col,width=w)
def lens_diagram(d,scale,origin):
 x,y=origin;circle(d,x,y,scale,B,BL,5)
 l(d,[(35,y),(815,y)],GRID,3);return lambda v:(x+scale*v[0],y-scale*v[1])
i,d=c(570,'斜着进入水中，光会改变方向')
d.rectangle((30,280,820,515),fill=BL);l(d,[(30,280),(820,280)],B,5);l(d,[(425,105),(425,515)],GRID,4)
# incidence45 refraction32.03
theta=math.radians(45);phi=asin(sin(theta)/NW);p=(425,280);q=(425-155,125);r=(425+210*math.tan(phi),490);a(d,q,p,O,7);a(d,p,r,B,7)
t(d,(80,155),'空气 n≈1.00',36,INK);t(d,(70,420),'水 n≈1.33',36,B);t(d,(302,225),'45°',36,O);t(d,(330,383),f'{math.degrees(phi):.1f}°',36,B)
t(d,(425,550),'夹角以界面法线为基准',36,INK,'ms');save(i,'01-snell.png','45度入射，水中约32.0度，斯涅尔折射示意')
i,d=c(650,'两面平行时，出射光方向可恢复')
d.rectangle((300,100,550,485),fill=BL);l(d,[(300,100),(300,485)],B,5);l(d,[(550,100),(550,485)],B,5)
p=(300,250);q=(550,250+250*math.tan(phi));a(d,(165,115),p,O,6);a(d,p,q,B,6);a(d,q,(690,q[1]+140),O,6)
t(d,(425,110),'平行平板水层',36,B,'mt');t(d,(425,615),'外侧均为空气，光线平行但位置偏移',36,INK,'ms');save(i,'02-parallel-plate.png','理想无壁平行水层，无全反射时出射与入射同方向但横移')
i,d=c(810,'杯子弯曲的方向，决定折射作用')
# front view rectangular vertical body, top view circle
d.rounded_rectangle((85,135,350,545),radius=18,fill=BL,outline=B,width=5);d.ellipse((85,110,350,180),outline=B,width=5);d.ellipse((85,505,350,575),outline=B,width=5)
l(d,[(218,180),(218,510)],INK,6);a(d,(125,370),(308,370),O,6);t(d,(217,602),'从正面看',36,INK,'mt')
circle(d,620,345,155,B,BL);l(d,[(440,345),(800,345)],GRID,4);a(d,(620,475),(620,215),O,6);t(d,(620,602),'从上往下看',36,INK,'mt')
t(d,(425,720),'橙箭头示意水平截面方向',36,O,'ms');t(d,(425,785),'理想圆柱侧壁：竖直方向不弯，水平弯曲',36,INK,'ms');save(i,'03-cylinder.png','圆柱水体正面与俯视截面，横向曲率和竖向无曲率')
i,d=c(550,'圆柱侧壁的法线方向处处不同')
S=132;x,y=425,310;fxy=lens_diagram(d,S,(x,y))
for ang in [130,180,230,50,0,-50]:
 v=np.array([cos(math.radians(ang)),sin(math.radians(ang))]);p=fxy(v);q=fxy(v*1.4);a(d,p,q,O,5)
t(d,(425,512),'橙色：垂直于曲面的局部法线',36,INK,'ms');save(i,'04-normals.png','圆柱横截面上的六条局部法线；与平板曲面差别')
i,d=c(640,'一束平行光经过圆形水柱')
fxy=lens_diagram(d,90,(335,350))
for h in [-.75,-.5,-.15,0,.15,.5,.75]:
 if h==0:
  l(d,[(40,350),(805,350)],G,5);continue
 o,p,q,v3,focus=forward(h);end=q+(4.5-q[0])/v3[0]*v3
 l(d,[fxy(np.array([-3.2,h])),fxy(p),fxy(q),fxy(end)],G if abs(h)>.6 else O,5)
t(d,(335,200),'水柱',36,B,'mm');t(d,(570,140),'光从左向右',36,INK,'mm');t(d,(425,600),'真实数值折射路径；无玻璃壁',36,INK,'ms');save(i,'05-rays.png','平行光束按两次Snell折射实际追迹，出射靠近光轴后分开')
i,d=c(630,'不同高度的光线，交点也不同')
hs=np.linspace(.01,.9,100);fx=np.array([forward(float(h))[-1] for h in hs]);x0,y0,w,h=115,130,650,340
for v in [1.3,1.5,1.7,1.9,2.1]:
 yy=y0+h*(2.1-v)/.85;l(d,[(x0,yy),(x0+w,yy)],GRID,3);t(d,(x0-12,yy),f'{v:.1f}',36,INK,'rm')
l(d,[(x0+w*j/99,y0+h*(2.1-val)/.85) for j,val in enumerate(fx)],O,7)
for frac,lab in [(0,'0.01'),(.33,'0.30'),(.66,'0.60'),(1,'0.90')]:t(d,(x0+w*frac,y0+h+15),lab,36,INK,'mt')
t(d,(425,100),'与中心轴交点 x / R',36,O,'mt');t(d,(425,570),'入射光高度 / R；近轴交点约2R',36,INK,'ms')
save(i,'06-focus.png','从0.01R至0.9R的入射高度与实际交点x，非单一理想焦点')
def back_fig(title,s,filename,role):
 i,d=c(610,title);scale=48;x,y=390,350;fxy=lens_diagram(d,scale,(x,y));xx=x-scale*s;l(d,[(xx,185),(xx,515)],INK,6);t(d,(xx,167),'纸',36,INK,'ms')
 eye=fxy(np.array([8.,0.]));circle(d,*eye,10,INK,INK);t(d,(eye[0],eye[1]-30),'眼',36,INK,'ms')
 for u,col in [(-.60,G),(.60,O)]:
  o,p,q,target=backward(u,s);l(d,[fxy(o),fxy(p),fxy(q),fxy(target)],col,6);end=fxy(target);circle(d,*end,4 if s<2 else 9,col,col);a(d,fxy(target),fxy(q),col,4 if s<2 else 5)
  if s<2:
   yy=245 if u>0 else 435;label='上：橙点' if u>0 else '下：绿点';t(d,(50,yy),label,36,col);l(d,[(205,yy+24),end],col,3)
 t(d,(425,566),'光路按Snell逆向计算；实际光朝眼传播',36,INK,'ms');save(i,filename,role)
back_fig('纸离水柱较远时，两束光发生交叉',6,'07-far-rays.png','逆向从眼追迹到纸x=-6R；对应实际正向光路在水柱左方交叉')
back_fig('纸离水柱很近时，交叉尚未发生',1.5,'08-near-rays.png','逆向从眼到纸x=-1.5R；颜色在纸上的次序与入射视线一致')
us=np.linspace(-.60,.60,261);far=np.array([mapping(float(u),6) for u in us]);near=np.array([mapping(float(u),1.5) for u in us]);dry=us*(EYE+6)/EYE;assert np.all(np.diff(near)>0) and np.all(np.diff(far)<0)
i,d=c(670,'视线坐标与纸面坐标的映射')
x0,y0,w,h=100,180,690,350
for v in [-1,0,1]:
 yy=y0+h*(1.4-v)/2.8;l(d,[(x0,yy),(x0+w,yy)],GRID,3);t(d,(x0-12,yy),v,36,INK,'rm')
for yy,col in [(far,B),(near,O),(dry,G)]:l(d,[(x0+w*j/(len(yy)-1),y0+h*(1.4-v)/2.8) for j,v in enumerate(yy)],col,6)
for frac,lab in [(0,'−0.60'),(.5,'0'),(1,'+0.60')]:t(d,(x0+w*frac,y0+h+14),lab,36,INK,'mt')
t(d,(425,100),'纸面横坐标 / R（纵轴）',36,INK,'mt');t(d,(45,145),'绿：无水；橙：近纸；蓝：远纸',36,INK)
t(d,(425,640),'视线在杯中心平面的横坐标 / R',36,INK,'ms');save(i,'09-mapping.png','实际数值反向追迹：无水正、近纸正、远纸负，边缘非线性')
# actual horizontal remapping of synthetic diagonal stripe chart
def stripe(y,z):
 c=np.floor((y+.52*z)/.24).astype(int)%3
 pal=np.array([[189,60,64],[235,190,75],[46,127,94]],dtype=np.uint8);return pal[c]
def remap_panel(s,filename,title,role):
 i,d=c(755,title);U=np.linspace(-.60,.60,760);V=np.linspace(-.50,.50,200)[:,None];direct=U*(EYE+s)/EYE;water=np.array([mapping(float(u),s) for u in U])
 for j,(xmap,lab) in enumerate([(direct,'无水：直接看纸'),(water,'有水：用逆向追迹取样')]):
  yy=125+j*290;t(d,(40,yy-20),lab,36,INK);im=Image.fromarray(stripe(xmap[None,:],V));i.paste(im,(45,yy+38))
 t(d,(425,730),'只模拟水平采样，非照片或完整3D成像',36,INK,'ms');save(i,filename,role)
remap_panel(6,'10-far-stripes.png','远纸：斜条纹在水中倒向另一边','真实水平采样映射重建远纸斜条纹，同一图案逆转')
remap_panel(1.5,'11-near-stripes.png','近纸：条纹变形，但未左右翻转','相同场景仅更改纸距到1.5R；仍保留水平顺序')
i,d=c(690,'移动纸面，中心附近的映射会过零')
ss=np.linspace(1.05,6,100);slope=np.array([(mapping(.001,s)-mapping(-.001,s))/.002 for s in ss])
x0,y0,w,h=125,150,655,345
for v in [-1.5,-1,0,.5]:
 yy=y0+h*(.75-v)/2.25;l(d,[(x0,yy),(x0+w,yy)],GRID if v else INK,3);t(d,(x0-12,yy),v,36,INK,'rm')
l(d,[(x0+w*j/99,y0+h*(.75-v)/2.25) for j,v in enumerate(slope)],B,7)
for frac,lab in [(0,'1.05'),((3-1.05)/(6-1.05),'3'),((5-1.05)/(6-1.05),'5'),(1,'6')]:t(d,(x0+w*frac,y0+h+40),lab,36,INK,'mt')
cross=float(np.interp(0,slope[::-1],ss[::-1]));xx=x0+w*(cross-1.05)/(6-1.05);yy=y0+h*.75/2.25;circle(d,xx,yy,8,O,O);l(d,[(xx,yy+8),(xx,yy+72)],O,3);t(d,(xx,yy+90),'2.67R',36,O,'mt');t(d,(425,110),'近轴采样斜率（正向 / 反向）',36,B,'mt');t(d,(425,660),'纸距 / R，眼固定在8R',36,INK,'ms');save(i,'12-zero.png','真实近轴映射斜率随纸距从正变负；非精确实杯阈值')
photos=[('glass.jpg','R-DSC00449-WMC.jpg','JrPol','CC BY-SA 4.0','实际圆水杯条纹方向变化'),('spoon.jpg','Just_a_refraction.jpg','Federico Poni','CC BY 4.0','勺子在透明液体杯中的折射照片'),('drop.jpg','Refrac%C8%9Bia_printr-o_picatur%C4%83_de_ap%C4%83.jpg','Just In AR','CC0 1.0','水滴内颜色倒转实际照片')]
for name,src,author,license,role in photos:
 p=P/'originals/photos'/name;im=Image.open(p);meta.append(dict(path=str(p.relative_to(P)),width=im.width,height=im.height,role=role,source='https://commons.wikimedia.org/wiki/File:'+src,author=author,license=license,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(P/'experiment.json').write_text(json.dumps(dict(radius=R,eye_x=EYE,water_index=NW,snell_test_81=True,central_sample_range=[-.60,.60],near_strictly_increasing=True,far_strictly_decreasing=True,near_edge_check={str(u):float(mapping(u,1.5)) for u in [-.65,-.62,.62,.65]},incident_deg=45,refracted_deg=math.degrees(phi),parallel_focus={str(h):float(forward(h)[-1]) for h in [.01,.15,.3,.5,.75,.9]},u=us.tolist(),far=far.tolist(),near=near.tolist(),dry_far=dry.tolist(),slope_distances=ss.tolist(),slopes=slope.tolist(),approx_zero_dist=cross,zero_method="linear interpolation of neighboring finite-difference slopes"),ensure_ascii=False,indent=2)+'\n')
