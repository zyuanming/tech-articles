"""CPU fixed/variable scan timing teaching model. Not a physical display test."""
from pathlib import Path
from fractions import Fraction as F
from bisect import bisect_right
from collections import deque
import hashlib,json,math,random
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
from matplotlib.colors import ListedColormap
from PIL import Image
P=Path(__file__).resolve().parent;O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';font_manager.fontManager.addfont(font);plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False})
BLUE='#176b91';GREEN='#237b5b';ORANGE='#ad5b29';RED='#a53c46';GRAY='#657481';DARK='#34454e';PURPLE='#8253ac';colors=[BLUE,ORANGE,GREEN,PURPLE,RED,'#16a09a','#b19a2f','#664b45','#9e7098','#414c9d','#9e7562','#628c48']
H=120;W=240;T=F(50,3);active=F(15);line=active/H
# Immutable test frames: translated vertical landmark on a stationary geometric background.
def frame(i):
 y,x=np.mgrid[:H,:W];a=np.empty((H,W,3),np.uint8);a[:]=[38,50,62];a[(x//15)%2==0]=[46,59,70];a[(y%20)==0]=[65,77,86];p=46+58*(i%3);a[6:114,p:p+42]=[232,170,70];a[12:108,p+6:p+14]=[255,235,166];a[10:110,p+36:p+40]=[161,80,37];return a
frames=[frame(i) for i in range(12)]
# Model uses row midpoint timestamps, event at same timestamp takes effect before row sample.
def scan(start,events,act=active,h=H):
 ts=[start+act*F(2*j+1,2*h) for j in range(h)];return [bisect_right(events,t) for t in ts]
def independent(start,events,act=active,h=H):
 # independent event-boundary integer formula: rows preceding event (strictly earlier midpoint).
 prev=[]
 for e in events:
  q=(e-start)*h/act-F(1,2);before=max(0,min(h,math.ceil(q)));prev.append(before)
 rows=[0]*h
 for i,p in enumerate(prev):
  for j in range(p,h):rows[j]=i+1
 return rows
# Round-trip verification of event mapping & rendered pixel slices.
def picture(ids):return np.stack([frames[i%len(frames)][j] for j,i in enumerate(ids)])
def spans(ids):
 out=[];start=0
 for j in range(1,len(ids)+1):
  if j==len(ids) or ids[j]!=ids[start]:out.append([start,j-1,ids[start]]);start=j
 return out
one=scan(F(0),[F(6)]);two=scan(F(0),[F(6),F(12)]);blankflip=scan(F(0),[F(16)]);assert spans(one)==[[0,47,0],[48,119,1]];assert spans(two)==[[0,47,0],[48,95,1],[96,119,2]];assert spans(blankflip)==[[0,119,0]]
for ev in [[F(6)],[F(6),F(12)],[F(16)]]:assert scan(F(0),ev)==independent(F(0),ev)
# Render completion schedule: not actual GPU, all available independent of queue capacity.
ready=list(map(F,[6,12,18,28,42,58,75,91]));starts=[i*T for i in range(7)]
def scheduled(starts,events,policy):
 q=deque();cur=0;idx=0;out=[];dropped=[];waits={};depth=[]
 for s in starts:
  while idx<len(events) and events[idx]<=s:q.append(idx+1);idx+=1
  if q:
   if policy=='latest':
    while len(q)>1:dropped.append(q.popleft())
   cur=q.popleft();waits[cur]=s-events[cur-1]
  out.append(cur);depth.append(len(q))
 return out,dropped,waits,depth
fifo,_,fw,fd=scheduled(starts,ready,'fifo');latest,drop,lw,ld=scheduled(starts,ready,'latest');assert fifo==[0,1,2,3,4,5,6];assert latest==[0,2,4,5,6,7,8]
# Independent event schedule oracle by index & count, no queue, latest = count ready by boundary.
fi=0
for s,f,l in zip(starts,fifo,latest):
 k=sum(e<=s for e in ready);fi=min(fi+1,k);assert fi==f and k==l
slow=[F(25),F(55),F(85)];slowseq,_,_,_=scheduled(starts,slow,'latest')
# exact feed at equal 60Hz phase; 120Hz phase means multiple switches.
equal=[F(6)+i*T for i in range(4)];equal_rows=[scan(s,equal) for s in starts[:4]];fast=[F(4)+i*T/2 for i in range(8)];fast_rows=[scan(s,fast) for s in starts[:4]]
# 30Hz render phase boundary at t0, one initial image plus updates at 2T,4T,..; repeat twice.
rate30=[2*T,4*T,6*T];r30,_,_,_=scheduled(starts,rate30,'latest')
# Abstract ideal VRR within range, separate scan active duration 7ms for all 48-120 example.
minT=F(25,3);maxT=F(125,6);vstarts=list(map(F,[0,10,22,36,54,71]));vintervals=[b-a for a,b in zip(vstarts,vstarts[1:])];assert all(minT<=v<=maxT for v in vintervals)
# independent random exact data tests including equality, blank, multiple changes, varied dimensions.
rng=random.Random(20261231);total=0;checks=[]
for i in range(80):
 hz=rng.choice([48,60,75,120,144]);period=F(1000,hz);act=period*F(rng.randint(6,9),10);h=rng.choice([7,17,120,240]);s=period*rng.randrange(3);ev=sorted(set([F(rng.randrange(-100,500),10) for _ in range(rng.randint(0,12))]+[s+act*F(2*rng.randrange(h)+1,2*h)]));a=scan(s,ev,act,h);b=independent(s,ev,act,h);assert a==b;total+=h;checks.append({'case':i,'hz':hz,'active_ms':str(act),'start_ms':str(s),'height':h,'events_ms':list(map(str,ev)),'spans':spans(a)})
orig=P/'originals/photos/crt-monitor.jpg';assert hashlib.sha1(orig.read_bytes()).hexdigest()=='7eb246b2b720c45934bdda5a2ae031fc134a5bb3'
with Image.open(orig) as im:im.load();size=im.size
R={'width':W,'height':H,'refresh_hz':60,'period_ms_exact':str(T),'active_ms':str(active),'blank_ms':str(T-active),'row_interval_ms':str(line),'row_midpoint_rule':'start+active*(row+0.5)/H; switch <= sample takes effect','one_switch':{'time_ms':6,'spans':spans(one),'rgb_sha256':hashlib.sha256(picture(one).tobytes()).hexdigest()},'two_switch':{'times_ms':[6,12],'spans':spans(two)},'blank_switch':{'time_ms':16,'spans':spans(blankflip)},'ready_times_ms':list(map(str,ready)),'starts_ms':list(map(str,starts)),'fifo':{'frames':fifo,'wait_ms':{k:str(v) for k,v in fw.items()},'pending':fd},'latest':{'frames':latest,'discarded':drop,'wait_ms':{k:str(v) for k,v in lw.items()},'pending':ld},'slow_ready_ms':list(map(str,slow)),'slow_frames':slowseq,'equal_60_phase6_spans':[spans(q) for q in equal_rows],'fast_120_phase4_spans':[spans(q) for q in fast_rows],'render30_sequence':r30,'vrr':{'range_hz':[48,120],'min_ms':str(minT),'max_ms':str(maxT),'active_ms':'7','ideal_starts_ms':list(map(str,vstarts)),'interval_ms':list(map(str,vintervals)),'too_fast_ready_ms':'5','too_fast_earliest_scan_ms':str(minT),'too_slow_ready_ms':'28','too_slow_latest_scan_ms':str(maxT)},'random':{'seed':20261231,'cases':checks,'total_rows':total},'photo':{'sha1':hashlib.sha1(orig.read_bytes()).hexdigest(),'sha256':hashlib.sha256(orig.read_bytes()).hexdigest(),'size':size},'versions':{'numpy':np.__version__,'matplotlib':matplotlib.__version__}}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in R.items() if k!='random'},ensure_ascii=False,indent=2));print('random total rows',total)
meta=[]
def fig(t,w=6.4,h=3.6):
 f,a=plt.subplots(figsize=(w,h));a.set_title(t,pad=10);return f,a
