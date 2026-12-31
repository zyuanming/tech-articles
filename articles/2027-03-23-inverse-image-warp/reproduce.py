from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle,Polygon
root=Path(__file__).resolve().parent
assets=root/'assets';assets.mkdir(exist_ok=True)
photo=root/'originals/photos/earth-apollo17.jpg'
assert hashlib.sha1(photo.read_bytes()).hexdigest()=='f0819d13a38e76038e8b0b31a253ba6224de903b'
src=np.asarray(Image.open(photo).convert('RGB').resize((192,192),Image.Resampling.LANCZOS))/255
M=np.array([[20,-21],[21,20]])/29
bg=np.array([.12,.17,.22]);hole=np.array([1.,.22,.50])
def roundp(q):return np.floor(q+.5).astype(int)
def warp(src,A,shape,offset):
 h,w=src.shape[:2];H,W=shape
 yy,xx=np.indices((h,w));p=np.stack([xx.ravel(),yy.ravel()],axis=1)
 t=p@A.T+offset;r=roundp(t)
 f=np.broadcast_to(bg,(H,W,3)).copy();occ=np.zeros((H,W),int)
 for (x,y),(u,v) in zip(p,r):
  if 0<=u<W and 0<=v<H:f[v,u]=src[y,x];occ[v,u]+=1
 Y,X=np.indices((H,W));q=np.stack([X,Y],axis=-1);z=(q-offset)@np.linalg.inv(A).T
 ri=roundp(z);ix,iy=ri[...,0],ri[...,1]
 valid=(ix>=0)&(ix<w)&(iy>=0)&(iy<h)
 n=np.broadcast_to(bg,(H,W,3)).copy();n[valid]=src[iy[valid],ix[valid]]
 b=np.broadcast_to(bg,(H,W,3)).copy()
 # Nearest-edge extension within transformed pixel support; outside support constant bg.
 zc=np.clip(z,[0,0],[w-1,h-1]);lo=np.floor(zc).astype(int);hi=np.minimum(lo+1,[w-1,h-1]);u,v=np.moveaxis(zc-lo,-1,0)
 x0,y0=np.moveaxis(lo,-1,0);x1,y1=np.moveaxis(hi,-1,0)
 v0=src[y0,x0]*(1-u[...,None])+src[y0,x1]*u[...,None]
 v1=src[y1,x0]*(1-u[...,None])+src[y1,x1]*u[...,None]
 bb=v0*(1-v[...,None])+v1*v[...,None];b[valid]=bb[valid]
 lost=valid&(occ==0);outside=(~valid)&(occ>0)
 marked=f.copy();marked[lost]=hole
 counts={'destination_pixels':H*W,'inside':int(valid.sum()),'holes':int(lost.sum()),'occupied':int((occ>0).sum()),'collision_pixels':int((occ>1).sum()),'extra_writes':int(np.maximum(occ-1,0).sum()),'outside_writes_pixels':int(outside.sum()),'in_bounds_writes':int(occ.sum())}
 return dict(f=f,marked=marked,n=n,b=b,occ=occ,valid=valid,z=z,counts=counts,t=t)
def centered(s,A,shape):
 h,w=s.shape[:2];H,W=shape;return np.array([(W-1)/2,(H-1)/2])-A@np.array([(w-1)/2,(h-1)/2])
# exact rational coefficients, coordinates of pixel centers are integer
offset=centered(src,M,(280,280))
r=warp(src,M,(280,280),offset)
small=np.stack(np.meshgrid(np.linspace(.15,.85,7),np.linspace(.15,.85,7)),axis=-1);small=np.concatenate([small,np.full((7,7,1),.55)],axis=-1)
S=np.array([[2.,0],[0,2.]])
s=warp(small,S,(14,14),np.array([.5,.5]))
rot=warp(small,M,(11,11),centered(small,M,(11,11)))
down=warp(small,np.eye(2)*.5,(5,5),centered(small,np.eye(2)*.5,(5,5)))
# independently calculate exact inverse inclusion for all rotation destinations with integer numerator arithmetic.
# centered transform: (u-139.5,v-139.5) -> M.T @ (...) + (95.5,95.5).
Y,X=np.indices((280,280));nx=20*(2*X-279)+21*(2*Y-279)+29*191;ny=-21*(2*X-279)+20*(2*Y-279)+29*191
valid_exact=(nx>=-29)&(nx<29*383)&(ny>=-29)&(ny<29*383)
assert np.array_equal(valid_exact,r['valid'])
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);tf=FontProperties(fname=font.get_file(),size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
meta=[]
def save(fig,num,role):
 p=assets/f'{num:02}.png';fig.savefig(p,dpi=110);plt.close(fig)
 with Image.open(p) as im: im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path='assets/'+p.name,width=w,height=h,role=role,type='原创计算实验/教学图',minimum_font_px=24))
