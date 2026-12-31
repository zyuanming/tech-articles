from pathlib import Path
from itertools import combinations
import json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyArrowPatch
from matplotlib.font_manager import FontProperties
from PIL import Image
base=Path(__file__).resolve().parent
dest=base/'assets';dest.mkdir(exist_ok=True)
photo=base/'originals/photos/ram-module.jpg';assert hashlib.sha1(photo.read_bytes()).hexdigest()=='313553b165d98bec7f7d75a8b89e9bd717b8b255'
# Abstract command-service units: no hardware timing, no real mapping.
T={'A':4,'R':4,'P':4}
def run(reqs,closed_after=False):
 state={};time=0;events=[];lat=[];kind=[];snap=[]
 for i,(bank,row,col) in enumerate(reqs):
  start=time;prior=state.get(bank)
  def add(cmd):
   nonlocal time
   events.append([i,bank,row,col,cmd,time,time+T[cmd]])
   time+=T[cmd]
  if prior is None:kind.append('cold');add('A');state[bank]=row
  elif prior==row:kind.append('hit')
  else:kind.append('conflict');add('P');add('A');state[bank]=row
  add('R');lat.append(time-start);snap.append(dict(state))
  if closed_after:add('P');state[bank]=None
 return dict(events=events,lat=lat,kind=kind,snap=snap,total=time,last_read=next(e[-1] for e in reversed(events) if e[4]=='R'),commands={k:sum(e[4]==k for e in events) for k in T})
group=[(0,r,c) for r in [0,1] for c in range(4)]
alt=[(0,r,c) for c in range(4) for r in [0,1]]
twob=[(r,r,c) for c in range(4) for r in [0,1]]
g,a,b,closed=run(group),run(alt),run(twob),run(group,True)
assert g['total']==44 and a['total']==92 and b['total']==40 and closed['total']==96
hist={}
for chosen in combinations(range(8),4):
 seq=[0 if j in chosen else 1 for j in range(8)]
 cnt={0:0,1:0};req=[]
 for r in seq:req.append((0,r,cnt[r]));cnt[r]+=1
 out=run(req);sw=sum(p!=q for p,q in zip(seq,seq[1:]))
 assert out['total']==4+8*4+8*sw
 hist[sw]=hist.get(sw,0)+1
assert sum(hist.values())==70
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);titlefont=FontProperties(fname=font.get_file(),size=21)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#367b9f';orange='#ce6a31';green='#259887';gray='#d7dadd';purple='#8764a1'
meta=[]
def fig(title,x='',y='',height=4.8):
 f,a=plt.subplots(figsize=(7.2,height),layout='constrained');a.set_title(title,fontproperties=titlefont,pad=12);a.set_xlabel(x,fontproperties=font);a.set_ylabel(y,fontproperties=font);return f,a
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def save(f,num,role):
 p=dest/(f'{num:02}.png');f.savefig(p,dpi=100);plt.close(f)
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path='assets/'+p.name,width=w,height=h,role=role,type='原创教学状态/时序模型图',minimum_font_px=23))
def bank(a,opened=None,selected=None,closed=False):
 a.set_xlim(-.5,5.4);a.set_ylim(-.8,4.7);a.set_aspect('equal');a.axis('off')
 for r in range(3):
  for c in range(4):
   a.add_patch(Rectangle((c,3-r),.9,.9,facecolor=blue if opened==r else '#e1e5e7',edgecolor='white'))
   if selected==(r,c):a.add_patch(Rectangle((c,3-r),.9,.9,fill=False,edgecolor=orange,lw=4))
  text(a,4.05,3.45-r,'行'+str(r),va='center')
 for c in range(4):
  a.add_patch(Rectangle((c,.1),.9,.65,facecolor=blue if opened is not None else gray,edgecolor='white'))
  if selected is not None and selected[1]==c:
   a.add_patch(Rectangle((c,.1),.9,.65,fill=False,edgecolor=orange,lw=3))
  text(a,c+.45,4.2,str(c),ha='center')
 text(a,4.05,.43,'行缓冲',va='center')
 if opened is not None:
  for c in range(4):a.plot([c+.45,c+.45],[1,.75],color=blue,lw=2)
 if selected is not None:
  c=selected[1];a.annotate('',xy=(c+.45,-.62),xytext=(c+.45,.1),arrowprops=dict(arrowstyle='->',lw=2,color=orange))
