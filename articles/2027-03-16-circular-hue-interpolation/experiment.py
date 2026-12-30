"""Hue-angle interpolation on encoded sRGB HSL/HSV; original model and CC0 photo derivation."""
from pathlib import Path
import math,colorsys,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
from matplotlib.colors import rgb_to_hsv as mpl_rgb2hsv
from PIL import Image,ImageOps
P=Path(__file__).resolve().parent;O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';font_manager.fontManager.addfont(font);plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False})
BLUE='#176b91';GREEN='#237b5b';ORANGE='#ad5b29';RED='#a53c46';GRAY='#657481';DARK='#34454e';PURPLE='#8253ac'
def delta(a,b,mode='shorter'):
 d=np.asarray(b)%360-np.asarray(a)%360
 if mode=='shorter':return np.where(d>180,d-360,np.where(d< -180,d+360,d))
 if mode=='longer':return np.where((d>0)&(d<180),d-360,np.where((d> -180)&(d<=0),d+360,d))
 if mode=='increasing':return np.where(d<0,d+360,d)
 if mode=='decreasing':return np.where(d>0,d-360,d)
 if mode=='naive':return d
 raise ValueError(mode)
def hue(a,b,t,mode='shorter'):return (np.asarray(a)%360+t*delta(a,b,mode))%360
def convert(h,s,q,space='hsl'):
 h,s,q=np.broadcast_arrays(np.asarray(h)%360,s,q);c=(1-np.abs(2*q-1))*s if space=='hsl' else q*s;m=q-c/2 if space=='hsl' else q-c;x=c*(1-np.abs((h/60)%2-1));z=np.zeros_like(c);sector=(h//60).astype(int)%6;rp=np.stack([c,x,z,z,x,c]);gp=np.stack([x,c,c,x,z,z]);bp=np.stack([z,z,x,c,c,x]);return np.stack([np.take_along_axis(k,sector[None,...],axis=0)[0]+m for k in [rp,gp,bp]],axis=-1).clip(0,1)
def rgb8(x):return np.rint(np.asarray(x)*255).astype(np.uint8)
def decode(x):x=np.asarray(x);return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def encode(x):x=np.asarray(x);return np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)
# Independent enumerate integer angle candidates, using directed signed-distance semantics.
A,B=np.meshgrid(np.arange(360),np.arange(360),indexing='ij');raw=B-A;arcs=np.stack([raw-360,raw,raw+360],axis=-1)
short_ref=np.take_along_axis(arcs,np.argmin(np.abs(arcs),axis=-1)[...,None],axis=-1)[...,0];short_ref=np.where(np.abs(raw)==180,raw,short_ref);assert np.array_equal(short_ref,delta(A,B))
inc_ref=np.min(np.where(arcs>=0,arcs,1000),axis=-1);dec_ref=np.max(np.where(arcs<=0,arcs,-1000),axis=-1);assert np.array_equal(inc_ref,delta(A,B,'increasing'));assert np.array_equal(dec_ref,delta(A,B,'decreasing'))
long_ref=np.where(short_ref>0,short_ref-360,np.where(short_ref<0,short_ref+360,360));long_ref=np.where(np.abs(raw)==180,raw,long_ref);assert np.array_equal(long_ref,delta(A,B,'longer'))
# Compare independent colorsys HLS/HSV conversion on fixed random triples and boundary cases.
rng=np.random.default_rng(20261231);p=rng.random((2000,3));p[:,0]*=720;p[:,0]-=180;p=np.concatenate([p,[[h,s,q] for h in [0,60,120,180,240,300,359,360] for s in [0,1] for q in [0,.5,1]]]);err={}
for name,func in [('hsl',lambda h,s,q:colorsys.hls_to_rgb((h%360)/360,q,s)),('hsv',lambda h,s,q:colorsys.hsv_to_rgb((h%360)/360,s,q))]:
 ref=np.array([func(*z) for z in p]);ours=convert(*p.T,name);err[name]=float(np.max(np.abs(ours-ref)));assert err[name]<1e-14
