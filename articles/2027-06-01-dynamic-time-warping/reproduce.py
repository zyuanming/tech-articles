"""Dynamic time warping: squared local cost, monotone three-step path, explicit band."""
from pathlib import Path
from functools import lru_cache
from itertools import product
import os,math,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('DTW_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PALE='#dce8eb';W=960;meta=[]
def validated(x,y,w):
    if w is not None and (isinstance(w,(bool,np.bool_)) or not isinstance(w,(int,np.integer)) or w<0):
      raise ValueError('band must be None or nonnegative integer')
    out=[]
    for v in (x,y):
      a=np.asarray(v)
      if a.ndim!=1 or not a.size or not (np.issubdtype(a.dtype,np.integer) or np.issubdtype(a.dtype,np.floating)):
        raise ValueError('nonempty one-dimensional real numeric sequence required')
      a=a.astype(float)
      if not np.all(np.isfinite(a)):raise ValueError('finite samples required')
      out.append(a)
    return *out,(None if w is None else int(w))
def dtw(x,y,w=None):
    x,y,w=validated(x,y,w);n=len(x);m=len(y)
    D=np.full((n+1,m+1),np.inf);D[0,0]=0;P=np.full((n,m),-1,int);C=(x[:,None]-y[None,:])**2;vis=0
    for i in range(n):
      for j in range(max(0,i-w) if w is not None else 0,min(m,i+w+1) if w is not None else m):
        # tie: diagonal, advance x, advance y
        a=[D[i,j],D[i,j+1],D[i+1,j]];k=int(np.argmin(a));vis+=1
        if np.isfinite(a[k]):D[i+1,j+1]=C[i,j]+a[k];P[i,j]=k
    path=[]
    if np.isfinite(D[n,m]):
      i=n-1;j=m-1
      while True:
        path.append((int(i),int(j)))
        if (i,j)==(0,0):break
        k=P[i,j];assert k>=0;i-=k!=2;j-=k!=1
      path.reverse()
      assert abs(sum(C[i,j] for i,j in path)-D[n,m])<1e-8
    return float(D[n,m]),path,C,D[1:,1:],vis
def rolling(x,y,w=None):
    # dictionary of only active band positions, padded index j+1
    x,y,w=validated(x,y,w)
    prev={0:0.};vis=0
    for i,a in enumerate(x):
      now={}
      for j in range(max(0,i-w) if w is not None else 0,min(len(y),i+w+1) if w is not None else len(y)):
        now[j+1]=(a-y[j])**2+min(prev.get(j,math.inf),prev.get(j+1,math.inf),now.get(j,math.inf));vis+=1
      prev=now
    return float(prev.get(len(y),math.inf)),vis
def brute(x,y,w=None):
    # explicit paths, no DP memoization or shared recurrence table
    best=math.inf;paths=0
    def recurse(i,j,s):
      nonlocal best,paths
      if w is not None and abs(i-j)>w:return
      s+=(x[i]-y[j])**2
      if (i,j)==(len(x)-1,len(y)-1):best=min(best,s);paths+=1;return
      for a,b in [(i+1,j),(i,j+1),(i+1,j+1)]:
        if a<len(x) and b<len(y):recurse(a,b,s)
    recurse(0,0,0);return best,paths
x=np.array([0,2,0]);y=np.array([0,1,2,2,0]);cost,path,C,D,vis=dtw(x,y)
overx=np.array([0,0,0,0,1,0]);overy=np.array([0,1,0,0,0,0]);oc,op,_,od,ov=dtw(overx,overy);bc,bp,_,bd,bv=dtw(overx,overy,1)
# synthetic motion displacement signal (no audio) with two unequal pulses
t=np.linspace(0,1,80)
def motion(t,k):
    if k==0:return 1.0*np.exp(-.5*((t-.32)/.09)**2)+.48*np.exp(-.5*((t-.68)/.10)**2)
    return .48*np.exp(-.5*((t-.32)/.09)**2)+1.0*np.exp(-.5*((t-.68)/.10)**2)
refs=[motion(t,k) for k in [0,1]]
rng=np.random.default_rng(20270102)
z=motion(t**1.6,0)+rng.normal(0,.03,len(t));example=dtw(refs[0],z);direct=float(np.sum((refs[0]-z)**2))
scores={}
for w in [0,4,8,12,16,24,None]:
    rr=dtw(refs[0],z,w);scores[str(w)]={'cost':rr[0],'cells':rr[4],'path_length':len(rr[1])}
classification={m:0 for m in ['direct','dtw','band12','band24']};conf={m:[[0,0],[0,0]] for m in classification};gammas=[]
for k in [0,1]:
 for _ in range(40):
    g=float(rng.uniform(.6,1.8));a=float(rng.uniform(.9,1.1));q=a*motion(t**g,k)+rng.normal(0,.03,len(t));gammas.append(g)
    d0=[float(np.sum((b-q)**2)) for b in refs];d1=[rolling(b,q)[0] for b in refs];d2=[rolling(b,q,12)[0] for b in refs];d3=[rolling(b,q,24)[0] for b in refs]
    for name,ds in zip(classification,[d0,d1,d2,d3]):
      pred=int(np.argmin(ds));classification[name]+=pred==k;conf[name][k][pred]+=1
scaled=2*refs[0]+.5
def znorm(a):return (a-np.mean(a))/np.std(a)
scale_raw=dtw(refs[0],scaled)[0];scale_norm=dtw(znorm(refs[0]),znorm(scaled))[0]
tri=[np.array([0]),np.array([1]),np.array([1,1,1])]
tri_cost=[dtw(tri[i],tri[j])[0] for i,j in [(0,1),(1,2),(0,2)]]
arr=[p for n in range(1,5) for p in product([0,1],repeat=n)]
ex=ep=0
for a in arr:
 for b in arr:
  for w in [None,0,1,2,3]:
    v,count=brute(a,b,w);z0=dtw(a,b,w)[0];z1=rolling(a,b,w)[0];assert v==z0==z1;(ex,ep)=(ex+1,ep+count)
rr=np.random.default_rng(71);rc=0
for _ in range(160):
    a=rr.integers(-5,6,rr.integers(1,18));b=rr.integers(-5,6,rr.integers(1,18))
    for w in [None,0,2,8]:
      d=dtw(a,b,w);q=rolling(a,b,w);assert d[0]==q[0] and d[4]==q[1];rc+=1
invalid=[([],[],None),([], [0],None),([0],[],None),([0],[1],-1),([0],[1],1.5),([0],[1],True),([float('nan')],[0],None),([0],[float('inf')],None),([1+2j],[0],None),([[0],[1]],[0],None),(['1'],[0],None),([0],[1],'1')]
rejected=0;unreachable=0;integer_band_regressions=0
for fn in (dtw,rolling):
    for a,b,w in invalid:
      try:fn(a,b,w)
      except ValueError:rejected+=1
      else:raise AssertionError((fn.__name__,a,b,w))
    z0=fn([0],[0,1],0)
    assert math.isinf(z0[0])
    if fn is dtw:assert z0[1]==[]
    unreachable+=1
    for w in [np.int32(1),np.int64(1),np.uint32(1),np.uint64(1),np.uint64(2**64-1),np.int64(2**63-1),2**100]:
      assert fn([1,2],[1,1,2],w)[0]==0
      assert fn([1,2],[1,1,2],w)[0]==fn([1,2],[1,1,2],int(w))[0]
      integer_band_regressions+=1
r={'toy':{'x':x.tolist(),'y':y.tolist(),'local':C.tolist(),'accumulated':D.tolist(),'cost':cost,'path':path,'visited_cells':vis},'overstretch':{'x':overx.tolist(),'y':overy.tolist(),'cost':oc,'path':op,'band1_cost':bc,'band1_path':bp},'example':{'length':80,'dt':.02,'gamma':1.6,'sigma':.03,'seed':20270102,'pointwise_cost':direct,'dtw_cost':example[0],'path_length':len(example[1]),'path':example[1],'scores_by_width':scores},'classification':{'counts':classification,'confusion':conf,'total':80,'gamma_range':[.6,1.8],'amplitude_range':[.9,1.1]},'amplitude':{'raw':scale_raw,'normalized':scale_norm},'triangle':tri_cost,'tests':{'exhaustive_cases':ex,'enumerated_paths':ep,'random_dp_rolling':rc,'invalid_input_rejections':rejected,'legal_unreachable_cases':unreachable,'integer_band_regressions':integer_band_regressions}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,default=lambda o:o.item())+'\n')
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
 def chart(self,series,xmax=79,ylim=(-.15,1.25),ticks=[0,20,40,60,79],yticks=[0,.5,1],unit='位移 / cm'):
    self.text(unit,44,self.y,34);top=self.y+62;bot=top+400;left=145;right=900;lo,hi=ylim
    P=lambda x,y:(int(left+(right-left)*x/xmax),int(bot-(bot-top)*(y-lo)/(hi-lo)))
    for a in yticks:
      _,b=P(0,a);self.line([(left,b),(right,b)],PALE,2);self.text(f'{a:g}',40,b-15,34,GRAY)
    for a in ticks:
      b,_=P(a,lo);self.text(str(a),b-15,bot+14,34,GRAY)
    self.line([(left,top),(left,bot),(right,bot)],INK,3)
    for yy,c,l in series:self.line([P(i,v) for i,v in enumerate(yy)],c,5)
    self.y=bot+70;self.text('采样索引',680,self.y,34);self.y+=56
    for yy,c,l in series:self.line([(44,self.y+17),(110,self.y+17)],c,6);self.text(l,130,self.y,34);self.y+=54
 def grid(self,A,path=None,band=None,numeric=True):
    n,m=A.shape;cell=min(110,700//max(n,m));left=(W-m*cell)//2;top=self.y+75
    if numeric:
      for j in range(m):self.text(str(j),left+j*cell+cell//2-10,top-50,34,BLUE)
      for i in range(n):self.text(str(i),left-65,top+i*cell+cell//2-19,34,BLUE)
    elif n>20:
      for j in [0,20,40,60,m-1]:self.text(str(j),left+j*cell-9,top-50,34,BLUE)
      for i in [0,20,40,60,n-1]:self.text(str(i),left-62,top+i*cell-9,34,BLUE)
    else:
      for j in range(m):self.text(str(j),left+j*cell+cell//2-10,top-50,34,BLUE)
      for i in range(n):self.text(str(i),left-65,top+i*cell+cell//2-19,34,BLUE)
    pv=set(path or []);finite=A[np.isfinite(A)];vmax=max(float(finite.max()),1.) if len(finite) else 1.
    for i in range(n):
      for j in range(m):
        l=left+j*cell;t0=top+i*cell;v=A[i,j]
        if band is not None and abs(i-j)>band:color='#c4c9c9'
        elif (i,j) in pv and numeric:color='#c2e4d6'
        else:
          f=min(1.,float(v)/vmax) if np.isfinite(v) else 1.;color=(int(245-65*f),int(245-55*f),int(240-30*f))
        self.d.rectangle((l,t0,l+cell-1,t0+cell-1),fill=color,outline=GRAY if numeric or n<20 else None,width=1)
        if numeric:
          st=f'{v:g}' if np.isfinite(v) else '∞';self.text(st,l+cell//2-ImageFont.truetype(FONT,36).getlength(st)/2,t0+cell//2-20,36,INK)
    if path and not numeric:
      points=[(left+j*cell+cell/2,top+i*cell+cell/2) for i,j in path];self.line(points,GREEN,6)
    self.y=top+n*cell+35
 def save(self,n,role):
    hh=int(self.y+32);assert max(b[3] for b in self.box)<hh
    for b in self.box:assert max(hi-lo for lo,hi in self.im.crop(b).getextrema())>15,(role,b)
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'原创数值运动及计算图','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
s=Sheet('同一动作，快慢不同','人工位移序列；80点，非设备实测');s.chart([(refs[0],GREEN,'参考动作 A'),(z,ORANGE,'时间变化后的同类动作')]);s.save(1,'实际同形运动时间局部伸缩及噪声')
s=Sheet('两种匹配方式','固定同一索引与允许时间轴局部伸缩');s.table(['方式','一组对应关系'],[['逐点','(20,20)、(21,21)…'],['DTW','、'.join(str(p).replace(' ','') for p in example[1] if 20<=p[0]<=21) ]],[210,640]);s.note('DTW这行取自图1实际最优路径。');s.save(2,'固定索引和重复对应的概念区别')
s=Sheet('手算：两个短位移序列','A有3项，B有5项；索引从0开始');s.table(['索引','0','1','2','3','4'],[['A / cm','0','2','0','—','—'],['B / cm','0','1','2','2','0']],[180,135,135,135,135,135]);s.save(3,'贯穿3×5人工样本')
s=Sheet('局部代价：每个数与每个数','行 i 对应A；列 j 对应B；单位 cm²');s.grid(C);s.note('例如 C(1,1)=(2−1)²=1。');s.save(4,'真实局部平方差矩阵')
s=Sheet('每格只有三种合法前驱','到达(i,j)前可从三相邻格中选');top=s.y;left=250;side=160
for i in range(2):
 for j in range(2):
    xx=left+j*side;yy=top+i*side;s.d.rectangle((xx,yy,xx+side-6,yy+side-6),fill=PALE if i+j<2 else '#c2e4d6',outline=GRAY,width=3)
for st,i,j in [('i−1,j−1',0,0),('i−1,j',0,1),('i,j−1',1,0),('i,j',1,1)]:s.text(st,left+j*side+(106 if i+j==2 else 12),top+i*side+20,34)
for i,j in [(0,0),(0,1),(1,0)]:
 a=(left+j*side+80,top+i*side+100);b=(left+side+80,top+side+100);s.line([a,b],BLUE,7)
 dx=b[0]-a[0];dy=b[1]-a[1];ll=math.hypot(dx,dy);ux=dx/ll;uy=dy/ll;s.d.polygon([b,(b[0]-18*ux-9*uy,b[1]-18*uy+9*ux),(b[0]-18*ux+9*uy,b[1]-18*uy-9*ux)],fill=BLUE)
s.y=top+340;s.note('沿 i、j 正方向走，不许回头。');s.save(5,'三邻DP前驱及单调步')
s=Sheet('第一行与第一列只能单向走','起点固定(0,0)，不能从任意格开始');s.table(['格子','累计代价','原因'],[['(0,0)','0','起始'],['(0,1)','1','0+1'],['(0,2)','5','1+4'],['(1,0)','4','0+4'],['(2,0)','4','4+0']],[230,300,320]);s.save(6,'实际边缘累计DP的基例')
s=Sheet('填一格：取最便宜的前驱','计算D(1,2)；局部代价为0');s.table(['候选前驱','累计值'],[[f'({i},{j})',f'{D[i,j]:g}'] for i,j in [(0,1),(0,2),(1,1)]],[430,420]);s.note(f'最小值 + 0 = {D[1,2]:g} cm²');s.save(7,'手算具体内部DP状态')
s=Sheet('完整累计最小代价矩阵','行 i 对应A；列 j 对应B；单位 cm²');s.grid(D);s.note(f'右下角 D(2,4) = {cost:g} cm²。');s.save(8,'真实最优累计DP表')
s=Sheet('回溯一条最优路径','从右下倒着走；实际经过的格子为绿色');s.grid(D,path);s.note('绿色格是实际最优路径经过的格子。');s.save(9,'真实回溯对齐路径')
s=Sheet('路径如何对应两条序列','重复对应不会改变原有顺序');s.table(['(i,j)','A[i]','B[j]','局部代价'],[[f'({i},{j})',str(x[i]),str(y[j]),str(int(C[i,j]))] for i,j in path],[230,185,185,250]);s.note(f'总计 {len(path)} 对匹配，代价和 {cost:g} cm²。');s.save(10,'实际最优路径对应的各样本及总代价')
s=Sheet('过度伸缩会掩盖时序差异','两个短动作的峰索引相差3格');s.table(['索引','0','1','2','3','4','5'],[['A','0','0','0','0','1','0'],['B','0','1','0','0','0','0']],[160,115,115,115,115,115,115]);s.note(f'无约束最小代价 = {oc:g}。');s.note(f'限制|i−j|≤1时 = {bc:g}。');s.save(11,'实际过度伸缩构造反例')
s=Sheet('无约束允许路径大幅偏离','上述6×6反例；绿格为最优路径');s.grid(od,op);s.save(12,'真实过度伸缩的零代价路径')
s=Sheet('用带状窗口限制可达格','|i−j|≤1；外部灰格禁止进入');s.grid(bd,bp,band=1);s.note(f'约束后总代价 {bc:g}，不再无条件迁就。');s.save(13,'同一反例带宽1的实际约束路径')
s=Sheet('长度不同：窗口可能切断终点','A长3、B长5；带宽1不允许(2,4)');s.grid(np.zeros((3,5)),band=1,numeric=False);s.note('终点差2大于1，因此无合法路径。');s.note('需增大窗口或采用长度适配约束。');s.save(14,'不等长固定索引窗口不可达')
s=Sheet('同类动作的真实对齐热图','横轴B索引，纵轴A索引；深色差大');s.grid(example[2],example[1],numeric=False);s.note(f'固定逐点 {direct:.3f}，DTW {example[0]:.3f} cm²。');s.save(15,'80点实际运动局部成本热图及路径')
s=Sheet('窗口越宽，候选格越多','同一80点示例；仅计访问DP格子');s.table(['带宽','格子数','代价 / cm²'],[[('不限' if k=='None' else k),f'{v["cells"]:,}',f'{v["cost"]:.4f}'] for k,v in scores.items()],[230,290,330]);s.note('宽窗口允许更多候选路径。');s.save(16,'实际窗口访问数量及最优代价')
s=Sheet('用两个动作模板做最近邻分类','人工80条带速度和幅值变化的测试');s.table(['方法','正确/80'],[[n,f'{classification[m]}/80'] for n,m in [('逐点','direct'),('无约束DTW','dtw'),('带宽12','band12'),('带宽24','band24')]], [460,380]);s.note('固定种子与模板；不是实际传感器成绩。');s.save(17,'真实人工分类正确计数')
s=Sheet('幅值偏差不会被时间伸缩消除','同一模板改成2A+0.5');s.chart([(refs[0],GREEN,'原动作'),(scaled,ORANGE,'幅值和偏置改变')],ylim=(0,2.8),yticks=[0,1,2]);s.note(f'原始DTW代价 {scale_raw:.3f} cm²。');s.note(f'z标准化后 {scale_norm:.2e}（无量纲）。');s.save(18,'幅值变化敏感及标准化效果')
s=Sheet('DTW不是严格数学距离','三个短序列的实际平方代价');s.table(['两条序列','和 / cm²','根 / cm'],[['[0] vs [1]',f'{tri_cost[0]:g}',f'{math.sqrt(tri_cost[0]):.3f}'],['[1] vs [1,1,1]',f'{tri_cost[1]:g}',f'{math.sqrt(tri_cost[1]):.3f}'],['[0] vs [1,1,1]',f'{tri_cost[2]:g}',f'{math.sqrt(tri_cost[2]):.3f}']],[400,220,230]);s.note('第三项 > 前两项之和；三角不等式失败。');s.save(19,'实际DTW平方成本及平方根的三角不等式反例')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False,indent=2,default=lambda o:o.item()))

