"""Binary mathematical morphology with independent explicit set-offset oracle."""
from pathlib import Path
import json,hashlib,itertools
import numpy as np
import scipy
from scipy import ndimage as nd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
from PIL import Image
P=Path(__file__).resolve().parent;O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';font_manager.fontManager.addfont(font);plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False})
BLUE='#176b91';GREEN='#237b5b';ORANGE='#ad5b29';RED='#a53c46';GRAY='#657481';DARK='#34454e'
sq=np.ones((3,3),bool);cross=nd.generate_binary_structure(2,1);hor=np.ones((1,3),bool);vert=np.ones((3,1),bool);asym=np.array([[0,0,0],[0,1,1],[0,1,0]],bool)
def offsets(B,origin=(0,0)):
 anchor=np.array(B.shape)//2+np.array(origin);return [tuple((p-anchor).tolist()) for p in np.argwhere(B)]
def oracle(A,B,mode,origin=(0,0),border=0):
 S={tuple(p) for p in np.argwhere(A)};off=offsets(B,origin);h,w=A.shape
 def has(p):return p in S if 0<=p[0]<h and 0<=p[1]<w else bool(border)
 out=np.zeros_like(A)
 for y,x in itertools.product(range(h),range(w)):
  if mode=='E':out[y,x]=all(has((y+dy,x+dx)) for dy,dx in off)
  else:out[y,x]=any(has((y-dy,x-dx)) for dy,dx in off)
 return out
def E(a,b=sq,origin=0,border=0):return nd.binary_erosion(a,structure=b,origin=origin,border_value=border)
def D(a,b=sq,origin=0,border=0):return nd.binary_dilation(a,structure=b,origin=origin,border_value=border)
def OPN(a,b=sq,origin=0):return nd.binary_opening(a,structure=b,origin=origin,border_value=0)
def CLS(a,b=sq,origin=0):return nd.binary_closing(a,structure=b,origin=origin,border_value=0)
def metrics(a):return {'ones':int(a.sum()),'components_4':int(nd.label(a)[1])}
# A real historical published reproduction; explicit pixel crop and threshold.
orig=P/'originals/photos/typewriter-letter.jpg';assert hashlib.sha1(orig.read_bytes()).hexdigest()=='c779d990f802575f634eb748bb77f4b4dfe0c55e'
with Image.open(orig) as im:im.load();gray=np.array(im.convert('L'));origsize=im.size
crop=gray[205:320,10:400];threshold=215;M=crop<threshold;Op=OPN(M);Cl=CLS(M);E0=E(M);D0=D(M)
assert np.array_equal(Op,oracle(oracle(M,sq,'E'),sq,'D'));assert np.array_equal(Cl,oracle(oracle(M,sq,'D'),sq,'E'))
# One square object, attached thin spur, singleton, thin stroke.
A=np.zeros((11,17),bool);A[3:8,3:8]=1;A[5,8:12]=1;A[2,13]=1;A[8,12:16]=1
AE=E(A);AD=D(A);AO=OPN(A);assert np.array_equal(AO,oracle(oracle(A,sq,'E'),sq,'D'))
# Two broken solid strokes with 1-pixel gap and an internal 1-pixel hole.
B=np.zeros((11,17),bool);B[3:8,2:7]=1;B[3:8,8:13]=1;B[5,4]=0;BC=CLS(B);BD=D(B)
# Large hole remains when larger than structure.
H=np.zeros((13,17),bool);H[2:11,2:15]=1;H[5:8,5:12]=0;HC=CLS(H)
# Unary impulse differences by structure and anchor.
I=np.zeros((7,9),bool);I[3,4]=1;Dsq=D(I,sq);Dc=D(I,cross);Da=D(I,asym);Da_shift=D(I,asym,origin=(0,1));assert np.array_equal(Da_shift,oracle(I,asym,'D',(0,1)))
# Directional line selection.
L=np.zeros((11,17),bool);L[2,2:9]=1;L[4:10,13]=1;L[7,3]=1;LH=OPN(L,hor);LV=OPN(L,vert)
# Border case shows finite crop effects zero vs one boundary (E) and pad closing.
F=np.zeros((9,11),bool);F[2:7,:5]=1;FE0=E(F);FE1=E(F,border=1);FC=CLS(F);Fcp=CLS(np.pad(F,2))[2:-2,2:-2]
# Random test: use asymmetric origin too, enumerate sampled boolean outputs and boundary policies.
rng=np.random.default_rng(20261231);checks=[];total=0
for i in range(40):
 aa=rng.random((7,9))<rng.uniform(.1,.9);bb=[sq,cross,hor,vert,asym][i%5];oo=(0,1) if i%5==4 and i%2 else (0,0)
 count=0
 for border in [0,1]:
  for name,fn in [('E',E),('D',D)]:
   got=fn(aa,bb,origin=oo,border=border);ref=oracle(aa,bb,name,oo,border);assert np.array_equal(got,ref);count+=aa.size
 for name,fn,seq in [('open',OPN,('E','D')),('close',CLS,('D','E'))]:
  got=fn(aa,bb,origin=oo);ref=oracle(oracle(aa,bb,seq[0],oo),bb,seq[1],oo);assert np.array_equal(got,ref);count+=aa.size
 total+=count; checks.append({'case':i+1,'B':bb.astype(int).tolist(),'origin':oo,'compared_outputs':count,'mismatches':0})