# Main experiment: all colors encoded sRGB, HSL fixed S=1,L=.5.
t=np.linspace(0,1,257);modes=['naive','shorter','longer','increasing','decreasing'];main={k:{'delta':int(delta(359,1,k)),'mid_hue':float(hue(359,1,.5,k)),'mid_rgb8':rgb8(convert(hue(359,1,.5,k),1,.5)).tolist()} for k in modes};endpoints=rgb8(convert([359,1],1,.5)).tolist()
# Same numerical H,S and different V/L.
space_samples={k:rgb8(convert(30,.8,.6,k)).tolist() for k in ['hsl','hsv']}
# sRGB vs linear-light vs HSL on red-green; opaque, no alpha.
red=np.array([1.,0,0]);green=np.array([0.,1,0]);sr=(1-t[:,None])*red+t[:,None]*green;li=encode((1-t[:,None])*decode(red)+t[:,None]*decode(green));hh=convert(120*t,1,.5);blend={'encoded':rgb8(sr[128]).tolist(),'linear':rgb8(li[128]).tolist(),'hsl':rgb8(hh[128]).tolist()}
# Real CC0 original photo, crop chosen and resize with explicit LANCZOS.
orig=P/'originals/photos/rose.jpg';assert hashlib.sha1(orig.read_bytes()).hexdigest()=='25ec2ff168d1bb4bcd3ff8402466a18c70d3fb54'
with Image.open(orig) as im:im.load();origsize=im.size;ic=im.info.get('icc_profile');crop=ImageOps.exif_transpose(im).convert('RGB').crop((1000,1050,1900,1680)).resize((360,252),Image.Resampling.LANCZOS)
# Treat decoded 8-bit RGB as sRGB encoded for this teaching model; no colorimetric measurement.
photo=np.array(crop);rgb=photo/255.;hsv=mpl_rgb2hsv(rgb);ph=hsv[...,0]*360;ps=hsv[...,1];pv=hsv[...,2]
# Cross-check every pixel via independent Python colorsys.
ref=np.array([colorsys.rgb_to_hsv(*q) for q in rgb.reshape(-1,3)]).reshape(hsv.shape);assert np.max(np.abs(hsv-ref))<1e-13
valid=(ps>=.35)&(pv>=.12);ordinary=valid&(ph<=25);circular=valid&(np.abs(delta(0,ph))<=25);assert np.array_equal(circular,valid&((ph<=25)|(ph>=335)))
recolor=photo.copy();recolor[circular]=rgb8(convert((ph[circular]+120)%360,ps[circular],pv[circular],'hsv'));# only selected pixels changed
assert np.array_equal(recolor[~circular],photo[~circular])
# independent recolor selected reference colorsys, integer rounding
ind=rgb8(np.array([colorsys.hsv_to_rgb(((float(h)+120)%360)/360,float(s),float(v)) for h,s,v in zip(ph[circular],ps[circular],pv[circular])]))
assert np.array_equal(recolor[circular],ind)
R={'seed':20261231,'angular_pairs':129600,'angular_methods':4,'conversion_cases_per_space':len(p),'conversion_max_abs_errors':err,'main':main,'endpoints_rgb8':endpoints,'space_samples':space_samples,'blend_red_green_midpoints':blend,'ties':{'0_to_180':{k:int(delta(0,180,k)) for k in modes},'180_to_0':{k:int(delta(180,0,k)) for k in modes},'equal_30':{k:int(delta(30,30,k)) for k in modes}},'photo':{'sha1':hashlib.sha1(orig.read_bytes()).hexdigest(),'sha256':hashlib.sha256(orig.read_bytes()).hexdigest(),'size':origsize,'icc_profile_present':bool(ic),'crop_xyxy':[1000,1050,1900,1680],'resize':[360,252],'s_at_least':.35,'v_at_least':.12,'hue_distance_at_most':25,'ordinary_selected':int(ordinary.sum()),'circular_selected':int(circular.sum()),'upper_side_added':int((circular&~ordinary).sum()),'unchanged_outside':int((~circular).sum()),'hue_shift':120,'input_rgb_sha256':hashlib.sha256(photo.tobytes()).hexdigest(),'recolor_rgb_sha256':hashlib.sha256(recolor.tobytes()).hexdigest()},'versions':{'numpy':np.__version__,'matplotlib':matplotlib.__version__}}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(json.dumps(R,ensure_ascii=False,indent=2))
meta=[]
def fig(t,w=6.4,h=3.6):
 f,a=plt.subplots(figsize=(w,h));a.set_title(t,pad=10);return f,a