def blank(t,w=6.4,h=3.6):
 f,a=fig(t,w,h);a.set(xlim=(0,1),ylim=(0,1));a.axis('off');return f,a
def pic(a,arr,label):a.imshow(arr,interpolation='nearest');a.set_title(label,fontsize=20,pad=8);a.axis('off')
def save(f,n,role):
 f.tight_layout(pad=.7);q=O/f'{n:02}.png';f.savefig(q,dpi=150,facecolor='white');plt.close(f)
 with Image.open(q) as im:im.load();meta.append({'path':'assets/'+q.name,'width':im.width,'height':im.height,'role':role,'type':'原创CPU逐行读出模型数值图','minimum_font_px':31})
# 01 real model tear result
f,a=fig('同一次扫描里，竖柱被切成两截',6.4,4.0);pic(a,picture(one),'CPU实算：上48行A，下72行B');a.axhline(47.5,color='#ffdf8e',ls='--',lw=1.3);save(f,1,'同一显示扫描120行在6ms换帧产生实际48/72行错位')
# 02 intact frames
f,axs=plt.subplots(2,1,figsize=(6.4,6.6));pic(axs[0],frames[0],'渲染帧 A：完整');pic(axs[1],frames[1],'渲染帧 B：完整');save(f,2,'两个独立完整CPU生成画面，对比人为撕裂')
# 03 photo original no duplicate
meta.append({'path':'originals/photos/crt-monitor.jpg','width':size[0],'height':size[1],'role':'真实CRT显示器物件照片，非撕裂或模型面板实证','type':'CC0原件','license':'CC0 1.0','source':'https://commons.wikimedia.org/wiki/File:Korea_Data_Systems_Visual_Sensations_VS-7E_CRT_Monitor_(Made_June,_1991).jpg'})
# 04 refresh timing active + blank
f,a=fig('60Hz模型：15ms扫描，1.667ms消隐',6.4,3.5);a.set(xlim=(-.3,34),ylim=(-.4,1.6),yticks=[],xlabel='时间（ms）');
for i in range(2):
 s=float(i*T);a.add_patch(Rectangle((s,.2),15,.6,facecolor='#d9e9f0',edgecolor=BLUE));a.add_patch(Rectangle((s+15,.2),float(T-active),.6,facecolor='#f5ddc9',edgecolor=ORANGE));a.text(s+7.5,.5,'有效扫描',ha='center',va='center',color=BLUE);a.axvline(s,c=GRAY,ls=':')
