"""Single-thread bounded FIFO ring variants, independent deque oracle, and figures."""
from pathlib import Path
from collections import deque
import sys,random,json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
from PIL import Image
P=Path(__file__).resolve().parent;O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';assert Path(font).exists()
font_manager.fontManager.addfont(font);plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
BLUE='#176b91';ORANGE='#a75c28';GREEN='#24795b';RED='#a43b44';GRAY='#687682';PURPLE='#80579a'
class CountRing:
 def __init__(self,n):
  assert n>0;self.n=n;self.buf=[None]*n;self.r=self.w=self.count=0
 def put(self,v):
  if self.count==self.n:return False
  self.buf[self.w]=v;self.w=(self.w+1)%self.n;self.count+=1;return True
 def get(self):
  if self.count==0:return False,None
  v=self.buf[self.r];self.r=(self.r+1)%self.n;self.count-=1;return True,v
 def snapshot(self):
  ix=[(self.r+i)%self.n for i in range(self.count)]
  assert self.w==(self.r+self.count)%self.n and 0<=self.count<=self.n
  return {'buf':self.buf.copy(),'read':self.r,'write':self.w,'count':self.count,'valid_indices':ix,'fifo':[self.buf[i] for i in ix]}
class GapRing:
 def __init__(self,n):
  assert n>=2;self.n=n;self.buf=[None]*n;self.r=self.w=0
 def put(self,v):
  new=(self.w+1)%self.n
  if new==self.r:return False
  self.buf[self.w]=v;self.w=new;return True
 def get(self):
  if self.r==self.w:return False,None
  v=self.buf[self.r];self.r=(self.r+1)%self.n;return True,v
 def snapshot(self):
  count=(self.w-self.r+self.n)%self.n;ix=[(self.r+i)%self.n for i in range(count)]
  return {'buf':self.buf.copy(),'read':self.r,'write':self.w,'count':count,'valid_indices':ix,'fifo':[self.buf[i] for i in ix]}
class SeqRing:
 def __init__(self,n):
  assert n>0;self.n=n;self.buf=[None]*n;self.r=self.w=0
 def put(self,v):
  if self.w-self.r==self.n:return False
  self.buf[self.w%self.n]=v;self.w+=1;return True
 def get(self):
  if self.w==self.r:return False,None
  v=self.buf[self.r%self.n];self.r+=1;return True,v
 def snapshot(self):
  count=self.w-self.r;ix=[(self.r+i)%self.n for i in range(count)]
  assert 0<=count<=self.n
  return {'buf':self.buf.copy(),'read':self.r%self.n,'write':self.w%self.n,'read_seq':self.r,'write_seq':self.w,'count':count,'valid_indices':ix,'fifo':[self.buf[i] for i in ix]}
class Linear:
 def __init__(self,n):self.buf=[None]*n;self.r=self.w=0
 def put(self,v):
  if self.w==len(self.buf):return False
  self.buf[self.w]=v;self.w+=1;return True
 def get(self):
  if self.r==self.w:return False,None
  v=self.buf[self.r];self.r+=1;return True,v
 def snapshot(self):return {'buf':self.buf.copy(),'read':self.r,'write':self.w,'count':self.w-self.r,'valid_indices':list(range(self.r,self.w)),'fifo':self.buf[self.r:self.w]}
def run(r,ops):
 out=[{'op':'初始','result':None,**r.snapshot()}]
 for op,v in ops:
  result=r.put(v) if op=='put' else r.get()
  out.append({'op':op,'value':v,'result':result,**r.snapshot()})
 return out
