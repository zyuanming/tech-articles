"""Original linear RGB gamut-mapping experiments; no device measurement."""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageCms
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch
from matplotlib.colors import ListedColormap
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
S=np.array([[.64,.33],[.30,.60],[.15,.06]])
P=np.array([[.68,.32],[.265,.69],[.15,.06]])
W=np.array([.3127,.3290])
def direction(xy):
    x,y=np.asarray(xy,dtype=float).T
    return np.stack([x/y,np.ones_like(x),((1-(x+y))/y)],axis=-1)
def matrix(prim,white):
    q=direction(prim).T; w=direction(white)
    factors=np.linalg.solve(q,w)
    return q*factors,q,factors
MS,QS,FS=matrix(S,W);MP,QP,FP=matrix(P,W)
A=np.linalg.solve(MS,MP);B=np.linalg.solve(MP,MS)
# Independent W3C exact rational coefficient reference.
MS_REF=np.array([[506752/1228815,87881/245763,12673/70218],[87098/409605,175762/245763,12673/175545],[7918/409605,87881/737289,1001167/1053270]])
MP_REF=np.array([[608311/1250200,189793/714400,198249/1000160],[35783/156275,247089/357200,198249/2500400],[0,32229/714400,5220557/5000800]])
SI_REF=np.array([[12831/3959,-329/214,-1974/3959],[-851781/878810,1648619/878810,36519/878810],[705/12673,-2585/12673,705/667]])
PI_REF=np.array([[446124/178915,-333277/357830,-72051/178915],[-14852/17905,63121/35810,423/17905],[11844/330415,-50337/660830,316169/330415]])
def to_linear(e):
    e=np.asarray(e,float)
    if not np.all(np.isfinite(e)) or np.any((e<0)|(e>1)):raise ValueError('SDR in-gamut encoded values only')
    return np.where(e<=.04045,e/12.92,((e+.055)/1.055)**2.4)
def encode(q):
    q=np.asarray(q,float)
    if not np.all(np.isfinite(q)) or np.any((q<0)|(q>1)):raise ValueError('in-gamut values only')
    return np.where(q<=.0031308,12.92*q,1.055*q**(1/2.4)-.055)
def xyz(q,M):return np.asarray(q)@M.T
def xy(v):
    v=np.asarray(v); return v[...,:2]/v.sum(-1,keepdims=True)
def convert(q):return xyz(q,A)
def valid(q,tol=1e-12):return np.all((q>=-tol)&(q<=1+tol),axis=-1)
def neutral_map(q):
    """Maximal segment fraction from neutral at same relative luminance.
    Intended for finite P3→sRGB triples with 0<=Y<=1 (up to roundoff).
    """
    q=np.asarray(q,float)
    if q.ndim<1 or q.shape[-1]!=3 or not np.all(np.isfinite(q)):raise ValueError('finite RGB triples')
    Y=q@MS[1];tol=1e-12
    if not np.all(np.isfinite(Y)) or np.any((Y< -tol)|(Y>1+tol)):raise ValueError('Y outside target SDR range')
    Y=np.clip(Y,0,1);n=Y[...,None];v=q-n
    lo=np.ones_like(q);hi=np.ones_like(q)
    np.divide(n,-v,out=lo,where=v<0);np.divide(1-n,v,out=hi,where=v>0)
    t=np.minimum(1,np.min(np.minimum(lo,hi),axis=-1))
    r=n+t[...,None]*v
    assert np.all(valid(r))
    # Only roundoff guard at the boundary; in-gamut inputs retain their coordinates.
    return np.clip(r,0,1),t
def bisect_oracle(q):
    Y=float(q@MS_REF[1]);n=np.full(3,np.clip(Y,0,1));lo,hi=0.,1.
    if np.all((q>=0)&(q<=1)):return q,1.
    for _ in range(55):
        m=(lo+hi)/2;r=(1-m)*n+m*q
        if np.all((r>=0)&(r<=1)):lo=m
        else:hi=m
    return (1-lo)*n+lo*q,lo