a.set_xticks([0,float(T),float(2*T)],['0','16.67','33.33']);a.annotate('15ms后消隐',xy=(15.8,.82),xytext=(20,1.25),color=ORANGE,ha='center',arrowprops=dict(arrowstyle='->',color=ORANGE));save(f,4,'固定60Hz周期与教学模型15ms有效扫描、余下1.667ms消隐')
# 05 row timing
f,a=fig('越靠屏幕下面，模型读到该行越晚',6.4,4.1);rr=np.arange(H);tm=(rr+.5)*float(line);a.plot(tm,rr,c=BLUE,lw=2.6);a.axvline(6,c=ORANGE,ls='--');a.axhline(47.5,c=ORANGE,ls=':');a.invert_yaxis();a.set(xlabel='从扫描开始的时间（ms）',ylabel='行号（0在顶部）',yticks=[0,24,48,72,96,119],xticks=[0,3,6,9,12,15]);save(f,5,'120行逐行中点读出时间及6ms对应47/48行边界')
# 06 front/back buffer abstraction
f,a=blank('完整帧在不同缓冲区，读出指针决定来源',6.4,4.0);a.add_patch(Rectangle((.06,.55),.37,.27,facecolor='#dcebf2',edgecolor=BLUE,lw=2));a.add_patch(Rectangle((.57,.55),.37,.27,facecolor='#f4dfcc',edgecolor=ORANGE,lw=2));a.text(.245,.68,'缓冲区A',ha='center',va='center',color=BLUE,fontsize=21);a.text(.755,.68,'缓冲区B',ha='center',va='center',color=ORANGE,fontsize=21);a.add_patch(Rectangle((.30,.13),.40,.21,facecolor='#e3f2e9',edgecolor=GREEN,lw=2));a.text(.5,.235,'逐行读出',ha='center',va='center',color=GREEN,fontsize=22);a.annotate('',xy=(.39,.34),xytext=(.245,.55),arrowprops=dict(arrowstyle='-|>',lw=2,color=BLUE));a.annotate('',xy=(.61,.34),xytext=(.755,.55),arrowprops=dict(arrowstyle='-|>',lw=2,color=ORANGE,ls='--'));a.text(.5,.44,'6ms切换',ha='center',fontsize=18,color=ORANGE);save(f,6,'前景读取从已完成A切向已完成B的缓冲指针示意，非写到半帧')
# 07 actual row identity
f,a=fig('一次换帧：48行A、72行B',6.4,3.7);a.imshow(np.array(one)[None,:],cmap=ListedColormap(colors[:2]),vmin=0,vmax=1,extent=(0,120,0,1),aspect='auto',interpolation='nearest');a.axvline(48,c='white',lw=2);a.set(xlabel='行区间端点（0至120）',yticks=[],xticks=[0,48,120]);a.text(24,.5,'A：48行',color='white',ha='center',va='center',fontsize=20);a.text(84,.5,'B：72行',color='white',ha='center',va='center',fontsize=20);save(f,7,'真实CPU行源分布及各范围长度')
# 08 two switches
f,a=fig('同一次扫描换两次，出现两条接缝',6.4,4.0);pic(a,picture(two),'CPU实算：48行A，48行B，24行C');
for j in [47.5,95.5]:a.axhline(j,color='#ffdf8e',ls='--',lw=1.3)
save(f,8,'6、12ms两次换帧造成三段实际图像')
# 09 blank flip no tear
f,a=fig('16ms换帧恰在消隐，扫描保持完整',6.4,3.8);pic(a,picture(blankflip),'当前120行仍全来自 A');save(f,9,'16ms消隐换帧时本次所有120行仍旧A')
# 10 equal fps phase tear sequence
f,axs=plt.subplots(1,3,figsize=(7.0,3.6));
for j,a in enumerate(axs):
 a.imshow(np.array(equal_rows[j])[:,None],cmap=ListedColormap(colors),vmin=0,vmax=len(colors)-1,aspect='auto',interpolation='nearest');a.set_title(f'刷新{j}',fontsize=20);a.set_yticks([0,47.5,119],['0','47/48','119']);a.set_xticks([]);a.axhline(47.5,c='white',lw=1.5)
 for y,ident in [(23,j),(83,j+1)]:a.text(0,y,chr(65+ident),color='white',ha='center',va='center',fontsize=20)