def timelines(a,sim,y):
 for evt in sim['events']:
  i,bank,row,col,cmd,s,e=evt
  a.add_patch(Rectangle((s,y),e-s,.56,fc={'A':blue,'R':green,'P':orange}[cmd],ec='white'))
  text(a,(s+e)/2,y+.28,cmd,ha='center',va='center',color='white')
f,a0=fig('相同8次读取，模型代价不同','教学时间单位',height=4)
a0.barh([0,1],[a['total'],g['total']],color=[orange,blue]);a0.set_yticks([0,1],['交错','分组'],fontproperties=font)
for yy,ss in enumerate([a,g]):text(a0,ss['total']+1,yy,str(ss['total']),va='center')
a0.set_xlim(0,108);save(f,1,'相同访问集合仅改变顺序，实际模型计数44/92')
with Image.open(photo) as im:im.verify()
with Image.open(photo) as im:w,h=im.size
meta.append(dict(path='originals/photos/ram-module.jpg',width=w,height=h,role='实物DDR SDRAM模块及芯片封装',type='真实授权原照',minimum_font_px=None))
f,a0=fig('一个简化内存芯片分成多个bank',height=4.3);a0.axis('off');a0.set_xlim(0,6);a0.set_ylim(0,3.5)
for k in range(4):
 x=(k%2)*3+.25;y=1.8-(k//2)*1.5
 a0.add_patch(Rectangle((x,y),2.5,1.15,fc='#e4eaed',ec=blue,lw=2));text(a0,x+1.25,y+.82,'Bank '+str(k),ha='center')
 a0.add_patch(Rectangle((x+.18,y+.14),2.14,.33,fc=blue));text(a0,x+1.25,y+.305,'行缓冲',ha='center',va='center',color='white')
save(f,3,'芯片内部多个逻辑bank示意，各自有当前活动行')
f,a0=fig('一个bank里的行与列',height=4.8);bank(a0);save(f,4,'未打开行时的3×4逻辑单元及行缓冲')
f,a0=fig('ACT：打开第0行',height=4.8);bank(a0,opened=0);save(f,5,'ACT后第0行连接至感测缓冲，逻辑状态')
f,a0=fig('READ：只选择所需的一列',height=4.8);bank(a0,opened=0,selected=(0,1));save(f,6,'行已打开，选取第1列输出')
f,a0=fig('同一行的另一列直接读取',height=4.8);bank(a0,opened=0,selected=(0,3));save(f,7,'行命中时保持第0行打开，改读第3列')
f,a0=fig('PRE：关闭当前活动行',height=4.8);bank(a0);a0.add_patch(Rectangle((0,3),3.9,.9,fill=False,edgecolor=orange,lw=3,ls='--'));text(a0,0,-.5,'虚线：第0行已关闭');save(f,8,'PRE完成后bank返回可激活状态，不是实际电荷图')
f,a0=fig('ACT打开第1行，随后READ',height=4.8);bank(a0,opened=1,selected=(1,0));save(f,9,'换行后新行活动并选取目标列')
f,a0=fig('三种访问的抽象服务流程','教学时间单位',height=4)
for y,seq in [(0,'R'),(1,'AR'),(2,'PAR')]:
 t=0
 for cmd in seq:
  a0.add_patch(Rectangle((t,y),T[cmd],.65,fc={'A':blue,'R':green,'P':orange}[cmd],ec='white'));text(a0,t+2,y+.325,cmd,ha='center',va='center',color='white');t+=T[cmd]
a0.set_xlim(0,12);a0.set_ylim(-.2,3);a0.set_yticks([.32,1.32,2.32],['命中','未开行','冲突'],fontproperties=font);a0.set_xticks([0,4,8,12]);save(f,10,'行命中、无活动行、行冲突的模型服务成本')
f,a0=fig('同一组请求的两种排列','请求编号',height=4.1)
for y,req in [(1,group),(0,alt)]:
 for i,(_,r,c) in enumerate(req):
  a0.add_patch(Rectangle((i,y),.92,.66,fc=blue if r==0 else purple,ec='white'));text(a0,i+.46,y+.33,f'{r}:{c}',ha='center',va='center',color='white')
a0.set_xlim(0,8);a0.set_ylim(-.25,2);a0.set_xticks(range(8));a0.set_yticks([.33,1.33],['交错','分组'],fontproperties=font);save(f,11,'等多重集的行:列请求，仅顺序不同')
# timeline dense blocks: use normalized unit one rectangle per op; no tiny labels at phone, legend.
f,a0=fig('两个请求序列的模型命令时间轴','教学时间单位',height=4.4)
for y,sim in [(1,g),(0,a)]:
 for evt in sim['events']:
  cmd,s,e=evt[4:];a0.add_patch(Rectangle((s,y),e-s,.65,fc={'A':blue,'R':green,'P':orange}[cmd],ec='white'))
a0.set_xlim(0,96);a0.set_ylim(-.3,2);a0.set_yticks([.325,1.325],['交错','分组'],fontproperties=font)
handles=[Rectangle((0,0),1,1,fc=c,label=label) for label,c in [('ACT',blue),('READ',green),('PRE',orange)]]
a0.legend(handles=handles,ncol=3,loc='upper right',prop=FontProperties(fname=font.get_file(),size=16));save(f,12,'所有模型命令在串行时钟上的实际排布')
f,a0=fig('每次读取累计花掉多少时间','已完成请求','教学时间单位')
for sim,c,label in [(g,blue,'分组'),(a,orange,'交错')]:a0.plot(np.arange(1,9),np.cumsum(sim['lat']),marker='o',lw=3,color=c,label=label)
a0.legend(prop=font);a0.set_xticks([1,2,4,6,8]);save(f,13,'每次请求完成时的实际模拟累计代价')
f,a0=fig('活跃行切换次数决定多余工作','命令种类','发生次数')
rr=np.arange(3);a0.bar(rr-.18,[g['commands'][k] for k in ['A','R','P']],.36,color=blue,label='分组');a0.bar(rr+.18,[a['commands'][k] for k in ['A','R','P']],.36,color=orange,label='交错');a0.set_xticks(rr,['ACT','READ','PRE']);a0.set_ylim(0,10.5);a0.legend(ncol=2,loc='upper center',prop=font);save(f,14,'相同READ数，ACT/PRE数不同')
f,a0=fig('70种行排列的完整穷举','换行次数','排列数')
xs=sorted(hist);a0.bar(xs,[hist[x] for x in xs],color=green);a0.set_xticks(xs)
for x in xs:text(a0,x,hist[x]+.5,str(hist[x]),ha='center')
a0.set_ylim(0,max(hist.values())+4);save(f,15,'四个0和四个1的70种行序列，按实际切换数归组')
f,a0=fig('两个bank分别记住活动行','查询完成编号','Bank编号')
for i,st in enumerate(b['snap']):
 for bk in [0,1]:
  val=st.get(bk);a0.add_patch(Rectangle((i,bk),.88,.7,fc=gray if val is None else blue if val==0 else purple,ec='white'));text(a0,i+.44,bk+.35,'—' if val is None else str(val),ha='center',va='center',color='black' if val is None else 'white')
a0.set_xlim(0,8);a0.set_ylim(-.2,2);a0.set_xticks(range(8));a0.set_yticks([.35,1.35],[0,1]);save(f,16,'抽象双bank交错读取保留各自活动行，无并行硬件假设')
f,a0=fig('开放行与每次关闭的代价对照','教学时间单位',height=4)
values=[g['total'],closed['last_read'],closed['total']]
a0.barh([0,1,2],values,color=[blue,orange,gray]);a0.set_yticks([0,1,2],['开放行','末次读完','再关闭'],fontproperties=font)
for j,v in enumerate(values):text(a0,v+1,j,str(v),va='center')
a0.set_xlim(0,112);save(f,17,'同一分组请求使用关闭行策略时的末次读完和闭合尾部')
res={'numpy':np.__version__,'costs':T,'requests':{'group':group,'alternate':alt,'two_bank':twob},'group':g,'alternate':a,'two_bank':b,'closed_after_group':closed,'hist_switch_count':hist}
(base/'results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
