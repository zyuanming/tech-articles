from pathlib import Path
import hashlib,json,os,platform
import numpy as np
from scipy.ndimage import correlate1d
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
HERE=Path(__file__).resolve().parent; OUT=HERE/'assets'
OUT.mkdir(exist_ok=True)
FONT=os.environ.get('PYRAMID_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
font_manager.fontManager.addfont(FONT)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':17,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5','text.color':'#24354b','axes.labelcolor':'#24354b','axes.titlecolor':'#24354b'})
meta=[]
def fig(rows=1,cols=1,h=4):return plt.subplots(rows,cols,figsize=(6.4,h),squeeze=False)
def done(f,n,role):
    f.tight_layout(pad=1.2);p=OUT/f'{n:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
    with Image.open(p) as im:w,h=im.size
    meta.append(dict(path=f'assets/{n:02}.png',type='原创程序实验图（部分含公版照片派生）',role=role,width=w,height=h,minimum_font_px=33))
def linear(a):
    return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a):
    a=np.clip(a,0,1);return np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
def panel(a,z,title,gray=False,**kw):
    a.imshow(z if gray else srgb(z),cmap='gray' if gray else None,interpolation='nearest',**kw)
    a.set_title(title);a.set_xticks([]);a.set_yticks([])
def reduce(a):
    z=correlate1d(a,[.25,.5,.25],axis=0,mode='nearest')
    if a.ndim==1:return z[::2]
    z=correlate1d(z,[.25,.5,.25],axis=1,mode='nearest')
    return z[::2,::2,...]
def expand_axis(a,n,axis):
    assert (n+1)//2==a.shape[axis]
    j=np.arange(n);lo=j//2;hi=np.minimum(lo+1,a.shape[axis]-1)
    t=(j%2)/2
    shape=[1]*a.ndim;shape[axis]=n;t=t.reshape(shape)
    return np.take(a,lo,axis=axis)*(1-t)+np.take(a,hi,axis=axis)*t
def expand(a,shape):
    z=expand_axis(a,shape[0],0)
    if len(shape)>1:z=expand_axis(z,shape[1],1)
    return z
def gaussian(a,n):
    g=[a]
    for _ in range(n):g.append(reduce(g[-1]))
    return g
def laplacian(g):
    return [a-expand(b,a.shape) for a,b in zip(g,g[1:])]+[g[-1]]
def rebuild(l):
    z=l[-1];st=[z]
    for a in reversed(l[:-1]):z=expand(z,a.shape)+a;st.append(z)
    return z,st
def blend(a,b,m,n):
    ga,gb,gm=gaussian(a,n),gaussian(b,n),gaussian(m,n)
    la,lb=laplacian(ga),laplacian(gb)
    lc=[x*w[...,None]+y*(1-w[...,None]) for x,y,w in zip(la,lb,gm)]
    return rebuild(lc)[0],(ga,gb,gm,la,lb,lc)
def luminance(a):return a@np.array([.2126,.7152,.0722])
def ramp(w,width=24):
    return np.clip((w-.5+width/2)/width,0,1)
