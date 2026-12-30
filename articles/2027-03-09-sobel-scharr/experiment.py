"""Sobel/Scharr normalized correlations on true photo and controlled inputs."""
from pathlib import Path
import hashlib,json,numpy as np,scipy
from scipy import ndimage
from numpy.lib.stride_tricks import sliding_window_view
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image
P=Path(__file__).resolve().parent;O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';assert Path(font).exists()
font_manager.fontManager.addfont(font);plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
BLUE='#176b91';ORANGE='#b05a28';GREEN='#227c5a';RED='#a03b47';GRAY='#657480';PURPLE='#785599'
S=np.array([[-1,0,1],[-2,0,2],[-1,0,1]],float);C=np.array([[-3,0,3],[-10,0,10],[-3,0,3]],float)
errs={};counts={}
def corr(a,k,mode='edge'):
 b=np.pad(a,1,mode=mode);return np.einsum('ijxy,xy->ij',sliding_window_view(b,(3,3)),k,optimize=True)
def grad(a,name,mode='edge',scharr=False):
 k=C/32 if scharr else S/8
 gx=corr(a,k,mode);gy=corr(a,k.T,mode)
 mode2='nearest' if mode=='edge' else 'constant'
 ox=ndimage.correlate(a,k,mode=mode2,cval=0.);oy=ndimage.correlate(a,k.T,mode=mode2,cval=0.)
 errs[name]=max(float(np.max(np.abs(gx-ox))),float(np.max(np.abs(gy-oy))));counts[name]=2*a.size;assert errs[name]<1e-10
 return gx,gy,np.hypot(gx,gy)
source=P/'originals/photos/jones-point.jpg';assert hashlib.sha1(source.read_bytes()).hexdigest()=='c7392271a3d198a7fbf5f428ac310adb322b1a93'
with Image.open(source) as f:assert f.mode=='L';photo=np.array(f,dtype=float)
pgx,pgy,pm=grad(photo,'photo_sobel');cgx,cgy,cm=grad(photo,'photo_scharr',scharr=True)
# Raw photo 801x617; first comparison crop is without resize. All filters operate on full original.
crop=(slice(95,510),slice(190,755));thresholds=[12,24]
patch=np.array([[20,40,60],[25,45,65],[30,50,70]],float);p1,p2,p3=grad(patch,'hand_patch')
assert (p1[1,1],p2[1,1])==(20,5)
prod_x=patch*S;prod_y=patch*S.T
# Synthetic clean rectangle, Gaussian noise, and pre-smoothing.
N=72;yy,xx=np.mgrid[:N,:N];shape=(xx>=20)&(xx<54)&(yy>=18)&(yy<56);clean=np.where(shape,180.,70.)
rng=np.random.default_rng(20261231);noisy=np.clip(clean+rng.normal(0,8,clean.shape),0,255)
smooth=ndimage.gaussian_filter(noisy,1,mode='nearest')
gx0,gy0,mc=grad(clean,'clean');gx1,gy1,mn=grad(noisy,'noisy');gx2,gy2,ms=grad(smooth,'smooth')
flat=(yy>=5)&(yy<12)&(xx>=5)&(xx<67)
flat_means=[float(m[flat].mean()) for m in [mc,mn,ms]]
# Isolated 1D step and polarity (replicate boundary)
row=np.where(np.arange(17)>=8,180.,70.);asc=np.tile(row,(3,1));desc=250-asc
asx,asy,asm=grad(asc,'step_up');dsx,dsy,dsm=grad(desc,'step_down')
flatimg=np.full((16,16),100.);_,_,pad0=grad(flatimg,'flat_zero','constant');_,_,pad1=grad(flatimg,'flat_nearest')
# Angular response at center of sinusoidal field; independent analytic response for separable filters.
theta=np.arange(0,91,dtype=float);rad=np.deg2rad(theta);omega=np.pi/2;amplitude=100.;py,px=np.mgrid[-1:2,-1:2]
theta_errors={};gains={};analytic_errors={}
for name,k,den,weights in [('sobel',S,8,[1,2,1]),('scharr',C,32,[3,10,3])]:
 v=np.array([127.5+amplitude*np.sin(omega*(px*np.cos(t)+py*np.sin(t))) for t in rad])
 gx=np.einsum('nij,ij->n',v,k/den);gy=np.einsum('nij,ij->n',v,k.T/den)
 w0,w1,w2=weights
 ax=amplitude*np.sin(omega*np.cos(rad))*(w1+2*w0*np.cos(omega*np.sin(rad)))/(w1+2*w0)
 ay=amplitude*np.sin(omega*np.sin(rad))*(w1+2*w0*np.cos(omega*np.cos(rad)))/(w1+2*w0)
 analytic_errors[name]=max(float(np.max(np.abs(gx-ax))),float(np.max(np.abs(gy-ay))));assert analytic_errors[name]<1e-10
 theta_errors[name]=np.rad2deg(np.arctan2(gy,gx))-theta;gains[name]=np.hypot(gx,gy)/(amplitude*omega)
