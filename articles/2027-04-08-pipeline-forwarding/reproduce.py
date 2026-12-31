import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
title=font.copy();title.set_size(22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':18,'axes.unicode_minus':False})
B='#176a9b';O='#dd7737';P='#8055a2';G='#728794';D='#243749'
stages=['F','D','E','M','W'];colors=dict(F='#d1e6f1',D='#a9d8e9',E='#f2c88b',M='#d9c6e7',W='#c3e1c7',hold='#f0d7d3')
MASK=2**32-1
def add(d,a,b):return ('ADD',d,a,b)
def lw(d,a,off):return ('LW',d,a,off)
reg=[0]*32;reg[1:9]=[2,3,7,11,13,17,19,23];reg[31]=100
mem={100:29,104:41,108:53,112:67}
def src(inst):
 return [inst[2],inst[3]] if inst[0]=='ADD' else [inst[2]]
def sequential(code,r,m):
 r=r.copy()
 for op,d,a,b in code:
  val=(r[a]+r[b])&MASK if op=='ADD' else m[(r[a]+b)&MASK]
  if d:r[d]=val
 return r
def simulate(code,forward,r=reg,m=mem):
 r=r.copy();s={k:None for k in stages};pc=0;cyc=0;trace=[];events=[];holds=0;retired=0
 def fetch():
  nonlocal pc
  if pc==len(code):return None
  v={'i':pc,'ins':code[pc]};pc+=1;return v
 s['F']=fetch()
 while any(v is not None for v in s.values()):
  cyc+=1
  w=s['W'];mm=s['M'];e=s['E'];d=s['D'];f=s['F']
  if w:
   rd=w['ins'][1]
   if rd:r[rd]=w['value']
   retired+=1
  if e:
   ins=e['ins'];values=e['read'].copy();routes=[]
   for j,rs in enumerate(src(ins)):
    route='RF'
    if forward and rs:
     if mm and mm['ins'][1]==rs:
      assert mm['ins'][0]!='LW', 'load not ready at start of E'
      values[j]=mm['value'];route='E/M'
     elif w and w['ins'][1]==rs:
      values[j]=w['value'];route='M/W'
    routes.append(route)
   op,rd,a,b=ins
   if op=='ADD':e['value']=(values[0]+values[1])&MASK
   else:e['address']=(values[0]+b)&MASK
   events.append(dict(cycle=cyc,i=e['i'],source=src(ins),values=values,routes=routes,result=e.get('value'),address=e.get('address')))
  # M load value only becomes available at END of cycle
  if mm and mm['ins'][0]=='LW':mm['value']=m[mm['address']]
  hold=False
  if d:
   needed=set(src(d['ins']))-{0}
   if forward: hold=bool(e and e['ins'][0]=='LW' and e['ins'][1] in needed)
   else: hold=any(v and v['ins'][1] in needed for v in [e,mm])
   if not hold:d['read']=[r[z] for z in src(d['ins'])]
  trace.append(dict(cycle=cyc,stages={k:v['i'] if v else None for k,v in s.items()},hold=hold))
  if hold:
   holds+=1;s=dict(F=f,D=d,E=None,M=e,W=mm)
  else:s=dict(F=fetch(),D=f,E=d,M=e,W=mm)
 assert retired==len(code)
 return dict(cycles=cyc,holds=holds,regs=r,trace=trace,events=events)
ind=[add(9,1,2),add(10,3,4),add(11,5,6)]
dep=[add(9,1,2),add(10,9,3)]
load=[lw(9,31,0),add(10,9,3)]
gap=[lw(9,31,0),add(11,5,6),add(10,9,3)]
newest=[add(9,1,2),add(9,9,3),add(10,9,4)]
original=[lw(9,31,0),add(10,9,3),add(11,5,6)]
zero=[add(0,1,2),add(10,0,3)]
codes=dict(independent=ind,dependent=dep,load=load,gap=gap,newest=newest,original=original,zero=zero)
results={k:{m:simulate(v,m=='forward') for m in ('plain','forward')} for k,v in codes.items()}
for k,v in codes.items():
 for m in results[k]:assert results[k][m]['regs']==sequential(v,reg,mem)
rng=np.random.default_rng(822);trials=250;count=0
for _ in range(trials):
 seq=[]
 for j in range(int(rng.integers(1,50))):
  d=int(rng.integers(0,15))
  if rng.random()<.25:seq.append(lw(d,31,int(rng.choice([0,4,8,12]))))
  else:seq.append(add(d,int(rng.integers(0,15)),int(rng.integers(0,15))))
 for mode in [False,True]:
  res=simulate(seq,mode);assert res['regs']==sequential(seq,reg,mem);assert res['cycles']==len(seq)+4+res['holds']
 count+=len(seq)
# repeated blocks no cross-block dependencies: same destinations don't affect independent sources
sizes=[1,2,4,8,16,32]
scale=[]
for n in sizes:
 group=original*n
 scale.append(dict(blocks=n,instructions=len(group),plain=simulate(group,False)['cycles'],forward=simulate(group,True)['cycles'],scheduled=simulate(gap*n,True)['cycles']))
(ROOT/'results.json').write_text(json.dumps(dict(codes=codes,reg=reg,mem=mem,results=results,trials=trials,seed=822,random_instructions=count,scale=scale),indent=2))
meta=[]
def fig(t,s=(7.2,4.7)):
 f,a=plt.subplots(figsize=s,dpi=110,layout='constrained');a.set_title(t,fontproperties=title);return f,a
def save(f,n,role):
 p=ROOT/'assets'/f'{n:02}.png';f.savefig(p);plt.close(f)
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path=f'assets/{n:02}.png',type='原创程序仿真或结构示意',role=role,width=w,height=h,minimum_font_px=23))
def timeline(a,res,nrows,labels=None,maxcycles=None):
 t=res['trace'];N=maxcycles or len(t)
 for row in t:
  c=row['cycle']
  for k,i in row['stages'].items():
   if i is None:continue
   hold=row['hold'] and k in ['F','D']
   a.add_patch(Rectangle((c-.45,i-.37),.9,.74,fc=colors['hold' if hold else k],ec='white'))
   a.text(c,i,k+('*' if hold else ''),ha='center',va='center',fontsize=18)
 a.set(xlim=(.5,N+.5),ylim=(nrows-.5,-.6),xticks=range(1,N+1),yticks=range(nrows),yticklabels=labels or [f'I{i+1}' for i in range(nrows)],xlabel='周期')
 for sp in a.spines.values():sp.set_visible(False)
 a.tick_params(length=0)
