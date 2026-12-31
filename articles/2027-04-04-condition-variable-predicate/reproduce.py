from pathlib import Path
from threading import Condition,Event,Thread
from collections import deque
import json,sys
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
base=Path(__file__).resolve().parent;assets=base/'assets';assets.mkdir(exist_ok=True)
# No sleep, no timing benchmark. Events coordinate predictable scenarios.
# Concurrent queue accesses and trace appends are protected by the condition lock; final checks follow join.
def require(e):
 if not e.wait(5):raise RuntimeError('coordination timeout; trial is not a result')
def finish(ts):
 for t in ts:
  t.join(5)
  if t.is_alive():raise RuntimeError('join timeout; trial is not a result')
def run_two(mode):
 cv=Condition();q=deque();ready=set();ready_all=Event();again=Event();trace=[];out=[]
 def log(w,event,token=None):trace.append(dict(who=w,event=event,queue=list(q),token=token))
 def worker(w):
  with cv:
   ready.add(w);log(w,'enter')
   if len(ready)==2:ready_all.set()
   if mode=='if':
    if not q:
     log(w,'wait');cv.wait();log(w,'return')
    # Diagnostic guard avoids actually performing invalid pop.
    if not q:log(w,'empty_guard');out.append((w,'empty'));return
   else:
    waits=0
    while not q:
     waits+=1;log(w,'wait')
     if waits==2:again.set()
     cv.wait();log(w,'return')
   token=q.popleft();log(w,'consume',token);out.append((w,token))
 ts=[Thread(target=worker,args=(w,),daemon=True) for w in ['C1','C2']]
 for t in ts:t.start()
 require(ready_all)
 with cv:
  q.append('A');log('P','append','A');cv.notify_all();log('P','notify_all')
 if mode=='while':
  require(again)
  with cv:q.append('B');log('P','append','B');cv.notify_all();log('P','notify_all')
 finish(ts)
 expected=['A','empty'] if mode=='if' else ['A','B'];assert sorted(x[1] for x in out)==sorted(expected)
 return dict(mode=mode,trace=trace,out=out,waits=sum(e['event']=='wait' for e in trace),returns=sum(e['event']=='return' for e in trace),consumes=sum(e['event']=='consume' for e in trace),empty_guards=sum(e['event']=='empty_guard' for e in trace))
def run_empty_notification():
 cv=Condition();q=deque();ready=Event();again=Event();trace=[]
 def log(w,event):trace.append(dict(who=w,event=event,queue=list(q)))
 def w():
  with cv:
   count=0
   while not q:
    count+=1;log('C','wait')
    if count==1:ready.set()
    else:again.set()
    cv.wait();log('C','return')
   q.popleft();log('C','consume')
 t=Thread(target=w,daemon=True);t.start();require(ready)
 with cv:cv.notify_all();log('P','notify_all')
 require(again)
 with cv:q.append('A');log('P','append');cv.notify_all();log('P','notify_all')
 finish([t]);assert sum(e['event']=='wait' for e in trace)==2;return trace
def early():
 cv=Condition();q=deque();trace=[]
 with cv:q.append('A');trace.append(dict(event='append',queue=list(q)));cv.notify_all();trace.append(dict(event='notify_all_no_waiter',queue=list(q)))
 def w():
  with cv:
   cv.wait_for(lambda:bool(q));trace.append(dict(event='predicate_true',queue=list(q)));q.popleft();trace.append(dict(event='consume',queue=list(q)))
 t=Thread(target=w,daemon=True);t.start();finish([t]);assert not q;return trace