R={'photo':{'shape':list(photo.shape),'sha1':hashlib.sha1(source.read_bytes()).hexdigest(),'crop_xyxy':[190,95,755,510],'display_magnitude_max':45,'thresholds':thresholds,'sobel_counts':[int((pm>=t).sum()) for t in thresholds],'scharr_counts':[int((cm>=t).sum()) for t in thresholds],'sobel_max':float(pm.max()),'scharr_max':float(cm.max())},'hand':{'patch':patch.tolist(),'products_gx':prod_x.tolist(),'products_gy':prod_y.tolist(),'raw_gx':float(prod_x.sum()),'raw_gy':float(prod_y.sum()),'gx':float(p1[1,1]),'gy':float(p2[1,1]),'magnitude':float(p3[1,1]),'angle_deg':float(np.rad2deg(np.arctan2(p2[1,1],p1[1,1])))},'step':{'ascending_gx':asx[1].tolist(),'descending_gx':dsx[1].tolist()},'noise':{'seed':20261231,'sigma':8,'clip':[0,255],'smoothing_sigma':1,'flat_roi_xyxy':[5,5,67,12],'flat_gradient_means':flat_means,'clean_boundary_pixels_ge12':int((mc>=12).sum()),'noisy_pixels_ge12':int((mn>=12).sum()),'smoothed_pixels_ge12':int((ms>=12).sum())},'padding':{'constant_center_left':float(pad0[8,0]),'replicate_max':float(pad1.max())},'angles':{'theta_deg':theta.tolist(),'period_pixels':4,'amplitude':amplitude,'max_angle_abs_error_deg':{k:float(np.max(np.abs(v))) for k,v in theta_errors.items()},'gain_range':{k:[float(v.min()),float(v.max())] for k,v in gains.items()},'angle_errors':{k:v.tolist() for k,v in theta_errors.items()},'gains':{k:v.tolist() for k,v in gains.items()},'analytic_max_errors':analytic_errors},'oracle':{'max_errors':errs,'values_checked':sum(counts.values()),'by_input':counts},'versions':{'numpy':np.__version__,'scipy':scipy.__version__,'matplotlib':matplotlib.__version__}}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in R.items() if k!='angles'},ensure_ascii=False,indent=2));print({k:v for k,v in R['angles'].items() if k not in ['theta_deg','angle_errors','gains']})
meta=[]
def fig(title,x='',y='',size=(6,4.2)):
 f,a=plt.subplots(figsize=size);a.set(xlabel=x,ylabel=y);a.set_title(title,pad=12);a.grid(alpha=.15);return f,a
def end(f,i,role):
 f.tight_layout(pad=.8);p=O/f'{i:02}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
 with Image.open(p) as im:im.load();meta.append({'path':'assets/'+p.name,'width':im.width,'height':im.height,'role':role,'type':'原创算法计算图（摄影输入见来源）','minimum_font_px':33})
def show(a,v,title='',vmin=0,vmax=255,cmap='gray'):
 a.imshow(v,vmin=vmin,vmax=vmax,cmap=cmap,interpolation='nearest');a.set_title(title,pad=8);a.set_xticks([]);a.set_yticks([]);a.grid(False)
def cell(a,v,title,cmap='Blues',lim=None):
 v=np.array(v);a.imshow(v,cmap=cmap,interpolation='nearest',vmin=lim[0] if lim else None,vmax=lim[1] if lim else None);a.set_title(title,pad=8);a.set_xticks([]);a.set_yticks([])
 for y in range(v.shape[0]):
  for x in range(v.shape[1]):a.text(x,y,f'{v[y,x]:g}',ha='center',va='center',fontsize=22,color=GRAY if v[y,x]==0 else ('white' if abs(v[y,x])>max(abs(v.min()),abs(v.max()))*.78 else '#142e41'))