def boxes(a,items):
 for x,y,label,c in items:
  a.add_patch(Rectangle((x,y),1.6,.73,facecolor=c,edgecolor=D,lw=1.5))
  a.text(x+.8,y+.365,label,ha='center',va='center',fontsize=18)
def canvas(a,x,y):a.set(xlim=x,ylim=y);a.axis('off')
# 1 two panels showing adjacent add repeated cycle difference
f,ax=plt.subplots(2,1,figsize=(7.2,5.4),dpi=110,layout='constrained');f.suptitle('下一条加法要用上一条的结果',fontproperties=title)
for a,mode,t in zip(ax,['plain','forward'],['无旁路：8周期','有旁路：6周期']):
 a.set_title(t,fontproperties=font);timeline(a,results['dependent'][mode],2,maxcycles=8)
save(f,1,'同两条相依加法使用旁路前后的真实仿真时序')
f,a=fig('一条指令依次经过五个阶段')
items=[(i*1.72,1,st+'\n'+label,colors[st]) for i,(st,label) in enumerate(zip(stages,['取指','译码','执行','访存','写回']))]
boxes(a,items);a.text(4.2,.25,'各阶段在相邻时钟周期推进',ha='center');canvas(a,(-.1,8.6),(0,2.1));save(f,2,'五级教学流水线各阶段的具体意义')
f,a=fig('三条互不依赖的指令可以重叠')
timeline(a,results['independent']['forward'],3);save(f,3,'独立指令理想填充与排空时序')
f,a=fig('读的值，来自上一条指令的写入')
boxes(a,[(.1,1.7,'x1=2',colors['D']),(2,1.7,'x2=3',colors['D']),(1.05,.6,'x9=5',colors['E']),(3.9,.6,'x3=7',colors['D']),(2.5,-.55,'x10=12',colors['E'])])
for start,end in [((.9,1.7),(1.55,1.33)),((2.8,1.7),(2.15,1.33)),((1.85,.6),(3.1,.18)),((4.7,.6),(3.7,.18))]:a.annotate('',end,start,arrowprops=dict(arrowstyle='->',lw=2,color=D))
canvas(a,(-.1,5.7),(-.8,2.6));save(f,4,'两条指令的数据流与具体数值')
f,a=fig('如果过早读寄存器，旧值还是0')
boxes(a,[(.1,1.5,'旧 x9=0',colors['D']),(2.3,1.5,'新 x9=5',colors['E']),(4.5,1.5,'x3=7',colors['D']),(0.3,.15,'错：7',colors['hold']),(3.3,.15,'对：12',colors['W'])])
a.annotate('',(.95,.88),(.95,1.5),arrowprops=dict(arrowstyle='->',lw=2));a.annotate('',(3.9,.88),(3.1,1.5),arrowprops=dict(arrowstyle='->',lw=2));a.text(3.1,-.37,'两边都加 x3',ha='center');canvas(a,(-.1,6.3),(-.6,2.5));save(f,5,'不处理RAW时提前读取旧值的具体反例')
f,a=fig('无旁路：D必须等到写回')
timeline(a,results['dependent']['plain'],2);save(f,6,'无旁路条件下译码保持和两周期暂停')
f,a=fig('同一个周期：先写回，再读')
boxes(a,[(.2,1.25,'W：x9=5',colors['W']),(3.1,1.25,'D：读 x9',colors['D'])])
a.annotate('',(3.1,1.62),(1.8,1.62),arrowprops=dict(arrowstyle='->',lw=2,color=O));a.text(2.4,.65,'周期5，读取5而不是0',ha='center');canvas(a,(0,5),(.3,2.2));save(f,7,'同周期寄存器先写后读规则')
f,a=fig('旁路：从阶段间暂存器直接取值')
boxes(a,[(.1,1.5,'E/M：5',colors['E']),(2.1,1.5,'M/W',colors['M']),(4.1,1.5,'D/E：旧值',colors['D']),(2.1,.15,'E：加7',colors['E'])])
a.annotate('',(2.9,.88),(.9,1.5),arrowprops=dict(arrowstyle='->',lw=3,color=O));a.annotate('',(2.1+1.6,.53),(4.9,1.5),arrowprops=dict(arrowstyle='->',lw=1.5,color=G,ls='--'));a.text(4.7,.62,'旧读值不用',ha='center',color=G);a.text(1.0,.62,'直接送5',color=O,ha='center');a.text(2.9,-.25,'12',ha='center',color=B);canvas(a,(-.1,5.9),(-.5,2.5));save(f,8,'EX产出被下一周期EX直接读取的旁路机制')
f,a=fig('有旁路：第二条指令不再等W')
timeline(a,results['dependent']['forward'],2);save(f,9,'依赖加法旁路后的无暂停时序')
f,a=fig('加载：执行阶段给的是地址')
boxes(a,[(.1,1.2,'E：100',colors['E']),(2.2,1.2,'M：29',colors['M']),(4.3,1.2,'W：29',colors['W'])])
for x in [1.7,3.8]:a.annotate('',(x+.5,1.56),(x,1.56),arrowprops=dict(arrowstyle='->',lw=2))
a.text(.9,.6,'地址',ha='center');a.text(3,.6,'读出的值',ha='center');a.text(5.1,.6,'写回值',ha='center');canvas(a,(-.1,6.1),(.3,2.3));save(f,10,'LW地址计算和数据读取的不同阶段')
f,a=fig('即使有旁路，加载后紧接加法仍要等')
timeline(a,results['load']['forward'],2);save(f,11,'load-use实际插入一个气泡')
f,a=fig('周期4：数据尚未到达')
boxes(a,[(.1,1.6,'M：读内存',colors['M']),(3.6,1.6,'E：需要值',colors['E']),(1.85,.25,'M/W：29',colors['M'])])
a.annotate('',(2.65,.98),(.9,1.6),arrowprops=dict(arrowstyle='->',lw=2,color=P));a.text(2.65,-.12,'周期4末才可用',ha='center');a.plot([1.7,3.6],[1.96,1.96],ls='--',color=O,lw=2);a.text(2.65,2.24,'不能及时通过',ha='center',color=O);canvas(a,(-.1,5.5),(-.4,2.65));save(f,12,'加载数据在该周期末才产生，下一周期才可旁路')
f,a=fig('把独立指令安排到等待的位置')
timeline(a,results['gap']['forward'],3,['LW','独立ADD','依赖ADD']);save(f,13,'独立加法填充load-use间隔后的实际零暂停时序')
f,a=fig('同三条指令，执行顺序不同')
vals=[results['original']['forward']['cycles'],results['gap']['forward']['cycles']];a.barh([1,0],vals,color=[O,B]);a.set(yticks=[1,0],yticklabels=['加载→依赖→独立','加载→独立→依赖'],xlabel='总周期（含填充排空）',xlim=(0,9))
for i,v in zip([1,0],vals):a.text(v+.1,i,str(v),va='center')
save(f,14,'重排独立指令使三条指令由8周期降为7周期')
f,a=fig('同寄存器连续写入：更新的值优先')
timeline(a,results['newest']['forward'],3,['写x9①','写x9②','读x9']);save(f,15,'连续写x9时两份候选同时存在的真实时序')
f,a=fig('周期5：两个候选，选择12')
boxes(a,[(.2,1.5,'M/W：5',colors['M']),(3.2,1.5,'E/M：12',colors['E']),(1.7,.1,'E：加11',colors['E'])])
a.annotate('',(2.5,.83),(1,1.5),arrowprops=dict(arrowstyle='->',lw=1.5,ls='--',color=G));a.annotate('',(2.5,.83),(4,1.5),arrowprops=dict(arrowstyle='->',lw=3,color=O));a.text(2.5,-.22,'结果 23',ha='center');canvas(a,(-.1,5.1),(-.5,2.4));save(f,16,'旁路选择最近生产者而非较旧的匹配值')
f,a=fig('三种策略的实际总周期')
xx=[s['instructions'] for s in scale]
for key,c,l in [('plain',O,'无旁路'),('forward',P,'有旁路'),('scheduled',B,'旁路＋重排')]:
 a.plot(xx,[s[key] for s in scale],'-o',color=c,label=l)
a.set(xlabel='指令条数',ylabel='总周期',xlim=(0,109));a.legend();
for key,c in [('plain',O),('forward',P),('scheduled',B)]:a.text(97,scale[-1][key],str(scale[-1][key]),color=c,va='center')
save(f,17,'重复独立三指令块的仿真周期数')
f,a=fig('处理器 x0 不会被写入')
timeline(a,results['zero']['forward'],2,['写x0','读x0']);save(f,18,'x0硬连零不产生有效RAW的真实边界时序')
(ROOT/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print([(k,[(m,v['cycles'],v['holds']) for m,v in z.items()]) for k,z in results.items()])
print(count,scale)