bad=[run_two('if') for _ in range(24)];good=[run_two('while') for _ in range(24)]
noitem=[run_empty_notification() for _ in range(12)];early_trials=[early() for _ in range(12)]
# abstract independent enumeration of the two return orders under one-item notify_all.
abstract=[]
for order in [('C1','C2'),('C2','C1')]:
 for mode in ['if','while']:
  q=1;steps=[]
  for c in order:
   if q:q-=1;steps.append([c,'consume',q])
   else:steps.append([c,'empty_guard' if mode=='if' else 'wait_again',q])
  if mode=='while':steps.extend([['P','append_B',1],[order[1],'consume_B',0]])
  abstract.append(dict(order=order,mode=mode,steps=steps))
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);tf=FontProperties(fname=font.get_file(),size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#367b9f';green='#259887';orange='#ce6a31';gray='#dce3e6';purple='#8764a1';dark='#263c49'
meta=[]
def fg(title,sz=(7.2,4.6)):
 f,a=plt.subplots(figsize=sz,layout='constrained');a.set_title(title,fontproperties=tf,pad=12);return f,a
def save(f,num,role):
 path=assets/f'{num:02}.png';f.savefig(path,dpi=110);plt.close(f)
 with Image.open(path) as im:im.verify()
 with Image.open(path) as im:w,h=im.size
 meta.append(dict(path='assets/'+path.name,type='原创线程实验/状态教学图',role=role,width=w,height=h,minimum_font_px=23))
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def box(a,x,y,w,h,s,c=gray,tc='black'):
 a.add_patch(Rectangle((x,y),w,h,fc=c,ec='white'));text(a,x+w/2,y+h/2,s,ha='center',va='center',color=tc)
def diagram(a,w=8,h=3):a.axis('off');a.set_xlim(0,w);a.set_ylim(0,h)
def arrow(a,p,q,c=blue):a.annotate('',q,p,arrowprops=dict(arrowstyle='->',color=c,lw=2))
f,a=fg('两人醒来，队列却只放了一份任务');a.bar([0,1,2],[2,1,1],color=[blue,green,orange]);a.set_xticks([0,1,2],['wait返回','成功消费','空队列拦截'],fontproperties=font);a.set_ylim(0,2.6);a.set_ylabel('一次真实if实验中的次数')
for i,v in enumerate([2,1,1]):text(a,i,v+.1,str(v),ha='center')
save(f,1,'真实if实验中的返回、消费和空队列保护诊断')
f,a=fg('条件不是通知：条件是队列有任务',(7.2,3.8));diagram(a)
box(a,.5,1.5,2.5,.78,'队列为空',gray);box(a,5,1.5,2.5,.78,'队列有 A',green,'white');arrow(a,(3,1.9),(4.95,1.9));text(a,4,2.35,'生产者入队',ha='center');text(a,1.75,.76,'predicate=false',ha='center');text(a,6.25,.76,'predicate=true',ha='center');save(f,2,'共享队列谓词随真实队列状态变化')
f,a=fg('同一把锁保护队列与谓词',(7.2,4.2));diagram(a)
box(a,.3,2,2.1,.6,'生产者',blue,'white');box(a,5.6,2,2.1,.6,'消费者',green,'white');box(a,3.05,1,1.9,.7,'同一把锁',orange,'white');box(a,3.05,.2,1.9,.6,'队列',gray)
arrow(a,(2.4,2.2),(3.1,1.65));arrow(a,(5.6,2.2),(4.9,1.65));arrow(a,(4,1),(4,.78));save(f,3,'生产者与消费者使用同一Condition关联锁检查和修改队列')
f,a=fg('等待前持锁，等待时释放，返回时重新持锁',(7.2,4.1));diagram(a,w=8,h=3)
for x,t,c in [(0.1,'持锁\n检查',blue),(2.8,'wait\n释放锁并等待',gray),(5.5,'重新持锁\n返回',green)]:
 box(a,x,1.1,2.4,1.1,t,c,'white' if c!=gray else 'black')
 if x<5:arrow(a,(x+2.4,1.65),(x+2.68,1.65))
save(f,4,'Condition.wait锁状态与返回前重取锁的阶段')
f,a=fg('notify_all并不会释放生产者的锁',(7.2,4.3));diagram(a)
box(a,.2,1.65,7.6,.56,'生产者仍持有锁',blue,'white')
for x,t in [(1,'加 A'),(3.8,'notify_all'),(7.8,'释放锁')]:text(a,x,2.5,t,ha='center')
arrow(a,(3.8,1.63),(3.8,.75),orange);box(a,2.5,.18,2.6,.55,'消费者可被唤醒',gray);save(f,5,'通知动作在生产者持锁区内；消费者返回前需重新拿锁')
f,a=fg('notify_all前：两位消费者都在等待',(7.2,4.1));diagram(a)
box(a,.25,1.55,3,.65,'C1：等待',gray);box(a,.25,.55,3,.65,'C2：等待',gray);box(a,4.8,1.05,2.7,.68,'队列：空',blue,'white');save(f,6,'两个消费者初始队列空且已开始wait')
def traceplot(a,tr,title=None):
 who=['P','C1','C2'];a.set_xlim(-.6,len(tr)-.35);a.set_ylim(-.55,2.6);a.set_yticks([2,1,0],who,fontproperties=font);a.set_xlabel('事件序号（非时间刻度）');a.set_xticks(range(len(tr)),[str(i) for i in range(len(tr))],fontsize=13)
 for i,e in enumerate(tr):
  y=2-who.index(e['who']);c=orange if e['event']=='empty_guard' else gray if e['event']=='wait' else green if e['event']=='consume' else blue
  a.scatter(i,y,c=c,s=95,zorder=5)
  a.plot([i,i],[-.3,y],color='#e5e5e3',lw=.7,zorder=1)
 # readable legend not dense labels
 from matplotlib.lines import Line2D
 leg=[Line2D([],[],marker='o',ls='',color=c,label=l) for c,l in [(gray,'wait'),(blue,'其他事件'),(green,'取任务'),(orange,'空队列')]]
 a.legend(handles=leg,prop=FontProperties(fname=font.get_file(),size=14),ncol=4,loc='upper center',bbox_to_anchor=(.5,-.20))
f,a=fg('真实if实验：一人拿到A，另一人发现空',(7.2,4.8));traceplot(a,bad[0]['trace']);save(f,7,'真实单次if线程事件轨迹，序号不表示时间')
f,a=fg('第一位恢复后消费，第二位恢复时已空');tr=bad[0]['trace'];a.step(range(len(tr)),[len(e['queue']) for e in tr],where='post',color=blue,lw=3);a.scatter(range(len(tr)),[len(e['queue']) for e in tr],c=blue,s=30);a.set_xlabel('真实事件序号（非时间）');a.set_ylabel('队列任务数');a.set_yticks([0,1]);save(f,8,'同一次if轨迹的实际队列长度')
f,a=fg('if：返回后，原先的判断已经无效',(7.2,4.4));diagram(a)
for x,t,c in [(.1,'队列为空',gray),(2.8,'wait返回',blue),(5.5,'队列仍空',orange)]:box(a,x,1.2,2.4,.8,t,c,'white' if c!=gray else 'black')
arrow(a,(2.5,1.6),(2.77,1.6));arrow(a,(5.2,1.6),(5.47,1.6));text(a,4,.5,'防护检查阻止非法取空队列',ha='center');save(f,9,'if失效逻辑示意，程序用诊断保护代替非法popleft')
f,a=fg('while：每次返回后重新检查谓词',(7.2,4.4));diagram(a)
box(a,.3,1.3,2.5,.75,'检查：队列空？',blue,'white');box(a,5.1,1.3,2.5,.75,'wait',gray);arrow(a,(2.8,1.7),(5,1.7));text(a,3.9,2.05,'是',ha='center');arrow(a,(5.1,1.23),(2.8,1.23),orange);text(a,4,.88,'返回后重查',ha='center');arrow(a,(1.55,1.26),(1.55,.75),green);text(a,.9,.92,'否',ha='center');box(a,.3,.1,2.5,.6,'取任务',green,'white');save(f,10,'循环谓词控制流：空则wait、返回后重查，非空才消费')
f,a=fg('真实while实验：空了就再等一次',(7.2,4.8));traceplot(a,good[0]['trace']);save(f,11,'真实while实验的所有线程事件，两个任务分别被消耗')
f,a=fg('while的任务数：A与B各消费一次');tr=good[0]['trace'];a.step(range(len(tr)),[len(e['queue']) for e in tr],where='post',color=green,lw=3);a.scatter(range(len(tr)),[len(e['queue']) for e in tr],c=green,s=25);a.set_xlabel('实际事件序号（非时间）');a.set_ylabel('队列任务数');a.set_yticks([0,1]);save(f,12,'真实while实验队列状态：等待后第二次入队完成')
f,a=fg('空队列下主动通知：返回也不等于有货',(7.2,4.4));tr=noitem[0];a.axis('off');a.set_xlim(-.3,len(tr)+.2);a.set_ylim(0,2.6)
for i,e in enumerate(tr):
 t={'wait':'等','return':'回','notify_all':'通知','append':'入队','consume':'取'}[e['event']];box(a,i+.04,1,.92,.8,t,orange if e['event']=='notify_all' else green if e['event']=='consume' else gray)
 text(a,i+.5,.63,str(len(e['queue'])),ha='center')
text(a,len(tr)/2,.15,'下方数字：事件后队列项数',ha='center');save(f,13,'真实无物品通知案例事件，确实wait两次，不宣称OS自发虚假唤醒')
f,a=fg('生产者先入队：通知不是可储存的令牌',(7.2,4.1));diagram(a)
box(a,.3,1.8,3,.65,'先入队 A 并通知',blue,'white');box(a,4.7,1.8,3,.65,'后来消费者',green,'white');arrow(a,(3.3,2.1),(4.6,2.1));box(a,4.7,.65,3,.65,'直接取 A',green,'white');arrow(a,(6.2,1.8),(6.2,1.35));text(a,1.8,.9,'当时无等待者',ha='center');save(f,14,'真实早到通知试验有任务时wait_for直接返回，不需要信号积累')
f,a=fg('另外一种错误：把检查与等待拆开',(7.2,4.3));diagram(a)
for x,t,c in [(.1,'C检查空',gray),(2.8,'P放入A并通知',orange),(5.5,'C才去wait',blue)]:box(a,x,1.2,2.4,.8,t,c,'white' if c!=gray else 'black')
arrow(a,(2.5,1.6),(2.77,1.6));arrow(a,(5.2,1.6),(5.47,1.6));text(a,4,.5,'概念时序：若无后续通知，可能一直等',ha='center');save(f,15,'抽象反例：检查和等待之间有缺口导致错过通知，未实际制造死锁')
f,a=fg('可退出的等待条件：任务或结束',(7.2,4.4));diagram(a)
box(a,.3,1.5,2.8,.8,'队列非空？',green,'white');box(a,4.9,1.5,2.8,.8,'已关闭？',orange,'white');box(a,2.6,.3,2.8,.8,'任一为真则不等',blue,'white');arrow(a,(1.7,1.5),(3.2,1.1));arrow(a,(6.3,1.5),(4.8,1.1));save(f,16,'另一类应用谓词：任务可用或关闭标志，同锁维护')
f,a=fg('两组各24次真实实验汇总');xx=np.arange(2);w=.27
for i,(key,label,c) in enumerate([('consumes','消费',green),('empty_guards','空队列拦截',orange),('waits','wait调用',blue)]):
 vals=[sum(r[key] for r in bad),sum(r[key] for r in good)];a.bar(xx+(i-1)*w,vals,w,label=label,color=c)
 for j,v in enumerate(vals):text(a,j+(i-1)*w,v+1.8,str(v),ha='center')
a.set_xticks(xx,['if（24次）','while（24次）'],fontproperties=font);a.set_ylabel('事件累计数');a.set_ylim(0,86);a.legend(prop=font,loc='upper left');save(f,17,'if/while各24次真实线程运行的消费数、诊断拦截数及wait次数')
f,a=fg('两种恢复先后都存在同样的逻辑问题',(7.2,4.3));diagram(a,w=8,h=3)
for y,order in [(1.8,('C1','C2')),(.65,('C2','C1'))]:
 box(a,.25,y,1.7,.65,order[0],green,'white');box(a,2.6,y,1.8,.65,'取 A',green,'white');box(a,4.95,y,1.3,.65,order[1],blue,'white');box(a,6.25,y,1.55,.65,'队列空',orange,'white');arrow(a,(1.95,y+.32),(2.55,y+.32));arrow(a,(4.4,y+.32),(4.9,y+.32))
save(f,18,'独立抽象枚举两种消费者恢复顺序，第二个都见空而非固定哪一线程')
res={'python':sys.version,'if_trials':bad,'while_trials':good,'no_item_notification':noitem,'early_notification':early_trials,'abstract_orders':abstract,'totals':{k:{field:sum(r[field] for r in z) for field in ['consumes','empty_guards','waits','returns']} for k,z in [('if',bad),('while',good)]}}
(base/'results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print(sys.version,res['totals'],bad[0]['trace'],good[0]['trace'],noitem[0],early_trials[0])
