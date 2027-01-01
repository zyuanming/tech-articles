"""Original orthographic CPU normal-shading demonstration, not a GPU benchmark."""
from pathlib import Path
import os,math,json
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
N=240;span=1.18;coords=(np.arange(N)+.5)/N*(2*span)-span;YY,XX=np.meshgrid(coords[::-1],coords,indexing='ij')
def unit(v):
    v=np.asarray(v,float);m=np.linalg.norm(v,axis=-1,keepdims=True)
    return np.divide(v,m,out=np.zeros_like(v),where=m>1e-14)
def make_sphere(lat,lon):
    v=[[0,1,0]]
    for t in np.radians(lat[1:-1]):
        for p in np.radians(lon):v.append([math.sin(t)*math.cos(p),math.cos(t),math.sin(t)*math.sin(p)])
    v.append([0,-1,0]);v=np.array(v);m=len(lon);rings=len(lat)-2;f=[]
    for j in range(m):f.append([0,1+j,1+(j+1)%m])
    for i in range(rings-1):
        for j in range(m):
            a=1+i*m+j;b=1+i*m+(j+1)%m;c=a+m;d=b+m;f.extend([[a,b,c],[b,d,c]])
    for j in range(m):f.append([len(v)-1,1+(rings-1)*m+j,1+(rings-1)*m+(j+1)%m])
    f=np.array(f)
    for i,tri in enumerate(f):
        a,b,c=v[tri]
        if np.dot(np.cross(b-a,c-a),a+b+c)<0:f[i,[1,2]]=f[i,[2,1]]
    return v,f
def rotate(v):
    a=.35;b=.45
    R1=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
    R2=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]])
    return v@R1.T@R2.T
def normals(v,f,method):
    acc=np.zeros_like(v);face=[]
    for ids in f:
        p=v[ids];cross=np.cross(p[1]-p[0],p[2]-p[0]);m=np.linalg.norm(cross);n=cross/m if m>1e-14 else np.zeros(3);face.append(n)
        if m<=1e-14:continue
        for j,idx in enumerate(ids):
            u=p[(j+1)%3]-p[j];w=p[(j+2)%3]-p[j]
            wt=1 if method=='uniform' else m if method=='area' else math.atan2(np.linalg.norm(np.cross(u,w)),np.dot(u,w))
            acc[idx]+=n*wt
    return np.array(face),unit(acc)
def raster(v,f):
    z=np.full((N,N),-np.inf);ids=np.full((N,N),-1,int);bary=np.zeros((N,N,3))
    for k,tri in enumerate(f):
        p=v[tri];a,b,c=p[:,:2];d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-14:continue
        u=((b[1]-c[1])*(XX-c[0])+(c[0]-b[0])*(YY-c[1]))/d
        w=((c[1]-a[1])*(XX-c[0])+(a[0]-c[0])*(YY-c[1]))/d
        t=1-u-w;zz=u*p[0,2]+w*p[1,2]+t*p[2,2];m=(u>=-1e-12)&(w>=-1e-12)&(t>=-1e-12)&(zz>z)
        ids[m]=k;z[m]=zz[m];bary[m]=np.stack([u[m],w[m],t[m]],axis=-1)
    return ids,bary,z
LIGHT=unit([-.45,.6,1.]);BASE=np.array([.34,.65,.84]);BG=np.array([.05,.065,.085])
def shade(norm):
    return BASE*(.12+.88*np.maximum(0,norm@LIGHT))[...,None]
def srgb(a):
    a=np.clip(a,0,1);return np.where(a<=.0031308,12.92*a,1.055*a**(1/2.4)-.055)
