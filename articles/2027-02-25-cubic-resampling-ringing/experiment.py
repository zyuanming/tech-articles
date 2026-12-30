import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from pathlib import Path
import json
from PIL import Image
font_manager.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc').get_name(),'font.size':19,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
out=Path(__file__).parent/'assets'; out.mkdir(exist_ok=True)
BLUE='#245f89'; RED='#bb3d45'; GREEN='#208775'
metadata=[]
def finish(fig,n,title,desc):
    fig.tight_layout(pad=1.2)
    p=out/f'{n:02d}.png';fig.savefig(p,dpi=140,facecolor='white');plt.close(fig)
    with Image.open(p) as im: metadata.append({'path':f'assets/{p.name}','width':im.width,'height':im.height,'role':desc,'type':'原创实验图','minimum_font_px':25})
def kernel(t,a=-.5):
    t=np.abs(t); return np.where(t<=1,(a+2)*t**3-(a+3)*t**2+1,np.where(t<2,a*t**3-5*a*t*t+8*a*t-4*a,0))
def calc(x,s,k):
    x=np.asarray(x); idx=np.floor(x).astype(int); o=np.arange(-1,3); j=idx[...,None]+o
    return np.sum(k(x[...,None]-j)*s[np.clip(j,0,len(s)-1)],axis=-1)
linear=lambda t:np.maximum(0,1-np.abs(t))
near=lambda t:(np.abs(t)<.5).astype(float)
s=np.array([.25]*6+[.75]*6)
x=np.linspace(2,9,701)
lin=calc(x,s,linear);cub=calc(x,s,kernel)
fig,ax=plt.subplots(figsize=(7,4.8));ax.plot(x,lin,label='线性',c=BLUE,lw=3);ax.plot(x,cub,label='三次',c=RED,lw=3);ax.scatter(np.arange(12),s,c='black',zorder=4);ax.axhline(.75,ls='--',c='gray');ax.axhline(.25,ls='--',c='gray');ax.set(xlim=(3.5,7.5),ylim=(.17,.83),xlabel='源像素坐标',ylabel='灰度（0～1）',title='放大边缘，出现新的亮暗带');ax.legend(loc='upper left');finish(fig,1,'边缘','同一个阶跃的实际采样曲线')
fig,ax=plt.subplots(figsize=(7,4));ax.stem(np.arange(12),s,linefmt=BLUE,markerfmt='o',basefmt=' ');ax.set(xlabel='源像素中心编号',ylabel='灰度',ylim=(0,1),title='输入：12个像素，一边暗、一边亮');finish(fig,2,'输入','源数据与中心坐标')
fig,ax=plt.subplots(figsize=(7,4));xx=np.linspace(4,7,301);ax.step(xx,s[np.floor(xx+.5).astype(int)],where='mid',c=GREEN,lw=3);ax.scatter(np.arange(4,8),s[4:8],c='black');ax.set(xlabel='源坐标',ylabel='灰度',ylim=(0,1),title='最近邻：直接沿用最近的样本');finish(fig,3,'最近邻','阶梯输出与取整')
fig,ax=plt.subplots(figsize=(7,4));ax.plot([5,6],[.25,.75],c=BLUE,lw=3);ax.scatter([5,5.25,6],[.25,.375,.75],c=[BLUE,RED,BLUE],s=90);ax.annotate('0.375',(5.25,.375),xytext=(5.4,.25),arrowprops={'arrowstyle':'->'});ax.set(xlim=(4.9,6.1),ylim=(0,1),xlabel='源坐标',ylabel='灰度',title='线性插值：距离决定两个样本的权重');finish(fig,4,'线性','手算四分之一位置')
fig,ax=plt.subplots(figsize=(7,4.6));t=np.linspace(-2,2,801);ax.plot(t,linear(t),label='线性',c=BLUE,lw=3);ax.plot(t,kernel(t),label='三次 a=-0.5',c=RED,lw=3);ax.axhline(0,c='gray');ax.fill_between(t,0,kernel(t),where=kernel(t)<0,color=RED,alpha=.3);ax.set(xlabel='输出位置与输入像素的距离',ylabel='权重',title='三次卷积核有两段负权重');ax.legend();finish(fig,5,'核','核的有限支撑与负瓣')
q=5.25; j=np.arange(4,8); w=kernel(q-j)
fig,ax=plt.subplots(figsize=(7,4));ax.bar(j,w,color=[RED if v<0 else BLUE for v in w]);ax.axhline(0,c='gray');ax.set(xticks=j,xlabel='输入像素中心编号',ylabel='权重',title='在 5.25 位置：四个权重之和等于1');finish(fig,6,'权重','具体位置的四个权重')
fig,ax=plt.subplots(figsize=(7,4));v=w*s[j];ax.bar(j,v,color=[RED if v<0 else GREEN for v in v]);ax.axhline(0,c='gray');ax.set(xticks=j,xlabel='源像素中心编号',ylabel='灰度 × 权重',title=f'四项相加 = {v.sum():.5f}');finish(fig,7,'乘积','计算实际贡献项')
fig,ax=plt.subplots(figsize=(7,4));a=np.ones(12)*.6;ax.plot(x,calc(x,a,kernel),c=GREEN,lw=3);ax.set(ylim=(0,1),xlabel='源坐标',ylabel='灰度',title='控制实验：常量灰度0.6不会凭空改变');finish(fig,8,'恒定','权重和为1的对照')
fig,ax=plt.subplots(figsize=(7,4));r=np.linspace(0,11,12)/11;ax.plot(x,calc(x,r,kernel),c=RED,lw=3,label='三次');ax.plot(x,x/11,c='black',ls='--',label='精确直线');ax.legend();ax.set(xlabel='源坐标',ylabel='灰度',title='远离边界的线性斜坡，三次卷积也能保留');finish(fig,9,'斜坡','线性一致性对照')
fig,ax=plt.subplots(figsize=(7,4));d=np.zeros(12);d[6]=1;ax.plot(x,calc(x,d,kernel),c=RED,lw=3,label='三次');ax.plot(x,calc(x,d,linear),c=BLUE,lw=3,label='线性');ax.legend();ax.axhline(0,c='gray');ax.set(xlabel='源坐标',ylabel='输出灰度',title='只有一个亮像素，负瓣仍然存在');finish(fig,10,'脉冲','响应局部亮点')
fig,ax=plt.subplots(figsize=(7,4));xx=np.linspace(3.5,7.5,401);full=np.array([0.]*6+[1.]*6);raw=calc(xx,full,kernel);ax.plot(xx,raw,c=RED,label='浮点输出');ax.plot(xx,np.clip(raw,0,1),c=BLUE,ls='--',label='限制到0～1');ax.set(xlabel='源坐标',ylabel='灰度',title='纯黑纯白阶跃：限幅会截掉超范围的波瓣');ax.legend();finish(fig,11,'限幅','实际越界值与限幅')
fig,ax=plt.subplots(figsize=(7,4));for_a=[-.25,-.5,-.75];[ax.plot(x,calc(x,s,lambda t:kernel(t,a)),label=f'a={a}',lw=2.5) for a in for_a];ax.set(xlim=(4,7),xlabel='源坐标',ylabel='灰度',title='调强负瓣，边缘过冲也随之改变');ax.legend();finish(fig,12,'参数','三种核参数实际比较')
# 2D separable sampling of original pixel icon, input values .25,.75
yy,xx=np.mgrid[:18,:18]; icon=np.where(((xx-8.5)**2+(yy-8.5)**2<34)|((xx>12)&(yy>10)),.75,.25)
p=(np.arange(180)+.5)/10-.5
def resize(im,k):
    hor=np.array([calc(p,row,k) for row in im])
    return np.array([calc(p,col,k) for col in hor.T]).T