def fig(title,sz=(7.2,5.2)):
 f,a=plt.subplots(figsize=sz,layout='constrained');a.set_title(title,fontproperties=tf,pad=12);return f,a
def pic(title,img,num,role):
 f,a=fig(title,(7.2,7.2));a.imshow(img,interpolation='nearest');a.axis('off');save(f,num,role)
def grid(a,w,h):
 a.set_xticks(range(w));a.set_yticks(range(h));a.set_xlim(-.55,w-.45);a.set_ylim(h-.45,-.55);a.set_aspect('equal');a.set_xticks(np.arange(-.5,w,1),minor=True);a.set_yticks(np.arange(-.5,h,1),minor=True);a.grid(which='minor',color='#899ba7',alpha=.6);a.tick_params(which='minor',length=0)
f,a=plt.subplots(1,2,figsize=(7.2,4.3),layout='constrained')
for ax,im,t in zip(a,[r['marked'],r['n']],['推送：粉色为空洞','回查：逐格取样']):
 ax.imshow(im,interpolation='nearest');ax.axis('off');ax.set_title(t,fontproperties=font)
save(f,1,'真实NASA照片旋转，前向写入与逆查同一画布；粉色标出空洞')
with Image.open(photo) as im:w,h=im.size
meta.append(dict(path='originals/photos/earth-apollo17.jpg',width=w,height=h,role='NASA Apollo 17 原始公开照片',type='真实公版原照',minimum_font_px=None))
f,a=fig('像素中心位于整数坐标');grid(a,4,3)
for y in range(3):
 for x in range(4):a.scatter(x,y,c='#367b9f',s=75);a.text(x,y+.25,f'{x},{y}',ha='center',fontsize=15)
a.set_xlabel('x');a.set_ylabel('y');save(f,3,'像素中心和连续覆盖方格的约定')
f,a=fig('放大2倍：原中心变成新坐标');grid(a,6,6)
for y in range(3):
 for x in range(3):
  u,v=2*x+.5,2*y+.5;a.scatter(u,v,c='#ce6a31',s=70);a.annotate('',xy=(np.floor(u+.5),np.floor(v+.5)),xytext=(u,v),arrowprops=dict(arrowstyle='->',color='#ce6a31',lw=2))
save(f,4,'2倍放大并平移0.5；源中心落在半整数并四舍五入写目标')
pic('放大：直接写入后留下空格',s['marked'],5,'7×7源变14×14，147空洞直接显示')
pic('放大：每个目标中心都反查',s['n'],6,'逆查最近邻放大填满196格')
f,a=fig('反查：四个新中心对应同一旧格');a.set_aspect('equal');a.set_xlim(-.85,1.02);a.set_ylim(.72,-.72);a.set_xticks([-.5,-.25,0,.25,.5]);a.set_yticks([-.5,-.25,0,.25,.5]);a.add_patch(Rectangle((-.5,-.5),1,1,fc='#e0e9ee',ec='#367b9f',lw=2));a.set_xlabel('源 x');a.set_ylabel('源 y')
colors=['#367b9f','#259887','#ce6a31','#8764a1']
for (u,v),c in zip([(0,0),(1,0),(0,1),(1,1)],colors):
 x,y=(u-.5)/2,(v-.5)/2;a.scatter(x,y,s=180,color=c,edgecolor='white');a.annotate(str((u,v)),(x,y),xytext=(0,16 if y>0 else -20),textcoords='offset points',fontsize=16,color=c,ha='center')
a.scatter(0,0,s=100,c='black',marker='+');a.annotate('源中心',(0,0),xytext=(.66,0),ha='left',va='center',fontsize=15,arrowprops=dict(arrowstyle='->',color='black'),annotation_clip=False);save(f,7,'目标左上四格逆查位置-0.25,+0.25，最近邻均为源(0,0)')
f,a=fig('旋转后连续中心与取整位置');grid(a,11,11)
a.scatter(rot['t'][:,0],rot['t'][:,1],c='#367b9f',s=30,label='连续目标')
roundt=roundp(rot['t']);a.scatter(roundt[:,0],roundt[:,1],facecolors='none',edgecolors='#ce6a31',s=95,label='落格中心')
a.legend(prop=font,loc='upper center',ncol=2,bbox_to_anchor=(.5,-.08));save(f,8,'7×7格点的有理旋转连续点与落格结果')
f,a=fig('哪些格子被写了几次？');grid(a,11,11)
c=np.broadcast_to(bg,(11,11,3)).copy();c[rot['valid']&(rot['occ']==0)]=hole;c[rot['occ']==1]=[.33,.64,.76];c[rot['occ']>1]=[.88,.64,.25]
a.imshow(c,interpolation='nearest')
for y,x in zip(*np.nonzero(rot['occ']>0)):a.text(x,y,str(rot['occ'][y,x]),ha='center',va='center',color='black',fontsize=14)
save(f,9,'旋转7×7格子实际占用次数，粉色内部空洞，金色多写')
f,a=fig('缩小也可能多点挤进同一格');grid(a,5,5);a.imshow(down['occ'],cmap='Blues',vmin=0,vmax=max(4,down['occ'].max()))
for y in range(5):
 for x in range(5):a.text(x,y,str(down['occ'][y,x]),ha='center',va='center',color='white' if down['occ'][y,x]>2 else 'black')