def quantize(q):return np.rint(255*encode(np.clip(q,0,1))).astype(np.uint8)
rng=np.random.default_rng(527)
samples=rng.random((3000,3));test=np.vstack([samples,np.array([[r,g,b] for r in (0,.5,1) for g in (0,.5,1) for b in (0,.5,1)])])
mx=float(max(np.max(np.abs(MS-MS_REF)),np.max(np.abs(MP-MP_REF))))
assert mx<1e-14
ref=xyz(xyz(test,MP_REF),SI_REF);raw=convert(test)
merr=float(np.max(np.abs(raw-ref)));rt=float(np.max(np.abs(xyz(raw,B)-test)))
reverse=float(np.max(np.abs(xyz(test,B)-xyz(xyz(test,MS_REF),PI_REF))))
mapped,t=neutral_map(raw)
# avoid testing t at singleton white/black where roundoff can change arbitrary t
check=np.flatnonzero((raw@MS[1]>1e-8)&(raw@MS[1]<1-1e-8))
refmap=np.array([bisect_oracle(ref[i])[0] for i in check])
berr=float(np.max(np.abs(mapped[check]-refmap)))
yerr=float(np.max(np.abs(mapped@MS[1]-test@MP[1])))
rt_transfer=float(np.max(np.abs(encode(to_linear(test))-test)))
assert max(merr,rt,reverse,berr,yerr)<1e-12 and rt_transfer<1e-7
assert np.all(valid(mapped,0))
assert np.max(np.abs(mapped[valid(raw)]-raw[valid(raw)]))<1e-12
for k in (1.,[1,2],[np.inf,0,0],[np.nan,0,0],[2,2,2],[-1,-1,-1]):
    try:neutral_map(k);raise AssertionError('invalid accepted')
    except ValueError:pass