l2=resize(icon,linear);c2=resize(icon,kernel)
fig,ax=plt.subplots(figsize=(6,5));ax.imshow(icon,cmap='gray',vmin=0,vmax=1,interpolation='nearest');ax.set(title='18×18 原始图标：只有两种灰度');ax.axis('off');finish(fig,13,'图标','二维人工原始样本')
fig,axs=plt.subplots(1,2,figsize=(7,4)); 
for a,im,tit in zip(axs,[l2,c2],['线性','三次']):a.imshow(im,cmap='gray',vmin=0,vmax=1,interpolation='nearest');a.set_title(tit);a.axis('off')
finish(fig,14,'二维','相同图标180×180实际插值结果')
fig,ax=plt.subplots(figsize=(7,4.5));im=ax.imshow(c2-l2,cmap='RdBu_r',vmin=-np.max(abs(c2-l2)),vmax=np.max(abs(c2-l2)));ax.axis('off');ax.set_title('三次减线性：差值集中在边缘');fig.colorbar(im,ax=ax,shrink=.7);finish(fig,15,'差值','二维差值定位')
res={'step_min':float(cub.min()),'step_max':float(cub.max()),'weights':w.tolist(),'at_5_25':float((w*s[j]).sum()),'constant_max_error':float(np.max(abs(calc(x,a if False else np.ones(12)*.6,kernel)-.6))),'ramp_max_error':float(np.max(abs(calc(x,r,kernel)-x/11))),'clipped_min':float(raw.min()),'clipped_max':float(raw.max()),'icon_cubic_min':float(c2.min()),'icon_cubic_max':float(c2.max()),'icon_difference_max':float(np.max(abs(c2-l2)))}
(Path(__file__).parent/'results.json').write_text(json.dumps(res,indent=2));(Path(__file__).parent/'figure-metadata.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2))
print(res)