R={'source':{'sha1':hashlib.sha1(orig.read_bytes()).hexdigest(),'sha256':hashlib.sha256(orig.read_bytes()).hexdigest(),'size':origsize,'crop_xyxy':[10,205,400,320],'threshold_lt':threshold,'input':metrics(M),'eroded':metrics(E0),'dilated':metrics(D0),'opened':metrics(Op),'closed':metrics(Cl)},'synthetic_A':{k:metrics(i) for k,i in [('input',A),('erosion',AE),('dilation',AD),('opening',AO)]},'synthetic_B':{k:metrics(i) for k,i in [('input',B),('dilation',BD),('closing',BC)]},'large_hole':{'before':int((~H[5:8,5:12]).sum()),'after':int((~HC[5:8,5:12]).sum())},'impulse':{'square':np.argwhere(Dsq).tolist(),'cross':np.argwhere(Dc).tolist(),'asym':np.argwhere(Da).tolist(),'asym_shift':np.argwhere(Da_shift).tolist()},'lines':{k:metrics(i) for k,i in [('input',L),('horizontal',LH),('vertical',LV)]},'boundary':{k:metrics(i) for k,i in [('input',F),('E0',FE0),('E1',FE1),('close0',FC),('close_padded',Fcp)]},'random':{'seed':20261231,'cases':checks,'compared_outputs':total},'versions':{'numpy':np.__version__,'scipy':scipy.__version__,'matplotlib':matplotlib.__version__}}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in R.items() if k!='random'},ensure_ascii=False,indent=2));print('random',total)
meta=[]
def fig(title,w=6.4,h=3.4):
 f,a=plt.subplots(figsize=(w,h));a.set_title(title,pad=10);return f,a
def mask(ax,m,title='',cells=False):
 ax.imshow(~m,cmap='gray',vmin=0,vmax=1,interpolation='nearest');ax.set_title(title,pad=7,fontsize=19);ax.set_xticks([]);ax.set_yticks([])
 for s in ax.spines.values():s.set_visible(False)
 if cells:
  h,w=m.shape
  for i in range(w+1):ax.axvline(i-.5,color='#c4cbce',lw=.55)
  for i in range(h+1):ax.axhline(i-.5,color='#c4cbce',lw=.55)
def pair(title,panels,labels,cell=False,w=6.4,h=4.5):
 f,axs=plt.subplots(len(panels),1,figsize=(w,h));f.suptitle(title,fontsize=21)
 for a,m,t in zip(np.atleast_1d(axs),panels,labels):mask(a,m,t,cell)
 return f
