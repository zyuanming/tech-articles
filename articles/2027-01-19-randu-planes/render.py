"""RANDU educational experiment; integer modular identity checked exactly."""
from pathlib import Path
import numpy as np, json,math,hashlib
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).parent;A=P/'assets';A.mkdir(exist_ok=True)
W=850;BG='#f5f2e8';INK='#25372d';G='#27755c';O='#b55e32';B='#326c98';GRID='#d2dcd4';WHITE='#fffefa';LG='#dbe9df'
def f(s=36):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2)
def t(d,p,s,z=36,col=INK,anchor=None):d.text(p,str(s),font=f(z),fill=col,anchor=anchor)
def c(h,title):
 i=Image.new('RGB',(W,h),BG);d=ImageDraw.Draw(i);t(d,(35,25),title,44,G);return i,d
def l(d,p,col=INK,w=5):d.line(p,fill=col,width=w)
def dot(d,p,col=G,r=2):d.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),fill=col)
def a(d,p,q,col=G):
 l(d,[p,q],col,5);an=math.atan2(q[1]-p[1],q[0]-p[0]);d.polygon([q,(q[0]-18*math.cos(an-.45),q[1]-18*math.sin(an-.45)),(q[0]-18*math.cos(an+.45),q[1]-18*math.sin(an+.45))],fill=col)
meta=[]
def save(i,n,role):
 i.save(A/n,optimize=True);meta.append(dict(path='assets/'+n,width=i.width,height=i.height,min_font_px=36,role=role))
M=2**31;mul=65539;N=5000;seed=1
x=seed;ints=[]
for _ in range(3*N):
 x=(mul*x)%M;ints.append(x)
arr=np.array(ints,dtype=np.int64);r=arr.reshape(N,3)/M;pcg=np.random.Generator(np.random.PCG64(1)).random((N,3))
sh=np.random.Generator(np.random.PCG64(2026)).permutation(arr).reshape(N,3)/M
q=9*arr.reshape(N,3)[:,0]-6*arr.reshape(N,3)[:,1]+arr.reshape(N,3)[:,2];assert np.all(q%M==0)
k=q//M;pk=9*pcg[:,0]-6*pcg[:,1]+pcg[:,2];sk=9*sh[:,0]-6*sh[:,1]+sh[:,2]
def scatter(d,x,y,box,xr=(0,1),yr=(0,1),col=G,radius=2):
 x0,y0,w,h=box
 for yy in (yr[0],yr[1]):
  yp=y0+h*(yr[1]-yy)/(yr[1]-yr[0]);l(d,[(x0,yp),(x0+w,yp)],GRID,2);t(d,(x0-12,yp),f'{yy:g}',36,INK,'rm')
 l(d,[(x0,y0),(x0,y0+h),(x0+w,y0+h)],INK,4)
 t(d,(x0,y0+h+19),f'{xr[0]:g}',36,INK,'mt');t(d,(x0+w,y0+h+19),f'{xr[1]:g}',36,INK,'mt')
 for p,v in zip(x,y):dot(d,(x0+w*(p-xr[0])/(xr[1]-xr[0]),y0+h*(yr[1]-v)/(yr[1]-yr[0])),col,radius)
# first actual effect
i,d=c(1150,'同样取五千个三维坐标')
for j,(name,vals,z,col) in enumerate((('RANDU',r,k,G),('PCG64',pcg,pk,B))):
 y=112+j*503;t(d,(80,y),name,42,col);t(d,(790,y+4),'9x − 6y + z',36,INK,'rt')
 scatter(d,vals[:,0],z,(110,y+62,680,350),yr=(-6,10),col=col,radius=2)
 t(d,(450,y+465),'横轴 x',36,INK,'mt')
save(i,'01-edge-projection.png','同五千点用相同法向坐标投影；实际呈15个离散层与连续对照')
# small modulus
i,d=c(585,'乘3、除16取余：四步回到1')
states=[1,3,9,11,1]
for j,s in enumerate(states):
 x=87+j*170;d.rounded_rectangle((x-60,170,x+60,290),radius=16,fill=WHITE,outline=G,width=5);t(d,(x,230),s,48,G,'mm')
 if j<4:a(d,(x+60,230),(x+110,230),G)
for j,formula in enumerate(('1×3=3','3×3=9','9×3=27','11×3=33')):
 x=87+j*170;t(d,(x+83,330),formula,36,INK,'mt')
t(d,(425,425),'27 除16余11，33 除16余1',38,O,'mt')
t(d,(425,510),'固定规则 + 固定初始值 = 固定序列',36,INK,'mt')
save(i,'02-small-cycle.png','小型乘余迭代实际四周期')
# factor
i,d=c(570,'65539 其实是 65536 + 3')
t(d,(425,125),'65539 × X',52,INK,'mt')
for y,formula,why,col in ((245,'65536 × X','左移16位',G),(345,'2 × X + X','左移1位再加原数',B)):
 t(d,(85,y),formula,42,col);t(d,(795,y+8),why,36,col,'rt')
