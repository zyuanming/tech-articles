"""Bilateral grayscale teaching model; all experiments reproducible."""
from pathlib import Path
import hashlib, json, os, math
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
HERE=Path(__file__).resolve().parent; OUT=HERE/'assets'; OUT.mkdir(exist_ok=True)
FONT=os.getenv('BILATERAL_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
def filter2(a,ss,sr,R,guide=None):
    a=np.asarray(a,dtype=float);g=a if guide is None else np.asarray(guide,dtype=float)
    if (a.ndim!=2 or not a.size or g.shape!=a.shape or not np.isfinite(a).all() or not np.isfinite(g).all() or np.any((a<0)|(a>1)) or np.any((g<0)|(g>1)) or not np.isfinite(ss) or ss<=0 or not isinstance(R,int) or R<0 or not sr>0):raise ValueError('invalid input')
    H,W=a.shape;pa=np.pad(a,R,mode='symmetric');pg=np.pad(g,R,mode='symmetric');num=np.zeros_like(a);den=np.zeros_like(a)
    for y in range(-R,R+1):
        for x in range(-R,R+1):
            v=pa[R+y:R+y+H,R+x:R+x+W];gv=pg[R+y:R+y+H,R+x:R+x+W]
            ws=math.exp(-.5*((x/ss)**2+(y/ss)**2))
            w=ws*np.exp(-.5*((gv-g)/sr)**2)
            num+=w*v;den+=w
    assert np.all(den>=1)
    return num/den
# oracle: scalar indexing and a single exponential of summed squared distances.
def index(k,n):
    z=k%(2*n);return z if z<n else 2*n-1-z
def oracle(a,ss,sr,R,g=None):
    H,W=a.shape;g=a if g is None else g;out=np.empty_like(a,dtype=float)
    for i in range(H):
        for j in range(W):
            terms=[];vals=[]
            for y in range(-R,R+1):
                for x in range(-R,R+1):
                    iy=index(i+y,H);jx=index(j+x,W)
                    w=math.exp(-((x*x+y*y)/(ss*ss)+(float(g[iy,jx]-g[i,j])/sr)**2)/2)
                    terms.append(w);vals.append(w*float(a[iy,jx]))
            out[i,j]=math.fsum(vals)/math.fsum(terms)
    return out
rng=np.random.default_rng(611)
source=HERE.parent/'2027-04-03-histogram-equalization/originals/photos/canyon-trail.jpg'
assert hashlib.sha1(source.read_bytes()).hexdigest()=='715af180dffeca5a9bff1b53e7acf0364c3c8468'
orig=Image.open(source).convert('L'); clean=np.array(orig.crop((100,190,292,382)),dtype=float)/255
sigma=.065;ss=2.;sr=.10;R=5
noise=np.clip(clean+rng.normal(0,sigma,clean.shape),0,1)
gaus=filter2(noise,ss,math.inf,R);bil=filter2(noise,ss,sr,R)
# hand example 1D
h=np.array([.22,.19,.20,.79,.81]);dx=np.arange(-2,3);sp=np.exp(-dx**2/2);ra=np.exp(-.5*((h-h[2])/.1)**2);w=sp*ra;norm=w/w.sum()
hand={'values':h.tolist(),'spatial':sp.tolist(),'range':ra.tolist(),'product':w.tolist(),'normalized':norm.tolist(),'sum':float(w.sum()),'numerator':float(w@h),'gaussian':float(sp@h/sp.sum()),'bilateral':float(norm@h)}
# synthetic step
step=np.full((80,128),.25);step[:,64:]=.75
sn=np.clip(step+rng.normal(0,sigma,step.shape),0,1)
sg=filter2(sn,ss,math.inf,R);sb=filter2(sn,ss,sr,R)
def rmse(a,b):return float(np.sqrt(np.mean((a-b)**2)))
def stepmetrics(a):
    res=np.concatenate([(a[:,:54]-.25).ravel(),(a[:,74:]-.75).ravel()])
    return {'flat_std':float(res.std()),'flat_rmse':float(np.sqrt(np.mean(res**2))),'jump':float((a[:,64]-a[:,63]).mean()),'rmse':rmse(a,step)}
stepm={n:stepmetrics(v) for n,v in [('clean',step),('noisy',sn),('gaussian',sg),('bilateral',sb)]}
# Photo masks defined by clean central gradient; exclude 1-px edge via inner slice.
gx=(clean[1:-1,2:]-clean[1:-1,:-2])/2;gy=(clean[2:,1:-1]-clean[:-2,1:-1])/2;gm=np.hypot(gx,gy)
q1,q3=np.quantile(gm,[.25,.75]);lo=gm<=q1;hi=gm>=q3
def photo_metrics(a):
    e=(a-clean)[1:-1,1:-1]
    return {'all':rmse(a,clean),'low_gradient':float(np.sqrt(np.mean(e[lo]**2))),'high_gradient':float(np.sqrt(np.mean(e[hi]**2)))}
pm={n:photo_metrics(v) for n,v in [('noisy',noise),('gaussian',gaus),('bilateral',bil)]}
# Vary one parameter at a time; fixed window R=5.
srs=[.025,.05,.1,.2,.4,1.0]; sss=[.5,1.,2.,4.,8.]
rp=[filter2(sn,ss,r,R) for r in srs]; pp=[filter2(noise,ss,r,R) for r in srs]
sp_out=[filter2(sn,s,sr,R) for s in sss]
range_metrics=[stepmetrics(a) for a in rp];range_photo=[photo_metrics(a) for a in pp];space_metrics=[stepmetrics(a) for a in sp_out]
# Impulse, weaker edge and guided counterexample.
imp=np.full((41,41),.25);imp[20,20]=.95
ig=filter2(imp,ss,math.inf,R);ib=filter2(imp,ss,sr,R)
weak=np.full((40,96),.48);weak[:,48:]=.54
wb=filter2(weak,ss,sr,R)
guide=np.full_like(step,.25);guide[:,69:]=.75
joint_bad=filter2(sn,ss,sr,R,guide);joint_good=filter2(sn,ss,sr,R,step)
# Nonlinear check with 1x3: independent impulses, sum etc. 
a=np.array([[.0,.5,0.]]);b=np.array([[.5,0.,0.]])
fa=filter2(a,1.,.2,1);fb=filter2(b,1.,.2,1);fab=filter2(a+b,1.,.2,1)
# Verify 80 random arrays, varying rectangle size including singleton axes and support larger than size.
test_rng=np.random.default_rng(612);err=0.;points=0;guide_cases=0
for i in range(80):
    shape=tuple(test_rng.integers(1,9,size=2));arr=test_rng.random(shape);g=test_rng.random(shape) if i%2 else None
    if g is not None: guide_cases+=1
    s=float(test_rng.uniform(.45,4));r=float(test_rng.uniform(.03,.8));rad=int(test_rng.integers(0,6))
    v=filter2(arr,s,r,rad,g);o=oracle(arr,s,r,rad,g)
    err=max(err,float(np.max(np.abs(v-o))));points+=v.size
    assert np.allclose(v,o,atol=2e-15,rtol=0)
oracle_photo=oracle(noise[:8,:9],ss,sr,R);assert np.allclose(oracle_photo,filter2(noise[:8,:9],ss,sr,R),atol=2e-15,rtol=0)
const=np.full((2,3),.37); assert np.allclose(filter2(const,2,.1,5),const,atol=1e-15,rtol=0)
res={'photo_sha1':hashlib.sha1(source.read_bytes()).hexdigest(),'crop_xyxy':[100,190,292,382],'seed':611,'noise_sigma_before_clip':sigma,'sigma_s':ss,'sigma_r':sr,'radius':R,'hand':hand,'step':stepm,'photo':pm,'photo_thresholds':[float(q1),float(q3)],'photo_mask_counts':[int(lo.sum()),int(hi.sum())],'range_values':srs,'range_step':range_metrics,'range_photo':range_photo,'space_values':sss,'space_step':space_metrics,'impulse_center':[float(imp[20,20]),float(ig[20,20]),float(ib[20,20])],'weak_jump_before':float(.54-.48),'weak_jump_after':float((wb[:,48]-wb[:,47]).mean()),'joint_good':stepmetrics(joint_good),'joint_bad':stepmetrics(joint_bad),'nonlinear_difference':float(np.max(np.abs(fab-fa-fb))),'oracle':{'seed':612,'cases':80,'guide_cases':guide_cases,'points':points,'max_abs':err,'photo_crop_points':72}}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
META=[]
def fig(rows=1,cols=1,h=4.5):return plt.subplots(rows,cols,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
    f.tight_layout(pad=.7) if i not in (7,14) else None;p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
    im=Image.open(p);META.append({'path':f'assets/{i:02}.png','role':role,'type':'原照裁剪/人工实验或原创计算示意','width':im.width,'height':im.height,'minimum_font_px':33})
def im(a,v,title):
    a.imshow(v,cmap='gray',vmin=0,vmax=1,interpolation='nearest');a.set_title(title);a.axis('off')
def line(a,x,y,**kw):a.plot(x,y,**kw);a.grid(alpha=.2)
blue='#3075a6';orange='#c65a30';green='#348267';gray='#778597'
# 1 real same crop 2x2
f,ax=fig(2,2,6.9)
for a,v,n in zip(ax.flat,[clean,noise,gaus,bil],['参考灰度','人工加噪','高斯滤波','双边滤波']):im(a,v,n)
save(f,1,'真实照片同一裁剪的参考、人工加噪与滤波实际效果')
f,ax=fig(1,2,4.8);a=ax[0,0];a.imshow(orig,cmap='gray',vmin=0,vmax=255);from matplotlib.patches import Rectangle
a.add_patch(Rectangle((100,190),192,192,facecolor='none',edgecolor='#eb9c36',linewidth=3));a.axis('off');a.set_title('原照灰度与裁剪框');im(ax[0,1],clean,'192×192 局部');save(f,2,'原照片与实验裁剪定位')
# 3 hand inputs
f,ax=fig(h=4.2);a=ax[0,0];a.bar(dx,h,color=[blue,blue,green,orange,orange]);a.set(xticks=dx,ylim=(0,1.02),xlabel='相对中心位置（像素）',ylabel='灰度值',title='一维五像素：中心靠近突变')
for x,v in zip(dx,h):a.text(x,v+.035,f'{v:.2f}',ha='center',fontsize=16)
save(f,3,'跨越明暗边界的一维手算输入')
# 4 same distances gaussian
f,ax=fig(h=4.2);a=ax[0,0];a.bar(dx,sp,color=blue);a.set(xticks=dx,ylim=(0,1.16),xlabel='相对中心位置（像素）',ylabel='空间权重',title='空间高斯：左右对称（σ=1 px）')
for x,v in zip(dx,sp):a.text(x,v+.035,f'{v:.3f}',ha='center',fontsize=16)
save(f,4,'距离相同的左右像素得到相同空间权重')
f,ax=fig(h=4.2);a=ax[0,0];a.bar(dx,ra,color=[blue,blue,green,orange,orange]);a.set(xticks=dx,ylim=(0,1.17),xlabel='邻点位置（像素）',ylabel='值域权重',title='值域高斯：亮侧与中心不相似')
for x,v in zip(dx,ra):a.text(x,v+.035,f'{v:.3f}' if v>.001 else '<.001',ha='center',fontsize=16)
save(f,5,'灰度差抑制跨边缘的像素权重')
f,ax=fig(h=4.4);a=ax[0,0];a.bar(dx,norm,color=green);a.set(xticks=dx,ylim=(0,.70),xlabel='邻点位置（像素）',ylabel='归一化权重',title='乘积再归一化：有效权重和为1')
for x,v in zip(dx,norm):a.text(x,v+.025,f'{v:.3f}' if v>.001 else '<.001',ha='center',fontsize=16)
save(f,6,'归一化之后的实际加权平均贡献')
# 7 two-dimensional adaptive kernel two pixels
f,ax=fig(1,2,4.6)
Y,X=np.mgrid[-R:R+1,-R:R+1];ws=np.exp(-(X*X+Y*Y)/(2*ss*ss))
for a,x,n in zip(ax.flat,[30,63],['平坦处（x=30）','暗边缘（x=63）']):
    patch=step[40-R:41+R,x-R:x+R+1];ww=ws*np.exp(-(patch-step[40,x])**2/(2*sr*sr));m=a.imshow(ww,cmap='viridis',vmin=0,vmax=1,interpolation='nearest');a.set_title(n);a.axis('off')
f.subplots_adjust(left=.04,right=.96,top=.88,bottom=.27,wspace=.12)
f.colorbar(m,cax=f.add_axes([.18,.16,.64,.035]),orientation='horizontal',ticks=[0,.5,1],label='乘积权重')
save(f,7,'同一空间核在不同中心灰度处形成不同二维有效权重（同色阶）')
f,ax=fig(2,2,4.9)
for a,v,n in zip(ax.flat,[step,sn,sg,sb],['人工参考阶梯','加噪','高斯输出','双边输出']):im(a,v,n)
save(f,8,'平坦噪声与明确阶梯边界的合成对照')
f,ax=fig(h=4.7);a=ax[0,0];x=np.arange(50,78)
for v,n,c,ls in [(step,'参考',gray,'--'),(sn,'加噪',green,':'),(sg,'高斯',blue,'-'),(sb,'双边',orange,'-')]:line(a,x,v.mean(axis=0)[x],label=n,c=c,ls=ls,lw=2)
a.set(xlabel='列 x（像素）',ylabel='整列平均灰度',title='边界附近的实际列均值',ylim=(.15,.85));a.legend(ncol=2)
save(f,9,'沿x列平均观察跨界过渡宽度和幅度')
f,ax=fig(2,1,7.4)
for a,key,title in [(ax[0,0],'flat_rmse','平坦区残差 RMSE（越小越接近）'),(ax[1,0],'jump','相邻两列均值差（参考0.5）')]:
 vals=[stepm[n][key] for n in ['noisy','gaussian','bilateral']];b=a.bar(['加噪','高斯','双边'],vals,color=[gray,blue,orange]);a.set_title(title);a.set_ylim(0,max(vals)*1.22);a.bar_label(b,fmt='%.3f',padding=3,fontsize=16)
save(f,10,'平坦区恢复误差与边缘跳变分开测量')
f,ax=fig(2,3,4.8)
for a,v,r in zip(ax.flat,pp,srs):im(a,v,f'σr={r:g}')
save(f,11,'真实照片改变值域尺度参数的六种输出')
f,ax=fig(h=4.7);a=ax[0,0];z=np.linspace(0,.6,301)
for r,c in zip([.025,.1,.4],[gray,orange,blue]):line(a,z,np.exp(-.5*(z/r)**2),label=f'σr={r:g}',c=c,lw=2)
a.set(xlabel='灰度差绝对值',ylabel='值域权重',title='值域尺度决定什么算相似');a.legend()
save(f,12,'同一灰度差在三种值域尺度下的实际权重')
f,ax=fig(2,1,7)
for a,key,lab in [(ax[0,0],'flat_rmse','平坦区 RMSE'),(ax[1,0],'jump','边界相邻列跳变')]:
 line(a,sss,[m[key] for m in space_metrics],marker='o',c=blue,lw=2);a.set(xlabel='σs（像素，固定半径5）',ylabel=lab)
save(f,13,'仅改变空间尺度时的平坦区-边缘指标')
f,ax=fig(1,3,4.0)
for a,v,n in zip(ax.flat,[noise,gaus,bil],['加噪误差','高斯误差','双边误差']):
 m=a.imshow(np.abs(v-clean),cmap='magma',vmin=0,vmax=.25,interpolation='nearest');a.set_title(n);a.axis('off')
f.subplots_adjust(left=.04,right=.96,top=.82,bottom=.30,wspace=.12)
f.colorbar(m,cax=f.add_axes([.18,.17,.64,.035]),orientation='horizontal',ticks=[0,.125,.25],label='绝对灰度误差')
f.suptitle('绝对误差：统一色标 0 至 0.25',fontsize=18)
save(f,14,'真实照片的参考误差图，统一颜色范围')
f,ax=fig(h=5.0);a=ax[0,0];x=np.arange(3)
for i,(n,c,label) in enumerate([('noisy',gray,'加噪'),('gaussian',blue,'高斯'),('bilateral',orange,'双边')]):
 vals=[pm[n][k] for k in ['all','low_gradient','high_gradient']];a.bar(x+(i-1)*.24,vals,width=.24,color=c,label=label)
a.set(xticks=x,xticklabels=['全局','低梯度','高梯度'],ylabel='RMSE',title='照片参考误差：三种区域');a.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.13));a.grid(alpha=.2,axis='y')
save(f,15,'照片整体、参考低梯度、高梯度区域的真实误差')
f,ax=fig(h=4.5);a=ax[0,0];x=np.arange(14,27)
for v,n,c in [(imp,'人工亮脉冲',gray),(ig,'高斯',blue),(ib,'双边',orange)]:line(a,x,v[20,x],label=n,c=c,lw=2)
a.set(xlabel='中心行 x（像素）',ylabel='灰度值',title='中心噪声过大时，双边可能保留它');a.legend()
save(f,16,'孤立亮脉冲反例的真实中心行')
f,ax=fig(h=4.5);a=ax[0,0];x=np.arange(42,55)
for v,n,c in [(weak,'参考弱边',gray),(wb,'双边',orange)]:line(a,x,v.mean(axis=0)[x],label=n,c=c,lw=2)
a.set(xlabel='列 x（像素）',ylabel='灰度值',title='微弱边界也可能被双边滤波变软',ylim=(.46,.56));a.legend()
save(f,17,'无噪弱边缘的保留限制')
f,ax=fig(h=4.8);a=ax[0,0];x=np.arange(55,79)
for v,n,c,ls in [(step,'参考阶梯',gray,'--'),(joint_good,'指导边界正确',green,'-'),(joint_bad,'指导右移5 px',orange,'-')]:line(a,x,v.mean(axis=0)[x],label=n,c=c,lw=2,ls=ls)
a.axvline(63.5,c=green,ls=':',lw=1.5);a.axvline(68.5,c=orange,ls=':',lw=1.5);a.set(xlabel='列 x（像素）',ylabel='整列均值',title='联合双边：指导图错位会损害边缘');a.legend();a.text(63.5,.82,'63.5',color=green,ha='right',fontsize=16);a.text(68.5,.82,'68.5',color=orange,ha='left',fontsize=16);a.set_ylim(.18,.88)
save(f,18,'理想和错位指导图的联合双边实际结果')
f,ax=fig(h=3);a=ax[0,0];a.axis('off');a.set(xlim=(-4.5,8.5),ylim=(0,2.2))
for i in range(-4,9):
 if i==8:continue
 j=index(i,4);a.text(i,.5,str(i),ha='center',fontsize=16);a.text(i,1.05,'abcd'[j],ha='center',fontsize=20,color=blue if 0<=i<4 else gray)
for x in [-.5,3.5]:a.axvline(x,c=orange,lw=2)
a.text(1.5,1.85,'半样本对称延拓：边缘样本重复',ha='center',fontsize=18)
save(f,19,'reflect边界的具体下标和镜像扩展')
f,ax=fig(h=3.8);a=ax[0,0];a.axis('off')
a.text(.5,.87,'独立直接循环验证',ha='center',fontsize=22)
for y,s in [(0.62,f'80组随机数组，{points}个输出像素'),(.42,f'{guide_cases}组独立指导图；包含单像素轴'),(.21,f'最大绝对差 {err:.2e}'),(.02,'另验真实裁片72点、常数图')]:a.text(.5,y,s,ha='center',fontsize=18)
save(f,20,'独立逐像素标量oracle实际试验覆盖')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