# 01 real photograph crop and actual computed gradient
f,axs=plt.subplots(1,2,figsize=(6,3.6));show(axs[0],photo[crop],'照片局部');show(axs[1],pm[crop],'Sobel 梯度',vmax=45);end(f,1,'同一个原照片局部与归一化梯度强度结果')
meta.append({'path':'originals/photos/jones-point.jpg','width':photo.shape[1],'height':photo.shape[0],'role':'1961年灯塔原始照片，完整实验输入','type':'真实USCG原站灰度JPEG未编辑','minimum_font_px':0})
# 03 actual row and gradient
f,axs=plt.subplots(2,1,figsize=(6,5.3),sharex=True);axs[0].step(range(17),row,where='mid',c=BLUE,lw=3);axs[0].set(title='亮度阶跃 70 → 180',ylabel='灰度值',ylim=(50,200));axs[1].stem(range(17),asx[1],basefmt=' ',linefmt=ORANGE,markerfmt='o');axs[1].set(title='中心差分的变化量',ylabel='灰度 / 像素',xlabel='像素列',ylim=(-4,65));end(f,3,'一维台阶灰度和中心差分出现的两个响应')
# 04 signed polarity
f,a=fig('同样是边缘，梯度符号可以相反','像素列','Gx（灰度 / 像素）')
a.plot(asx[1],'o-',c=BLUE,lw=2,label='暗到亮');a.plot(dsx[1],'o-',c=ORANGE,lw=2,label='亮到暗');a.axhline(0,c=GRAY);a.set(xlim=(4,12),ylim=(-65,65));a.legend(fontsize=17,frameon=False);end(f,4,'灰度反转时带符号梯度的实算对照')
# 05 actual patch
f,a=plt.subplots(figsize=(6,3.8));cell(a,patch,'三行三列的灰度邻域',cmap='gray',lim=(0,255));# numbers dark on dark choose white text
for txt in a.texts:txt.set_color('white')
end(f,5,'手算的真实3×3取样值')
# 06 x kernel, row product detail in panels
f,axs=plt.subplots(1,2,figsize=(6,3.7));cell(axs[0],S,'Sobel x 核',cmap='RdBu_r',lim=(-2,2));cell(axs[1],prod_x,'对应元素相乘',cmap='RdBu_r',lim=(-130,130))
# dark on positive high, white negative etc
for ax in axs:
 for txt in ax.texts:
  if abs(float(txt.get_text()))<max(abs(float(t.get_text())) for t in ax.texts)*.65:txt.set_color('#142e41')
end(f,6,'x核与手算逐元素乘积，求和160')
# 07 y kernel products
f,axs=plt.subplots(1,2,figsize=(6,3.7));cell(axs[0],S.T,'Sobel y 核',cmap='RdBu_r',lim=(-2,2));cell(axs[1],prod_y,'对应元素相乘',cmap='RdBu_r',lim=(-100,100))
end(f,7,'y核与手算逐元素乘积，求和40')
# 08 vector direction
f,a=fig('梯度方向朝灰度增加的一侧','x 分量','y 分量');a.set(xlim=(-2,25),ylim=(12,-6),aspect='equal');a.axhline(0,c=GRAY);a.axvline(0,c=GRAY);a.annotate('',(20,5),(0,0),arrowprops={'arrowstyle':'->','color':GREEN,'lw':3});a.plot([0,20,20],[0,0,5],ls='--',c=GRAY);a.text(7,-1.5,'Gx = 20',c=BLUE);a.text(24.8,2,'Gy=5',ha='right',c=ORANGE,fontsize=17);a.text(4,7.5,'|G| ≈ 20.62',c=GREEN);end(f,8,'真实手算梯度向量(20,5)的空间方向')
# 09 signed real photo component
f,axs=plt.subplots(1,2,figsize=(6,3.8));show(axs[0],pgx[crop],'Gx（左右变化）',vmin=-35,vmax=35,cmap='RdBu_r');show(axs[1],pgy[crop],'Gy（上下变化）',vmin=-35,vmax=35,cmap='RdBu_r');f.colorbar(axs[1].images[0],ax=list(axs),orientation='horizontal',ticks=[-35,0,35],fraction=.055,pad=.15);# manual avoid tight-layout warning
f.subplots_adjust(left=.03,right=.97,top=.86,bottom=.25,wspace=.08)
# use bbox default without tight adjustment helper
p=O/'09.png';f.savefig(p,dpi=150);plt.close(f)
with Image.open(p) as im:im.load();meta.append({'path':'assets/09.png','width':im.width,'height':im.height,'role':'同一真实照片的带符号左右和上下梯度','type':'原创算法计算图（摄影输入见来源）','minimum_font_px':33})
# 10 threshold actual cropped
f,axs=plt.subplots(1,2,figsize=(6,3.6));show(axs[0],(pm[crop]>=12).astype(float),'保留 |G| ≥ 12',vmax=1);show(axs[1],(pm[crop]>=24).astype(float),'保留 |G| ≥ 24',vmax=1);end(f,10,'真实照片两个阈值的边缘线变化')
# 11 edge vs segmentation
f,axs=plt.subplots(1,2,figsize=(6,3.8));show(axs[0],(mc>=12).astype(float),'梯度阈值',vmax=1);show(axs[1],shape.astype(float),'内部区域真值',vmax=1);end(f,11,'边缘像素集合与对象分割内部区域不同')
# 12 noisy input and edge output
f,axs=plt.subplots(2,2,figsize=(6,5.5))
for a,v,t,vm in zip(axs.flat,[clean,noisy,mc,mn],['干净 0–255','加噪 0–255','梯度 0–65','含噪梯度 0–65'],[255,255,65,65]):show(a,v,t,vmax=vm)
end(f,12,'同样Sobel作用于清洁及实际固定随机噪声输入')
# 13 denoise image and gradient
f,axs=plt.subplots(1,2,figsize=(6,3.8));show(axs[0],smooth,'平滑后 0–255');show(axs[1],ms,'梯度 0–65',vmax=65);end(f,13,'σ=1平滑预处理对真实含噪梯度的影响')
# 14 profile noisy vs blur
f,a=fig('去噪也会把真实边缘变软','像素列 x','平均 |Gx|');xx1=np.arange(N)
for v,col,lab in [(gx0,GRAY,'干净'),(gx1,ORANGE,'加噪'),(gx2,GREEN,'先平滑')]:a.plot(xx1,np.abs(v[26:44]).mean(axis=0),c=col,lw=2,label=lab)
a.set(xlim=(13,28),ylim=(0,68));a.legend(fontsize=17,frameon=False);end(f,14,'横切矩形左边缘的实际18行平均剖面')
# 15 boundary phantom
f,axs=plt.subplots(1,2,figsize=(6,3.8));show(axs[0],pad0,'外侧补零',vmax=65);show(axs[1],pad1,'复制边界',vmax=65);end(f,15,'恒定灰度100的两种边界延拓导致伪边缘')
# 16 Scharr kernel
f,axs=plt.subplots(1,2,figsize=(6,3.7));cell(axs[0],S,'Sobel（除以 8）',cmap='RdBu_r',lim=(-2,2));cell(axs[1],C,'Scharr（除以 32）',cmap='RdBu_r',lim=(-10,10));end(f,16,'两种x方向3×3核及公平归一化')
# 20 actual sinusoidal field geometry, fixed amplitude/frequency/center phase, varied orientation only
f,axs=plt.subplots(1,3,figsize=(6,3.4))
gy0,gx0=np.mgrid[-6:7,-6:7]
for ax,deg in zip(axs,[0,30,45]):
 angle=np.deg2rad(deg);wave=127.5+amplitude*np.sin(omega*(gx0*np.cos(angle)+gy0*np.sin(angle)))
 show(ax,wave,f'{deg}°',vmin=0,vmax=255)
 ax.annotate('',xy=(6+4*np.cos(angle),6+4*np.sin(angle)),xytext=(6,6),arrowprops={'arrowstyle':'->','color':'#e47220','lw':3,'mutation_scale':20})
 ax.scatter([6],[6],s=30,c='#e47220',edgecolors='white',linewidths=1,zorder=5)