t(d,(425,478),'相加后取除以 2^31 的余数',39,INK,'mt')
a(d,(425,198),(425,236),INK)
save(i,'03-shift-math.png','整数数学上的移位分解，不断言真实机器具体性能')
# time sample points actual
i,d=c(560,'先看24个单独的输出')
lft,tp,pw,ph=100,120,690,340
for val in (0,.5,1):
 yy=tp+ph*(1-val);l(d,[(lft,yy),(lft+pw,yy)],GRID,3);t(d,(lft-12,yy),f'{val:g}',36,INK,'rm')
for j,v in enumerate(arr[:24]/M):dot(d,(lft+pw*j/23,tp+ph*(1-v)),G,6)
for j in (0,12,23):t(d,(lft+pw*j/23,tp+ph+20),j+1,36,INK,'mt')
t(d,(425,520),'横轴：输出次序（不含种子）',36,INK,'mt')
save(i,'04-sequence.png','首24个实际归一化输出点的时间顺序')
# hist counts
rh,_=np.histogram(arr/M,np.linspace(0,1,21));phist,_=np.histogram(pcg.ravel(),np.linspace(0,1,21));maxh=900
assert max(rh.max(),phist.max())<=maxh
i,d=c(650,'一维20箱计数看不出那15层')
lft,tp,pw,ph=110,160,680,335
for val in (0,450,900):
 y=tp+ph*(1-val/maxh);l(d,[(lft,y),(lft+pw,y)],GRID,2);t(d,(lft-10,y),val,36,INK,'rm')
for h,col in ((rh,G),(phist,B)):
 l(d,[(lft+pw*(j+.5)/20,tp+ph*(1-int(v)/maxh)) for j,v in enumerate(h)],col,5)
for p,txt in ((lft,'0'),(lft+pw,'1')):t(d,(p,tp+ph+22),txt,36,INK,'mt')
for j,(name,col) in enumerate((('RANDU',G),('PCG64',B))):
 x=140+340*j;l(d,[(x,588),(x+55,588)],col,6);t(d,(x+65,563),name,36,col)
t(d,(110,100),'箱计数折线（共20箱）',36,INK)
save(i,'05-histogram.png','两组各15000个单值20箱计数相近')
# two dimensional
i,d=c(630,'只取前两个坐标，也像散点')
for j,(name,vals,col) in enumerate((('RANDU',r,G),('PCG64',pcg,B))):
 x=90+390*j;t(d,(x,105),name,38,col);scatter(d,vals[:,0],vals[:,1],(x,165,305,305),col=col,radius=2)
 t(d,(x+152,550),'横轴 x',36,INK,'mt')
t(d,(425,590),'纵轴 y；同样5000对',36,INK,'mt')
save(i,'06-pairs.png','同一三元组样本取前两维的散点对照')
# grouping three
i,d=c(515,'把连续输出分成三个一组')
for j in range(3):
 y=115+j*116
 d.rounded_rectangle((45,y,805,y+95),radius=12,fill=WHITE,outline=GRID,width=3)
 t(d,(65,y+26),f'第{j+1}点',36,G)
 for z,axis in enumerate('xyz'):
  x=265+180*z;t(d,(x,y+26),f'{axis}={r[j,z]:.3f}',36,INK,'mt')
t(d,(425,480),'数值仅显示3位小数，计算用完整值',36,INK,'ms')
save(i,'07-group-triples.png','连续非重叠三元组实际归一化值映射xyz')
# 3D oblique projection actual
i,d=c(745,'三维立方体，换个方向看')
def proj(v):
 x,y,z=v;return (425+255*x-255*y,620-95*x-95*y-320*z)
corners=[(x,y,z) for x in (0,1) for y in (0,1) for z in (0,1)]
for v in corners:
 for j in range(3):
  if v[j]==0:
   w=list(v);w[j]=1;l(d,[proj(v),proj(w)],GRID,3)
for v in r[:1500]:dot(d,proj(v),G,2)
for ax,v in [('x',(1,0,0)),('y',(0,1,0)),('z',(0,0,1))]:
 a(d,proj((0,0,0)),proj(v),INK);p=proj(v);tx=p[0]+(-20 if ax=='y' else 23);ty=p[1]-40;d.rounded_rectangle((tx-20,ty-6,tx+20,ty+46),radius=6,fill=BG);t(d,(tx,ty),ax,40,INK,'mt')
t(d,(425,695),'前1500点斜视投影 · 每轴0到1',36,INK,'mt')
save(i,'08-oblique.png','实际三维点云常规斜视投影未必能看出明显缝')
# algebra relation
i,d=c(600,'乘数让两个相邻更新互相牵连')
t(d,(425,114),'a = 2^16 + 3',46,G,'mt')
t(d,(425,207),'(a − 3)^2 = 2^32',46,INK,'mt')
a(d,(425,275),(425,325),O)
t(d,(425,344),'a^2 − 6a + 9 = 2^32',44,INK,'mt')
t(d,(425,432),'2^32 = 2 × 2^31',44,O,'mt')
t(d,(425,528),'所以除以 2^31 后，左边的余数为0',36,G,'mt')
save(i,'09-algebra.png','乘数平方展开得到可被模数整除的确切恒等式')
# exact sample choose first nonzero k
j=int(np.flatnonzero(k)[0]);xx,yy,zz=arr.reshape(N,3)[j];kk=int(k[j])
i,d=c(650,'取一个实际三元组核算，不靠画图')
for num,(lab,v) in enumerate((('X',xx),('Y',yy),('Z',zz))):
 y=130+105*num;t(d,(75,y),lab,42,G);t(d,(790,y),f'{int(v):,}',42,INK,'rt');l(d,[(60,y+78),(800,y+78)],GRID,3)