# Source colors are explicitly linear P3 unless labeled encoded.
EX=np.array([[1,0,0],[0,1,0],[1,.35,0],[.8,.3,.3],[.55,.4,.3]])
XR=convert(EX);XC=np.clip(XR,0,1);XN,T=neutral_map(XR)
same=np.array([.8,.3,.3]);same_lin=to_linear(same);same_raw=convert(same_lin);same_clip=np.clip(same_raw,0,1)
ramp=np.linspace(.83,1,64);GR=np.stack([ramp,0*ramp,0*ramp],axis=1)
RR=convert(GR);RC=np.clip(RR,0,1);RN,RT=neutral_map(RR)
ramp_unique=[len(np.unique(quantize(z),axis=0)) for z in [RC,RN]]
# Same-Y source pair on the same neutral ray, both beyond sRGB.
p1=np.array([1.,0.,0.]);Y0=float(p1@MP[1]);p2=.85*p1+.15*Y0
pair=np.stack([p1,p2]);pair_raw=convert(pair);pair_map,pair_t=neutral_map(pair_raw);pair_u8=quantize(pair_map)
assert np.all(valid(pair,0)) and np.all(~valid(pair_raw))
assert np.max(np.abs(pair@MP[1]-Y0))<1e-12 and np.max(np.abs(pair_map[0]-pair_map[1]))<1e-12 and np.array_equal(pair_u8[0],pair_u8[1])
# Sample grid of P3 cube (uniform in linear RGB, NOT real photograph or volume in perceptual space)
grid=np.array([[r,g,b] for r in np.linspace(0,1,21) for g in np.linspace(0,1,21) for b in np.linspace(0,1,21)])
gg=convert(grid);gc=np.clip(gg,0,1);gn,gt=neutral_map(gg)
oy=grid@MP[1];cy=gc@MS[1];ny=gn@MS[1]
errors=np.abs(cy-oy);xyzclip=np.linalg.norm(xyz(gc,MS)-xyz(grid,MP),axis=1);xyzneutral=np.linalg.norm(xyz(gn,MS)-xyz(grid,MP),axis=1)
# counterexample, nonperceptual Euclidean XYZ distance
worst=int(np.argmax(xyzneutral-xyzclip));ce={'p3_linear':grid[worst].tolist(),'raw':gg[worst].tolist(),'clip':gc[worst].tolist(),'neutral':gn[worst].tolist(),'xyz_clip_error':float(xyzclip[worst]),'xyz_neutral_error':float(xyzneutral[worst])}
res={'sRGB_XYZ':MS.tolist(),'P3_XYZ':MP.tolist(),'sRGB_Q':QS.tolist(),'P3_Q':QP.tolist(),'sRGB_factors':FS.tolist(),'P3_factors':FP.tolist(),'white_XYZ':direction(W).tolist(),'P3_to_sRGB':A.tolist(),'sRGB_to_P3':B.tolist(),'examples':{'p3_linear':EX.tolist(),'p3_xyz':xyz(EX,MP).tolist(),'raw_srgb':XR.tolist(),'clip_linear':XC.tolist(),'neutral_linear':XN.tolist(),'t':T.tolist(),'clip_u8':quantize(XC).tolist(),'neutral_u8':quantize(XN).tolist(),'Y_source':(EX@MP[1]).tolist(),'Y_clip':(XC@MS[1]).tolist(),'Y_neutral':(XN@MS[1]).tolist()},'same_encoding':{'encoded':same.tolist(),'linear':same_lin.tolist(),'srgb_xyz':xyz(same_lin,MS).tolist(),'p3_xyz':xyz(same_lin,MP).tolist(),'converted_encoded_srgb':encode(same_clip).tolist()},'ramp':{'n':64,'range':[.83,1],'unique_u8':ramp_unique,'source_y':[float(GR[0]@MP[1]),float(GR[-1]@MP[1])],'clip_y':[float(RC[0]@MS[1]),float(RC[-1]@MS[1])],'neutral_y':[float(RN[0]@MS[1]),float(RN[-1]@MS[1])]},'grid':{'n':len(grid),'outside':int(np.sum(~valid(gg))),'clip_max_abs_Y_error':float(errors.max()),'clip_mean_abs_Y_error':float(errors.mean()),'neutral_max_abs_Y_error':float(np.max(np.abs(ny-oy))),'xyz_counterexample':ce},'same_Y_counterexample':{'p3_linear':pair.tolist(),'Y':Y0,'raw':pair_raw.tolist(),'mapped':pair_map.tolist(),'t':pair_t.tolist(),'u8':pair_u8.tolist()},'validation':{'seed':527,'triples':len(test),'bisection_points':len(check),'matrix_max_error':mx,'raw_max_error':merr,'reverse_max_error':reverse,'linear_roundtrip_max_error':rt,'bisection_max_error':berr,'luminance_max_error':yerr,'transfer_roundtrip_max_error':rt_transfer}}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');print(json.dumps(res,ensure_ascii=False,indent=2))
# Original diagrams and computed plots, all PNG RGB tagged sRGB.
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';font_manager.fontManager.addfont(font)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':17,'axes.titlesize':20,'axes.labelsize':17,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False})
ICC=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
C=['#c54943','#1a8a64','#3272ba'];colors=['#7953a4','#d06c37','#178e7a']
meta=[]
def fig(h=4.6):return plt.subplots(figsize=(6.4,h),dpi=150)
def save(f,n,role):
    f.tight_layout(pad=.8);p=OUT/f'{n:02d}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
    im=Image.open(p).convert('RGB');im.save(p,icc_profile=ICC)
    w,h=im.size
    meta.append({'path':f'assets/{n:02d}.png','role':role,'type':'原创色度计算与sRGB展示示意','width':w,'height':h,'minimum_font_px':33})
def bars(a,vals,labels,cols=C):
    b=a.bar(range(len(vals)),vals,color=cols);a.set_xticks(range(len(vals)),labels);a.axhline(0,color='#444',lw=1);return b
def xyaxes(a):
    for pp,col,ls,lab in [(P,colors[0],'-','Display P3'),(S,colors[2],'--','sRGB')]:
        zz=np.vstack([pp,pp[0]]);a.plot(zz[:,0],zz[:,1],color=col,ls=ls,lw=2.4,label=lab)
    a.scatter(*W,c='black',s=26);a.set_xlabel('色度 x');a.set_ylabel('色度 y');a.set_xlim(.12,.72);a.set_ylim(.03,.73);a.set_aspect('equal')
def sw(a,x,y,w,h,q):a.add_patch(Rectangle((x,y),w,h,facecolor=encode(np.clip(q,0,1)),edgecolor='none'))
def diagram(h=4.5):
    f,a=fig(h);a.axis('off');a.set_xlim(0,6);a.set_ylim(0,h);return f,a