ops=[('put',v) for v in 'ABCDE']+[('put','X')]+[('get',None)]*3+[('put',v) for v in 'FGH']+[('put','Y')]+[('get',None)]*6
main=run(CountRing(5),ops);seq=run(SeqRing(5),ops)
assert main[12]['fifo']==list('DEFGH') and main[12]['buf']==list('FGHDE') and main[12]['read']==main[12]['write']==3
assert main[18]['fifo']==[] and main[18]['read']==main[18]['write']==3
assert [main[i]['result'][1] for i in range(14,19)]==list('DEFGH') and main[19]['result']==(False,None)
linear=run(Linear(5),ops[:10]);assert linear[-1]['result']==False
gap=run(GapRing(5),[('put',v) for v in 'ABCDE']+[('get',None)]*2+[('put',v) for v in 'FG'])
assert gap[4]['count']==4 and gap[5]['result']==False and gap[-1]['fifo']==list('CDFG')
# A separate cross-boundary group writes E,F,G at positions 4,0,1.
bulk=run(CountRing(5),[('put',v) for v in 'ABCD']+[('get',None)]*2+[('put',v) for v in 'EFG'])
before=bulk[6];assert before['write']==4 and before['count']==2
after=bulk[-1];assert after['fifo']==list('CDEFG')
pieces=[min(3,5-before['write']),3-min(3,5-before['write'])]
assert pieces==[1,2]
# Compare equal logical capacities across implementations.
rng=random.Random(20261231);tests=[]
for cap in [1,2,5,8]:
 rings=[CountRing(cap),GapRing(cap+1),SeqRing(cap)];q=deque();success_put=success_get=blocked_put=blocked_get=0;wraps=[0,0,0];steps=5000
 for i in range(steps):
  put=rng.random()<.54;v=i
  if put:
   expected=len(q)<cap
   if expected:q.append(v);success_put+=1
   else:blocked_put+=1
  else:
   expected=(True,q.popleft()) if q else (False,None)
   if expected[0]:success_get+=1
   else:blocked_get+=1
  for j,r in enumerate(rings):
   old=r.snapshot();actual=r.put(v) if put else r.get();new=r.snapshot()
   assert actual==expected and new['fifo']==list(q) and new['count']==len(q)
   wraps[j]+=int((put and actual and old['write']==r.n-1 and new['write']==0) or ((not put) and actual[0] and old['read']==r.n-1 and new['read']==0))
 tests.append({'logical_capacity':cap,'physical_slots':[cap,cap+1,cap],'steps':steps,'success_put':success_put,'success_get':success_get,'blocked_put':blocked_put,'blocked_get':blocked_get,'wrap_counts':wraps,'final_len':len(q),'mismatch':0})
# Reject vs overwrite, actual bounded deque behavior for contrast only.
reject=CountRing(5);[reject.put(x) for x in 'ABCDE'];accepted=reject.put('F')
overwrite=deque('ABCDE',maxlen=5);overwrite.append('F')
# Counted concrete moves when repeatedly draining a simple list and ring.
a=list(range(8));moves=[]
for _ in range(8):
 moves.append(len(a)-1);a.pop(0)
R={'versions':{'python':sys.version.split()[0],'numpy':np.__version__,'matplotlib':matplotlib.__version__},'main':main,'seq':seq,'linear':linear,'one_slot':gap,'bulk':bulk,'bulk_pieces':pieces,'random_seed':20261231,'random_tests':tests,'total_operations':sum(x['steps'] for x in tests),'total_variant_checks':3*sum(x['steps'] for x in tests),'policy':{'reject_accepted':accepted,'reject_fifo':reject.snapshot()['fifo'],'overwrite_fifo':list(overwrite)},'drain_list_moves':moves,'drain_ring_moves':0,'mod_mask':{'n5_mod':[i%5 for i in range(10)],'n5_mask':[i&4 for i in range(10)],'n8_equal':all(i%8==i&7 for i in range(128))}}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(json.dumps({'main':main,'gap':gap,'bulk':bulk,'tests':tests,'policy':R['policy'],'moves':moves},ensure_ascii=False,indent=2))
meta=[]
def fig(title,x='',y='',size=(6,4.2)):
 f,a=plt.subplots(figsize=size);a.set(xlabel=x,ylabel=y);a.set_title(title,pad=12);a.grid(alpha=.15);return f,a
def blank(title,size=(6,3.5),ylim=(0,1)):
 f,a=fig(title,size=size);a.set(xlim=(0,1),ylim=ylim);a.axis('off');return f,a
def end(f,i,role):
 f.tight_layout(pad=.8);p=O/f'{i:02}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
 with Image.open(p) as im:im.load();meta.append({'path':'assets/'+p.name,'width':im.width,'height':im.height,'role':role,'type':'原创实际单线程程序状态图','minimum_font_px':33})
def arr(a,p,q,c=GRAY):
 a.annotate('',xy=q,xytext=p,arrowprops={'arrowstyle':'->','color':c,'lw':2.2})
def cells(a,vals,valid,yy=.5,x0=.12,w=.76,h=.19,labels=True,colors=None):
 n=len(vals);step=w/n
 for i,v in enumerate(vals):
  x=x0+i*step
  c=colors.get(i,BLUE) if colors else BLUE
  a.add_patch(Rectangle((x,yy-h/2),step-.012,h,facecolor='#e7f2f4' if i in valid else '#f5f5f5',edgecolor=c if i in valid else '#aeb7bd',lw=2))
  a.text(x+(step-.012)/2,yy,'—' if v is None else str(v),ha='center',va='center',color=c if i in valid else GRAY,fontsize=23)
  if labels:a.text(x+(step-.012)/2,yy+h/2+.07,str(i),ha='center',va='center',color=GRAY,fontsize=17)
 return [x0+i*step+(step-.012)/2 for i in range(n)]