def blank(t,w=6.4,h=3.6):
 f,a=fig(t,w,h);a.set(xlim=(0,1),ylim=(0,1));a.axis('off');return f,a
def strip(a,y,c,label=None,x=.04,w=.92,h=.15):
 a.imshow(np.repeat(np.asarray(c)[None,:,:],20,axis=0),extent=(x,x+w,y-h/2,y+h/2),aspect='auto',interpolation='nearest')
 if label:a.text(x,y+h/2+.035,label,fontsize=18,color=DARK)
def save(f,n,role,kind='原创数学数值色彩图'):
 f.tight_layout(pad=.7);q=O/f'{n:02}.png';f.savefig(q,dpi=150,facecolor='white');plt.close(f)
 with Image.open(q) as im:im.load();meta.append({'path':'assets/'+q.name,'width':im.width,'height':im.height,'role':role,'type':kind,'minimum_font_px':31})
def swatch(a,x,y,c,label,ww=.26,hh=.36):
 a.add_patch(Rectangle((x-ww/2,y-hh/2),ww,hh,facecolor=c,edgecolor=GRAY,lw=1));a.text(x,y-hh/2-.08,label,ha='center',va='center',fontsize=18,color=DARK)
# 01 first actual difference
f,a=blank('359°到1°：两种走法，颜色截然不同',6.4,3.8);strip(a,.7,convert(hue(359,1,t,'naive'),1,.5),'普通数字插值（中点180°）',h=.22);strip(a,.28,convert(hue(359,1,t),1,.5),'最短弧插值（中点0°）',h=.22);a.text(.04,.04,'起点359°',ha='left',fontsize=17);a.text(.96,.04,'终点1°',ha='right',fontsize=17);save(f,1,'359°与1°普通及环形短弧的实际色条强反差')
# 02 endpoint samples
f,a=blank('两种红只差2°色相',6.4,3.4)
for x,h,c in zip([.27,.73],[359,1],convert([359,1],1,.5)):
 swatch(a,x,.65,c,f'{h}°',ww=.38,hh=.45);a.text(x,.14,str(tuple(rgb8(c).tolist())),ha='center',fontsize=18)
save(f,2,'HSL端点各自真实8位RGB值')
# 03 actual hue wheel
f,a=fig('色相是一圈，而且0°与360°是同一点',6.4,5.2);a.axis('off');a.set(aspect='equal',xlim=(-1.4,1.4),ylim=(-1.33,1.33));H=np.arange(360);theta=np.deg2rad(H);a.scatter(np.cos(theta),np.sin(theta),c=convert(H,1,.5),s=135,edgecolors='none')
for h in [0,60,120,180,240,300]:z=np.deg2rad(h);a.text(1.22*np.cos(z),1.22*np.sin(z),f'{h}°',ha='center',va='center',fontsize=18)
a.text(0,0,'HSL\nS=1, L=.5',ha='center',va='center',fontsize=20);save(f,3,'HSL色相轮真实计算，展示周期六色主方向')
# 04 unwrap axis
f,a=fig('从359走到361，就只跨过两度',6.4,3.3);a.set(xlim=(356.5,363.5),ylim=(-.6,1.25),xticks=range(357,364),yticks=[]);a.axhline(0,c=GRAY);a.axvline(360,c=GRAY,ls=':');a.annotate('',xy=(361,.52),xytext=(359,.52),arrowprops=dict(arrowstyle='-|>',color=GREEN,lw=3));
for x,hv in [(359,359),(360,0),(361,1)]:a.scatter(x,0,s=120,c=[convert(hv,1,.5)],edgecolors=GRAY,zorder=4);a.text(x,-.30,f'{hv}°',ha='center',fontsize=18)
a.text(360,.86,'展开后直线插值',ha='center',color=GREEN);a.set_xlabel('展开角度（未取模）');save(f,4,'展开359→361后取模，0°就是跨界中点')
# 05 two arcs geometry choose 350 and10 for visibility but main 359/1 tiny; explicitly zoomed separate pair 350/10
f,a=fig('350°到10°：20°短弧或340°长弧',6.4,5.1);a.axis('off');a.set(aspect='equal',xlim=(-1.42,1.42),ylim=(-1.25,1.25));
for h0,d,col in [(350,20,GREEN),(350,-340,ORANGE)]:
 z=np.deg2rad(np.linspace(h0,h0+d,300));a.plot(np.cos(z),np.sin(z),c=col,lw=4);j=180 if d<0 else 220;a.annotate('',xy=(np.cos(z[j+6]),np.sin(z[j+6])),xytext=(np.cos(z[j]),np.sin(z[j])),arrowprops=dict(arrowstyle='-|>',color=col,lw=3))
