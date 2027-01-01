"""Radial camera model, synthetic multi-pose calibration, and inverse sampling."""
from pathlib import Path
import os,hashlib,json,math
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from scipy.ndimage import map_coordinates
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
SRC=HERE/'originals/photos/french-consulate-pondicherry.jpg';assert hashlib.sha1(SRC.read_bytes()).hexdigest()=='036ad69ca817fb575f1e2fe1dc81ef4ce7303d65'
FONT=next((f for f in [os.getenv('CAM_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PALE='#dce8eb';W=960;meta=[]
K=np.array([800.,820.,640.,360.,-.23,.08]);IW,IH=1280,720
def radial(xy,k1,k2):
    r2=np.sum(xy*xy,axis=-1,keepdims=True);return xy*(1+k1*r2+k2*r2*r2)
def pix(xy,K):return radial(xy,K[4],K[5])*K[:2]+K[2:4]
def project(P,K,pose):
    xyz=Rotation.from_rotvec(pose[:3]).apply(P)+pose[3:];assert np.all(xyz[:,2]>0)
    return pix(xyz[:,:2]/xyz[:,2:],K)
def oracle(P,K,pose):
    # Rodrigues using explicit axis/skew, independent scalar projection
    theta=np.linalg.norm(pose[:3]);a=pose[:3]/theta if theta else np.array([1.,0.,0.]);ax,ay,az=a
    C=np.array([[0,-az,ay],[az,0,-ax],[-ay,ax,0]])
    R=np.eye(3)+math.sin(theta)*C+(1-math.cos(theta))*(C@C)
    out=[]
    for Q in P:
      X,Y,Z=R@Q+pose[3:];x=X/Z;y=Y/Z;r=x*x+y*y;g=1+K[4]*r+K[5]*r*r
      out.append([K[0]*x*g+K[2],K[1]*y*g+K[3]])
    return np.array(out)
B=np.array([[(i-4)*30.,(j-2.5)*30.,0.] for j in range(6) for i in range(9)])
poses_deg=[(-22,15,-7,-90,-43,400),(25,-16,8,85,-30,450),(18,28,12,0,54,420),(-28,-18,-10,-30,64,470),(9,-35,6,-115,10,450),(32,14,-5,103,30,470),(-15,8,20,44,-70,420),(18,-24,-12,-53,-54,450),(28,30,5,50,65,490),(-23,-27,-9,-82,50,490)]
poses=np.array([np.r_[Rotation.from_euler('xyz',p[:3],degrees=True).as_rotvec(),p[3:]] for p in poses_deg])
clean=np.array([project(B,K,p) for p in poses]);assert np.min(clean)>=0 and np.max(clean[:,:,0])<IW and np.max(clean[:,:,1])<IH
rng=np.random.default_rng(20270102);obs=clean+rng.normal(0,.25,clean.shape)
initK=np.array([750.,750.,640.,360.,0.,0.]);initP=poses[:8]+rng.normal(0,[.035,.035,.035,8,8,22],(8,6))
def fit(mode):
    n={'full':6,'k1':5,'none':4}[mode];logs=[]
    def residual(q):
      p=q[n:].reshape(-1,6);ki=np.r_[q[:n],np.zeros(6-n)]
      z=np.array([project(B,ki,pi) for pi in p])-obs[:8]
      return z.ravel()
    q=np.r_[initK[:n],initP.ravel()]
    initial=float(np.sqrt(np.mean(np.sum(residual(q).reshape(-1,2)**2,axis=1))))
    result=least_squares(residual,q,x_scale='jac',ftol=1e-11,xtol=1e-11,gtol=1e-10,max_nfev=300)
    assert result.success,(mode,result.message)
    ki=np.r_[result.x[:n],np.zeros(6-n)]
    rr=residual(result.x).reshape(8,54,2)
    hold=np.array([project(B,ki,p) for p in poses[8:]])-clean[8:]
    rms=lambda a:float(np.sqrt(np.mean(np.sum(a*a,axis=-1))))
    return {'K':ki.tolist(),'pose':result.x[n:].reshape(-1,6).tolist(),'initial':initial,'rms':rms(rr),'hold_true_pose_clean_rms':rms(hold),'nfev':result.nfev,'residual':rr.tolist()}
fits={m:fit(m) for m in ['full','k1','none']}
referr=max(float(np.max(abs(project(B,K,p)-oracle(B,K,p)))) for p in poses)
assert referr<1e-9
# independent random projection oracle, arbitrary visible points
rg=np.random.default_rng(45);er=0.
for _ in range(100):
    P=rg.uniform(-120,120,(32,3));p=np.r_[rg.uniform(-.4,.4,3),[3,4,500]]
    er=max(er,float(np.max(abs(project(P,K,p)-oracle(P,K,p)))))
assert er<1e-9
# degeneracy of fronto-parallel board with unknown distance
p0=np.array([0,0,0,0,0,450.]);K2=K*np.array([2,2,1,1,4,16]);p2=p0.copy();p2[5]*=2
degerr=float(np.max(abs(project(B,K,p0)-project(B,K2,p2))));assert degerr<1e-9
sample=np.array([[.5,.25]]);samplepx=pix(sample,K)[0];g=1+K[4]*.3125+K[5]*.3125**2
# artificial image raster on 640x360, K scaled half
rw,rh=640,360;ks=K.copy();ks[:4]*=.5
Y,X=np.mgrid[:rh,:rw];out=np.stack((X,Y),axis=-1)
norm=(out-ks[2:4])/ks[:2]
def inverse_xy(xd,k):
    rd=np.linalg.norm(xd,axis=-1);lo=np.zeros_like(rd);hi=np.full_like(rd,2.)
    for _ in range(45):
      mid=(lo+hi)/2;v=mid*(1+k[4]*mid**2+k[5]*mid**4);lo=np.where(v<rd,mid,lo);hi=np.where(v>=rd,mid,hi)
    r=(lo+hi)/2;return xd*np.divide(r,rd,out=np.ones_like(r),where=rd>0)[...,None]
back=inverse_xy(norm,ks)
check=float(np.max(abs(radial(back,ks[4],ks[5])-norm)));assert check<1e-10
# define checker pattern continuously over ideal plane, add coordinate lines and colored accents
def pattern(xy):
    u=xy[...,0]*ks[0]+ks[2];v=xy[...,1]*ks[1]+ks[3]
    s=(np.floor(u/40)+np.floor(v/40))%2
    im=np.stack([np.where(s,211,43),np.where(s,223,75),np.where(s,222,90)],axis=-1).astype(float)
    line=(np.mod(u,40)<1.5)|(np.mod(v,40)<1.5);im[line]=[238,171,65]
    return im
ideal=pattern(norm).astype(np.uint8);dist=pattern(back).astype(np.uint8)
def remap(kin,kout):
    xy=(out-kout[2:4])/kout[:2];source=pix(xy,kin);valid=(source[...,0]>=0)&(source[...,0]<=rw-1)&(source[...,1]>=0)&(source[...,1]<=rh-1)
    a=np.stack([map_coordinates(dist[...,i].astype(float),[source[...,1],source[...,0]],order=1,mode='constant',cval=0) for i in range(3)],axis=-1)
    return np.rint(np.clip(a,0,255)).astype(np.uint8),valid
kf=np.array(fits['full']['K']);kf[:4]*=.5;kw=np.array(fits['none']['K']);kw[:4]*=.5
correct,valid=remap(kf,ks);wrong,vwrong=remap(kw,ks);truecor,vtrue=remap(ks,ks)
wide=ks.copy();wide[:2]*=.73;narrow=ks.copy();narrow[:2]*=1.10
wideim,wvalid=remap(ks,wide);narrowim,nvalid=remap(ks,narrow)
def rm(a):return float(np.sqrt(np.mean(np.sum(a*a,axis=-1))))
r={'K':K.tolist(),'poses_euler_xyz_degrees_translation_mm':poses_deg,'observations':obs.tolist(),'train_views':8,'heldout_views':2,'sigma_px_per_axis':.25,'seed':20270102,'fits':fits,'oracle_max_px':max(referr,er),'oracle_random_points':3200,'degenerate_max_px':degerr,'sample':{'normalized':sample[0].tolist(),'r2':.3125,'g':g,'ideal_px':(sample[0]*K[:2]+K[2:4]).tolist(),'dist_px':samplepx.tolist()},'remap':{'size':[rw,rh],'wide_scale':.73,'narrow_scale':1.10,'true_valid_fraction':float(vtrue.mean()),'estimated_valid_fraction':float(valid.mean()),'wide_valid_fraction':float(wvalid.mean()),'narrow_valid_fraction':float(nvalid.mean()),'radial_inverse_max_normalized_error':check}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,2400),BG);self.d=ImageDraw.Draw(self.im);self.box=[];self.sizes=[];self.text(title,44,26,46);self.y=100
    if sub:self.text(sub,44,self.y,34,GRAY);self.y+=72
 def text(self,s,x,y,size=36,c=INK):
    f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),str(s),font=f,anchor='lt');assert b[0]>=0 and b[2]<=W and b[1]>=0 and b[3]<2400,(s,b)
    assert all(b[2]<=a[0] or a[2]<=b[0] or b[3]<=a[1] or a[3]<=b[1] for a in self.box),(s,b)
    self.box.append(b);self.sizes.append(size);self.d.text((x,y),str(s),font=f,fill=c,anchor='lt')
 def line(self,p,c=INK,width=4):self.d.line(p,fill=c,width=width,joint='curve')
 def arrow(self,a,b,c=BLUE,width=6):
    self.line([a,b],c,width);dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy);ux=dx/l;uy=dy/l
    self.d.polygon([b,(b[0]-ux*20-uy*10,b[1]-uy*20+ux*10),(b[0]-ux*20+uy*10,b[1]-uy*20-ux*10)],fill=c)
 def note(self,s,c=INK):self.text(s,44,self.y,34,c);self.y+=55
 def table(self,heads,rows,widths):
    xs=[40]
    for ww in widths:xs.append(xs[-1]+ww)
    yy=self.y
    for i,a in enumerate(heads):self.text(a,xs[i]+8,yy,34,BLUE)
    yy+=56
    for j,row in enumerate(rows):
      if j%2==0:self.d.rectangle((40,yy-8,920,yy+46),fill='#e8efee')
      for i,a in enumerate(row):self.text(str(a),xs[i]+8,yy,34)
      yy+=61
    self.y=yy+12
 def pic(self,im,width=820):
    if isinstance(im,np.ndarray):im=Image.fromarray(im)
    im=im.convert('RGB');im=im.resize((width,round(width*im.height/im.width)),Image.Resampling.LANCZOS);self.im.paste(im,((W-width)//2,self.y));self.y+=im.height+28
 def two(self,a,b,la,lb):
    for i,(x,l) in enumerate([(a,la),(b,lb)]):
      x=Image.fromarray(x) if isinstance(x,np.ndarray) else x;left=45+445*i;self.text(l,left,self.y,34)
      x=x.resize((420,round(420*x.height/x.width)),Image.Resampling.NEAREST);self.im.paste(x,(left,self.y+60))
    self.y+=60+max(round(420*(a.shape[0]/a.shape[1] if isinstance(a,np.ndarray) else a.height/a.width)),round(420*(b.shape[0]/b.shape[1] if isinstance(b,np.ndarray) else b.height/b.width)))+28
 def grid(self,k1,k2,offset=0):
    t=self.y;left=220;side=520;scale=side/2
    P=lambda q:[(int(left+side/2+x*scale),int(t+side/2+y*scale)) for x,y in q]
    for v in np.linspace(-.85,.85,9):
      a=np.linspace(-.85,.85,201);p=radial(np.c_[a,np.full_like(a,v)],k1,k2);q=radial(np.c_[np.full_like(a,v),a],k1,k2);self.line(P(p),BLUE,4);self.line(P(q),BLUE,4)
    self.d.ellipse((left+side/2-6,t+side/2-6,left+side/2+6,t+side/2+6),fill=ORANGE);self.y=t+side+45
 def save(self,n,role):
    hh=int(self.y+32);assert max(b[3] for b in self.box)<hh
    for b in self.box:assert max(hi-lo for lo,hi in self.im.crop(b).getextrema())>15,(role,b)
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'CC BY 3.0照片等比缩放' if n==1 else '原创模拟图或实算结果','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
s=Sheet('广角照片里的弯曲边缘','印度本地治里法国领事馆，2012年');s.pic(Image.open(SRC));s.note('摄影：Sandip Dey，CC BY 3.0。');s.note('原作者注明11mm广角且未修桶形畸变。');s.save(1,'真实广角照片，作者注明未校正桶形畸变')
s=Sheet('同一方格，中心近似不变','右图为模拟径向畸变，非实拍');s.two(ideal,dist,'理想网格','带桶形畸变');s.note('模型 k1=−0.23，k2=0.08。');s.save(2,'同一人工网格正向畸变的真实渲染')
s=Sheet('透视投影先除以深度','侧视示意：Z向右，X在纸面向上');top=s.y+20;cam=(180,top+350);planeX=470
s.line([(cam[0],cam[1]),(870,cam[1])],GRAY,3);s.arrow(cam,(860,cam[1]),GRAY);s.line([(planeX,top+40),(planeX,top+450)],BLUE,5);pt=(810,top+60);s.line([cam,pt],ORANGE,5)
yy=int(cam[1]+(pt[1]-cam[1])*(planeX-cam[0])/(pt[0]-cam[0]));s.d.ellipse((planeX-8,yy-8,planeX+8,yy+8),fill=ORANGE);s.text('相机中心',65,cam[1]+25,34);s.text('Z=1 的平面',405,top,34,BLUE);s.text('空间点',740,top+5,34,ORANGE);s.text('归一化 x=X/Z',500,yy+15,34);s.text('Z',840,cam[1]+15,34);s.y=top+500;s.save(3,'针孔归一化的几何相似三角形')
s=Sheet('归一化平面与像素坐标','模型尺寸1280×720，主点(640,360)');t=s.y;s.d.rectangle((100,t,860,t+428),outline=INK,width=4);cx=480;cy=t+214;s.arrow((100,t),(820,t),GRAY);s.arrow((100,t),(100,t+400),GRAY);s.d.ellipse((cx-7,cy-7,cx+7,cy+7),fill=ORANGE);s.text('主点',cx+16,cy+22,36,ORANGE);s.text('u / px',743,t+20,34);s.text('v / px',123,t+367,34);s.text('(0,0)',120,t+12,34);s.y=t+455;s.note('u=fx·x+cx，v=fy·y+cy。');s.save(4,'像素方向、主点、尺度转换')
s=Sheet('手算一个像点向哪里移','输入空间点(100,50,200) mm');s.table(['量','理想','畸变后'],[['x','0.5',f'{sample[0,0]*g:.6f}'],['y','0.25',f'{sample[0,1]*g:.6f}'],['u / px','1040',f'{samplepx[0]:.3f}'],['v / px','565',f'{samplepx[1]:.3f}']],[180,300,350]);s.note(f'r²=0.3125，缩放 g={g:.7f}');s.save(5,'归一化坐标径向缩放再映射像素的手算')
s=Sheet('桶形：边缘向主点收缩','k1=−0.23，k2=0.08；橙点为中心');s.grid(-.23,.08);s.save(6,'负径向项作用在格线形状')
s=Sheet('枕形：边缘向外扩张','仅示范 k1=+0.16，k2=0');s.grid(.16,0);s.save(7,'正径向项相反的像点位移')
s=Sheet('远离主点，影响更大','同一条水平归一化射线 y=0');s.table(['x','g(r)','u偏移 / px'],[[f'{x:g}',f'{1+K[4]*x*x+K[5]*x**4:.5f}',f'{800*x*(K[4]*x*x+K[5]*x**4):.3f}'] for x in [0,.2,.4,.6,.8]],[180,310,350]);s.save(8,'半径与像点偏移的实际数值')
s=Sheet('透视与径向不是一回事','绿线为透视变形，未加入镜头畸变');t=s.y;L=220;T=t+20;pts=[(L,T+400),(L+520,T+400),(L+430,T+40),(L+90,T+40)]
for a,b in zip(pts,pts[1:]+pts[:1]):s.line([a,b],GREEN,6)
for f in [.2,.4,.6,.8]:s.line([(L+520*f,T+400),(L+90+340*f,T+40)],GREEN,4)
for f in [.2,.4,.6,.8]:s.line([(L+90*f,T+400-360*f),(L+520-90*f,T+400-360*f)],GREEN,4)
s.y=T+435;s.note('针孔透视可改变平行关系，但不弯直线。');s.save(9,'模拟透视梯形仍为线段')
s=Sheet('棋盘标定板：已知点坐标','9列×6行内角点；相邻点30mm');t=s.y;left=180;step=64
for i in range(7):
 for j in range(10):
    s.d.rectangle((left+j*step,t+i*step,left+(j+1)*step,t+(i+1)*step),fill='#e8e8e8' if (i+j)%2 else '#263e4a')
for i in range(1,7):
 for j in range(1,10):
    X0=left+j*step;Y0=t+i*step;s.d.ellipse((X0-5,Y0-5,X0+5,Y0+5),fill=ORANGE)
s.y=t+7*step+30;s.note('54个橙色内角点，平面 Z=0。');s.save(10,'已知物理间距的棋盘内角点模型')
s=Sheet('同一棋盘的不同模拟姿态','橙色为带噪角点，非真实拍摄')
for j in range(4):
 p=obs[j];left=60+(j%2)*445;top=s.y+(j//2)*320;s.text(f'视角{j+1}',left,top,34)
 x0,y0=left,top+55;scale=.31;s.d.rectangle((x0,y0,x0+IW*scale,y0+IH*scale),outline=GRAY,width=2)
 for u,v in p:
    x=x0+u*scale;y=y0+v*scale;s.d.ellipse((x-3,y-3,x+3,y+3),fill=ORANGE)
s.y+=640;s.note('点在画面不同位置、不同倾角。');s.save(11,'实际模拟观测不同姿态覆盖')
s=Sheet('单个正视角的参数歧义','两组不同相机和距离，像点完全相同');s.table(['参数','方案A','方案B'],[['fx / px','800','1600'],['fy / px','820','1640'],['Z / mm','450','900'],['k1','−0.23','−0.92'],['k2','0.08','1.28']],[260,270,320]);s.note(f'54点最大坐标差 {degerr:.1e} px。');s.save(12,'真实前视投影比例及畸变参数非唯一')
s=Sheet('标定就是减少重投影误差','观测、预测；误差的两个坐标分量');t=s.y;A=(260,t+150);B0=(655,t+345);s.d.ellipse((A[0]-11,A[1]-11,A[0]+11,A[1]+11),fill=ORANGE);s.d.ellipse((B0[0]-11,B0[1]-11,B0[0]+11,B0[1]+11),fill=BLUE);s.arrow(B0,A,GREEN);s.line([A,(B0[0],A[1]),B0],GRAY,3);s.text('观测(u,v)',100,t+80,36,ORANGE);s.text("预测(u',v')",610,t+370,36,BLUE);s.text('Δu',420,t+92,36);s.text('Δv',680,t+220,36);s.y=t+450;s.note('最小化所有角点 Δu²+Δv² 的总和。');s.save(13,'重投影残差两坐标分量几何')
s=Sheet('8个视角拟合共享内参','每张图单独拟合6个姿态参数');s.table(['量','真值','估计'],[[n,f'{a:.4f}',f'{b:.4f}'] for n,a,b in zip(['fx / px','fy / px','cx / px','cy / px','k1','k2'],K,fits['full']['K'])],[260,270,320]);s.save(14,'实际带噪六内参估计')
s=Sheet('给模型少一个畸变项会怎样','实际RMS；保留两新姿态作检查');s.table(['模型','训练 / px','新姿态 / px'],[[n,f'{fits[m]["rms"]:.4f}',f'{fits[m]["hold_true_pose_clean_rms"]:.4f}'] for n,m in [('k1,k2','full'),('仅k1','k1'),('无畸变','none')]], [210,320,320]);s.note('新姿态使用已知真姿态与无噪模型点。');s.save(15,'实际训练以及独立模型点检验')
s=Sheet('校正时按输出像素寻找来源','目标格点不等于原图同一位置');t=s.y;L=(100,t+80);R=(560,t+80)
for base in [L,R]:
 for i in range(6):s.line([(base[0]+i*57,base[1]),(base[0]+i*57,base[1]+228)],GRAY,2)
 for i in range(5):s.line([(base[0],base[1]+i*57),(base[0]+285,base[1]+i*57)],GRAY,2)
A=(L[0]+171,L[1]+114);B0=(R[0]+130,R[1]+103);s.d.ellipse((A[0]-9,A[1]-9,A[0]+9,A[1]+9),fill=ORANGE);s.arrow(A,B0,ORANGE)
for i in [2,3]:
 for j in [1,2]:
    x=R[0]+i*57;y=R[1]+j*57;s.d.ellipse((x-6,y-6,x+6,y+6),fill=BLUE)
s.text('目标理想格',100,t+15,36);s.text('原畸变格',560,t+15,36);s.y=t+345;s.note('小数坐标从周围4点双线性取样。');s.save(16,'反向重采样方向及4邻点')
s=Sheet('用拟合参数实际校正','同一人工网格；拟合内参来自8个视角');s.two(dist,correct,'模拟畸变输入','校正输出');s.note('边缘不完全相同：有插值及拟合误差。');s.save(17,'实际以估计模型执行反向重采样')
s=Sheet('输出焦距改变，黑边与视野变化','同样640×360，使用已知真模型');s.two(wideim,narrowim,'扩大视场：0.73×','缩小视场：1.10×');s.note(f'有效像素 {100*wvalid.mean():.1f}% / {100*nvalid.mean():.1f}%');s.save(18,'实际改变输出虚拟内参产生黑边裁切权衡')
s=Sheet('错误模型并非只是拟合数字偏大','无畸变拟合与完整径向拟合分别校正');s.two(wrong,correct,'无畸变模型','双径向模型');s.note('左图残留弯曲，右图接近直线。');s.save(19,'真实人工网格错误模型校正反例')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in r.items() if k!='observations'},ensure_ascii=False,indent=2))