source=HERE.parent/'2027-04-03-histogram-equalization/originals/photos/canyon-trail.jpg'
assert hashlib.sha1(source.read_bytes()).hexdigest()=='715af180dffeca5a9bff1b53e7acf0364c3c8468'
S=linear(np.asarray(Image.open(source).convert('RGB'),dtype=float)/255)
H,W=S.shape[:2];X=np.arange(W)
A=.60*S+.01
B=.90*S+.06
M=np.broadcast_to((X<W//2).astype(float),(H,W)).copy()
F24=np.broadcast_to(1-ramp(X-W//2+1,24),(H,W))
F96=np.broadcast_to(1-ramp(X-W//2+1,96),(H,W))
def direct(m):return A*m[...,None]+B*(1-m[...,None])
hard,narrow,wide=direct(M),direct(F24),direct(F96)
C,details=blend(A,B,M,5);ga,gb,gm,la,lb,lc=details
outputs={'hard':hard,'feather24':narrow,'feather96':wide,'multiband5':C}
results={'source_shape':list(S.shape),'levels':[list(g.shape[:2]) for g in ga],'seam_x':W//2,
         'seam_jump':{k:float(np.mean(abs(luminance(v)[:,W//2]-luminance(v)[:,W//2-1]))) for k,v in outputs.items()},
         'original_seam_jump':float(np.mean(abs(luminance(S)[:,W//2]-luminance(S)[:,W//2-1]))),'ranges':{k:[float(v.min()),float(v.max())] for k,v in outputs.items()}}
crop=(slice(100,245),slice(None))
f,ax=fig(3,1,8)
for a,z,t in zip(ax[:,0],[hard,narrow,C],['硬接缝','24 像素羽化','5 次降采样的多频段融合']):panel(a,z[crop],t)
done(f,1,'同一真实纹理的人工曝光差三种融合结果局部')
f,ax=fig(1,2,5.1)
for a,z,t in zip(ax[0],[A,B],['A：较暗版本','B：较亮版本']):panel(a,z,t)
done(f,2,'同一公版照片人工生成的两份严格对齐输入')
f,ax=fig(1,1,4.4);a=ax[0,0]
for z,t in zip([M,F24,F96],['硬切','24 像素','96 像素']):a.plot(X,z[0],label=t,lw=2)
a.set(xlim=(90,234),ylim=(-.05,1.05),xlabel='原图横向像素位置 x',ylabel='A 的混合权重');a.legend();a.grid(alpha=.2)
done(f,3,'硬切与不同宽度线性羽化的权重定义')
# exact hand example
u=np.array([2.,4.,8.,10.,14.]);g=gaussian(u,2);l=laplacian(g);up=expand(g[1],u.shape)
results['hand']={'g':[v.tolist() for v in g],'l':[v.tolist() for v in l],'up':up.tolist(),'reconstructed':rebuild(l)[0].tolist()}
f,ax=fig(2,1,6.8)
for a,z,t in zip(ax[:,0],[u,g[1]],['原信号 G0','先平滑再隔格保留：G1']):
    x=np.arange(len(z))*(1 if len(z)==len(u) else 2);a.stem(x,z,basefmt=' ');a.set(xlim=(-.5,4.5),ylim=(0,17),xticks=np.arange(5),title=t)
    for xx,yy in zip(x,z):a.text(xx,yy+.5,f'{yy:g}',ha='center',fontsize=17)
done(f,4,'一维降采样保留偶数位置的实际数值')
f,ax=fig(2,1,6.8)
for a,z,t in zip(ax[:,0],[up,l[0]],['扩回五格：E(G1)','残差 G0 − E(G1)']):
    a.stem(np.arange(5),z,basefmt=' ');a.set(xlim=(-.5,4.5),xticks=np.arange(5),title=t)
    for xx,yy in enumerate(z):a.annotate(f'{yy:g}',(xx,yy),xytext=(0,8 if yy>=0 else -20),textcoords='offset points',ha='center',fontsize=17)
    a.margins(y=.3)
done(f,5,'插值扩展与带符号的一维残差')
f,ax=fig(2,1,6.8)
for a,z,t in zip(ax[:,0],[g[-1],rebuild(l)[0]],['最粗层 G2','逐层加回残差：重建 G0']):
    a.stem(np.arange(len(z)),z,basefmt=' ');a.set(title=t,ylim=(0,17),xlim=(-.5,len(z)-.5),xticks=np.arange(len(z)),xlabel='当前层内索引')
    for xx,yy in enumerate(z):a.text(xx,yy+.6,f'{yy:g}',ha='center')
done(f,6,'两次降采样后从粗层无损重建原输入')
f,ax=fig(2,2,7.6)
for a,i in zip(ax.flat,[0,1,3,5]):
    z=ga[i];panel(a,z,f'G{i}：{z.shape[1]}×{z.shape[0]}')
done(f,7,'真实图像高斯金字塔中的粗细层级')
f,ax=fig(3,1,8)
indices=[0,2,4]
residuals=[luminance(la[i])[100//(2**i):(245+2**i-1)//(2**i),:] for i in indices]
lim=float(np.quantile(np.concatenate([abs(z).ravel() for z in residuals]),.95))
results['residual_display_limit']=lim
for a,i,z in zip(ax[:,0],indices,residuals):
    a.imshow(z,cmap='coolwarm',vmin=-lim,vmax=lim,interpolation='nearest');a.set_title(f'L{i}：蓝负，红正；±{lim:.5f}');a.set_xticks([]);a.set_yticks([])
done(f,8,'同一色阶下的带符号拉普拉斯亮度残差')
recon,st=rebuild(la);err=float(abs(recon-A).max());results['real_recon_error']=err
f,ax=fig(1,2,5)
panel(ax[0,0],A,'原始 A');panel(ax[0,1],recon,'从 6 层重建 A')
done(f,9,'真实输入A的残差重建校验')
def full_mask(g,i):
    z=g[i]
    for j in range(i-1,-1,-1):z=expand(z,g[j].shape)
    return z
mfull=[full_mask(gm,i) for i in range(len(gm))]
f,ax=fig(1,1,4.7);a=ax[0,0]
for i in [0,1,3,5]:a.plot(X,mfull[i][H//2],label=f'M{i}',lw=2)
a.set(xlim=(70,254),ylim=(-.05,1.05),xlabel='换回原图的 x 坐标',ylabel='A 的掩膜权重');a.legend(ncol=2);a.grid(alpha=.2)
done(f,10,'各尺度掩膜在统一原图坐标下的过渡宽度')
# actual blend of a single residual at the same pixel
y,x=100,W//2;w=float(gm[0][y,x]);va=float(luminance(la[0])[y,x]);vb=float(luminance(lb[0])[y,x]);vc=float(luminance(lc[0])[y,x])
# M0 exactly 0 on right; use level2 center cell with fractional weight instead
y,x=25,W//2//4;w=float(gm[2][y,x]);va=float(luminance(la[2])[y,x]);vb=float(luminance(lb[2])[y,x]);vc=float(luminance(lc[2])[y,x])
results['blend_pixel']={'level':2,'y':y,'x':x,'weight_a':w,'la_Y':va,'lb_Y':vb,'lc_Y':vc}
f,ax=fig(1,1,4.8);a=ax[0,0]
z=[va,vb,vc];a.bar(['A 残差','B 残差','融合残差'],z,color=['#82adc8','#d99050','#679f74'])
for i,v in enumerate(z):a.annotate(f'{v:.6f}',(i,v),xytext=(0,8 if v>=0 else -20),textcoords='offset points',ha='center')
a.set(ylabel='线性亮度残差',title=f'L2 像素 ({x},{y})，A 权重 {w:.4f}');a.axhline(0,color='#777');a.margins(y=.4)
done(f,11,'同层同点的实际带符号残差加权')
_,steps=rebuild(lc)
f,ax=fig(2,2,7.4)
for a,z,i in zip(ax.flat,[steps[0],steps[2],steps[4],steps[5]],[5,3,1,0]):panel(a,z,f'融合重建 C{i}')
done(f,12,'逐层扩展加回混合残差的真实图像')
f,ax=fig(1,2,5)
for a,z,t in zip(ax[0],[wide,C],['96 像素羽化','5 次降采样融合']):panel(a,z,t)
done(f,13,'宽羽化与多频段融合全图视觉对照')
f,ax=fig(1,1,4.7);a=ax[0,0]
for k,v in outputs.items():a.plot(X,luminance(v).mean(axis=0),label={'hard':'硬切','feather24':'24 羽化','feather96':'96 羽化','multiband5':'多频段'}[k],lw=2)
a.set(xlim=(120,204),xlabel='x（像素）',ylabel='列平均线性亮度');a.legend(ncol=2);a.axvline(W//2-.5,color='#999',ls='--');a.grid(alpha=.2)
done(f,14,'真实纹理列平均亮度曲线揭示接缝')
levels=[0,2,5];variants=[blend(A,B,M,n)[0] for n in levels]
results['level_jumps']={str(i):float(np.mean(abs(luminance(z)[:,W//2]-luminance(z)[:,W//2-1]))) for i,z in zip(levels,variants)}
f,ax=fig(3,1,8)
for a,z,i in zip(ax[:,0],variants,levels):panel(a,z[crop],f'降采样 {i} 次')
done(f,15,'减少或增加融合层数时的实际接缝差异')
# registration counterexample: two versions of a bright thin diagonal stripe
yy,xx=np.indices((96,192));base=.16+0*xx
aa=np.repeat((base+.72*(abs(xx-(90+.4*(yy-48)))<2))[...,None],3,axis=2)
bb=np.repeat((base+.72*(abs(xx-(104+.4*(yy-48)))<2))[...,None],3,axis=2)
mm=(xx<96).astype(float);ff=np.clip((112-xx)/32,0,1)
mis_h=aa*mm[...,None]+bb*(1-mm[...,None]);mis_f=aa*ff[...,None]+bb*(1-ff[...,None]);mis_c=blend(aa,bb,mm,4)[0]
f,ax=fig(5,1,12.2)
for a,z,t in zip(ax[:,0],[aa,bb,mis_h,mis_f,mis_c],['原始 A 斜线','原始 B 斜线','硬切','32 像素羽化','多频段（4 次降采样）']):panel(a,z,t)
done(f,18,'两条错位人工亮线，混合不等于配准')
# exact flat-field transition tests
aa=np.ones((64,192,3))*.2;bb=np.ones_like(aa)*.8;mm=np.broadcast_to((np.arange(192)<96).astype(float),(64,192))
f,ax=fig(1,1,4.7);a=ax[0,0];flat={}
for n in [0,2,5]:
    zz=blend(aa,bb,mm,n)[0][32,:,0];flat[str(n)]=float(abs(np.diff(zz)).max());a.plot(np.arange(192),zz,label=f'{n} 次降采样',lw=2)
a.set(xlim=(45,145),xlabel='x（像素）',ylabel='线性灰度');a.legend();a.grid(alpha=.2)
done(f,17,'纯低频常量差：不同层数对最大相邻跳变的实测')
results['flat_max_jump']=flat
# Controlled high-frequency conflict over a smooth level difference.
xx=np.arange(192);yy=np.arange(64)
wave=.1*np.sin(2*np.pi*xx/8)
a=np.broadcast_to((.25+wave)[None,:,None],(64,192,3)).copy()
b=np.broadcast_to((.65-wave)[None,:,None],(64,192,3)).copy()
af=np.ones_like(a)*.25;bf=np.ones_like(b)*.65
m=np.broadcast_to((xx<96).astype(float),(64,192));fw=np.broadcast_to(np.clip((144-xx)/96,0,1),(64,192))
wf=(a*fw[...,None]+b*(1-fw[...,None]))[32,:,0]
wf0=(af*fw[...,None]+bf*(1-fw[...,None]))[32,:,0]
mb=blend(a,b,m,5)[0][32,:,0];mb0=blend(af,bf,m,5)[0][32,:,0]
zone=(xx>=80)&(xx<112)
results['texture_conflict_rms']={'feather96':float(np.sqrt(np.mean((wf[zone]-wf0[zone])**2))),'multiband5':float(np.sqrt(np.mean((mb[zone]-mb0[zone])**2)))}
f,ax=fig(2,1,7.1)
for a1,signal,base1,title in zip(ax[:,0],[wf,mb],[wf0,mb0],['96 像素羽化','5 次降采样融合']):
    a1.plot(xx,signal,color='#3073ac',lw=2);a1.plot(xx,base1,color='#ba6336',ls='--');a1.axvspan(80,112,color='#b9d5df',alpha=.35)
    a1.set(xlim=(56,136),ylim=(.1,.8),ylabel='线性灰度',title=title);a1.grid(alpha=.2)
ax[1,0].set_xlabel('x（像素）')
done(f,16,'低频基线差与反相高频纹理冲突的对照')

# independent explicit loops on arbitrary odd/even arrays
rng=np.random.default_rng(173);mx=[0.,0.,0.,0.];count=0;constant_mask_error=0.
for h in range(1,10):
    for w in range(1,10):
        a=rng.random((h,w));r=reduce(a);rr=np.zeros_like(r)
        for i,j in np.ndindex(r.shape):
            rr[i,j]=sum(a[min(h-1,max(0,2*i+di)),min(w-1,max(0,2*j+dj))]*wi*wj/16 for di,wi in [(-1,1),(0,2),(1,1)] for dj,wj in [(-1,1),(0,2),(1,1)])
        e=expand(r,a.shape);ee=np.zeros_like(a)
        for i,j in np.ndindex(a.shape):
            y=i//2;x=j//2;fy=(i%2)/2;fx=(j%2)/2
            ee[i,j]=sum(r[min(y+di,r.shape[0]-1),min(x+dj,r.shape[1]-1)]*wi*wj for di,wi in [(0,1-fy),(1,fy)] for dj,wj in [(0,1-fx),(1,fx)])
        rgb=np.repeat(a[...,None],3,axis=2)
        m=rng.random(a.shape)
        ident=blend(rgb,rgb,m,3)[0]
        other=1-rgb
        constant_mask_error=max(constant_mask_error,float(abs(blend(rgb,other,np.ones_like(a),3)[0]-rgb).max()),float(abs(blend(rgb,other,np.zeros_like(a),3)[0]-other).max()))
        mx=[max(mx[0],float(abs(r-rr).max())),max(mx[1],float(abs(e-ee).max())),max(mx[2],float(abs(rebuild(laplacian(gaussian(a,3)))[0]-a).max())),max(mx[3],float(abs(ident-rgb).max()))]
        count+=1
assert max(mx+[constant_mask_error])<1e-12
results['independent']={'cases':count,'max_reduce':mx[0],'max_expand':mx[1],'max_rebuild':mx[2],'max_same_input_blend':mx[3],'max_constant_mask_blend':constant_mask_error}
(HERE/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
(HERE/'figure-metadata.json').write_text(json.dumps(sorted(meta,key=lambda v:v["path"]),ensure_ascii=False,indent=2)+'\n')
print(json.dumps(results,ensure_ascii=False))