def box(a,x,y,w,h,s,fc='#eaf1f6',fs=17):
    a.add_patch(Rectangle((x,y),w,h,facecolor=fc,edgecolor='#59718a',linewidth=1.5));a.text(x+w/2,y+h/2,s,ha='center',va='center',fontsize=fs)
def arrow(a,x,y,xx,yy):a.add_patch(FancyArrowPatch((x,y),(xx,yy),arrowstyle='-|>',mutation_scale=17,color='#526877',lw=1.7))
# 1 two output bands; real quantized colors not fake source preview
f,a=diagram(4.3)
for y,q,lab in [(2.65,RC,f'逐通道裁剪：{ramp_unique[0]}种8位RGB'),(.73,RN,f'等Y收缩：{ramp_unique[1]}种8位RGB')]:
    a.text(.3,y+1.0,lab,fontsize=19)
    a.imshow(quantize(q)[None,:,:],extent=(.3,5.7,y,y+.78),aspect='auto',interpolation='nearest')
a.text(.3,.3,'同一64级人工P3红色亮度输入 →',fontsize=16)
save(f,1,'两种映射导出同一原始渐变')
#2 same encoded display
f,a=diagram(3.9);sw(a,.35,1.35,2.45,1.8,same_lin);sw(a,3.2,1.35,2.45,1.8,same_raw)
a.text(1.58,3.48,'解释为 sRGB',ha='center');a.text(4.42,3.48,'解释为 P3',ha='center');a.text(1.58,.92,'原 sRGB 编码',ha='center',fontsize=16)
a.text(4.42,.92,'转换到 sRGB 后',ha='center',fontsize=16)
a.text(3,.28,'同一输入编码 (0.8, 0.3, 0.3)',ha='center');save(f,2,'同样编码三数的真实sRGB可显示差异')
#3 TRC
f,a=fig();e=np.linspace(0,1,500);a.plot(e,to_linear(e),color=colors[0],lw=2.5);a.plot(e,e,'--',color='#999');a.scatter([.5],[to_linear(.5)],s=55,color=colors[1]);a.annotate('0.5 → 0.214',(.5,to_linear(.5)),(.54,.09),arrowprops={'arrowstyle':'->'});a.set_xlabel('编码值');a.set_ylabel('线性强度');a.set_title('两种色域共用同一解码曲线');save(f,3,'共同传递曲线')
#4 primaries triangle
f,a=fig(5.6);xyaxes(a);a.legend(loc='upper right');a.annotate('D65',W,W+[.035,-.05]);a.text(.64,.255,'红',color=C[0]);a.text(.18,.66,'绿',color=C[1]);a.text(.185,.04,'蓝',color=C[2]);a.set_title('原色定义：色度三角形不同');save(f,4,'两套原色色度角点与共同白点')
#5 same chromaticity different Y
f,a=fig();base=direction(W);v=np.stack([.2*base,.6*base,base]);x=np.arange(3)
for i,k in enumerate('XYZ'):a.bar(x+(i-1)*.25,v[:,i],width=.23,label=k,color=C[i])
a.set_xticks(x,['Y=0.2','Y=0.6','Y=1']);a.set_ylabel('相对白的三刺激值');a.legend(ncol=3);a.set_title('三组XYZ不同，色度却都是D65');save(f,5,'xy丢掉亮度尺度的具体示例')
#6 Q red basis geometric numbers
f,a=fig();v=QP[:,0];b=bars(a,v,list('XYZ'));[a.text(i,max(float(k),0)+.06,f'{k:.3f}',ha='center',va='bottom') for i,k in enumerate(v)];a.set_ylim(0,2.55);a.set_title('P3红方向：暂令 Y=1');a.set_ylabel('方向向量分量');save(f,6,'由红色原色xy得到XYZ方向')
#7 scaled white contributions
f,a=fig();bottom=np.zeros(3)
for i,k in enumerate('RGB'):
 a.bar(list('XYZ'),MP[:,i],bottom=bottom,color=C[i],label=k);bottom+=MP[:,i]