def ang(a,b):return np.degrees(np.arccos(np.clip(np.sum(a*b,axis=-1),-1,1)))
def render(v,f):
    ids,b,z=raster(v,f);m=ids>=0;faces=f[ids[m]];bw=b[m];point=np.sum(v[faces]*bw[...,None],axis=1)
    truth=unit(point);out={};metrics={};nmap={}
    for method in ['flat','uniform','area','angle','radial']:
        fn,vn=normals(v,f,'uniform' if method in ['flat','radial'] else method)
        if method=='flat':nn=fn[ids[m]]
        elif method=='radial':nn=unit(np.sum(unit(v)[faces]*bw[...,None],axis=1))
        else:nn=unit(np.sum(vn[faces]*bw[...,None],axis=1))
        rgb=shade(nn);im=np.tile(BG,(N,N,1));im[m]=rgb;nmap[method]=nn
        err=ang(nn,truth);metrics[method]={'pixel_angle_mean_deg':float(err.mean()),'pixel_angle_rmse_deg':float(np.sqrt(np.mean(err**2))),'max_deg':float(err.max()),'linear_rgb_rmse':float(np.sqrt(np.mean((rgb-shade(truth))**2)))}
        if method not in ('flat','radial'):
            ev=ang(vn,unit(v));metrics[method]['vertex_mean_deg']=float(ev.mean());metrics[method]['vertex_rmse_deg']=float(np.sqrt(np.mean(ev*ev)))
        out[method]=im
    ref=np.tile(BG,(N,N,1));ref[m]=shade(truth);out['truth']=ref
    return out,metrics,ids,b,z,nmap,truth
v0,f0=make_sphere([0,30,60,90,120,150,180],np.arange(0,360,30));v0=rotate(v0)
v,f=make_sphere([0,8,18,45,75,115,150,172,180],[0,16,50,68,105,142,175,220,240,268,315,342]);v=rotate(v)
R0,M0,I0,B0,Z0,N0,T0=render(v0,f0);R,M,I,B,Z,Nmap,T=render(v,f)
# analytic sphere raster, distinct reference silhouette; radial normals exact on analytic surface
mSphere=XX**2+YY**2<=1;sphereN=np.stack([XX,YY,np.sqrt(np.maximum(0,1-XX**2-YY**2))],axis=-1)
sphere_img=np.tile(BG,(N,N,1));sphere_img[mSphere]=shade(sphereN[mSphere])
# independent vertex normal computation: explicit cross components; acos of corner dot product
def reference(v,f,method):
    ans=np.zeros_like(v)
    for i in range(len(v)):
        for tri in f:
            if i not in tri:continue
            j=list(tri).index(i);u=v[tri[(j+1)%3]]-v[i];w=v[tri[(j+2)%3]]-v[i]
            c=np.array([u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]])
            mag=math.sqrt(sum(x*x for x in c))
            if mag<=1e-14:continue
            if method=='uniform':weight=1.
            elif method=='area':weight=mag
            else:weight=math.acos(max(-1.,min(1.,float(np.dot(u,w)/(np.linalg.norm(u)*np.linalg.norm(w))))))
            ans[i]+=weight*c/mag
    return unit(ans)
verr=0.
for vv,ff in [(v0,f0),(v,f)]:
 for name in ['uniform','area','angle']:
    verr=max(verr,float(np.max(abs(normals(vv,ff,name)[1]-reference(vv,ff,name)))))
assert verr<1e-12
# independent projected triangle intersection for 81 visible and background points via 3x3 solves
rng=np.random.default_rng(678);rc=rng.choice(N*N,81,replace=False);b_err=0.;zerr=0.;hits=0
for ix in rc:
 y,x=divmod(int(ix),N);best=-np.inf;bt=None;bid=-1
 for k,tri in enumerate(f):
    p=v[tri];A=np.vstack([p[:,0],p[:,1],np.ones(3)])
    if abs(np.linalg.det(A))<1e-14:continue
    w=np.linalg.solve(A,[XX[y,x],YY[y,x],1])
    if np.min(w)<-1e-12:continue
    zz=float(w@p[:,2])
    if zz>best:best=zz;bt=w;bid=k
 assert (bid<0)==(I[y,x]<0)
 if bid>=0:
    assert bid==I[y,x];hits+=1;zerr=max(zerr,abs(best-Z[y,x]));b_err=max(b_err,float(np.max(abs(bt-B[y,x]))))
assert b_err<1e-12 and zerr<1e-12
# two manual triangles at common origin; area and angle split checks
handv=np.array([[0.,0,0],[2,0,0],[0,1,0],[0,0,3],[0,1,1]])
handf=np.array([[0,1,2],[0,3,4]])
splitv=np.vstack([handv,(handv[1]+handv[2])/2]);splitf=np.array([[0,1,5],[0,5,2],[0,3,4]])
hand={};split={}
for method in ['uniform','area','angle']:
 hand[method]=normals(handv,handf,method)[1][0].tolist();split[method]=normals(splitv,splitf,method)[1][0].tolist()
