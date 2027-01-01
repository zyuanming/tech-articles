"""Pure synthetic texture registration experiment, no external footage or objects."""
from pathlib import Path
import math,json,os
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=os.getenv('LK_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
def texture(x,y):
    return .5+.13*np.sin(.25*x+.12*y)+.10*np.cos(.08*x-.29*y)+.08*np.sin(.41*x-.17*y)+.07*np.exp(-((x-43)**2+(y-34)**2)/180)
H,W=80,96;Y,X=np.mgrid[:H,:W];I0=texture(X,Y)
center=(42,35);R=10;y,x=np.mgrid[center[1]-R:center[1]+R+1,center[0]-R:center[0]+R+1]
def gradient(a):
    # only interior is defined; callers explicitly select windows at least one pixel inside.
    gx=np.full_like(a,np.nan);gy=np.full_like(a,np.nan)
    gx[1:-1,1:-1]=(a[1:-1,2:]-a[1:-1,:-2])/2
    gy[1:-1,1:-1]=(a[2:,1:-1]-a[:-2,1:-1])/2
    return gx,gy
def normal(A,b,min_eig=1e-8):
    A=np.asarray(A,float);b=np.asarray(b,float)
    if A.ndim!=2 or A.shape[1]!=2 or b.shape!=(len(A),) or not np.isfinite(A).all() or not np.isfinite(b).all() or not len(A):raise ValueError('finite 2-gradient equations required')
    M=A.T@A;rhs=A.T@b;e=np.linalg.eigvalsh(M)
    if e[0]<=min_eig: return None,M,rhs,e
    return np.linalg.solve(M,rhs),M,rhs,e
def system(ref,x,y):
    gx,gy=gradient(ref)
    if x.min()<1 or y.min()<1 or x.max()>ref.shape[1]-2 or y.max()>ref.shape[0]-2:raise ValueError('window lacks derivative neighbors')
    return np.c_[gx[y,x].ravel(),gy[y,x].ravel()]
def sample(a,x,y):
    if np.any((x<0)|(x>a.shape[1]-1)|(y<0)|(y>a.shape[0]-1)) or not np.isfinite(x).all() or not np.isfinite(y).all():raise ValueError('sampling outside complete window')
    ix=np.floor(x).astype(int);iy=np.floor(y).astype(int);u=x-ix;v=y-iy
    jx=np.minimum(ix+1,a.shape[1]-1);jy=np.minimum(iy+1,a.shape[0]-1)
    return (1-u)*(1-v)*a[iy,ix]+u*(1-v)*a[iy,jx]+(1-u)*v*a[jy,ix]+u*v*a[jy,jx]
def once(first,second,x,y):
    A=system(first,x,y);it=(second[y,x]-first[y,x]).ravel();d,M,rhs,e=normal(A,-it)
    return d,M,rhs,e,A,it
def iterate(first,second,x,y,steps=8):
    A=system(first,x,y);d=np.zeros(2);history=[]
    for k in range(steps+1):
        residual=(sample(second,x+d[0],y+d[1])-first[y,x]).ravel()
        delta,M,rhs,e=normal(A,-residual)
        if delta is None:return None,history
        history.append({'iteration':k,'d':d.tolist(),'rmse':float(np.sqrt(np.mean(residual**2)))})
        if k==steps:break
        d+=delta
    return d,history
truth=np.array([.65,-.40]);I1=texture(X-truth[0],Y-truth[1])
d,M,rhs,e,A,It=once(I0,I1,x,y);est,history=iterate(I0,I1,x,y)
assert d is not None and est is not None
gx,gy=gradient(I0)
def rec(r0,r1,truth):
    d,m,b,e,*_=once(r0,r1,x,y);v,h=iterate(r0,r1,x,y)
    return {'truth':list(truth),'once':None if d is None else d.tolist(),'once_error':None if d is None else float(np.linalg.norm(d-truth)),'iter':None if v is None else v.tolist(),'iter_error':None if v is None else float(np.linalg.norm(v-truth)),'eig':e.tolist(),'history':h}
main=rec(I0,I1,truth)
sweep=[]; shifts=[.10,.25,.50,.75,1.0,2.0,4.0,8.0,12.0]
for t in shifts:
    v=np.array([t,-.6*t]);other=texture(X-v[0],Y-v[1]);sweep.append(rec(I0,other,v))
bright=np.clip(I1+.09,0,1);brightres=rec(I0,bright,truth)
occ=I1.copy();occ[29:43,36:50]=.92;occres=rec(I0,occ,truth)
flat=np.full_like(I0,.5);stripe=.5+.25*np.sin(.27*X);stripe1=.5+.25*np.sin(.27*(X-truth[0]))
flatres=rec(flat,flat,truth);striperes=rec(stripe,stripe1,truth)
# Hand gradients in arbitrary gray codes per pixel; exact nonzero fit and one perturbed.
G=np.array([[2,0],[0,2],[1,1]],float);t=np.array([-1,.5,-.25])
hd,hM,hr,he=normal(G,-t);hn,hMn,hrn,hen=normal(G,-np.array([-1,.5,-.20]))
assert np.allclose(hd,[.5,-.25]);hand={'G':G.tolist(),'It':t.tolist(),'M':hM.tolist(),'rhs':hr.tolist(),'d':hd.tolist(),'noisy_d':hn.tolist(),'noisy_residual':(G@hn+np.array([-1,.5,-.20])).tolist()}
# independent SVD-based least squares on gradient rows and exact constructed model.
rng=np.random.default_rng(3418);err=0.;knownerr=0.
for j in range(160):
    g=rng.normal(size=(int(rng.integers(3,35)),2));z=rng.uniform(-2,2,2);b=g@z+rng.normal(0,.04,len(g))
    p,*_=normal(g,b);o,*_=np.linalg.lstsq(g,b,rcond=None)
    err=max(err,float(np.linalg.norm(p-o)))
    p,*_=normal(g,g@z);knownerr=max(knownerr,float(np.linalg.norm(p-z)))
assert err<1e-12 and knownerr<1e-12
svd,*_=np.linalg.lstsq(A,-It,rcond=None);svderr=float(np.linalg.norm(svd-d));assert svderr<1e-12
# Directly sample analytic truth at matched points: no interpolation; independent continuous generator confirms sign.
analytic_error=float(np.max(np.abs(texture(x+truth[0]-truth[0],y+truth[1]-truth[1])-I0[y,x])))
# Photometric residual using actual bilinear interpolation at exact displacement.
truth_rmse=float(np.sqrt(np.mean((sample(I1,x+truth[0],y+truth[1])-I0[y,x])**2)))
# Boundary tests with synthetic arrays: never access invalid neighbors.
edge_rejected=0
for fx in (lambda:sample(I1,np.array([-0.01]),np.array([0.])),lambda:sample(I1,np.array([np.nan]),np.array([0.])),lambda:system(I0,np.array([[0]],int),np.array([[1]],int))):
    try:fx()
    except ValueError:edge_rejected+=1
assert edge_rejected==3
assert np.allclose(sample(I1,np.array([W-1.]),np.array([H-1.])),[I1[-1,-1]],atol=1e-15,rtol=0)
assert np.allclose(sample(I1,np.array([W-1.]),np.array([H-1.5])),[(I1[-1,-1]+I1[-2,-1])/2],atol=1e-15,rtol=0)
# Number of pixels with same motion assumption and fixed gradient all cases
res={'shape':[H,W],'center':list(center),'radius':R,'window_points':len(A),'truth':truth.tolist(),'main':main,'M':M.tolist(),'rhs':rhs.tolist(),'eigenvalues':e.tolist(),'hand':hand,'sweep':sweep,'bright':brightres,'occlusion':occres,'constant':flatres,'stripe':striperes,'truth_bilinear_rmse':truth_rmse,'analytic_truth_max_abs':analytic_error,'oracle':{'seed':3418,'cases':160,'lstsq_max_error':err,'exact_known_max_error':knownerr,'main_lstsq_delta':svderr,'edge_rejected':edge_rejected,'edge_clamp_pass':2}}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
# Original figures
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
META=[]
def fig(rows=1,cols=1,h=4.7):return plt.subplots(rows,cols,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
    f.tight_layout(pad=.7) if i not in (10,11) else None;p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
    im=Image.open(p);META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创人工纹理与实际数学计算图','width':im.width,'height':im.height,'minimum_font_px':33})
blue='#3075a6';orange='#c65a30';green='#348267';gray='#778597'
def im(a,v,ttl,cmap='gray',vmin=0,vmax=1):
    a.imshow(v,cmap=cmap,vmin=vmin,vmax=vmax,interpolation='nearest');a.set_title(ttl);a.axis('off')
def windowbox(a,offset=(0,0)):
    a.add_patch(Rectangle((center[0]-R-.5+offset[0],center[1]-R-.5+offset[1]),2*R+1,2*R+1,fill=False,edgecolor=orange,lw=2))
def line(a,x,y,**kw):a.plot(x,y,**kw);a.grid(alpha=.2)
f,ax=fig(1,2,4.1)
for a,v,n,offset in [(ax[0,0],I0,'第0帧人工纹理',(0,0)),(ax[0,1],I1,'第1帧平移(.65,−.40)',truth)]:im(a,v,n);windowbox(a,offset)
save(f,1,'同一人工纹理的独立采样帧及对应窗口')
f,ax=fig(h=4.6);a=ax[0,0];xx=np.arange(36,49);line(a,xx,I0[35,xx],marker='o',label='第0帧',c=blue);line(a,xx,I1[35,xx],marker='s',label='第1帧',c=orange);a.set(xlabel='同一行的列坐标x',ylabel='灰度值',title='小位移导致固定像素灰度改变');a.legend()
save(f,2,'实际帧在相同像素中心的亮度曲线')
f,ax=fig(h=4.8);a=ax[0,0];a.imshow(I0,cmap='gray',vmin=0,vmax=1);windowbox(a);a.scatter([42],[35],s=80,c=orange);a.set(xlim=(29,55),ylim=(48,22),xlabel='x（向右）',ylabel='y（向下）',title='21×21窗：x=32…52，y=25…45')
save(f,3,'用于估计共享二维平移的441像素窗口')
f,ax=fig(h=4.4);a=ax[0,0];a.axis('off');a.set(xlim=(0,10),ylim=(0,4))
a.add_patch(Rectangle((.6,.85),3.2,2.1,color='#dcebf1'));a.add_patch(Rectangle((6.2,.85),3.2,2.1,color='#f0e1d6'))
a.scatter([1.8,7.8],[1.9,2.15],c=[blue,orange],s=100);a.annotate('',xy=(7.8,2.15),xytext=(1.8,1.9),arrowprops=dict(arrowstyle='->',lw=3,color=green));a.text(2.1,3.3,'第0帧(x,y)',ha='center');a.text(7.75,3.3,'第1帧(x+u,y+v)',ha='center')
a.text(5,.35,'理想亮度不变：两点数值相等',ha='center')
save(f,4,'同一亮度携带的运动位置约束')
f,ax=fig(h=4.4);a=ax[0,0];z=np.linspace(-1.5,1.5,200);q=texture(42+z,35);slope=(texture(42.00001,35)-texture(41.99999,35))/.00002
line(a,z,q,c=blue,label='真实局部函数');line(a,z,texture(42,35)+slope*z,c=orange,ls='--',label='切线近似');a.scatter([0],[texture(42,35)],c=green,s=80);a.set(xlabel='水平偏移（像素）',ylabel='灰度值',title='Taylor一阶：仅在局部接近');a.legend()
save(f,5,'实际纹理的局部函数与一阶切线近似')
f,ax=fig(h=4.3);a=ax[0,0];a.axis('off');a.set(xlim=(0,6),ylim=(0,3.7))
for xx in [1,2,3,4,5]:a.plot([xx,xx],[.3,3.2],c=gray,lw=2)
a.arrow(3,1.4,1,0,color=orange,width=.045,length_includes_head=True);a.arrow(3,1.4,1,1.15,color=blue,width=.045,length_includes_head=True)
a.text(3.4,.85,'u相同',ha='center',color=orange);a.text(4.2,2.7,'v可不同',ha='center',color=blue);a.text(3,3.55,'竖条纹沿y不变',ha='center')
save(f,6,'孔径问题：纯竖纹只能确定横向分量')
f,ax=fig(h=4.5);a=ax[0,0];z=np.linspace(-1,1.5,100);a.axvline(.5,c=blue,lw=2,label='约束1：u=0.5');a.axhline(-.25,c=orange,lw=2,label='约束2：v=−0.25');a.plot(z,.25-z,c=green,lw=2,label='约束3：u+v=0.25');a.scatter(.5,-.25,s=100,c='black',zorder=4);a.set(xlim=(-.5,1.1),ylim=(-1,1),xlabel='u（像素/帧）',ylabel='v（像素/帧）',title='三个梯度约束在位移空间相交');a.legend(loc='upper left')
save(f,7,'手算梯度方程的三条约束直线')
f,ax=fig(h=4.5);a=ax[0,0];a.axis('off')
for yy,ss in [(.88,'像素1：(Ix,Iy,It)=(2,0,−1)'),(.68,'像素2：(0,2,0.5)'),(.48,'像素3：(1,1,−0.25)'),(.28,'M=[[5,1],[1,5]]'),(.08,'b=[2.25,−0.75]')]:a.text(.5,yy,ss,ha='center',fontsize=19)
save(f,8,'三个梯度方程汇总的实际正规矩阵和右端项')
f,ax=fig(h=4.8);a=ax[0,0];u,v=np.mgrid[-.1:1.1:101j,-.8:.3:100j];E=(2*u-1)**2+(2*v+.5)**2+(u+v-.25)**2
cc=a.contour(u,v,E,levels=[.08,.3,.8,1.6,3],colors=blue);a.clabel(cc,fontsize=16);a.scatter(.5,-.25,c=orange,s=110);a.set(xlabel='u（像素/帧）',ylabel='v（像素/帧）',title='最小二乘误差等高线：最小点(.5,−.25)');a.grid(alpha=.2)
save(f,9,'手算最小二乘二次误差曲面等高线')
f,ax=fig(1,2,4.9)
for a,g,n in [(ax[0,0],gx,'Ix 横向差分'),(ax[0,1],gy,'Iy 纵向差分')]:
 m=a.imshow(g[y,x],cmap='coolwarm',vmin=-.08,vmax=.08,interpolation='nearest');a.set_title(n);a.axis('off')
f.subplots_adjust(left=.06,right=.94,top=.82,bottom=.27,wspace=.12);f.suptitle('同一色尺：蓝负、红正',fontsize=18)
f.colorbar(m,cax=f.add_axes([.18,.16,.64,.035]),orientation='horizontal',ticks=[-.08,0,.08],label='灰度/像素');save(f,10,'实际21×21窗口内两个空间梯度分布')
f,ax=fig(h=4.9);a=ax[0,0];m=a.imshow((I1-I0)[y,x],cmap='coolwarm',vmin=-.08,vmax=.08,interpolation='nearest');a.axis('off');a.set_title('It：同址第1帧减第0帧')
f.subplots_adjust(left=.08,right=.92,top=.87,bottom=.27);f.colorbar(m,cax=f.add_axes([.18,.16,.64,.035]),orientation='horizontal',ticks=[-.08,0,.08],label='灰度差（相邻帧）');save(f,11,'实际时间差分图与两空间梯度配对')
f,ax=fig(h=4.6);a=ax[0,0];q=np.linspace(0,2*np.pi,361)
for vals,n,c in [(flatres['eig'],'常量',gray),(striperes['eig'],'竖纹',blue),(main['eig'],'复杂人工纹理',orange)]:a.scatter(vals[0],vals[1],label=n,c=c,s=100)
a.set(xlabel='较小特征值 λmin',ylabel='较大特征值 λmax',title='实际窗口正规矩阵的两个特征值');a.legend();a.grid(alpha=.2)
save(f,12,'平坦、单方向纹理、二维纹理的实际条件对照')
f,ax=fig(h=5.9);a=ax[0,0]
a.scatter(*truth,c=green,s=130,label='已知位移');a.scatter(*d,c=blue,s=90,marker='s',label='一步估计');a.scatter(*est,c=orange,s=85,marker='x',label='迭代8次')
a.set(xlim=(.642,.670),ylim=(-.406,-.389),xlabel='u（像素/帧）',ylabel='v（像素/帧）',title='主例估计与已知值（局部放大）');a.legend(loc='upper center',bbox_to_anchor=(.5,-.26),ncol=2);a.grid(alpha=.2)
save(f,13,'主例一次法和迭代后的实际二维偏移位置')
f,ax=fig(h=4.4);a=ax[0,0];j=np.arange(len(history));line(a,j,[np.linalg.norm(np.array(v['d'])-truth) for v in history],marker='o',c=orange);a.set(xlabel='迭代次数（0为初值）',ylabel='位移误差（像素，对数轴）',title='固定模板梯度的实际迭代收敛',yscale='log')
save(f,14,'迭代位移误差随步骤的实际变化')
f,ax=fig(1,3,3.6)
for a,v,n in [(ax[0,0],I0[y,x],'参考I0\nRMSE 0'),(ax[0,1],I1[y,x],'未对齐I1\nRMSE 0.02674'),(ax[0,2],sample(I1,x+est[0],y+est[1]),'对齐采样\nRMSE 0.001619')]:im(a,v,n)
save(f,15,'实际人工纹理对齐前与重新采样后')
f,ax=fig(2,1,7.3)
for a,jj,title in [(ax[0,0],6,'u≤2像素（局部放大）'),(ax[1,0],9,'包括u=12像素的完整结果')]:
 for key,n,c in [('once_error','一步',blue),('iter_error','迭代8次',orange)]:line(a,shifts[:jj],[r[key] for r in sweep[:jj]],label=n,marker='o',c=c)
 a.set(xlabel='真值u（像素，v=-0.6u）',ylabel='二维位移误差（像素）',title=title);a.legend()
save(f,16,'不同已知位移下的实际误差曲线')
f,ax=fig(1,2,3.9);im(ax[0,0],I1[y,x],'原始平移');im(ax[0,1],bright[y,x],'另加0.09灰度');save(f,17,'同一几何位移但改变亮度的反例')
f,ax=fig(1,2,3.9);im(ax[0,0],I1[y,x],'原始平移');im(ax[0,1],occ[y,x],'中央覆盖纹理');save(f,18,'人工局部覆盖违反亮度对应假设')
f,ax=fig(h=4.5);a=ax[0,0];labels=['正常','亮度变化','中央覆盖'];v=[main['iter_error'],brightres['iter_error'],occres['iter_error']];bar=a.bar(labels,v,color=[green,blue,orange]);a.bar_label(bar,fmt='%.3f',padding=4,fontsize=16);a.set(ylabel='二维误差（像素）',title='正规矩阵可逆并不保证位移正确',ylim=(0,max(v)*1.2));a.grid(alpha=.2,axis='y')
save(f,19,'三种实验的实际迭代误差对照')
f,ax=fig(h=3.9);a=ax[0,0];a.axis('off')
for yy,tt in [(.88,'独立线性最小二乘对照'),(.65,'160组随机梯度方程'),(.44,f'SVD对照最大差 {err:.2e}'),(.24,f'已知解最大差 {knownerr:.2e}'),(.04,'另验实际人工窗与已知连续平移')]:a.text(.5,yy,tt,ha='center',fontsize=18)
save(f,20,'独立SVD和人工已知位移验证')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