def save(f,n,role,kind='原创数值实验图'):
 f.tight_layout(pad=.7,rect=[0,0,1,.93] if f._suptitle is not None else None);p=O/f'{n:02}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
 with Image.open(p) as im:im.load();meta.append({'path':'assets/'+p.name,'width':im.width,'height':im.height,'role':role,'type':kind,'minimum_font_px':31})
# 01 real scan comparison
f=pair('同样的二值文字，先让小黑点消失',[M,Op],[f'阈值215：{metrics(M)["components_4"]}个连通块',f'3×3开运算：{metrics(Op)["components_4"]}个连通块'],h=6.0);save(f,1,'真实扫描裁剪阈值后的原掩膜与开运算输出','PD历史图像派生数值实验')
# 02 original photo directly referenced, no duplicate
meta.append({'path':'originals/photos/typewriter-letter.jpg','width':origsize[0],'height':origsize[1],'role':'1829信件的1924年出版复制图扫描，下载文件保持原字节','type':'PD授权原件','license':'Public Domain Mark 1.0','source':'https://commons.wikimedia.org/wiki/File:First_letter_on_a_typewriter_1829.jpg'})
# 03 crop gray
f,a=fig('原图裁剪：灰度保留纸面的浅色颗粒',6.5,2.75);a.imshow(crop,cmap='gray',vmin=0,vmax=255);a.set_xticks([]);a.set_yticks([]);save(f,3,'原件确定坐标裁剪的灰度图','PD历史图像派生数值实验')
# 04 histogram threshold
f,a=fig('本实验：灰度低于215即标为前景',6.4,3.6);counts=np.bincount(crop.ravel(),minlength=256);a.semilogy(np.arange(256),np.maximum(counts,0.8),color=BLUE);a.axvline(threshold,c=ORANGE,ls='--',lw=2);a.text(208,max(counts)*.15,'215',ha='right',color=ORANGE);a.set(xlabel='灰度（0黑、255白）',ylabel='像素频数',xlim=(0,255));save(f,4,'真实裁剪灰度直方图与阈值边界','PD历史图像派生数值实验')
# 05 structuring elements
f,axs=plt.subplots(1,3,figsize=(6.8,3.0))
for a,b,n in zip(axs,[sq,cross,hor],['方形','十字','横线']):mask(a,b,n,True);y,x=np.array(b.shape)//2;a.add_patch(Rectangle((x-.45,y-.45),.9,.9,fill=False,edgecolor=ORANGE,lw=2.5))
save(f,5,'三种结构元形状及橙框中心锚点')
# 06 synthetic A
f,a=fig('可控小图：实块、细枝、单点和细线',6.4,4.2);mask(a,A,'方块、细枝、单点、细线（黑=1）',True);save(f,6,'人工掩膜同时含可保留实块与不同细小结构')
# 07 erosion local fits
f,axs=plt.subplots(1,2,figsize=(6.5,4));
for a,p,lab in zip(axs,[(5,5),(3,3)],['中心：全部覆盖','边角：有白格']):
 y,x=p;m=A[y-2:y+3,x-2:x+3];mask(a,m,lab,True);a.add_patch(Rectangle((.5,.5),3,3,fill=False,edgecolor=ORANGE,lw=2.6));a.scatter(2,2,s=90,facecolor='none',edgecolor=GREEN if lab.startswith('中心') else RED,lw=2.5)