assert np.allclose(hand['uniform'],unit([-1,0,1])) and np.allclose(hand['area'],unit([-3,0,2])) and np.allclose(hand['angle'],unit([-1,0,2]))
assert np.allclose(split['area'],hand['area']) and np.allclose(split['angle'],hand['angle']) and not np.allclose(split['uniform'],hand['uniform'])
# degenerate, reversed winding and singular cases
dv=np.array([[0.,0,0],[1,0,0],[2,0,0],[0,1,0]])
assert np.array_equal(normals(dv,np.array([[0,1,2]]),'area')[1],np.zeros_like(dv))
fn,vn=normals(dv,np.array([[0,1,3],[0,3,1]]),'uniform');assert np.allclose(fn[0],-fn[1]) and np.array_equal(vn,np.zeros_like(dv))
# normal matrix orthogonality; random invertible affine maps
ortho=0.
for _ in range(100):
    A=rng.normal(size=(3,3))+3*np.eye(3);t=rng.normal(size=3);u=rng.normal(size=3);nn=unit(np.cross(t,u));nt=unit(np.linalg.solve(A.T,nn))
    ortho=max(ortho,abs(float(np.dot(unit(A@t),nt))),abs(float(np.dot(unit(A@u),nt))))
assert ortho<1e-12
# box hard faces vs incorrectly averaged vertex normals; original geometry
cv=np.array(list(__import__('itertools').product([-.68,.68],repeat=3)));cf=[]
for dim in range(3):
 for sign in [-1,1]:
    idx=np.where(np.sign(cv[:,dim])==sign)[0];others=[k for k in range(3) if k!=dim]
    p=cv[idx][:,others];order=np.argsort(np.arctan2(p[:,1],p[:,0]));idx=idx[order]
    for t in [[idx[0],idx[1],idx[2]],[idx[0],idx[2],idx[3]]]:
        a,b,c=cv[t]
        if np.dot(np.cross(b-a,c-a),a+b+c)<0:t=[t[0],t[2],t[1]]
        cf.append(t)
cv=rotate(cv);cf=np.array(cf);ci,cb,cz=raster(cv,cf);cm=ci>=0;fn,cn=normals(cv,cf,'angle');cube={}
for k,norm in [('hard',fn[ci[cm]]),('smooth',unit(np.sum(cn[cf[ci[cm]]]*cb[cm,...,None],axis=1)))]:
 im=np.tile(BG,(N,N,1));im[cm]=shade(norm);cube[k]=im