save(f,10,'相同60Hz生产频率但相位晚6ms，连续3次刷新均在47与48行之间分界')
# 11 render30 repeats
f,a=fig('30FPS与60Hz对齐：每张完整图重复两次',6.4,3.4);a.set(xlim=(-.5,6.5),ylim=(0,1),yticks=[],xticks=range(7),xlabel='显示刷新序号')
for i,k in enumerate(r30):a.add_patch(Rectangle((i-.44,.27),.88,.45,facecolor=colors[k],alpha=.85));a.text(i,.49,chr(65+k),color='white',ha='center',va='center',fontsize=22)
save(f,11,'30fps按刷新边界更新的实际序列A A B B C C D')
# 12 sync timeline fixed ready events
f,a=fig('同步：B就绪后等待下一刷新',6.4,3.9);a.set(xlim=(-.5,34.5),ylim=(-.4,2.4),yticks=[0,1,2],yticklabels=['读取源','就绪事件','刷新边界'],xlabel='时间（ms）',xticks=[0,6,16.667,25,33.333]);
for s in starts[:3]:a.axvline(float(s),c=GRAY,ls=':');a.scatter(float(s),2,c=GRAY,s=45)
a.scatter(6,1,c=ORANGE,s=80);a.text(6,1.23,'B',ha='center',color=ORANGE);a.plot([0,float(T)],[0,0],c=BLUE,lw=8);a.plot([float(T),34],[0,0],c=ORANGE,lw=8);a.text(8,.26,'A',ha='center',color=BLUE);a.text(25,.26,'B',ha='center',color=ORANGE);a.annotate('',xy=(float(T),.67),xytext=(6,.67),arrowprops=dict(arrowstyle='<->',color=GREEN,lw=2));a.text(11.3,.82,'等待10.67ms',color=GREEN,ha='center',fontsize=17);save(f,12,'同步边界等待单一B完成6ms到16.667ms，图与主模型一致')
# 13 slow rendering repeats
f,a=fig('新渲染帧来迟：同步会重复旧图',6.4,3.9);a.set(xlim=(-2,117),ylim=(-.5,2.4),yticks=[0,1],yticklabels=['扫描帧源','渲染就绪'],xlabel='时间（ms）');
for j,k in enumerate(slowseq):
 x=float(starts[j]);a.add_patch(Rectangle((x-.1,-.18),15,.36,facecolor=colors[k],edgecolor='none'));a.text(x+7.5,0,chr(65+k),color='white',ha='center',va='center',fontsize=18)