for hv in [350,10]:z=np.deg2rad(hv);a.scatter(np.cos(z),np.sin(z),c=RED,s=75,zorder=4);a.text(1.18*np.cos(z),1.18*np.sin(z),f'{hv}°',ha='center',va='center',fontsize=17)
a.text(0,.26,'短弧 +20°',ha='center',color=GREEN);a.text(0,-.15,'长弧 −340°',ha='center',color=ORANGE);save(f,5,'放大差异用350→10展示同一端点的两条定向圆弧')
# 06 angle interpolation actual graph
f,a=fig('插值前先展开，避免色相数字突然跳变',6.4,3.9);a.plot(t,359+t*delta(359,1),c=GREEN,lw=2.5,label='短弧展开');a.plot(t,359+t*delta(359,1,'naive'),c=ORANGE,lw=2.5,label='普通数值');a.axhline(360,c=GRAY,ls=':');a.set(xlabel='插值比例 t',ylabel='展开角度（°）',xticks=[0,.25,.5,.75,1]);a.set_ylim(-23,400);a.text(.02,372,'359°',ha='left',va='bottom',color=GREEN,fontsize=17);a.text(.98,374,'361°',ha='right',va='bottom',color=GREEN,fontsize=17);a.text(.98,18,'1°',ha='right',va='bottom',color=ORANGE,fontsize=17);a.legend(frameon=False,fontsize=16,loc='center right');save(f,6,'真实数值趋势：359→361短弧与359→1普通长路径')
# 07 tie
f,a=blank('正好相差180°：两条路一样长',6.4,3.9);strip(a,.73,convert(hue(0,180,t,'shorter'),1,.5),'0°→180°，保留+180°',h=.2);strip(a,.29,convert((0-180*t)%360,1,.5),'另一条等长弧 −180°',h=.2);save(f,7,'180°平局选择不同方向产生完全不同渐变')
# 08 fixed direction four gradients
f,a=blank('20°→300°：四种方向规则',6.4,5.2)
for y,k,z in zip([.84,.60,.36,.12],['shorter','longer','increasing','decreasing'],['短弧','长弧','角度增加','角度减少']):strip(a,y,convert(hue(20,300,t,k),1,.5),f'{z}：{int(delta(20,300,k)):+d}°',h=.13)
save(f,8,'20到300四种CSS式插值方法的实际色带')
# 09 equal endpoints special
f,a=blank('端点都是30°，长弧可整整走一圈',6.4,3.8);strip(a,.72,convert(hue(30,30,t,'shorter'),1,.5),'短弧：0°',h=.2);strip(a,.28,convert(hue(30,30,t,'longer'),1,.5),'长弧：+360°（CSS规则）',h=.2);save(f,9,'同色端点CSS longer全圈与shorter不移动')
# 10 hue powerless gray
f,a=blank('饱和度为0，换色相也仍是灰',6.4,3.2)
for x,h in zip([.17,.50,.83],[0,120,240]):swatch(a,x,.64,convert(h,0,.5),f'{h}°',ww=.25,hh=.45)
a.text(.5,.06,'全部 RGB8 = (128,128,128)',ha='center',fontsize=18);save(f,10,'无彩色S0的三种角度产生相同RGB')
# 11 missing hue custom policy
f,a=blank('从灰到红：不要让任意灰色角度带偏',6.4,3.8);strip(a,.72,convert(hue(120,0,t),t,.5),'灰被随意赋120°再插值',h=.2);strip(a,.28,convert(np.zeros_like(t),t,.5),'借用有彩端点0°再插值',h=.2);save(f,11,'灰色端点无固有色相，借用红端点色相避免人为绿黄过渡')
# 12 HSL HSV not identical coordinate values
f,a=blank('同样 H=30°、S=.8、末项=.6',6.4,3.4)
for x,k in zip([.27,.73],['hsl','hsv']):
 c=convert(30,.8,.6,k);swatch(a,x,.65,c,k.upper(),ww=.38,hh=.43);a.text(x,.13,str(tuple(rgb8(c).tolist())),ha='center',fontsize=18)