screen_lam=np.ones(3)/3;persp_w=np.array([1.,2.,4.]);corrected=screen_lam/persp_w;corrected/=corrected.sum();assert np.allclose(corrected,[4/7,2/7,1/7],atol=1e-15,rtol=0)
res={'perspective_weights_example':{'screen':screen_lam.tolist(),'W':persp_w.tolist(),'corrected':corrected.tolist()},'regular':{'vertices':len(v0),'triangles':len(f0),'visible_pixels':int((I0>=0).sum()),'metrics':M0},'irregular':{'vertices':len(v),'triangles':len(f),'visible_pixels':int((I>=0).sum()),'metrics':M},'analytic_sphere_pixels':int(mSphere.sum()),'hand_normals':hand,'split_normals':split,'oracle':{'vertex_components_max_error':verr,'raster_samples':81,'raster_hits':hits,'barycentric_max_error':b_err,'depth_max_error':zerr,'normal_transform_cases':100,'normal_transform_max_dot':ortho,'degenerate_reversed_checks':2}}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
FONT=os.getenv('NORMAL_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':15,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
META=[];blue='#3478a8';orange='#ca603d';green='#42836f';gray='#78889b'
def fig(r=1,c=1,h=4.7):return plt.subplots(r,c,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
 f.tight_layout(pad=.7);p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
 with Image.open(p) as im:META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创CPU三维几何渲染与数值图','width':im.width,'height':im.height,'minimum_font_px':33})
def img(a,z,t,encoded=False):
 a.imshow(z if encoded else srgb(z),vmin=0,vmax=1,interpolation='nearest');a.axis('off');a.set_title(t)
def show2(i,z1,z2,t1,t2,role):
 f,ax=fig(1,2,4.2);img(ax[0,0],z1,t1);img(ax[0,1],z2,t2);save(f,i,role)
show2(1,R0['flat'],R0['angle'],'面法线着色','顶点法线着色','同网格实际平面与光滑着色')
f,ax=fig(1,2,4.2)
for a,z,t in zip(ax.flat,[R0['angle'],sphere_img],['光滑着色多面体','解析单位球']):
 m=I0>=0 if a is ax[0,0] else mSphere;img(a,z,t);a.contour(m,[.5],colors=[orange],linewidths=1.4)
save(f,2,'真正几何轮廓与仅改变光照的对照')
f=plt.figure(figsize=(6.4,4.9));a=f.add_subplot(111,projection='3d');p=np.array([[0,0,0],[2,0,0],[0,1,0]])
a.plot_trisurf(p[:,0],p[:,1],p[:,2],triangles=[[0,1,2]],alpha=.4,color=blue);a.quiver(0,0,0,2,0,0,color=blue);a.quiver(0,0,0,0,1,0,color=green);a.quiver(.5,.3,0,0,0,1,color=orange);a.set(xlabel='x',ylabel='y',zlabel='z',title='两边叉积垂直于三角形面',xlim=(0,2),ylim=(0,1.2),zlim=(0,1.2),xticks=[0,1,2],yticks=[0,1],zticks=[0,1]);save(f,3,'手算面法线的三维几何方向')
f,ax=fig(1,2,4.1)
for a,seq,t in zip(ax.flat,[[0,1,2],[0,2,1]],['绕序 A→B→C','反向 A→C→B']):
 p=np.array([[.4,.5],[2.5,.5],[.4,2.2]]);a.add_patch(plt.Polygon(p,fill=False,edgecolor=blue,lw=2));a.set(xlim=(0,3),ylim=(0,3),aspect='equal',title=t);a.axis('off')
 for j,i in enumerate(seq):
    q=p[seq[(j+1)%3]];a.annotate('',xy=p[i]+.8*(q-p[i]),xytext=p[i]+.2*(q-p[i]),arrowprops={'arrowstyle':'->','color':green,'lw':2})
 for pt,n in zip(p,['A','B','C']):a.text(pt[0],pt[1]-.2,n,ha='center')
 a.text(1.4,2.65,'法线 +z' if seq[1]==1 else '法线 −z',ha='center',color=orange)
save(f,4,'绕序翻转法线方向')
show2(5,cube['hard'],cube['smooth'],'硬边：独立面法线','错误跨棱平均','同一立方体保持硬边与跨棱平均反例')
f,ax=fig(h=5.5);a=ax[0,0];a.axis('off');a.set(xlim=(0,10),ylim=(0,6))
# Draw two projected adjoining triangle regions around the same edge positions.
for xc,t,is_split in [(2.5,'共享位置索引',False),(7.5,'按硬边拆属性索引',True)]:
 A=np.array([xc,1.8]);B=np.array([xc,4.1]);L=np.array([xc-1.8,3.1]);right_corner=np.array([xc+1.65,2.8])
 a.add_patch(plt.Polygon([A,B,L],facecolor='#d9e7f0',edgecolor=blue,lw=2));a.add_patch(plt.Polygon([A,B,right_corner],facecolor='#dcefe5',edgecolor=green,lw=2))
 a.plot([A[0],B[0]],[A[1],B[1]],c=orange,lw=3);a.scatter([A[0],B[0]],[A[1],B[1]],c=orange,s=55)
 a.text(xc,5.25,t,ha='center',fontsize=16)
 if not is_split:
    a.text(xc,4.45,'B',ha='center');a.text(xc,1.45,'A',ha='center');a.text(xc,0.5,'同一条几何边',ha='center',fontsize=15)
 else:
    a.text(xc,4.45,'B1 / B2',ha='center');a.text(xc,1.45,'A1 / A2',ha='center')
    a.arrow(xc,3.1,-.9,.7,width=.035,color=blue,length_includes_head=True);a.arrow(xc,3.1,.9,.7,width=.035,color=green,length_includes_head=True)
    a.text(xc-1.22,4,'n1',color=blue,ha='center');a.text(xc+1.2,4,'n2',color=green,ha='center');a.text(xc,0.5,'两套不同法线属性',ha='center',fontsize=15)
a.annotate('',xy=(5.45,3),xytext=(4.35,3),arrowprops={'arrowstyle':'->','color':gray})
a.text(5,5.85,'同位置的A/B，拆为A1/A2与B1/B2',ha='center')
save(f,6,'共享硬边的相邻三角形与同位置两套属性索引示意')
f=plt.figure(figsize=(6.4,5.2));a=f.add_subplot(111,projection='3d')
for ids,col in zip(handf,[blue,green]):
 p=handv[ids];a.plot_trisurf(p[:,0],p[:,1],p[:,2],triangles=[[0,1,2]],color=col,alpha=.5)
a.set(xlabel='x',ylabel='y',zlabel='z',title='共享原点的两三角形：90°与45°',xlim=(0,2),ylim=(0,1),zlim=(0,3),xticks=[0,1,2],yticks=[0,1],zticks=[0,1,2,3]);save(f,7,'共享点两面不同面积与夹角的手算几何')
f,ax=fig();a=ax[0,0]
for method,c,l in zip(['uniform','area','angle'],[blue,orange,green],['均匀','面积','角度']):
 n=np.array(hand[method]);a.arrow(0,0,n[0],n[2],width=.012,color=c,length_includes_head=True);a.scatter(n[0],n[2],c=c,label=l,s=65)
a.set(xlim=(-1.1,.15),ylim=(-.05,1.1),xlabel='x 分量',ylabel='z 分量',title='同一共享点：三种权重产生不同方向',aspect='equal');a.grid(alpha=.2);a.legend(loc='lower left');save(f,8,'具体手算三种顶点法线对照')
f,ax=fig(1,2,4.1)
for a,t,cut in zip(ax.flat,['原一块平面','拆成两个共面三角'],[False,True]):
 p=np.array([[0,0],[2,0],[0,1]]);a.add_patch(plt.Polygon(p,fill=False,edgecolor=blue,lw=2));a.scatter([0],[0],c=orange,s=70);a.set(xlim=(-.25,2.25),ylim=(-.3,1.35),aspect='equal',title=t);a.axis('off')
 if cut:a.plot([0,1],[0,.5],c=green,lw=2)
 a.text(.15,-.23,'共享顶点',fontsize=15)
save(f,9,'共面三角形拆分不改变形状但改变面数')
f,ax=fig();a=ax[0,0]
for meth,col,label in zip(['uniform','area','angle'],[blue,orange,green],['均匀','面积','角度']):
 aa=ang(np.array(hand[meth]),np.array(split[meth]));a.bar(label,aa,color=col)
a.set(title='共面拆分前后顶点法线方向改变',ylabel='角度差（度）');a.grid(axis='y',alpha=.2);save(f,10,'实际不同权重对同一共面拆分的敏感性')
f,ax=fig();a=ax[0,0];p=np.array([[0,0],[.8,0],[0,.8]])
a.add_patch(plt.Polygon(p,fill=False,edgecolor=blue,lw=2));a.scatter(p[:,0],p[:,1],c=blue,s=70);a.scatter(.25,.25,c=orange,s=90)
for xy,t in zip(p,['A','B','C']):a.text(xy[0]+.025,xy[1]+.032,t)
a.text(.28,.27,'P');a.set(title='重心插值：P在三角形内部',xlim=(-.08,.9),ylim=(-.08,.9),xlabel='投影 x',ylabel='投影 y',aspect='equal');a.grid(alpha=.2);save(f,11,'重心权重手算空间位置')
f,ax=fig();a=ax[0,0]
for val,col,t in [([1,0],blue,'nA'),([0,1],green,'nB'),([.5,.5],gray,'平均'),([2**-.5,2**-.5],orange,'归一后')]:
 a.arrow(0,0,*val,width=.012,color=col,length_includes_head=True);a.scatter(*val,c=col,label=t,s=65)
a.set(xlim=(-.05,1.15),ylim=(-.05,1.15),aspect='equal',title='插值后的方向长度通常不再为1');a.grid(alpha=.2);a.legend(loc='upper right');save(f,12,'单位向量插值及归一化')
f,ax=fig(2,2,6.5)
for a,z,t in zip(ax.flat,[R['flat'],R['uniform'],R['area'],R['angle']],['面法线','均匀权重','面积权重','角度权重']):img(a,z,t)
save(f,13,'不均匀三角球网格上四种实际着色')
f,ax=fig(1,2,4.2)
for a,ii,title,vv,ff in [(ax[0,0],I0,'近均匀经纬网格',v0,f0),(ax[0,1],I,'不均匀经纬网格',v,f)]:
 m=ii>=0;edges=np.zeros_like(m);edges[1:,:]|=(ii[1:,:]!=ii[:-1,:])&m[1:,:];edges[:,1:]|=(ii[:,1:]!=ii[:,:-1])&m[:,1:];rgb=np.ones((N,N,3));rgb[m]=[.88,.91,.94];rgb[edges]=[.18,.3,.44];img(a,rgb,title,True)
save(f,14,'两个实际球网格的可见三角分布')
f,ax=fig(2,1,6.8)
methods=['uniform','area','angle'];labels=['均匀','面积','角度']
for a,key,title in [(ax[0,0],'vertex_rmse_deg','顶点角度RMSE'),(ax[1,0],'pixel_angle_rmse_deg','可见像素角度RMSE')]:
 x=np.arange(3);a.bar(x-.18,[M0[m][key] for m in methods],.36,label='近均匀',color=gray);a.bar(x+.18,[M[m][key] for m in methods],.36,label='不均匀',color=blue);a.set(xticks=x,xticklabels=labels,ylabel='度',title=title);a.legend();a.grid(alpha=.2)
save(f,15,'实际两种网格的顶点及可见像素角误差')
f,ax=fig();a=ax[0,0];methods=['flat','uniform','area','angle'];labels=['面','均匀','面积','角度'];a.bar(labels,[M[m]['linear_rgb_rmse'] for m in methods],color=[gray,blue,orange,green]);a.set(title='不均匀网格与径向参考颜色差',ylabel='线性RGB RMSE');a.grid(alpha=.2);save(f,16,'相同几何遮罩下真实颜色误差对照')
f=plt.figure(figsize=(6.4,7.1));gs=f.add_gridspec(3,2,height_ratios=[1,1,.12]);cmap=plt.get_cmap('magma').copy();cmap.set_bad('#d5dce5')
for i,(k,n) in enumerate(zip(['flat','uniform','area','angle'],['面法线','均匀','面积','角度'])):
 a=f.add_subplot(gs[i//2,i%2]);zz=np.full((N,N),np.nan);zz[I>=0]=ang(Nmap[k],T);cim=a.imshow(zz,cmap=cmap,vmin=0,vmax=30);a.axis('off');a.set_title(n)
cax=f.add_subplot(gs[2,:]);cb=f.colorbar(cim,cax=cax,orientation='horizontal',ticks=[0,10,20,30]);cb.set_label('角误差（度）')
f.suptitle('四种方法使用同一色尺；浅灰为背景',fontsize=18);save(f,17,'实际逐像素角误差空间分布')
f,ax=fig();a=ax[0,0]
for val,c,n in [([2,1],blue,'变换后切向'),([-2,1],orange,'错误法线'),([-.5,1],green,'正确法线')]:
 v2=unit(val);a.arrow(0,0,*v2,width=.015,color=c,length_includes_head=True);a.scatter(*v2,c=c,label=n)
a.set(title='非均匀缩放后法线需逆转置',xlim=(-1.1,1.1),ylim=(-.1,1.2),aspect='equal',xlabel='x',ylabel='y');a.legend(loc='lower left');a.grid(alpha=.2);save(f,18,'非均匀缩放的二维切线和错误/正确法线')
f,ax=fig();a=ax[0,0];d=np.linspace(0,1,200);linear=.12+.88*d;a.plot(d,linear,label='线性照明因子',c=blue);a.plot(d,srgb(linear),label='sRGB编码',c=orange);a.set(xlabel='max(0,n·l)',ylabel='数值',title='光照在线性空间计算，显示前编码');a.legend();a.grid(alpha=.2);save(f,19,'Lambert光照与sRGB显示编码的区别')
f,ax=fig(h=4.9);a=ax[0,0]
x=np.arange(3);a.bar(x-.18,screen_lam,.36,label='屏幕权重',color=gray);a.bar(x+.18,corrected,.36,label='透视校正',color=blue)
a.set(xticks=x,xticklabels=['A：W=1','B：W=2','C：W=4'],ylabel='权重',title='透视校正：不同W改变插值权重',ylim=(0,.72));a.legend();a.grid(axis='y',alpha=.2)
for j,t in enumerate(['4/7','2/7','1/7']):a.text(x[j]+.18,corrected[j]+.02,t,ha='center',fontsize=16)
save(f,20,'透视插值手算权重的实际数值对照')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