a.set_ylim(0,1.25);a.set_ylabel('三刺激值');a.legend(ncol=3,loc='upper left');a.set_title('三个P3原色全亮，相加得到白');save(f,7,'三列矩阵相加重建D65白')
#8 relative Y weights
f,a=fig();x=np.arange(3);a.bar(x-.18,FS,width=.34,label='sRGB',color=colors[2]);a.bar(x+.18,FP,width=.34,label='P3',color=colors[0]);a.set_xticks(x,list('RGB'));a.set_ylim(0,.81);a.set_ylabel('对相对亮度 Y 的贡献');a.legend();a.set_title('原色不同，白点相同，权重仍不同');save(f,8,'两空间原色亮度系数')
#9 P3 red raw, clip
f,a=fig();x=np.arange(3);a.bar(x-.2,XR[0],width=.36,label='未映射',color=colors[0]);a.bar(x+.2,XC[0],width=.36,label='裁剪后',color=colors[1]);a.axhline(0,color='gray');a.axhline(1,color='gray',ls='--');a.set_xticks(x,list('RGB'));a.set_ylim(-.15,1.44);a.set_ylabel('线性 sRGB');a.legend();a.set_title('P3 纯红换坐标后的越界通道');save(f,9,'真实超范围线性通道')
#10 target colors swatches + Y
f,a=diagram(4.3)
for x,q,lab in [(.3,XC[0],'裁剪'),(3.2,XN[0],'等Y收缩')]:
    sw(a,x,1.25,2.5,1.85,q);a.text(x+1.25,3.45,lab,ha='center',fontsize=19);a.text(x+1.25,.9,f'Y={q@MS[1]:.5f}',ha='center')
a.text(3,.28,f'源 P3红：Y={EX[0]@MP[1]:.5f}（仅数值）',ha='center',fontsize=16);save(f,10,'纯红两种可显示映射颜色及Y')
#11 neutral segment channels
f,a=fig();tt=np.linspace(0,1,101);q=XR[0];Y=q@MS[1];vv=Y+tt[:,None]*(q-Y)
for i,k in enumerate('RGB'):a.plot(tt,vv[:,i],color=C[i],lw=2.3,label=k)
a.axhspan(0,1,color='#e1efe6',alpha=.52);a.axvline(T[0],ls='--',color='black');a.text(T[0]+.015,.64,f't={T[0]:.3f}',fontsize=16);a.axhline(0,color='gray');a.axhline(1,color='gray');a.set_xlabel('保留原色方向比例 t');a.set_ylabel('线性通道值');a.legend(ncol=3,loc='upper left');a.set_title('同Y中性起点，走到第一条边界');save(f,11,'收缩路径三通道约束')
#12 individual t bound
f,a=fig();v=XR[0]-Y;bounds=np.where(v>0,(1-Y)/v,Y/-v);b=bars(a,bounds,list('RGB'));a.bar_label(b,fmt='%.3f',padding=3);a.axhline(1,ls='--',color='gray');a.set_ylim(0,1.13);a.set_ylabel('各通道允许的最大 t');a.set_title('三道限制，取最小边界');save(f,12,'手算红色允许的t')
#13 ramp channels
f,a=fig(5.2)
for i,k in enumerate('RGB'):
 a.plot(ramp,RC[:,i],ls='--',color=C[i],lw=2,label=f'裁剪{k}')
 a.plot(ramp,RN[:,i],ls='-',color=C[i],lw=2,label=f'等Y {k}')
a.legend(ncol=2,loc='center left');a.set_xlabel('源 P3 线性红通道');a.set_ylabel('目标线性 sRGB');a.set_title('裁剪造成完全相同的输出');save(f,13,'渐变输出通道数值')
#14 ramp Y
f,a=fig();a.plot(ramp,GR@MP[1],lw=4,color=colors[0],label='源P3');a.plot(ramp,RN@MS[1],ls='--',lw=2,color=colors[2],label='等Y');a.plot(ramp,RC@MS[1],lw=2,color=colors[1],label='裁剪')
a.set_xlabel('源 P3 线性红通道');a.set_ylabel('相对亮度 Y');a.set_title('源的亮度坡度被裁剪压平');a.legend();save(f,14,'渐变亮度实测')
#15 three vivid pairs
f,a=diagram(5.5);a.text(2.65,5.05,'裁剪',ha='center');a.text(4.65,5.05,'等Y收缩',ha='center')
for i,lab in enumerate(['红','绿','橙']):
 y=3.9-i*1.55;a.text(.55,y+.45,lab,va='center',fontsize=19);sw(a,1.8,y,1.7,1.05,XC[i]);sw(a,3.8,y,1.7,1.05,XN[i])