save(f,12,'HSL与HSV同数字不同真实RGB，L与V不能互换')
# 13 RGB color-space contrast
f,a=blank('红→绿：三种插值不会给同一个中点',6.4,4.9)
for y,c,l in [( .83,sr,'sRGB编码值线性插值'),(.51,li,'线性光RGB中插值'),(.19,hh,'HSL短弧插值')]:strip(a,y,c,l+' '+str(tuple(rgb8(c[128]).tolist())),h=.19)
save(f,13,'同一红绿端点三种插值模式实际中点RGB8')
# 14 photo original direct
meta.append({'path':'originals/photos/rose.jpg','width':origsize[0],'height':origsize[1],'role':'CC0原照片（下载后字节未修改）真实来源','type':'CC0 1.0 原件','license':'CC0 1.0','source':'https://commons.wikimedia.org/wiki/File:Red_Flower_rose.jpg'})
# 15 original crop
f,a=fig('真实照片裁剪：玫瑰花与背景',6.4,4.7);a.imshow(photo);a.axis('off');save(f,15,'CC0原照片局部裁剪及LANCZOS缩小后真实RGB','CC0照片衍生数值图')
# 16 masks
f,axs=plt.subplots(2,1,figsize=(6.4,7.7));
for a,m,l in zip(axs,[ordinary,circular],[f'只选0°～25°：{int(ordinary.sum())}像素',f'圆周距离≤25°：{int(circular.sum())}像素']):a.imshow(m,cmap='gray',vmin=0,vmax=1,interpolation='nearest');a.axis('off');a.set_title(l,fontsize=20)
save(f,16,'真实照片普通0至25规则和圆周红色选区对比，白为选中','CC0照片衍生数值图')
# 17 hue histogram
f,a=fig('相对红色±30°范围的真实像素',6.4,3.7);edges=np.arange(-30,31,5);rel=delta(0,ph[valid]);cnt,_=np.histogram(rel,bins=edges);a.bar(edges[:-1]+2.5,cnt,width=4.5,color=BLUE);a.axvline(0,c=GRAY,lw=1.6);a.axvspan(-25,25,color=ORANGE,alpha=.14);a.set(xlabel='相对0°的最短有符号角差（°）',ylabel='像素数',xticks=[-30,-20,-10,0,10,20,30]);a.text(3,max(cnt)*.84,'橙区：±25°选区',fontsize=16,color=ORANGE);save(f,17,'通过S V门限后只展示相对红色±30°范围的直方图，橙区为±25°选择','CC0照片衍生数值图')
# 18 recolor result
f,a=fig('选中红色附近像素，HSV色相增加120°',6.4,4.7);a.imshow(recolor);a.axis('off');save(f,18,'仅循环色相掩膜选中像素加120度，S、V保持，其他RGB字节保持','CC0照片衍生数值图')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