def state(a,v,y=.53,count_label=None):
 xs=cells(a,v['buf'],v['valid_indices'],yy=y);r=v['read'];w=v['write'];n=len(xs)
 if r<n:arr(a,(xs[r],y-.28),(xs[r],y-.12),GREEN)
 if w<n:arr(a,(xs[w],y+.31),(xs[w],y+.20),ORANGE)
 # label read/write outside the arrays for pointer overlap
 a.text(xs[r],y-.36,f"R={r}",color=GREEN,fontsize=17,ha='center');a.text(xs[w],y+.39,f"W={w}",color=ORANGE,fontsize=17,ha='center')
 a.text(.95,.05,count_label or f"count={v['count']}",color=BLUE,ha='right',fontsize=17)
# 01 actual final arrays and logical queue
f,a=blank('数组没搬家，读取顺序却跨过末尾',size=(6,4.0));v=main[12]
a.text(.05,.93,'实际数组下标',color=GRAY);cells(a,v['buf'],v['valid_indices'],yy=.62)
a.text(.05,.37,'实际读出次序',color=GRAY);cells(a,v['fifo'],range(5),yy=.19,labels=False)
end(f,1,'跨界后实际数组FGHDE与FIFO顺序DEFGH')
# 02 linear blocked
f,a=blank('不回头的数组：明明有空位却写不了',size=(6,4.1));v=linear[-1];cells(a,v['buf'],v['valid_indices'],yy=.60)
a.text(.12,.38,'前三格已读出（灰色）',fontsize=17,color=GRAY);a.text(.12,.15,'W = 5，写入 F 被拒绝',color=RED);end(f,2,'线性指针模式在尾部失败但前面空闲')
# 03 modulo map
f,a=fig('取余：写到最后一格就回到0','成功写入序号（从0起）','物理下标');z=np.arange(10);a.step(z,z%5,where='mid',c=GREEN,lw=2.4);a.scatter(z,z%5,c=GREEN,s=60);a.set(xticks=z,yticks=range(5));end(f,3,'物理槽号由成功写入序号 mod 5 得到')
# 04 initial empty state
f,a=blank('空队列：读写指针都指向0');state(a,main[0]);end(f,4,'初始两个下标同一位置且计数0')
# 05 3 pushes
f,a=blank('写入 A、B、C 后，W指向下一空位');state(a,main[3]);end(f,5,'写指针移动到槽3，读指针还在0')
# 06 full
f,a=blank('写满五格，W又回到0');state(a,main[5]);end(f,6,'满状态R=W=0但计数5')
# 07 read three
f,a=blank('读出 A、B、C 后，旧值仍在槽中');state(a,main[9]);end(f,7,'读取推进R，灰色旧值不再是有效排队元素')
# 08 write F at beginning
f,a=blank('重新使用最前面的槽：写入 F');state(a,main[10]);end(f,8,'W从0前进，F覆盖旧A槽不挪动D/E')
# 09 compare full and empty identical index
f,a=blank('R=W=3：满和空都可能发生',size=(6,4.4))
for yy,v,label in [(.70,main[12],'满：count = 5'),(.25,main[18],'空：count = 0')]:
 a.text(.05,yy+.22,label,color=BLUE if v['count'] else GRAY,fontsize=18);cells(a,v['buf'],v['valid_indices'],yy=yy,labels=False)
a.text(.5,.04,'两个下标相同，计数却不同',ha='center',fontsize=17,color=GRAY);end(f,9,'同一对r=w=3的满和空实际快照')
# 10 read split intervals with actual data
f,a=blank('跨界队列分成两个连续区段',size=(6,3.8));v=main[12];cells(a,v['buf'],v['valid_indices'],yy=.65,colors={0:GREEN,1:GREEN,2:GREEN,3:ORANGE,4:ORANGE})
a.text(.78,.37,'① 先读 D E',color=ORANGE,ha='center');a.text(.29,.37,'② 再读 F G H',color=GREEN,ha='center')
a.annotate('',xy=(.20,.17),xytext=(.81,.17),arrowprops={'arrowstyle':'->','lw':2,'color':GRAY,'connectionstyle':'arc3,rad=-.25'});end(f,10,'跨界的两段物理连续区域读取顺序')
# 11 fixed write vs full rejection
f,a=blank('写满时拒绝 Y，内容没有变化',size=(6,3.9))
for yy,v,label in [(.72,main[12],'尝试前'),(.25,main[13],'返回 False')]:
 a.text(.05,yy+.20,label,color=RED if yy<.5 else GRAY,fontsize=18);cells(a,v['buf'],v['valid_indices'],yy=yy,labels=False)