save(f,7,'3×3实际两锚点腐蚀判断，完整覆盖才留下中心')
# 08 erosion result
f,a=fig('一次腐蚀：只剩3×3核心',6.4,4.2);mask(a,AE,f'腐蚀：只剩{int(AE.sum())}格核心',True);save(f,8,'方形结构元实际腐蚀输出，孤点、细枝及细线消失')
# 09 impulse dilation patterns
f,axs=plt.subplots(1,2,figsize=(6.6,3.6));mask(axs[0],Dsq,'方形：9格',True);mask(axs[1],Dc,'十字：5格',True);save(f,9,'相同单点经方形与十字结构元膨胀形成不同覆盖范围')
# 10 dilation full synthetic
f,a=fig('一次膨胀：原来细线也被加粗',6.4,4.2);mask(a,AD,f'膨胀：连细线一起扩大到{int(AD.sum())}格',True);save(f,10,'原始小图直接膨胀使主体、细枝、噪点和线扩大')
# 11 opening restores square not lost details
f,a=fig('先腐蚀，再膨胀：主体回来，细枝没了',6.4,4.2);mask(a,AO,f'开运算：只恢复{int(AO.sum())}格主体',True);save(f,11,'同一A实际开运算恢复实块，已删小结构不恢复')
# 12 breaks input
f,a=fig('另一小图：一道裂缝和一个小孔',6.4,4.2);mask(a,B,f'一格裂缝和一格孔：共{int(B.sum())}格前景',True);save(f,12,'两实块相距一像素，左块含一个单像素内孔')
# 13 closed sequence
f=pair('先膨胀，再腐蚀',[BD,BC],[f'膨胀：{int(BD.sum())}格',f'闭运算：{int(BC.sum())}格'],cell=True,h=6.6);save(f,13,'闭运算真实两阶段，桥接裂缝并填小孔')
# 14 large hole survives
f,a=fig('孔若太大，3×3闭运算填不满',6.4,4.4);mask(a,HC,'3×3闭运算：3×7孔仍在',True);save(f,14,'大孔对同一结构元闭运算的反例')
# 15 axis select
f,axs=plt.subplots(3,1,figsize=(6.4,9.2));mask(axs[0],L,'原始：横线、竖线、孤点',True);mask(axs[1],LH,'1×3横向开运算',True);mask(axs[2],LV,'3×1纵向开运算',True);save(f,15,'同一合成线条输入，方向性结构元保留不同方向细线')
# 16 asym anchor
f,axs=plt.subplots(2,2,figsize=(6.6,5.5));
for a,x,lab in zip(axs[0],[1,2],['中心锚点','锚点右移1格']):
 mask(a,asym,lab,True);a.add_patch(Rectangle((x-.45,.55),.9,.9,fill=False,edgecolor=ORANGE,lw=2.5))
mask(axs[1,0],Da,'膨胀结果',True);mask(axs[1,1],Da_shift,'膨胀结果',True)
for a in axs[1]:a.scatter(4,3,s=85,facecolor='none',edgecolor=ORANGE,lw=2.5)
save(f,16,'非对称L结构元，同一单点，改变锚点导致膨胀位置偏移')
# 17 border
f,axs=plt.subplots(2,2,figsize=(6.6,5));
for a,m,l in zip(axs.ravel(),[FE0,FE1,FC,Fcp],['腐蚀外部0：9格','腐蚀外部1：12格','直接闭：20格','补边后闭：25格']):
 mask(a,m,l,True);a.axvline(-.5,color=ORANGE,lw=3,clip_on=False)
save(f,17,'橙线标左图像边界，真实腐蚀9/12格及闭运算20/25格')
# 18 real close
f=pair('同一真实文字：闭运算可能把邻近笔画粘住',[M,Cl],['阈值215','3×3闭运算'],h=6.0);save(f,18,'真实扫描掩膜与闭运算的实际结果及粘连风险','PD历史图像派生数值实验')
# 19 quantitative actual scan foreground and components
f,a=fig('真实裁剪：不同操作改变了多少前景？',6.4,3.8);names=['原掩膜','腐蚀','膨胀','开','闭'];vals=[int(q.sum()) for q in [M,E0,D0,Op,Cl]];xx=np.arange(5);a.bar(xx,vals,color=[GRAY,BLUE,ORANGE,GREEN,RED]);a.set_xticks(xx,names);a.set_ylim(0,max(vals)*1.2);a.set_ylabel('黑色前景像素数')
for x,v in zip(xx,vals):a.text(x,v+300,str(v),ha='center',fontsize=16)
save(f,19,'真实扫描同一裁剪及阈值下5种操作像素数量对照','PD历史图像派生数值实验')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