a.text(3,.25,'只展示两种 sRGB 输出，不展示源 P3 超色域',ha='center',fontsize=16);save(f,15,'不同原色方向的两种实际输出')
#16 xy red and orange arrows zoom
f,a=fig(6.5);xyaxes(a);orig=xy(xyz(EX[:3],MP));cl=xy(xyz(XC[:3],MS));nn=xy(xyz(XN[:3],MS))
for i in [0,1,2]:
 a.plot([orig[i,0],cl[i,0]],[orig[i,1],cl[i,1]],'-',color=colors[1],lw=2)
 a.plot([orig[i,0],nn[i,0]],[orig[i,1],nn[i,1]],'-',color=colors[2],lw=2)
a.scatter(orig[:,0],orig[:,1],marker='x',s=80,c='#111',label='源');a.scatter(cl[:,0],cl[:,1],marker='s',s=40,c=colors[1],label='裁剪');a.scatter(nn[:,0],nn[:,1],marker='o',s=32,c=colors[2],label='等Y')
a.text(W[0]+.025,W[1]-.035,'D65',fontsize=16);a.legend(loc='upper center',bbox_to_anchor=(.5,-.15),fontsize=15,ncol=2);a.set_title('两种映射的色度移动方向');save(f,16,'真实原色及映射xy轨迹')
#17 actual slice
f,a=fig(5.2);n=101;u=np.linspace(0,1,n);R,G=np.meshgrid(u,u);sl=np.stack([R,G,np.full_like(R,.2)],axis=-1);mask=~valid(convert(sl))
a.imshow(mask,extent=(-.005,1.005,-.005,1.005),origin='lower',cmap=ListedColormap(['#72b7a4','#d78b69']),vmin=0,vmax=1,interpolation='nearest')
a.set_xlabel('P3 线性 R');a.set_ylabel('P3 线性 G');a.set_title('固定 P3 B=0.2：绿可表示，橙越界');save(f,17,'线性P3切片的真实越界分布')
#18 Y error histogram clip, neutral
f,a=fig();bins=np.linspace(0,errors.max()*1.01,11);a.hist(errors,bins=bins,color=colors[1],edgecolor='white');a.set_xlabel('裁剪造成的 |相对Y误差|');a.set_ylabel('网格点数');a.set_title('21³个P3网格样本的实际亮度误差');save(f,18,'全网格亮度误差分布')
#19 counterexample
f,a=fig();vals=[ce['xyz_clip_error'],ce['xyz_neutral_error']];b=bars(a,vals,['裁剪','等Y收缩'],cols=colors[1:]);a.bar_label(b,fmt='%.4f',padding=3);a.set_ylim(0,max(vals)*1.28);a.set_ylabel('XYZ欧氏距离（非感知色差）');a.set_title('保Y不保证离原XYZ最近');save(f,19,'反例：另一指标更偏爱裁剪')
#20 profile assignment instead of conversion concept
f,a=diagram(5.3);a.text(.25,4.85,'正确转换：按源定义计算目标编码',fontsize=19)
box(a,.3,3.9,2.25,.65,'P3 编码');box(a,3.45,3.9,2.25,.65,'sRGB 新编码');arrow(a,2.55,4.22,3.45,4.22)
a.text(3,3.45,'解码 → XYZ → 目标 → 映射/编码',ha='center',fontsize=16)
a.text(.25,2.65,'只改标签：数值不变，含义变了',fontsize=19)
box(a,.3,1.65,2.25,.65,'P3 编码');box(a,3.45,1.65,2.25,.65,'同数值作 sRGB','#fae5db');arrow(a,2.55,1.97,3.45,1.97)
a.text(3,.75,'显示设备还需要自己的描述文件',ha='center',fontsize=17);save(f,20,'转换和重贴标签的区别')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