end(f,11,'满状态额外put被拒且原数据未改变')
# 12 one empty slot
f,a=blank('一空槽法：5格最多存4项');state(a,gap[4],count_label='占用=4（由R/W算出）');end(f,12,'仅两下标，一空槽策略W下一步等于R则满')
# 13 wrap gap formula
f,a=blank('一空槽法跨界：R=2，W=1',size=(6,3.8));v=gap[-1];cells(a,v['buf'],v['valid_indices'],yy=.67);a.text(.05,.40,'逻辑顺序：'+' '.join(v['fifo']),color=BLUE);a.text(.05,.16,'(1 − 2 + 5) % 5 = 4',color=GREEN,fontsize=22);end(f,13,'一空槽法跨界占用数的取余公式')
# 14 compare physical capacity cost
f,a=fig('相同逻辑容量4，需要多少物理槽？','实现','槽数');a.bar(['计数法','一空槽法','累计序号法'],[4,5,4],color=[BLUE,ORANGE,GREEN]);[a.text(i,v+.12,str(v),ha='center') for i,v in enumerate([4,5,4])];a.set_ylim(0,6);end(f,14,'相同逻辑容量的物理槽数比较')
# 15 monotonic sequence and physical mapping
f,a=blank('累计序号不回头，物理下标才取余',size=(6,4.1));v=seq[12]
a.text(.5,.85,f"R_seq={v['read_seq']}     W_seq={v['write_seq']}",ha='center',fontsize=20,color=BLUE);a.text(.5,.60,f"未读 = {v['write_seq']} − {v['read_seq']} = {v['count']}",ha='center',color=GREEN,fontsize=20);cells(a,v['buf'],v['valid_indices'],yy=.28);a.text(.5,.05,'两个物理位置都在 3',ha='center',color=GRAY,fontsize=18)
end(f,15,'累计序号3与8保留距离5，物理下标同为3')
# 16 cross-boundary bulk write
f,a=blank('写入三个元素：拆成长度1和2',size=(6,4.1));cells(a,before['buf'],before['valid_indices'],yy=.64);a.text(.05,.94,'写入前 W=4，空余3格',fontsize=18,color=GRAY)
cells(a,after['buf'],after['valid_indices'],yy=.25,colors={4:ORANGE,0:GREEN,1:GREEN});a.text(.78,.05,'首段 E',ha='center',color=ORANGE,fontsize=17);a.text(.27,.05,'次段 F G',ha='center',color=GREEN,fontsize=17);end(f,16,'实际跨界批量写入E/F/G在4,0,1')
# 17 reject vs overwrite
f,a=blank('满了以后：拒绝还是丢最旧数据？',size=(6,4.1))
for y,lab,v,c in [(.72,'拒绝 F 后的 FIFO',R['policy']['reject_fifo'],RED),(.27,'覆盖旧 A 后的 FIFO',R['policy']['overwrite_fifo'],GREEN)]:
 a.text(.05,y+.21,lab,color=c,fontsize=18);cells(a,v,range(5),yy=y,labels=False)
end(f,17,'固定容量拒绝与有界deque丢弃最旧数据的真实区别')
# 18 moving elements count
f,a=fig('队首取出8项，剩余元素搬动次数','第几次取出','剩余元素槽位移动数');i=np.arange(1,9);a.bar(i,moves,color=ORANGE,label='连续紧凑数组');a.plot(i,[0]*8,'o-',c=GREEN,label='环形数组');a.set(xticks=i,ylim=(0,8.2));a.legend(fontsize=17,frameon=False);end(f,18,'紧凑数组逐个删首总计28次移位，环形不移剩余数据')
# 19 actual random results count status per capacity
f,a=fig('四种容量，各执行5000次操作','逻辑容量','操作次数');cs=[str(t['logical_capacity']) for t in tests];bottom=np.zeros(4)
for key,lab,col in [('success_put','成功写入',BLUE),('success_get','成功读出',GREEN),('blocked_put','写满拒绝',ORANGE),('blocked_get','读空拒绝',GRAY)]:
 values=[t[key] for t in tests];a.bar(cs,values,bottom=bottom,color=col,label=lab);bottom+=values
a.set_ylim(0,5700);a.legend(loc='upper center',bbox_to_anchor=(.5,-.30),ncol=2,fontsize=16,frameon=False);end(f,19,'固定随机流20,000操作，三种实现各自独立核对')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
