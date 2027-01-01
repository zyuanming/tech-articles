"""Poisson editing in discrete grayscale, sparse and dense least-squares checks."""
from pathlib import Path
import os,math,json,hashlib
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from scipy.ndimage import distance_transform_edt
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
SRC=HERE.parent/'2027-03-09-sobel-scharr/originals/photos/jones-point.jpg';assert hashlib.sha1(SRC.read_bytes()).hexdigest()=='c7392271a3d198a7fbf5f428ac310adb322b1a93'
FONT=next((f for f in [os.getenv('POISSON_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PALE='#dce8eb';W=960;meta=[]
def validated(S,T,M):
    S=np.asarray(S);T=np.asarray(T);M=np.asarray(M)
    if S.ndim!=2 or not S.size or S.shape!=T.shape or S.shape!=M.shape or M.dtype!=bool:raise ValueError('same-size real 2D arrays and boolean mask')
    for a in [S,T]:
      if not (np.issubdtype(a.dtype,np.integer) or np.issubdtype(a.dtype,np.floating)):raise ValueError('real numeric grayscale')
    S=S.astype(float);T=T.astype(float)
    if not np.all(np.isfinite(S)) or not np.all(np.isfinite(T)):raise ValueError('finite')
    if np.max(abs(S))>1e6 or np.max(abs(T))>1e6:raise ValueError('grayscale magnitude exceeds teaching domain 1e6')
    if M.all():raise ValueError('full mask lacks fixed boundary')
    return S,T,M
def neigh(y,x,h,w):
    for yy,xx in [(y-1,x),(y+1,x),(y,x-1),(y,x+1)]:
      if 0<=yy<h and 0<=xx<w:yield yy,xx
def grad(S,T,y,x,yy,xx,mixed):
    v=S[y,x]-S[yy,xx];u=T[y,x]-T[yy,xx]
    return u if mixed and abs(u)>abs(v) else v
def solve(S,T,M,mixed=False,details=False):
    S,T,M=validated(S,T,M);h,w=S.shape;out=T.copy();pts=np.argwhere(M);n=len(pts)
    if n==0:return out,{'n':0,'nnz':0,'residual':0.},None,None,pts
    idx=np.full((h,w),-1,int);idx[M]=np.arange(n);rr=[];cc=[];vv=[];b=np.zeros(n)
    for i,(y,x) in enumerate(pts):
      d=0
      for yy,xx in neigh(y,x,h,w):
        d+=1;b[i]+=grad(S,T,y,x,yy,xx,mixed)
        j=idx[yy,xx]
        if j>=0:rr.append(i);cc.append(j);vv.append(-1.)
        else:b[i]+=T[yy,xx]
      rr.append(i);cc.append(i);vv.append(float(d))
    if not np.all(np.isfinite(b)):raise ValueError('nonfinite system right-hand side')
    A=coo_matrix((vv,(rr,cc)),shape=(n,n)).tocsr();z=spsolve(A,b)
    if not np.all(np.isfinite(z)):raise ValueError('nonfinite solution')
    out[M]=z;residual=float(np.max(abs(A@z-b)))
    if not math.isfinite(residual):raise ValueError('nonfinite residual')
    return out,{'n':n,'nnz':int(A.nnz),'residual':residual},A,b,pts
def ref(S,T,M,mixed=False):
    # Each undirected grid edge once. Build independent least squares incidence rows.
    S,T,M=validated(S,T,M);h,w=S.shape;pts=list(map(tuple,np.argwhere(M)));n=len(pts);out=T.copy()
    if not n:return out
    ix={p:i for i,p in enumerate(pts)};rows=[];rhs=[]
    for y in range(h):
     for x in range(w):
      for yy,xx in [(y,x+1),(y+1,x)]:
       if yy>=h or xx>=w or (not M[y,x] and not M[yy,xx]):continue
       a=np.zeros(n);g=S[y,x]-S[yy,xx];u=T[y,x]-T[yy,xx]
       if mixed and abs(u)>abs(g):g=u
       if M[y,x]:a[ix[(y,x)]]=1
       else:g-=T[y,x]
       if M[yy,xx]:a[ix[(yy,xx)]]=-1
       else:g+=T[yy,xx]
       rows.append(a);rhs.append(g)
    out[M]=np.linalg.lstsq(np.array(rows),np.array(rhs),rcond=None)[0];return out
def energy(F,S,T,M,mixed=False):
    h,w=S.shape;out=0.;count=0;seam=[]
    for y in range(h):
     for x in range(w):
      for yy,xx in [(y,x+1),(y+1,x)]:
       if yy>=h or xx>=w or (not M[y,x] and not M[yy,xx]):continue
       v=grad(S,T,y,x,yy,xx,mixed);d=F[y,x]-F[yy,xx]
       out+=(d-v)**2;count+=1
       if M[y,x]!=M[yy,xx]:seam.append(abs(d))
    return {'energy':float(out),'edges':count,'mean_seam_abs':float(np.mean(seam)) if seam else 0.}
# 1-D chain: 5 positions, endpoints fixed
s1=np.array([50.,60.,70.,60.,50.]);t1=np.array([10.,20.]);g1=np.diff(s1);correction=(t1[1]-t1[0]-g1.sum())/4;f1=np.r_[t1[0],t1[0]+np.cumsum(g1+correction)]
assert np.isclose(f1[-1],t1[1])
# two adjacent unknowns, actual 3x4 numeric model
S2=np.array([[0,10,10,0],[10,30,40,10],[0,10,10,0.]]);T2=np.full((3,4),5.);M2=np.zeros((3,4),bool);M2[1,1:3]=True;F2,I2,A2,b2,pts2=solve(S2,T2,M2)
# synthetic compact bright bump on linear background; exact model truth
h,w=160,240;Y,X=np.mgrid[:h,:w];r2=((X-120)/39)**2+((Y-80)/31)**2;blob=.29*np.maximum(0,1-r2)**2
T=.18+.22*X/(w-1)+.10*Y/(h-1);S=.56+blob;M=((X-120)/65)**2+((Y-80)/53)**2<=1
truth=T+blob
hard=np.where(M,S,T);alpha=np.minimum(distance_transform_edt(M)/24,1);feather=T*(1-alpha)+S*alpha;po,info,A,b,pts=solve(S,T,M)
assert np.max(abs(po-truth))<1e-10
def stats(F):return {**energy(F,S,T,M),'mse_truth':float(np.mean((F-truth)**2)),'max_error_truth':float(np.max(abs(F-truth)))}
syn={'hard':stats(hard),'feather':stats(feather),'poisson':stats(po),'system':info}
# true PD photo as destination only; original 8-bit grayscale decode and resize, artificial donor
photo=Image.open(SRC).convert('L').resize((240,185),Image.Resampling.LANCZOS);PT=np.asarray(photo,dtype=float)/255
H,Ww=PT.shape;YY,XX=np.mgrid[:H,:Ww];rad=((XX-137)/42)**2+((YY-103)/32)**2
PS=.48+.26*np.maximum(0,1-rad)**2;PM=((XX-137)/56)**2+((YY-103)/44)**2<=1
phard=np.where(PM,PS,PT);pp,pinfo,_,_,_=solve(PS,PT,PM);pm,pminfo,_,_,_=solve(PS,PT,PM,True)
def pstats(F,mixed=False):return {**energy(F,PS,PT,PM,mixed),'range':[float(F.min()),float(F.max())],'outside_max_error':float(np.max(abs(F[~PM]-PT[~PM])))}
photo_stats={'normal_system':pinfo,'mixed_system':pminfo,'direct_normal_energy':pstats(phard),'normal_source_energy':pstats(pp),'mixed_source_energy':pstats(pm),'mixed_guidance_energy':pstats(pm,True),'normal_mixed_guidance_energy':pstats(pp,True)}
# flat source brightness not retained if target boundary is constant
SM=np.full((60,100),.9);TM=np.full_like(SM,.2);mm=np.zeros_like(SM,bool);mm[10:50,20:80]=True;FM,fi,_,_,_=solve(SM,TM,mm)
assert np.max(abs(FM-TM))<1e-12
rng=np.random.default_rng(20270102);checks=0;err=0.;edgecases=0
for _ in range(160):
    hh=int(rng.integers(1,9));ww=int(rng.integers(1,9));a=rng.normal(size=(hh,ww));b0=rng.normal(size=(hh,ww));m=rng.random((hh,ww))<.55
    if m.all():m.flat[0]=False
    if m[0].any() or m[-1].any() or m[:,0].any() or m[:,-1].any():edgecases+=1
    for mixed in [False,True]:
      v,i,_,_,_=solve(a,b0,m,mixed);q=ref(a,b0,m,mixed)
      err=max(err,float(np.max(abs(v-q))));assert np.allclose(v,q,atol=1e-9,rtol=1e-9);assert np.array_equal(v[~m],b0[~m]);checks+=1
# explicit contract cases
invalid=[(np.ones((2,2)),np.zeros((2,2)),np.ones((2,2),bool)),(np.ones((2,2)),np.zeros((2,3)),np.zeros((2,2),bool)),(np.ones((2,2)),np.zeros((2,2)),np.zeros((2,2),int)),(np.array([[float('nan')]]),np.zeros((1,1)),np.zeros((1,1),bool)),(np.empty((0,2)),np.empty((0,2)),np.zeros((0,2),bool))]
invalid += [(np.array([[1e308,-1e308]]),np.zeros((1,2)),np.array([[True,False]])),(np.array([[-1e308,1e308]]),np.zeros((1,2)),np.array([[True,False]])),(np.zeros((1,2)),np.array([[1e6+1,0.]]),np.array([[True,False]])),(np.zeros((1,2)),np.array([[float('inf'),0.]]),np.array([[True,False]]))]
rejected=0
for a,b0,m in invalid:
 try:solve(a,b0,m)
 except ValueError:rejected+=1
 else:raise AssertionError
edge=np.zeros((3,3),bool);edge[0,0]=True;ee,ei,EA,Eb,_=solve(np.zeros((3,3)),np.arange(9).reshape(3,3),edge)
empty=np.zeros((2,2),bool);assert np.array_equal(solve(np.ones((2,2)),np.zeros((2,2)),empty)[0],np.zeros((2,2)))
legal_extremes=0
for val in [-1e6,1e6,-2.,3.]:
    a=np.zeros((1,2));b0=np.full((1,2),val);m=np.array([[True,False]])
    v,ii,_,_,_=solve(a,b0,m);assert np.all(v==val) and ii['residual']==0
    legal_extremes+=1
r={'one_d':{'source':s1.tolist(),'boundary':t1.tolist(),'source_forward_gradients':g1.tolist(),'gradient_correction':correction,'solution':f1.tolist(),'energy':float(np.sum((np.diff(f1)-g1)**2))},'two_d':{'source':S2.tolist(),'target':T2.tolist(),'mask':M2.tolist(),'A':A2.toarray().tolist(),'b':b2.tolist(),'solution':F2[M2].tolist()},'synthetic':syn,'photo':photo_stats,'constant':{'solution_max_error':float(np.max(abs(FM-TM))),'n':int(mm.sum())},'tests':{'dense_reference_comparisons':checks,'max_abs_difference':err,'edge_touch_random_masks':edgecases,'rejected':rejected,'legal_extreme_grayscale_cases':legal_extremes,'corner_degree':int(EA[0,0]),'corner_value':float(ee[0,0])}}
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
 def pic(self,a,width=800):
    a=Image.fromarray(np.rint(np.clip(a,0,1)*255).astype(np.uint8)) if isinstance(a,np.ndarray) else a
    im=a.convert('RGB').resize((width,round(width*a.height/a.width)),Image.Resampling.NEAREST);self.im.paste(im,((W-width)//2,self.y));self.y+=im.height+24
 def two(self,a,b,la,lb):
    for i,(x,l) in enumerate([(a,la),(b,lb)]):
      left=45+445*i;self.text(l,left,self.y,34);im=Image.fromarray(np.rint(np.clip(x,0,1)*255).astype(np.uint8)).convert('RGB');im=im.resize((420,round(420*im.height/im.width)),Image.Resampling.NEAREST);self.im.paste(im,(left,self.y+60))
    self.y+=60+max(round(420*a.shape[0]/a.shape[1]),round(420*b.shape[0]/b.shape[1]))+28
 def chart(self,series,ylim=(0,1),ticks=[0,40,80,120,160,200,239],yticks=[0,.25,.5,.75,1],unit='灰度数值'):
    self.text(unit,44,self.y,34);top=self.y+62;bot=top+400;left=145;right=900;lo,hi=ylim;n=len(series[0][0])
    P=lambda x,y:(int(left+(right-left)*x/(n-1)),int(bot-(bot-top)*(y-lo)/(hi-lo)))
    for a in yticks:
      _,b0=P(0,a);self.line([(left,b0),(right,b0)],PALE,2);self.text(f'{a:g}',30,b0-15,34,GRAY)
    for a in ticks:
      b0,_=P(a,lo);self.text(str(a),b0-15,bot+14,34,GRAY)
    self.line([(left,top),(left,bot),(right,bot)],INK,3)
    for yy,c,l in series:self.line([P(i,v) for i,v in enumerate(yy)],c,5)
    self.y=bot+70;self.text('横坐标 x / 像素',620,self.y,34);self.y+=56
    for yy,c,l in series:self.line([(44,self.y+17),(110,self.y+17)],c,6);self.text(l,130,self.y,34);self.y+=54
 def save(self,n,role):
    hh=int(self.y+32);assert max(b[3] for b in self.box)<hh
    for b in self.box:assert max(hi-lo for lo,hi in self.im.crop(b).getextrema())>15,(role,b)
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'公有领域照片衍生/原创计算图' if n in [14,15,16,17] else '原创数值图','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
s=Sheet('同一个亮斑，两种贴法','人工灰度图；背景明暗不同');s.two(hard,po,'直接复制像素','泊松：保留梯度');s.note('左边可见椭圆边界，右边只保留亮斑。');s.save(1,'实际同一源与目标的直接粘贴/泊松视觉差异')
s=Sheet('源图、目标图与编辑区域','源亮斑；目标背景为线性坡度');s.two(S,T,'源灰度图','目标灰度图');s.pic(M.astype(float),width=550);s.note('白色椭圆为可修改未知像素。');s.save(2,'人工原始输入、固定目标及遮罩')
s=Sheet('先用五个格子手算','源值与目标两端固定；中间未知');s.table(['位置','0','1','2','3','4'],[['源','50','60','70','60','50'],['目标','10','?','?','?','20']],[180,135,135,135,135,135]);s.note('数值为灰度单位，不是现实亮度。');s.save(3,'贯穿五点一维源和边界')
s=Sheet('梯度是相邻差，不是像素值','向右的差 = 后一个值−前一个值');s.table(['边','源梯度'],[[f'{i}→{i+1}',f'{v:+g}'] for i,v in enumerate(g1)],[420,430]);s.note('四个源梯度相加为0。');s.save(4,'实际源前向差分与总和')
s=Sheet('目标两端差10，源梯度总和0','每条梯度都加2.5，才能满足边界');s.table(['边','源差','新差'],[[f'{i}→{i+1}',f'{v:+g}',f'{v+correction:+g}'] for i,v in enumerate(g1)],[250,300,300]);s.note('改动尽量均匀，平方误差和最小。');s.save(5,'边界约束引起的实际梯度校正')
s=Sheet('把新梯度逐步加回去','从固定端点10开始，走到20');s.table(['位置','新值','来源'],[[str(i),f'{v:g}','固定' if i in [0,4] else f'{f1[i-1]:g} + ({g1[i-1]+correction:g})'] for i,v in enumerate(f1)],[160,250,430]);s.note(f'实际梯度平方误差和={np.sum((np.diff(f1)-g1)**2):g}。');s.save(6,'一维最小二乘解及恢复过程')
s=Sheet('二维：一个像素有四个邻居','p为选区内；q1、q3在选区外');t=s.y;cx=480;cy=t+220;pos=[(cx,cy),(cx,cy-150),(cx+150,cy),(cx,cy+150),(cx-150,cy)]
for x,y in pos[1:]:s.line([(cx,cy),(x,y)],GRAY,5)
for j,(x,y) in enumerate(pos):
 s.d.rounded_rectangle((x-46,y-46,x+46,y+46),radius=8,fill='#d3e7eb' if j in [0,2,4] else '#ecd8cd',outline=INK,width=3);s.text('p' if j==0 else f'q{j}',x-20,y-18,38)
s.y=t+440;s.note('蓝：未知；橙：目标固定值。');s.save(7,'四邻居梯度及已知边界分类')
s=Sheet('两个相邻未知量的实际方程','灰度3×4，居中两个点未知');s.table(['像素','负拉普拉斯源值','边界和'],[['p',f'{b2[0]-15:g}','15'],['q',f'{b2[1]-15:g}','15']],[220,340,290]);s.note('源中 p=30，q=40；六个外邻均10。');s.note('目标六个外邻均5。');s.note(f'4p−q={b2[0]:g}；4q−p={b2[1]:g}。');s.note(f'实际解 p={F2[M2][0]:.3f}，q={F2[M2][1]:.3f}。');s.save(8,'二维两未知数的真实线性方程')
s=Sheet('稀疏矩阵来自局部连接','只示范两未知量；大图仍每行至多5项');s.table(['行','p列','q列','右端'],[['p','4','−1',f'{b2[0]:g}'],['q','−1','4',f'{b2[1]:g}']],[180,220,220,220]);s.note('邻居未知放左边，外部已知放右边。');s.save(9,'真实2×2 Laplacian矩阵和右端')
s=Sheet('遮罩内未知，外面全部固定','实际椭圆选区与1像素外侧边界');bb=(~M)&(distance_transform_edt(~M)==1)
im=np.zeros_like(T)+.35;im[M]=.75;im[bb]=1.;s.pic(im);s.note(f'未知数 {info["n"]:,}；非零矩阵项 {info["nnz"]:,}。');s.save(10,'实际椭圆遮罩及稀疏方程规模')
s=Sheet('羽化不等于梯度重建','人工例：24像素羽化宽度');s.two(feather,po,'羽化粘贴','泊松解');s.note('羽化带仍有源/目标基础灰度差。');s.save(11,'真实羽化与泊松的视觉对比')
s=Sheet('横穿亮斑的一条扫描线','取 y=80，所有曲线来自实际输出');s.chart([(T[80],GRAY,'目标背景'),(hard[80],ORANGE,'硬贴'),(feather[80],BLUE,'羽化'),(po[80],GREEN,'泊松')]);s.note('硬贴、羽化在中心完全重合。');s.save(12,'真实中心行的灰度剖面')
s=Sheet('实际误差与方程残差','合成模型真值=目标背景+亮斑');s.table(['方法','梯度误差和','对真值MSE'],[[n,f'{syn[k]["energy"]:.5f}',(f'{syn[k]["mse_truth"]:.2e}' if k=='poisson' else f'{syn[k]["mse_truth"]:.6f}')] for n,k in [('硬贴','hard'),('羽化','feather'),('泊松','poisson')]], [210,320,320]);s.note(f'线性方程最大绝对残差 {info["residual"]:.2e}。');s.save(13,'实际平方梯度目标与真值/残差核验')
s=Sheet('真实照片作为受编辑背景','美国海岸警卫队1961年灯塔照');s.pic(PT);s.note('原件灰度解码并缩小至240×185。');s.save(14,'真实PD照片作为目标图')
s=Sheet('把人工亮斑贴进真实照片','灰度纹理强，源只含平滑亮斑');s.two(PS,phard,'人工源图','直接复制');s.note('亮斑是人工数值，不是实际拍摄现象。');s.save(15,'真实目标的直接复制与人工源')
s=Sheet('源梯度与混合梯度的不同','实际同一个目标、同一个遮罩');s.two(pp,pm,'普通源梯度','混合梯度');s.note('混合：每条边选择变化更强的一侧。');s.save(16,'真实照片上的普通与混合梯度对照')
s=Sheet('放大查看保留了哪些纹理','同一屋檐局部裁图');sl=np.s_[75:145,100:175];s.two(pp[sl],pm[sl],'普通源梯度','混合梯度');s.note('普通模式可能抹弱原目标局部纹理。');s.save(17,'真实细节裁切对比，不能保证语义遮挡')
s=Sheet('绝对灰度不一定会保留','源整块0.9，目标边缘固定0.2');s.two(np.where(mm,SM,TM),FM,'直接复制','泊松求解');s.note('源梯度全0；解回到目标0.2。');s.save(18,'真实常量源绝对亮度不能保留反例')
s=Sheet('边缘、孤立点与空遮罩','只考虑图内邻边；全图未知时拒绝');s.table(['情形','实际结果'],[['角落孤立点',f'度数{int(EA[0,0])}，灰度{ee[0,0]:g}'],['空遮罩','原目标原样返回'],['全图遮罩','无固定边界，拒绝'],['随机参考',f'{checks}次全部通过']],[330,510]);s.note(f'稠密参考最大差 {err:.2e}。');s.save(19,'实际角落/空/全遮罩与随机稠密oracle')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False,indent=2))