save(f,10,'7×7缩为0.5倍，目标格写入次数，展示重叠')
pic('真实照片：前向落格（空洞标粉）',r['marked'],11,'真实照片旋转前向落格，展示完整空洞分布')
pic('真实照片：逐个目标像素反查',r['n'],12,'真实照片反向最近邻结果，支持域内无空洞')
f,a=fig('一个反查点的四个邻居');grid(a,2,2)
for x,y,z in [(0,0,0),(1,0,100),(0,1,200),(1,1,240)]:
 a.add_patch(Rectangle((x-.42,y-.42),.84,.84,fc=str(.1+.8*z/240)));a.text(x,y,str(z),ha='center',va='center',color='white' if z<200 else 'black',fontsize=24)
a.plot(.25,.4,'o',c='#ce6a31',ms=12);a.annotate('(.25, .4)',(.25,.4),xytext=(25,-20),textcoords='offset points',color='#ce6a31',fontsize=17)
save(f,13,'反查亚像素点(0.25,0.4)与四个灰值邻居')
# actual image crop to distinguish NN/bilinear with same location and display scale
f,a=plt.subplots(1,2,figsize=(7.2,4.4),layout='constrained')
for ax,img,t in zip(a,[r['n'],r['b']],['最近邻','双线性']):
 ax.imshow(img[100:140,85:125],interpolation='nearest');ax.set_title(t,fontproperties=font);ax.axis('off')
save(f,14,'真实旋转照片相同坐标40×40局部，比较两种反查插值')
f,a=fig('内部空洞与有效域外背景',(7.2,6.5))
m=np.broadcast_to(bg,(280,280,3)).copy();m[r['valid']]=[.25,.66,.60];m[r['valid']&(r['occ']==0)]=hole;m[~r['valid']&(r['occ']>0)]=[.90,.65,.30]
a.imshow(m,interpolation='nearest');a.axis('off');save(f,15,'逆查有效支持域绿色、内部未写粉红、外部误入金色、画布背景深灰')
f,a=fig('可逆与不可逆的区别',(7.2,4.6));a.axis('off');a.set_xlim(-.5,6.5);a.set_ylim(-1,3.8)
for off,mat,label in [(0,M,'旋转：面积不为0'),(4,np.array([[1,0],[0,0]]),'压扁：面积为0')]:
 pts=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])@mat.T+[off+1,1.5]
 a.add_patch(Polygon(pts,closed=True,facecolor='#8ebac8',edgecolor='#367b9f',lw=4));a.text(off+1,-.45,label,fontproperties=font,ha='center')
save(f,16,'可逆旋转与退化投影，面积及逆矩阵条件')
f,a=fig('同一幅图：计数不是观感',(7.2,4.5))
vals=[r['counts']['inside'],r['counts']['holes'],r['counts']['collision_pixels'],r['counts']['outside_writes_pixels']]
a.barh(range(4),vals,color=['#259887','#e53880','#ce6a31','#8764a1']);a.set_yticks(range(4),['有效域格数','内部空洞','多写格数','域外被写'],fontproperties=font);a.set_xlim(0,max(vals)*1.2)
for i,v in enumerate(vals):a.text(v+500,i,str(v),va='center')
save(f,17,'实际280×280旋转实验按支持域统计')
data={'photo_sha1':hashlib.sha1(photo.read_bytes()).hexdigest(),'matrix':M.tolist(),'source_shape':[192,192],'out_shape':[280,280],'offset':offset.tolist(),'rotation':r['counts'],'scale2':s['counts'],'small_rotation':rot['counts'],'scale_half':down['counts'],'small_rotation_occupancy':rot['occ'].tolist(),'small_rotation_valid':rot['valid'].astype(int).tolist(),'scale_half_occupancy':down['occ'].tolist(),'bilinear_example':(0*.75+100*.25)*.6+(200*.75+240*.25)*.4,'exact_mask_check':True}
(root/'results.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n');(root/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print({k:v for k,v in data.items() if not isinstance(v,list)})