t(d,(425,455),'9X − 6Y + Z',46,INK,'mt')
t(d,(425,528),f'= {kk} × 2^31',45,O,'mt')
save(i,'10-exact-triple.png','从实际输出找一组三元组代入验证整倍数')
# bounds
i,d=c(520,'可能的整数恰好只有15个')
x0,y0,pw=70,240,710
l(d,[(x0,y0),(x0+pw,y0)],INK,5)
for n in range(-6,11):
 x=x0+pw*(n+6)/16
 if n in (-6,10):d.ellipse((x-10,y0-10,x+10,y0+10),outline=O,width=5,fill=BG)
 else:dot(d,(x,y0),G,8)
 if n in (-6,-5,0,5,9,10):t(d,(x,y0+30 if n not in (-5,9) else y0-75),n,36,O if n in (-6,10) else INK,'mt')
t(d,(425,366),'−6 < 9x − 6y + z < 10',44,G,'mt')
t(d,(425,440),'每个整数对应一个平面',36,INK,'mt')
save(i,'11-bounds.png','严格开区间中的15个整数层级')
# counts
i,d=c(620,'5000个点落到了哪些层？')
counts=np.bincount(k+5,minlength=15);maxc=int(counts.max());lft,tp,pw,ph=95,145,705,320
for val in (0,maxc):
 y=tp+ph*(1-val/maxc);l(d,[(lft,y),(lft+pw,y)],GRID,3);t(d,(lft-8,y),val,36,INK,'rm')
for j,num in enumerate(counts):
 x=lft+pw*(j+.12)/15;right=lft+pw*(j+.88)/15
 d.rectangle((x,tp+ph*(1-num/maxc),right,tp+ph),fill=G)
 t(d,((x+right)/2,tp+ph+20),j-5,36,INK,'mt')
t(d,(425,550),'整数平面编号 k（每层的点数）',36,INK,'mt')
save(i,'12-plane-counts.png','15个整数层上实际计数')
# low bits
i,d=c(480,'有些低位甚至每两次就重复')
for j,n in enumerate(arr[:20]%4):
 x=75+(j%10)*75;y=130+(j//10)*135;d.rectangle((x-30,y,x+30,y+72),fill=G if n==1 else O)
 t(d,(x,y+36),n,40,WHITE,'mm')
t(d,(425,418),'前20个输出除4的余数',38,INK,'mt')
save(i,'13-low-bits.png','RANDU低两位实际仅交替3和1')
# bias indicator
frac=lambda z:np.abs(z-np.rint(z))<.01
rates=[float(np.mean(frac(k))),float(np.mean(frac(pk))),float(np.mean(frac(sk)))]
i,d=c(580,'找靠近整数的点，结果完全不同')
for j,(lab,val,col) in enumerate((('RANDU',rates[0],G),('PCG64',rates[1],B),('独立均匀的理论值',.02,O))):
 y=120+j*145;t(d,(45,y),lab,36,col);d.rectangle((45,y+55,45+val*565,y+103),fill=col)
 t(d,(805,y+80),f'{val*100:.2f}%',40,col,'rm')
save(i,'14-indicator.png','数值函数近整数条件的实际样本均值与独立理论值')
# shuffle demonstration
i,d=c(600,'只打乱顺序，单值直方图原样')
scatter(d,sh[:,0],sk,(110,125,680,355),yr=(-6,10),col=O,radius=2)
t(d,(450,530),'横轴 x；纵轴 9x − 6y + z',36,INK,'mt')
save(i,'15-shuffled.png','同一组输出仅重排的三元组对照，不作为修复建议')
for p in sorted((P/'originals/photos').glob('*.jpg')):
 im=Image.open(p);im.verify();meta.append(dict(path=p.relative_to(P).as_posix(),width=im.width,height=im.height,min_font_px=None,role='开放许可IBM System/360历史设备实物照片原件，非本次实测',sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
assert np.array_equal(np.histogram(sh.ravel(),np.linspace(0,1,21))[0],rh)
res=dict(seed=seed,N=N,modulus=M,multiplier=mul,identity=(mul-3)**2,exact_triple=[int(xx),int(yy),int(zz)],exact_triple_index=j,plane_k=kk,plane_counts={str(i-5):int(v) for i,v in enumerate(counts)},hist_randu=rh.tolist(),hist_pcg64=phist.tolist(),indicator_rates=rates,first24=arr[:24].tolist(),numpy=np.__version__,pcg64_seed=1,shuffle_seed=2026)
# exact triple index variable reused earlier; explicitly recover before saving
res['exact_triple_index']=int(np.flatnonzero(k)[0])
(P/'experiment.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');print(res)
