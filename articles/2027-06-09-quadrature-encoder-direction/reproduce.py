"""Quadrature state decoder: ideal B-leading positive convention, synthetic observations."""
from pathlib import Path
import os,math,json,hashlib,platform,itertools
from fractions import Fraction as F
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('ENCODER_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
cycle=[0,1,3,2];names=lambda x:f'{x:02b}'
def integer(x,lo,hi,name):
    if isinstance(x,(bool,np.bool_)) or not isinstance(x,(int,np.integer)):raise ValueError(name)
    x=int(x)
    if not lo<=x<=hi:raise ValueError(name)
    return x
def states(a):
    if isinstance(a,np.ndarray):
        if type(a) is not np.ndarray or a.ndim!=1 or a.dtype.kind not in 'iu' or not len(a):raise ValueError('ordinary integer ndarray')
        if np.any(a<0) or np.any(a>3):raise ValueError('state range')
        return [int(x) for x in a]
    if type(a) not in (list,tuple) or not len(a):raise ValueError('nonempty ordinary list or tuple')
    return [integer(x,0,3,'state') for x in a]
def step(prev,new,mode):
    # fixed table indexed by previous/new A*2+B
    table=((0,1,-1,None),(-1,0,None,1),(1,None,0,-1),(None,-1,1,0))
    v=table[prev][new]
    if v is None:return 0,1
    if mode==1 and {prev,new}!={0,2}:v=0
    if mode==2 and (prev>>1)==(new>>1):v=0
    return v,0
def decode(seq,mode=4):
    seq=states(seq);mode=integer(mode,1,4,'mode')
    if mode not in (1,2,4):raise ValueError('mode must be 1,2,4')
    d=[];fault=[];counts=[0];errors=[0]
    for prev,new in zip(seq,seq[1:]):
        x,e=step(prev,new,mode);d.append(x);fault.append(e);counts.append(counts[-1]+x);errors.append(errors[-1]+e)
    return {'increments':d,'faults':fault,'count':counts[-1],'errors':errors[-1],'trace':counts,'error_trace':errors}
def path(pos,steps):
    v=[pos]
    for s in steps:v.append(v[-1]+s)
    return v,[cycle[x%4] for x in v]
hand=[0,0,1,3,2,3,2,0,1,1];handr=decode(hand)
bounce=[0,1,0,1,3,2,0];bouncer=decode(bounce)
drop=[0,3,2,0];dropr=decode(drop)
# Validate all 16 transitions, modes against independent cycle path logic.
pairs=0
for old,new in itertools.product(range(4),repeat=2):
  a=cycle.index(old);b=cycle.index(new);dist=(b-a)%4;d=1 if dist==1 else -1 if dist==3 else 0;fault=int(dist==2)
  for mode in [1,2,4]:
    q=decode([old,new],mode);expected=( (a+d)//(4//mode)-a//(4//mode) ) if d else 0
    assert q['count']==expected and q['errors']==fault;pairs+=1
# Random legal streams oracle uses signed mechanical quarter-state index and floor crossing counts.
rng=np.random.default_rng(20270102);randomn=0;positions_checked=0
for _ in range(300):
    start=int(rng.integers(-40,41));moves=rng.integers(-1,2,size=int(rng.integers(1,201))).tolist();pos,seq=path(start,moves)
    for mode in [1,2,4]:
       q=decode(seq,mode);div=4//mode;expected=[x//div-pos[0]//div for x in pos]
       assert q['trace']==expected and q['errors']==0;positions_checked+=len(pos);randomn+=1
# Uniform ideal speed: PPR 100; 600 rpm -> 1000 cycles/s -> 4000 transitions/s.
PPR=100;rpm=600;fedge=4000;duration=F(1,50);phase=F(3,10)
def sampled(fs):
    n=int(fs*duration)
    times=[F(i,fs) for i in range(n+1)];absolute=[math.floor(phase+fedge*t) for t in times]
    seq=[cycle[q%4] for q in absolute];q=decode(seq)
    q.update({'fs':fs,'samples':len(seq),'true_delta':absolute[-1]-absolute[0],'absolute':absolute,'states':seq,'times_ms':[float(t*1000) for t in times]})
    return q
samples={str(fs):sampled(fs) for fs in [16000,4000,3000,2000,1250,1000]}
invalid=[lambda:decode([]),lambda:decode('0011'),lambda:decode([True,1]),lambda:decode([0,np.bool_(True)]),lambda:decode([0,1.]),lambda:decode([0,4]),lambda:decode([-1,1]),lambda:decode(np.array([[0,1]])),lambda:decode(np.array([0,1],bool)),lambda:decode(np.ma.array([0,4],mask=[False,True])),lambda:decode(np.array([0,2**64-1],np.uint64)),lambda:decode([0,1],True),lambda:decode([0,1],3),lambda:decode([0,1],4.),lambda:decode([0,1],np.uint64(2**64-1)),lambda:decode(range(4)),lambda:decode(range(0,10**100))]
rejected=0
for fn in invalid:
 try:fn()
 except ValueError:rejected+=1
 else:raise AssertionError('invalid accepted')
assert decode([np.uint64(0),np.int32(1)],np.uint64(4))==decode([0,1],4)
assert decode(np.array([0,1,3,2,0],np.uint64),np.int32(2))['count']==2
assert decode([0])['count']==0 and decode([0,0])['count']==0
photo=HERE/'originals/photos/rotary-encoder.jpg';sha=hashlib.sha1(photo.read_bytes()).hexdigest();assert sha=='2dd75efcd93ffc15ab469b7c97049a66b0664dfc'
r={'photo_sha1':sha,'hand':{'states':hand,**handr},'bounce':{'states':bounce,**bouncer},'lost':{'states':drop,**dropr},'ppr':PPR,'rpm':rpm,'edge_frequency_hz':fedge,'duration_ms':20,'initial_phase_edge_units':.3,'sampling':samples,'oracle':{'pair_mode_cases':pairs,'legal_sequence_mode_cases':randomn,'positions_checked':positions_checked,'invalid_rejected':rejected,'uint_signed_passed':True}}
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
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'原创编码器教学及实算图','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
def waveform(s,seq,labels=True,stepcount=False):
    left=165;right=900;n=len(seq);width=(right-left)/n;top=s.y+35
    for k,(m,col) in enumerate([(1,BLUE),(0,ORANGE)]):
       base=top+k*145;s.text('A' if m==1 else 'B',44,base+35,42,col)
       points=[]
       for i,b in enumerate(seq):
        level=(b>>m)&1;y=base+(75 if level==0 else 0);x=left+i*width;points.extend([(x,y),(x+width,y)])
       s.line(points,col,6)
       s.text('1',100,base-17,34,GRAY);s.text('0',100,base+57,34,GRAY)
    bot=top+260
    if labels:
      for i,b in enumerate(seq):
       x=round(left+(i+.5)*width);s.text(names(b),x-21,bot,34,INK)
    s.y=bot+75
def circles(s,items):
    for i,(label,x,y,col) in enumerate(items):
      s.d.ellipse((x-60,y-60,x+60,y+60),fill=col,outline=INK,width=3);s.text(label,x-30,y-24,42)
def arrow(s,a,b,c=BLUE,w=6):
    s.line([a,b],c,w);dx=b[0]-a[0];dy=b[1]-a[1];n=math.hypot(dx,dy);ux=dx/n;uy=dy/n;s.d.polygon([b,(b[0]-ux*22-uy*11,b[1]-uy*22+ux*11),(b[0]-ux*22+uy*11,b[1]-uy*22-ux*11)],fill=c)
def state_strip(s,seq,counts=None):
    n=len(seq);x0=44;w=min(105,840/n-4)
    for i,b in enumerate(seq):
        x=x0+(w+5)*i;s.d.rounded_rectangle((x,s.y,x+w,s.y+68),radius=8,fill=PALE);s.text(names(b),round(x+w/2-20),s.y+15,36)
        if counts is not None:s.text(str(counts[i]),round(x+w/2-11),s.y+92,34,ORANGE)
    s.y+=150 if counts is not None else 100
s=Sheet('一根转轴与后面的电信号','实际增量旋转编码器外观照片')
im=Image.open(photo).convert('RGB');ww=790;hh=round(ww*im.height/im.width);s.im.paste(im.resize((ww,hh),Image.Resampling.LANCZOS),(85,s.y));s.y+=hh+30;s.note('Joao Paulo Chagas / CC BY 4.0');s.note('原照片同比显示；非本文模拟设备实测。');s.save(1,'真实增量编码器转轴及外观（CC BY 4.0）');meta[-1]['type']='CC BY 4.0照片同比显示；Joao Paulo Chagas'
s=Sheet('同一个圆盘，两只错开的读头','四个透光槽的理想教学示意；非实机结构')
cx=420;cy=s.y+275;R=230
s.d.ellipse((cx-R,cy-R,cx+R,cy+R),fill='#d4d8d8',outline=INK,width=4)
for i in range(4):
  s.d.pieslice((cx-R,cy-R,cx+R,cy+R),i*90,(i*90+45),fill='#ffffff',outline=INK,width=3)
s.d.ellipse((cx-138,cy-138,cx+138,cy+138),fill='#d4d8d8',outline=INK,width=3)
s.d.ellipse((cx-30,cy-30,cx+30,cy+30),fill=GRAY)
for angle,label,col in [(11.25,'A',BLUE),(33.75,'B',ORANGE)]:
  th=math.radians(angle);x=cx+187*math.cos(th);y=cy+187*math.sin(th);s.d.ellipse((x-15,y-15,x+15,y+15),fill=col,outline=INK,width=2)
  lx=720;ly=round(y-18);s.line([(round(x+18),round(y)),(lx-10,round(y))],col,3);s.text(label,lx,ly,40,col)
s.y=cy+R+38;s.note('白色透光、灰色遮光；槽周期90°机械角。');s.note('读头错开22.5°机械角，即90°电相位。');s.save(2,'光盘槽和双读头的机械角/电相位示意')
s=Sheet('一条线自己不告诉你方向','只看A；两种运动都能产生周期方波');s.table(['样本','0','1','2','3','4','5'],[['方向甲',0,0,1,1,0,0],['方向乙',0,0,1,1,0,0]],[245,120,120,120,120,120,120]);s.note('初相允许不同，仅一条方波无法确定正负。');s.save(3,'单通道波形方向歧义')
s=Sheet('B先变化，A滞后四分之一周期','本文规定B领先的正方向；AB为两位状态')
waveform(s,[0,1,3,2,0,1,3,2]);s.note('第一位为A，第二位B；时间向右推进。');s.save(4,'正向理想两通道相位与状态序列')
s=Sheet('反向时，两条线的先后关系交换','从同样00开始；A先变化')
waveform(s,[0,2,3,1,0,2,3,1]);s.note('时间向右推进；状态顺序与正向相反。');s.save(5,'反向理想A/B波形与状态序列')
s=Sheet('四个状态排成一个环','蓝箭头为本文正方向；反向沿反箭头')
y=s.y+85;pts=[(480,y),(790,y+190),(480,y+380),(170,y+190)]
for i in range(4):
 a=pts[i];b=pts[(i+1)%4];dx=b[0]-a[0];dy=b[1]-a[1];n=math.hypot(dx,dy);u=(dx/n,dy/n);arrow(s,(a[0]+65*u[0],a[1]+65*u[1]),(b[0]-68*u[0],b[1]-68*u[1]),BLUE)
circles(s,[(names(v),x,y,PALE) for v,(x,y) in zip(cycle,pts)]);s.y=y+480;s.note('每次正常相邻跃迁只改变一位。');s.save(6,'Gray环正向及逆向状态关系')
s=Sheet('旧状态与新状态，共16种组合','行旧、列新；X4逐跃迁计数')
heads=['旧/新']+[names(x) for x in cycle];rows=[]
for a in cycle:
 rows.append([names(a)]+[('错误' if step(a,b,4)[1] else f'{step(a,b,4)[0]:+d}' if step(a,b,4)[0] else '0') for b in cycle])
s.table(heads,rows,[190,165,165,165,165]);s.note('错误：相邻两次观测两位都不同。');s.save(7,'16种状态转移真实查表及非法跃迁')
s=Sheet('逐样本累积，不是直接读出角度','同态、正转、反转混合的实际手算')
s.table(['旧→新','本次Δ','累计'],[[names(a)+' → '+names(b),d,q] for a,b,d,q in zip(hand,hand[1:],handr['increments'],handr['trace'][1:])],[360,240,240]);s.save(8,'实际混合序列的逐步X4计数')
s=Sheet('X1、X2、X4不是不同的机械圆盘','同一个正向周期；本例X1选B=0的A边沿')
seq=[0,1,3,2,0];s.table(['AB跃迁','X1','X2','X4'],[[names(a)+'→'+names(b)]+[step(a,b,m)[0] for m in (1,2,4)] for a,b in zip(seq,seq[1:])],[330,175,175,175]);s.note('四次跃迁一周期，终计数分别1、2、4。');s.save(9,'同周期三个解码倍率的实际计数')
s=Sheet('每转100个A周期，换算机械角','假想编码器；PPR按单通道完整周期定义')
s.table(['解码','计数/转','角度/计数'],[[f'X{m}',PPR*m,f'{360/(PPR*m):g}°'] for m in (1,2,4)],[270,290,290]);s.note('X4计数+45，对应相对角位移+40.5°。');s.save(10,'三个倍率的具体机械角分辨率及换算')
s=Sheet('一次合法往返，不该凭空多一格','实际人工抖动序列，X4每次转移计数')
state_strip(s,bounce,bouncer['trace']);s.note('蓝格：AB状态；橙字：累计计数。');s.note('开头00→01→00往返，净计数0。');s.save(11,'触点来回跳变的真实净计数抵消')
s=Sheet('跳过中间一态，就出现方向歧义','实际只看到00和11')
s.note('可能路径一');state_strip(s,[0,1,3]);s.note('可能路径二');state_strip(s,[0,2,3]);s.note('正走2次或反走2次都能得到同一观测。');s.note('本模型记1次错误，不猜+2或−2。');s.save(12,'双位跃迁的正负二步不可判定反例')
s=Sheet('有些漏采甚至不是非法转移','实际隐去未采样的中间状态')
s.note('真实正走3步');state_strip(s,[0,1,3,2]);s.note('只采到首尾：00→10，解码−1。');s.note('真实正走4步');state_strip(s,[0,1,3,2,0]);s.note('只采到首尾：00→00，解码0。');s.save(13,'采样混叠的合法反向与同态反例')
s=Sheet('发现非法跃迁后，全局位置已不确定','观察00→11→10→00；只加可判定的转移')
state_strip(s,drop,dropr['trace']);s.note('错误计数1，后续可读增量+2。');s.note('初段实际可能+2或−2，不能恢复绝对计数。');s.save(14,'丢样后重同步观测并保留错误标记')
s=Sheet('转速决定每秒会发生多少跃迁','假想100 PPR、600 rpm；理想匀速')
s.table(['量','计算','结果'],[['每秒转速','600/60','10转/s'],['A周期频率','100×10','1000 Hz'],['AB跃迁频率','4×1000','4000次/s'],['相邻状态时长','1/4000','0.25 ms']],[280,280,290]);s.save(15,'转速到边沿时间预算的真实计算')
s=Sheet('只改变采样率，计数竟会倒退','理想匀速20ms；真实+80次；无电噪声')
s.table(['采样Hz','解码计数','错误跃迁'],[[fs,samples[str(fs)]['count'],samples[str(fs)]['errors']] for fs in (16000,4000,3000,2000,1250,1000)],[280,290,290]);s.note('从同一初相0.3个边沿单位开始。');s.save(16,'实际六种采样率的计数与错误')
s=Sheet('观察序列是怎样变成错计数的','取真实模拟样本0至4；3000/1250 Hz')
for fs in [3000,1250]:
  q=samples[str(fs)];s.note(f'{fs} Hz；真实位移索引');s.table(['样本','实际索引','AB','累计'],[[i,q['absolute'][i],names(q['states'][i]),q['trace'][i]] for i in range(5)],[180,250,200,230])
s.save(17,'实际低速采样时相位索引与状态/计数')
s=Sheet('Z是一次每转的参考标志，而非计步线','简化4周期/转；示意Z脉冲位置，非具体产品')
left=140;right=900;n=16;dx=(right-left)/n;top=s.y+70
for row,l,col in [(0,'A',BLUE),(1,'B',ORANGE),(2,'Z',GREEN)]:
    base=top+row*120;s.text(l,44,base+30,42,col);points=[]
    for i in range(n):
        value=((cycle[i%4]>>(1-row))&1) if row<2 else int(i==8)
        yy=base+(65 if value==0 else 0);points.extend([(left+i*dx,yy),(left+(i+1)*dx,yy)])
    s.line(points,col,5)
s.line([(right,top),(right,top+65)],BLUE,5);s.y=top+390;s.note('右边界还原00，是第16次AB跃迁。');s.note('Z仅一脉冲；相对AB时序按设备手册。');s.save(18,'一圈多周期A/B与单Z参考标志的教学波形')
s=Sheet('独立机械位置索引核对解码','人工合法前进/后退/停止；不接实物')
s.table(['验证','实际数量'],[['16种转移×3倍率',pairs],['300序列×3倍率',randomn],['累计位置比较',positions_checked],['拒绝非法输入',rejected]],[580,270]);s.note('另核对原始/typed整数与无符号边界。');s.save(19,'实际独立路径oracle与输入边界测试覆盖')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n');print(json.dumps(r,ensure_ascii=False))