for i,t0 in enumerate(slow):a.scatter(float(t0),1,c=colors[i+1],s=70);a.text(float(t0),1.27,chr(66+i),ha='center',color=colors[i+1],fontsize=18)
save(f,13,'25/55/85ms慢就绪实际刷帧A A B B C C D')
# 14 queue policy sequence
f,a=fig('同样的就绪事件，FIFO与最新帧不同',6.4,4.5);a.set(xlim=(-.5,6.5),ylim=(-.6,1.7),yticks=[0,1],yticklabels=['最新帧','FIFO'],xticks=range(7),xlabel='显示刷新序号')
for y,seq in [(1,fifo),(0,latest)]:
 for i,k in enumerate(seq):a.add_patch(Rectangle((i-.43,y-.26),.86,.52,facecolor=colors[k],alpha=.90));a.text(i,y,chr(65+k),color='white',ha='center',va='center',fontsize=20)
save(f,14,'相同6/12/18/28/42/58/75/91ms就绪序列，FIFO与latest显示ID对照')
# 15 queue wait for actual displayed frames
f,a=fig('就绪到扫描开始：队列会改变等待时间',6.4,3.9);x=np.arange(1,9);a.plot(list(fw),[float(q) for q in fw.values()],'o-',c=BLUE,label='FIFO');a.scatter(list(lw),[float(q) for q in lw.values()],c=ORANGE,label='最新帧',s=48,zorder=4);a.set(xlabel='渲染帧ID（B=1）',ylabel='等待（ms）',xticks=x);a.legend(frameon=False,fontsize=15,loc='center right');a.grid(alpha=.2);save(f,15,'仅实际被选帧的就绪→扫描开始等待；latest丢弃B/D，FIFO观察期未展示H/I，无对应统计')
# 16 VRR ideal variable intervals
f,a=fig('VRR教学例：扫描起点跟随就绪时间',6.4,3.8);a.set(xlim=(-2,80),ylim=(-.5,1.65),yticks=[],xlabel='时间（ms）');
for i,s in enumerate(vstarts):a.add_patch(Rectangle((float(s),0),7,.45,facecolor=colors[i],alpha=.85));a.text(float(s)+3.5,.22,chr(65+i),color='white',ha='center',va='center',fontsize=17)
for s,e in zip(vstarts,vstarts[1:]):a.annotate('',xy=(float(e),.86),xytext=(float(s),.86),arrowprops=dict(arrowstyle='<->',color=GRAY,lw=1.4));a.text(float((s+e)/2),1.08,str(e-s),ha='center',fontsize=16)
a.set_xticks([0,10,22,36,54,71]);save(f,16,'48-120Hz假想范围内可变10/12/14/18/17ms周期，有效扫描固定7ms')
# 17 range boundaries
f,a=fig('可变刷新也有最短、最长周期',6.4,3.9);a.set(xlim=(-1,30),ylim=(-.55,1.6),yticks=[],xlabel='距离上次扫描开始的时间（ms）');a.axvspan(float(minT),float(maxT),color='#dcefdc');a.axvline(float(minT),color=GREEN,ls='--');a.axvline(float(maxT),color=GREEN,ls='--');a.scatter([5,28],[.4,.4],color=ORANGE,s=90);a.text(5,.68,'太早：5',ha='center',color=ORANGE,fontsize=17);a.text(28,.68,'太晚：28',ha='center',color=ORANGE,fontsize=17);a.text(float((minT+maxT)/2),1.17,'允许的下次开始范围',ha='center',color=GREEN,fontsize=17);a.set_xticks([0,5,float(minT),15,float(maxT),28],['0','5','8.33','15','20.83','28']);save(f,17,'假想48-120Hz范围导出的8.333到20.833ms周期，早晚边界事件')
# 18 random independent verification output rows
f,a=fig('80组时序与精确整数边界算法独立核对',6.4,3.8);a.plot(range(1,len(checks)+1),[q['height'] for q in checks],'o-',color=GREEN,ms=3,lw=1);a.set(xlabel='试验编号',ylabel='每组实际核对行数',yticks=[0,60,120,180,240]);a.grid(alpha=.15);a.text(.5,1.015,f'共{total}行，0不一致',transform=a.transAxes,ha='center',va='bottom',color=GREEN,fontsize=16);a.set_title('80组时序的独立验证',pad=26);save(f,18,'80组精确分数时间事件含等时切换，独立行来源核验全部一致')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
