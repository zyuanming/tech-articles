"""MinHash with actual shared random permutations of a finite teaching universe."""
from pathlib import Path
import os,math,json,itertools
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('MINHASH_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
def integer(v,lo,hi,name):
    if isinstance(v,(bool,np.bool_)) or not isinstance(v,(int,np.integer)):raise ValueError(name)
    v=int(v)
    if not lo<=v<=hi:raise ValueError(name)
    return v
def ids(xs,u):
    u=integer(u,1,100000,'universe size')
    if isinstance(xs,(str,bytes,bytearray,dict)):raise ValueError('iterable of integer IDs, not text or mapping')
    try:return set(integer(v,0,u-1,'element ID') for v in xs)
    except TypeError as e:raise ValueError('iterable of IDs') from e
def vector_values(v,hi):
    if isinstance(v,np.ndarray):
        if v.ndim!=1 or v.dtype.kind not in 'iu':raise ValueError('integer vector')
        if np.any(v<0) or np.any(v>hi):raise ValueError('rank range')
        return v.astype(np.int64,copy=False)
    if not isinstance(v,(list,tuple,range)):raise ValueError('integer sequence')
    return np.array([integer(x,0,hi,'rank') for x in v],dtype=np.int64)
def ranks(p,u):
    if isinstance(p,np.ndarray):
        p=np.asarray(p)
    elif isinstance(p,(list,tuple)):
        p=np.asarray([vector_values(row,u-1) for row in p],dtype=np.int64)
    else:raise ValueError('rank matrix')
    if p.ndim!=2 or p.shape[1]!=u or not p.shape[0] or p.dtype.kind not in 'iu':raise ValueError('nonempty KxU integer rank matrix')
    if np.any(p<0) or np.any(p>=u):raise ValueError('rank outside universe')
    p=p.astype(np.int64)
    if not np.all(np.sort(p,axis=1)==np.arange(u)):raise ValueError('not permutation ranks')
    return p
def signature(xs,p,u):
    xs=ids(xs,u);p=ranks(p,int(u))
    return p[:,sorted(xs)].min(axis=1) if xs else np.full(len(p),int(u),dtype=np.int64)
def estimate(a,b):
    a=vector_values(a,100000);b=vector_values(b,100000)
    if a.ndim!=1 or b.shape!=a.shape or not len(a) or a.dtype.kind not in 'iu' or b.dtype.kind not in 'iu':raise ValueError('matching nonempty integer signatures')
    if np.any(a<0) or np.any(b<0) or np.any(a>100000) or np.any(b>100000):raise ValueError('rank outside teaching universe range')
    # The caller must ensure shared permutation family and universe.
    return float(np.mean(a==b))
def exact(a,b):
    return len(a&b)/len(a|b) if a|b else 1.
def band_match(a,b,r):
    a=vector_values(a,100000);b=vector_values(b,100000)
    if a.ndim!=1 or a.shape!=b.shape or not len(a) or a.dtype.kind not in 'iu' or b.dtype.kind not in 'iu':raise ValueError('matching nonempty integer signatures')
    if np.any(a<0) or np.any(b<0) or np.any(a>100000) or np.any(b>100000):raise ValueError('rank outside teaching universe range')
    r=integer(r,1,len(a),'rows per band')
    if len(a)%r:raise ValueError('complete bands required')
    return bool(np.any(np.all((a==b).reshape(-1,r),axis=1)))
A={0,1,2,3};B={2,3,4};names='abcde'
orders=['cabde','eacdb','dabce','baced','cdeab','decab','edcba','dceab']
handrank=np.array([[order.index(x) for x in names] for order in orders])
ha=signature(A,handrank,5);hb=signature(B,handrank,5)
# Exact enumeration of all ranks on four elements and all 16 subsets.
allp=np.array(list(itertools.permutations(range(4))));subsets=[{i for i in range(4) if m&(1<<i)} for m in range(16)];sigs=[signature(a,allp,4) for a in subsets]
ncheck=0
for i,a in enumerate(subsets):
 for j,b in enumerate(subsets):
    eq=sum(int(x==y) for x,y in zip(sigs[i],sigs[j]))
    assert abs(eq/len(allp)-exact(a,b))<1e-15
    assert np.array_equal(np.minimum(sigs[i],sigs[j]),signature(a|b,allp,4));ncheck+=1
# Small exact oracle: scalar walk through rank-order list and select first member.
rng=np.random.default_rng(20270102);randomchecks=0
for _ in range(180):
    u=int(rng.integers(1,41));k=int(rng.integers(1,21));p=np.array([rng.permutation(u) for _ in range(k)]);a=set(np.flatnonzero(rng.random(u)<.4).tolist())
    s=signature(list(a)+list(a),p,u);ref=[]
    for row in p:
        seq=sorted(range(u),key=lambda j:row[j]);ref.append(next((i for i,x in enumerate(seq) if x in a),u))
    assert s.tolist()==ref;randomchecks+=k
# Actual draws of uniform permutations (PRNG); each trial uses a fresh shared family.
s0=1/3;u=75;X=np.arange(50);Y=np.arange(25,75);ks=[16,64,256]
curves={k:[] for k in ks}
for _ in range(500):
    p=rng.permuted(np.broadcast_to(np.arange(u),(256,u)),axis=1)
    hits=p[:,X].min(axis=1)==p[:,Y].min(axis=1)
    for k in ks:curves[k].append(float(np.mean(hits[:k])))
stats={str(k):{'avg':float(np.mean(v)),'rmse':float(np.sqrt(np.mean((np.array(v)-s0)**2))),'se_theory':math.sqrt(s0*(1-s0)/k),'values':v} for k,v in curves.items()}
# finite affine bijections over mod5: exact min counts for subset 0,1,2
aff=np.array([[(a*x+b)%5 for x in range(5)] for a in range(1,5) for b in range(5)])
affmins=np.argmin(aff[:,:3],axis=1);affcounts=np.bincount(affmins,minlength=3).tolist()
full=np.array(list(itertools.permutations(range(5))));fullcounts=np.bincount(np.argmin(full[:,:3],axis=1),minlength=3).tolist()
# Band candidate frequencies from fresh permutation families per pair, 200 repetitions.
ls=[]
for q in [10,25,35,40,45]:
    s=q/(100-q);a=np.arange(50);b=np.arange(50-q,100-q);counts={4:0,8:0};trials=200
    for _ in range(trials):
        p=rng.permuted(np.broadcast_to(np.arange(100),(64,100)),axis=1);x=p[:,a].min(axis=1);y=p[:,b].min(axis=1)
        for r in counts:counts[r]+=band_match(x,y,r)
    ls.append({'intersection':q,'jaccard':s,'trials':trials,'hits':counts,'expected':{r:1-(1-s**r)**(64//r) for r in counts}})
threshold=.6
funnel={r:{'tp':sum(z['hits'][r] for z in ls if z['jaccard']>=threshold),'fp':sum(z['hits'][r] for z in ls if z['jaccard']<threshold),'fn':sum(z['trials']-z['hits'][r] for z in ls if z['jaccard']>=threshold),'tn':sum(z['trials']-z['hits'][r] for z in ls if z['jaccard']<threshold)} for r in [4,8]}
invalid=[lambda:signature([True],allp,4),lambda:signature([-1],allp,4),lambda:signature([4],allp,4),lambda:signature([1.],allp,4),lambda:signature([float('nan')],allp,4),lambda:signature(None,allp,4),lambda:signature([1],[[0,0,1,2]],4),lambda:signature([1],[[0.,1.,2.,3.]],4),lambda:signature([1],allp,4.0),lambda:signature([1],allp,True),lambda:estimate([],[]),lambda:estimate([1],[1,2]),lambda:band_match([1,2],[1,2],True),lambda:band_match([1,2,3],[1,2,3],2),lambda:signature([1],np.array([[0,1,2,2**64-1]],dtype=np.uint64),4),lambda:signature('',allp,4),lambda:estimate([-1],[-1]),lambda:estimate(np.array([2**64-1],dtype=np.uint64),[1]),lambda:band_match([100001],[100001],1),lambda:signature([1],[[0,True,2,3]],4),lambda:signature([1],[[0,np.bool_(True),2,3]],4),lambda:estimate([True,2],[1,2]),lambda:estimate([np.bool_(True),2],[1,2]),lambda:band_match([True,2],[1,2],1),lambda:band_match([np.bool_(True),2],[1,2],1)]
rejected=0
for fn in invalid:
 try:fn()
 except ValueError:rejected+=1
 else:raise AssertionError('invalid accepted')
assert np.array_equal(signature([np.uint64(2),np.int32(1)],allp.astype(np.uint64),np.uint32(4)),signature([1,2],allp,4))
# Typed arrays already narrowed by their creator have no information about prior Boolean values.
assert signature([1],[[0,1,2,3]],4).tolist()==[1]
assert signature([1],np.array([[0,True,2,3]],dtype=np.int64),4).tolist()==[1]
assert signature([1],[[np.uint64(0),1,2,3]],4).tolist()==[1]
assert estimate([1,2],np.array([1,2],dtype=np.uint64))==1
assert estimate(np.array([True,2],dtype=np.int64),[1,2])==1
assert band_match([1,2],np.array([1,2],dtype=np.uint64),1)
assert band_match(np.array([True,2],dtype=np.int64),[1,2],1)
r={'hand':{'A':sorted(A),'B':sorted(B),'orders':orders,'a':ha.tolist(),'b':hb.tolist(),'estimated':estimate(ha,hb),'actual':exact(A,B)},'stats':stats,'affine_counts':affcounts,'full_counts':fullcounts,'lsh':ls,'funnel':funnel,'oracle':{'all_subset_pairs':ncheck,'permutations_each':len(allp),'scalar_reference_slots':randomchecks,'invalid_rejected':rejected,'unsigned_boundary_passed':True,'raw_boolean_regressions_rejected':6,'valid_sequence_regressions':7}}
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
 def chart(self,series,ylim,yticks,ticks,xname,yname):
    self.text(yname,44,self.y,34);top=self.y+62;bot=top+430;left=145;right=900;lo,hi=ylim;n=len(series[0][0])
    P=lambda x,y:(int(left+(right-left)*x/(n-1)),int(bot-(bot-top)*(y-lo)/(hi-lo)))
    for a in yticks:
      _,b0=P(0,a);self.line([(left,b0),(right,b0)],PALE,2);self.text(f'{a:g}',30,b0-15,34,GRAY)
    for a in ticks:
      b0,_=P(a,lo);self.text(str(a),b0-15,bot+14,34,GRAY)
    self.line([(left,top),(left,bot),(right,bot)],INK,3)
    for yy,c,l in series:self.line([P(i,v) for i,v in enumerate(yy)],c,5)
    self.y=bot+70;self.text(xname,580,self.y,34);self.y+=56
    for yy,c,l in series:self.line([(44,self.y+17),(110,self.y+17)],c,6);self.text(l,130,self.y,34);self.y+=54
 def save(self,n,role):
    hh=int(self.y+32);assert max(b[3] for b in self.box)<hh
    for b in self.box:assert max(hi-lo for lo,hi in self.im.crop(b).getextrema())>15,(role,b)
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'原创MinHash数学及实算图','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
def chips(s,items,cols=5,box=(152,72)):
    bw,bh=box;xx0=44;yy0=s.y
    for i,(v,c) in enumerate(items):
        x=xx0+(i%cols)*(bw+17);y=yy0+(i//cols)*(bh+14);s.d.rounded_rectangle((x,y,x+bw,y+bh),radius=12,fill=c);s.text(v,x+15,y+17,36)
    s.y=yy0+math.ceil(len(items)/cols)*(bh+14)+18
s=Sheet('两份正文，不只看它们有相同的词','人工短句；按空格分词后的相邻二词组合')
s.note('A：雨 停 了 风 起 了');chips(s,[('雨 停',PALE),('停 了',PALE),('了 风','#f3d9c9'),('风 起','#f3d9c9'),('起 了','#f3d9c9')])
s.note('B：雨 停 了 云 散 了');chips(s,[('雨 停',PALE),('停 了',PALE),('了 云','#e2e9df'),('云 散','#e2e9df'),('散 了','#e2e9df')])
s.note('共同的二词组合有2个，合计不同组合8个。');s.save(1,'原创短句拆为局部词序特征')
s=Sheet('相似度先看共同元素占并集多少','A={a,b,c,d}；B={c,d,e}')
s.d.ellipse((100,s.y+35,520,s.y+430),fill='#d7e8ec',outline=BLUE,width=5);s.d.ellipse((400,s.y+35,820,s.y+430),fill='#f2dbca',outline=ORANGE,width=5);mask1=Image.new('1',s.im.size);mask2=Image.new('1',s.im.size);ImageDraw.Draw(mask1).ellipse((100,s.y+35,520,s.y+430),fill=1);ImageDraw.Draw(mask2).ellipse((400,s.y+35,820,s.y+430),fill=1);from PIL import ImageChops; s.im.paste('#cee0cb',(0,0,*s.im.size),ImageChops.logical_and(mask1,mask2));s.d.ellipse((100,s.y+35,520,s.y+430),outline=BLUE,width=5);s.d.ellipse((400,s.y+35,820,s.y+430),outline=ORANGE,width=5)
for v,x,y in [('A',160,70),('B',700,70),('a',210,170),('b',210,270),('c',444,170),('d',444,270),('e',650,220)]:s.text(v,x,s.y+y,44)
s.y+=465;s.note('交集2、并集5，Jaccard相似度=2/5=0.4。');s.save(2,'集合交并和Jaccard实际手算')
s=Sheet('重复次数不进入普通Jaccard','同一个集合A，两份输入顺序/次数不同');s.note('输入1');chips(s,[('a',PALE),('b',PALE),('c',PALE),('d',PALE)])
s.note('输入2');chips(s,[(x,PALE) for x in 'acabbdd'])
s.note('去重后都是{a,b,c,d}，相似度1。');s.save(3,'普通集合忽略重复与顺序的反例')
s=Sheet('共享同一份随机排列','排列c a b d e；秩从0开始')
for x0,u0,label,color in [(44,A,'A',BLUE),(494,B,'B',ORANGE)]:
    s.text(label,x0,s.y,40,color)
    for i,x in enumerate(orders[0]):
        y0=s.y+70+i*75;s.d.rectangle((x0,y0,x0+420,y0+65),fill=PALE if names.index(x) in u0 else '#ece9df');s.text(f'{i}   {x}',x0+30,y0+15,38); 
        if names.index(x) in u0 and i==(ha[0] if label=='A' else hb[0]):s.text('最小',x0+245,y0+15,36,color)
s.y+=465;s.note('首个共同元素c使两个最小秩均为0。');s.save(4,'实际共同随机秩表及MinHash最小值')
s=Sheet('谁先出现在并集，决定两个最小值','五项每一个成为首位的机会均为1/5');s.table(['并集首项','A/B最小值是否相同'],[[x,'相同' if x in 'cd' else '不同'] for x in names],[280,580]);s.note('2种相同结果，共5种等概率首项。');s.save(5,'MinHash碰撞概率等于Jaccard的证明分情况')
s=Sheet('八次排列，得到八格签名','沿用A、B；相同格用“是”');s.table(['排列顺序','A最小秩','B最小秩','相同'],[[o,' '+str(a),' '+str(b),'是' if a==b else '否'] for o,a,b in zip(orders,ha,hb)],[300,200,200,160]);s.note(f'{sum(ha==hb)}/8格相同；估计{estimate(ha,hb):.3f}，真实0.4。');s.save(6,'八份真实排列下的签名估计')
s=Sheet('两份不同的排列不能直接比较','A和B即便相同，也可能产生不同秩');s.table(['集合','秩0至4排列','最小秩'],[['{c}','c a b d e','0'],['{c}','a b d e c','4']],[230,400,230]);s.note('本来相同的集合，却因排列不共享而失配。');s.save(7,'不同随机家族不可比的反例')
s=Sheet('多留一些签名，估计会更稳','真实J=1/3；500次独立重抽排列族');s.table(['签名格数','实算RMSE','理论标准误'],[[k,f"{stats[str(k)]['rmse']:.4f}",f"{stats[str(k)]['se_theory']:.4f}"] for k in ks],[230,320,310]);s.note('误差不固定为一个数，反复抽样才形成分布。');s.save(8,'实际估计均方根误差与理论标准误')
s=Sheet('短签名的估计更分散','同一真实J=1/3；每组500次；每箱宽0.05')
# plot histogram of actual 500 repeated estimators; common vertical axis and binning
bins=np.linspace(0,1,21);freqs=[np.histogram(curves[k],bins=bins)[0] for k in [16,256]];ma=max(max(a) for a in freqs);top=s.y+45;bot=top+390;left=120;right=900
s.text('次数',44,s.y,34)
for tick in [0,100,200,300]:
 if tick>ma+30:continue
 y0=round(bot-(bot-top)*tick/(ma+10));s.line([(left,y0),(right,y0)],PALE,2);s.text(str(tick),15,y0-15,34,GRAY)
for i,(a,b) in enumerate(zip(*freqs)):
 x0=left+(right-left)*i/20;ww=(right-left)/20
 for j,(z,c) in enumerate([(a,ORANGE),(b,BLUE)]):
    if z:s.d.rectangle((round(x0+j*ww/2),round(bot-(bot-top)*int(z)/(ma+10)),round(x0+(j+1)*ww/2-1),bot),fill=c)
s.line([(left,top),(left,bot),(right,bot)],INK,3)
for t in [0,.25,.5,.75,1]:s.text(f'{t:g}',round(left+(right-left)*t)-20,bot+14,34,GRAY)
s.y=bot+70;s.note('横轴：估计J；橙16格；蓝256格。');s.save(9,'实际重复估计的共同尺度直方图')
s=Sheet('标准误并不等于最大可能误差','理论√(s(1−s)/K)；s=0.5最不稳定');ss=np.arange(101)/100;s.chart([(np.sqrt(ss*(1-ss)/16),ORANGE,'K=16'),(np.sqrt(ss*(1-ss)/64),GREEN,'K=64'),(np.sqrt(ss*(1-ss)/256),BLUE,'K=256')],(0,.135),[0,.05,.1],[0,25,50,75,100],'s（百分数）','标准误');s.save(10,'理论标准误关于真实相似度的曲线')
s=Sheet('排列是双射，也未必均匀选首项','有限域0至4，固定子集{0,1,2}');s.table(['最小元素','完整120排列','20个仿射排列'],[[i,fullcounts[i],affcounts[i]] for i in range(3)],[235,300,315]);s.note('仿射排列：h(x)=(ax+b) mod 5。');s.note('a=1至4，b=0至4，各选一次。');s.save(11,'真实穷举的有限排列族非minwise反例')
s=Sheet('哈希碰撞会把不同元素变一样','h(x)=x mod 3；只为演示有冲突的哈希');s.table(['集合','原编号','哈希值'],[['A','{1}','{1}'],['B','{4}','{1}']],[200,330,330]);s.note('原J=0；只比较哈希值却会得到1。');s.save(12,'实际取模哈希碰撞反例')
s=Sheet('空集合怎样处理？','U=5，合法秩0至4，空签名哨兵5');s.table(['输入','示例三格签名','定义的J'],[['空 / 空','5,5,5 / 5,5,5','1'],['空 / 非空','5,5,5 / 0,1,2','0']], [250,360,250]);s.note('双方为空时J=1，是本文明确采用的约定。');s.save(13,'空集合和非空的哨兵边界')
s=Sheet('不只数相同的格子：把签名分带','沿用8格签名，每2格为一带，4带')
for j in range(4):
  i=2*j;s.text(f'带 {j+1}',44,s.y+20,36,BLUE)
  for l,vv in enumerate([ha[i:i+2],hb[i:i+2]]):
   x0=260+l*340
   for t,val in enumerate(vv):
    x1=x0+t*115;s.d.rectangle((x1,s.y,x1+95,s.y+80),fill='#d6e5d5' if np.all(ha[i:i+2]==hb[i:i+2]) else PALE);s.text(str(val),x1+29,s.y+18,42)
  if np.all(ha[i:i+2]==hb[i:i+2]):s.text('匹配',820,s.y+22,34,GREEN)
  s.y+=98
s.note('每行左为A，右为B；两格全等才算一带。');s.save(14,'实际八格签名分为四个两格带并判定候选')
s=Sheet('一带全等的概率并不等于s','假设独立排列；b=16带，每带r=4格');s.table(['真实s','一带全等','至少一带'],[[v,f'{v**4:.4f}',f'{1-(1-v**4)**16:.4f}'] for v in [.2,.4,.6,.8]],[240,300,310]);s.note('至少一带 = 1−(1−s的4次方)的16次方。');s.save(15,'带匹配及至少一带匹配的理论概率')
s=Sheet('同样64格，两种候选门槛','理论 P=1−(1−s的r次方)的b次方');s.chart([(1-(1-ss**4)**16,BLUE,'16带，每带4格'),(1-(1-ss**8)**8,ORANGE,'8带，每带8格')],(0,1.05),[0,.25,.5,.75,1],[0,25,50,75,100],'s（百分数）','候选概率');s.save(16,'两种分带策略的理论S曲线')
s=Sheet('候选概率也用真实排列测一遍','每行200次新排列族；K=64');s.table(['真实J','16×4次数','8×8次数'],[[f"{z['jaccard']:.3f}",z['hits'][4],z['hits'][8]] for z in ls],[250,300,300]);s.note('一次命中指至少有一整带匹配。');s.save(17,'实际五类相似度的两种候选命中数')
s=Sheet('先取候选，再精算交并集','1000次合成配对；真正门槛J≥0.6');z=funnel[4];s.table(['结果','16×4策略'],[['应保留且命中',z['tp']],['低于门槛却命中',z['fp']],['应保留却漏掉',z['fn']],['低于门槛且未命中',z['tn']]],[580,280]);s.note(f"候选共{z['tp']+z['fp']}，精算后保留{z['tp']}。");s.save(18,'真实候选误报和漏报及精确复筛数量')
s=Sheet('合并集合也可以直接合并最小值','沿用前4个签名格；同一排列族');s.table(['格','A','B','并集min'],[[i+1,ha[i],hb[i],min(ha[i],hb[i])] for i in range(4)],[150,210,210,280]);s.note('逐格取较小秩，恰好得到并集的签名。');s.save(19,'实际并集签名的逐格最小合并恒等式')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n');print(json.dumps(r,ensure_ascii=False))

