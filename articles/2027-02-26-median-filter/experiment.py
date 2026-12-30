from pathlib import Path
from PIL import Image
import numpy as np, json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import scipy
from scipy.ndimage import uniform_filter, median_filter
from matplotlib import font_manager
import sys
font_manager.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc').get_name(),'font.size':19,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
out=Path(__file__).parent/'assets';out.mkdir(exist_ok=True);meta=[]
def finish(fig,n,role):
 fig.tight_layout(pad=1.1);p=out/f'{n:02d}.png';fig.savefig(p,dpi=140,facecolor='white');plt.close(fig)
 with Image.open(p) as im:meta.append({'path':f'assets/{p.name}','width':im.width,'height':im.height,'role':role,'minimum_font_px':25,'type':'原创数据图'})
def images(n,ims,titles,role,cmap='gray',lim=(0,255)):
 fig,axs=plt.subplots(2,2,figsize=(7,7)) if len(ims)==4 else plt.subplots(1,len(ims),figsize=(7,4.2));axs=np.atleast_1d(axs).ravel()
 for ax,a,t in zip(axs,ims,titles):ax.imshow(a,cmap=cmap,vmin=lim[0],vmax=lim[1],interpolation='nearest');ax.axis('off');ax.set_title(t)
 if n==15: fig.suptitle('暗色=0；亮色=120及以上',fontsize=19)
 finish(fig,n,role)
photo=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent.parent/'2027-02-23-counting-sort/originals/photos/moon.jpg'
base=np.asarray(Image.open(photo).convert('L').crop((1822,1822,2078,2078)),dtype=float)
rng=np.random.default_rng(20261231);u=rng.random(base.shape);noisy=np.where(u<.035,0,np.where(u<.07,255,base))
mean=uniform_filter(noisy,size=3,mode='nearest');median=median_filter(noisy,size=3,mode='nearest')
images(1,[base,noisy,mean,median],['原图','脉冲噪声','均值','中值'],'同一照片及两种滤波实际输出')
images(2,[base[96:144,96:144],noisy[96:144,96:144]],['原图局部','污染局部'],'同位置像素局部对照')
fig,ax=plt.subplots(figsize=(6,5));ax.imshow(u<.07,cmap='gray',interpolation='nearest');ax.set_title('污染位置：白色表示被赋值');ax.axis('off');finish(fig,3,'固定随机位置掩膜')
p=np.array([[80,80,80],[80,255,80],[80,80,80]])
fig,ax=plt.subplots(figsize=(5.5,4.5));ax.imshow(p,cmap='gray',vmin=0,vmax=255)
for (i,j),v in np.ndenumerate(p):ax.text(j,i,str(v),ha='center',va='center',color='black' if v>150 else 'white',fontsize=25)
ax.set_title('3×3：八个80，中间255');ax.axis('off');finish(fig,4,'手算输入')
fig,ax=plt.subplots(figsize=(7,4));ax.bar([0,1],[p.mean(),np.median(p)],color=['#bd5f43','#208775']);ax.set(xticks=[0,1],xticklabels=['均值','中值'],ylim=(0,120),ylabel='输出灰度',title='同一个窗口，两种算法')
for i,v in enumerate([p.mean(),np.median(p)]):ax.text(i,v+3,f'{v:.2f}',ha='center');finish(fig,5,'手算结果') if i==1 else None
fig,ax=plt.subplots(figsize=(7,3.5));ax.scatter(np.arange(1,10),np.sort(p.ravel()),s=130,c='#269282');ax.scatter(5,80,s=220,facecolors='none',edgecolors='red',linewidths=3);ax.set(xticks=np.arange(1,10),xlabel='从小到大排列后的序号',ylabel='灰度',title='第5项是中值，不是原空间中心');finish(fig,6,'排序位置')
fig,ax=plt.subplots(figsize=(7,4));ks=np.arange(10);m=(80*(9-ks)+255*ks)/9;med=np.where(ks>=5,255,80);ax.plot(ks,m,'o-',label='均值');ax.step(ks,med,where='mid',label='中值');ax.set(xlabel='窗口内被改成255的样本数',ylabel='输出灰度',title='污染超过半数，中值也会失守');ax.legend();finish(fig,7,'破坏点反例')
imp=np.full((11,11),80.);imp[5,5]=255
images(8,[uniform_filter(imp,3,mode='nearest'),median_filter(imp,3,mode='nearest')],['均值','中值'],'单个脉冲的二维传播')
edge=np.tile(np.r_[np.full(12,40.),np.full(12,200.)],(24,1))
fig,ax=plt.subplots(figsize=(7,4));ax.plot(edge[12],label='原始',lw=4,c='gray');ax.plot(uniform_filter(edge,3,mode='nearest')[12],label='均值');ax.plot(median_filter(edge,3,mode='nearest')[12],label='中值',ls='--');ax.set(xlim=(8,15),xlabel='横向像素',ylabel='灰度',title='直线边缘：均值混合两侧灰度');ax.legend();finish(fig,9,'阶跃边界')
line=np.full((21,21),40.);line[:,10]=200
images(10,[line,median_filter(line,3,mode='nearest')],['细线输入','中值输出'],'细线被删除的反例')
pts=np.full((21,21),40.);pts[9:12,9:12]=200
images(11,[pts,median_filter(pts,3,mode='nearest')],['小方块输入','中值输出'],'角点被削的反例')
fig,ax=plt.subplots(figsize=(7,4.2)); names=['污染','均值3','中值3','均值5','中值5'];vals=[np.mean(abs(a-base)) for a in [noisy,mean,median,uniform_filter(noisy,5,mode='nearest'),median_filter(noisy,5,mode='nearest')]];ax.bar(names,vals,color='#245f89');ax.set(ylabel='平均绝对灰度误差',title='月面照片：同一随机污染的误差');finish(fig,12,'五种方案错误比较')
images(13,[median_filter(noisy,3,mode='nearest')[96:144,96:144],median_filter(noisy,5,mode='nearest')[96:144,96:144]],['3×3中值局部','5×5中值局部'],'相同48×48局部，更大窗口的实际照片对比')
n2=base+rng.normal(0,12,base.shape);nn=sum([np.mean((a-base)**2) for a in [n2]])
fig,ax=plt.subplots(figsize=(7,4));names2=['加噪','均值3','中值3'];vals2=[float(np.mean((a-base)**2)) for a in [n2,uniform_filter(n2,3,mode='nearest'),median_filter(n2,3,mode='nearest')]];ax.bar(names2,vals2,color='#208775');ax.set(ylabel='均方误差',title='改成高斯噪声：结论需要重新测');finish(fig,14,'另一噪声模型')
images(15,[abs(mean-base),abs(median-base)],['均值误差','中值误差'],'同一色标的误差空间分布',cmap='magma',lim=(0,120))
res={'mae':dict(zip(names,map(float,vals))),'mse_gaussian':dict(zip(names2,vals2)),'polluted':int(np.sum(u<.07)),'salt':int(np.sum((u>=.035)&(u<.07))),'pepper':int(np.sum(u<.035)),'center_mean':float(p.mean()),'center_median':float(np.median(p)),'seed':20261231,'versions':{'numpy':np.__version__,'scipy':scipy.__version__,'matplotlib':matplotlib.__version__,'python':sys.version.split()[0]}}
(Path(__file__).parent/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2));(Path(__file__).parent/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2));print(res)