f.suptitle('只改变方向：周期 4 像素',fontsize=19,y=.97)
f.tight_layout(rect=[0,.05,1,.87],pad=.6)
p=O/'20.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
with Image.open(p) as im:im.load();meta.append({'path':'assets/20.png','width':im.width,'height':im.height,'role':'按同一正弦公式实算三种方向的条带和中心真实梯度箭头','type':'原创算法计算图','minimum_font_px':33})
# 17 directional angle bias actual sampled field
f,a=fig('同一空间频率，旋转方向会影响估计','真实梯度方向 (°)','方向误差 (°)');a.plot(theta,theta_errors['sobel'],c=BLUE,lw=2.5,label='Sobel');a.plot(theta,theta_errors['scharr'],c=GREEN,lw=2.5,label='Scharr');a.axhline(0,c=GRAY);a.set(xticks=[0,15,30,45,60,75,90]);a.legend(fontsize=17,frameon=False);end(f,17,'周期4像素的正弦场中心梯度方向角误差')
# 18 amplitude angular response normalized truth
f,a=fig('方向更准，不等于幅度没有衰减','真实梯度方向 (°)','估计幅值 / 真实幅值');a.plot(theta,gains['sobel'],c=BLUE,lw=2.5,label='Sobel');a.plot(theta,gains['scharr'],c=GREEN,lw=2.5,label='Scharr');a.set(xticks=[0,15,30,45,60,75,90],ylim=(.5,1.03));a.axhline(1,c=GRAY,ls='--');a.legend(fontsize=17,frameon=False);end(f,18,'相同正弦测试下真实幅值比及方向变化')
# 19 photo detail actual comparison
detail=(slice(260,465),slice(245,605))
f,axs=plt.subplots(1,2,figsize=(6,3.5));show(axs[0],pm[detail],'Sobel',vmax=45);show(axs[1],cm[detail],'Scharr',vmax=45);end(f,19,'真实照片墙面窗口局部同尺度两核结果')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
