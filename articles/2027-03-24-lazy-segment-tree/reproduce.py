from pathlib import Path
import json,random
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
base=Path(__file__).resolve().parent;assets=base/'assets';assets.mkdir(exist_ok=True)
# f(x)=a*x+b, a in {0,1}; identity (1,0), add (1,d), assign (0,v)
def compose(f,g):return (f[0]*g[0],f[0]*g[1]+f[1])
class Node:
 def __init__(self,a,l,r,depth=0):
  self.l=l;self.r=r;self.depth=depth;self.total=0;self.tag=(1,0);self.children=[]
  if r-l>1:
   m=(l+r)//2;self.children=[Node(a,l,m,depth+1),Node(a,m,r,depth+1)];self.total=sum(c.total for c in self.children)
  else:self.total=a[l]
class Tree:
 def __init__(self,a):
  self.n=len(a);self.root=Node(a,0,self.n) if a else None;self.calls=[];self.pushes=0
 def reset(self):self.calls=[];self.pushes=0
 def apply(self,node,f):
  node.total=f[0]*node.total+f[1]*(node.r-node.l)
  if node.children:node.tag=compose(f,node.tag)
 def push(self,node):
  if node.children and node.tag!=(1,0):
   for c in node.children:self.apply(c,node.tag)
   node.tag=(1,0);self.pushes+=1
 def update(self,l,r,f):
  assert 0<=l<=r<=self.n;assert f[0] in (0,1);self.reset()
  def rec(n):
   self.calls.append([n.l,n.r])
   if l<=n.l and n.r<=r:self.apply(n,f);return
   self.push(n)
   for c in n.children:
    if c.l<r and l<c.r:rec(c)
   n.total=sum(c.total for c in n.children)
  if l<r:rec(self.root)
 def query(self,l,r):
  assert 0<=l<=r<=self.n;self.reset()
  def rec(n):
   self.calls.append([n.l,n.r])
   if l<=n.l and n.r<=r:return n.total
   self.push(n)
   return sum(rec(c) for c in n.children if c.l<r and l<c.r)
  return rec(self.root) if l<r else 0
 def snap(self):
  out=[]
  def rec(n):
   out.append(dict(l=n.l,r=n.r,depth=n.depth,total=n.total,tag=list(n.tag)))
   for c in n.children:rec(c)
  if self.root:rec(self.root)
  return out
a=[2,1,3,4,1,5,2,6];t=Tree(a)
initial=t.snap();q0=t.query(2,6);trace0=t.calls.copy()
t.update(0,8,(1,3));rootadd=t.snap();rootcalls=t.calls.copy()
# simulate push root only, isolated copy for pedagogical in-between state
p=Tree(a);p.update(0,8,(1,3));p.push(p.root);pushed=p.snap()
q1=t.query(2,6);trace1=t.calls.copy();afterquery=t.snap()
t.update(2,6,(0,4));assigned=t.snap();assigncalls=t.calls.copy()
t.update(4,8,(1,-1));added=t.snap();addcalls=t.calls.copy()
q2=t.query(0,8);q3=t.query(4,6);assert (q0,q1,q2,q3)==(13,25,35,6)
# Random arrays, same operation stream applied to explicit list. Query arbitrary half-open ranges incl empty.
rng=random.Random(20270324);rows=[]
for n in [0,1,2,3,7,8,15,16,31,64,127,256]:
 arr=[rng.randint(-10,10) for _ in range(n)];tr=Tree(arr);stats={'n':n,'add':0,'assign':0,'query':0,'empty':0,'max_calls':0,'queries_verified':0,'node_visits':0,'list_elements':0,'pushes':0}
 for i in range(1000):
  l,r=sorted([rng.randrange(n+1),rng.randrange(n+1)]);kind=rng.choice(['add','assign','query']);v=rng.randint(-20,20);stats[kind]+=1;stats['empty']+=l==r
  if kind=='query':assert tr.query(l,r)==sum(arr[l:r]);stats['queries_verified']+=1
  else:
   tr.update(l,r,(1,v) if kind=='add' else (0,v));arr[l:r]=[x+v if kind=='add' else v for x in arr[l:r]]
  stats['max_calls']=max(stats['max_calls'],len(tr.calls));stats['node_visits']+=len(tr.calls);stats['list_elements']+=r-l;stats['pushes']+=tr.pushes
  # independent full aggregate invariant after each operation without traversing or destroying lazy state
  assert (tr.root.total if tr.root else 0)==sum(arr)
 assert [tr.query(i,i+1) for i in range(n)]==arr
 rows.append(stats)
# precise structural counts for wide fixed intervals, using same implementation
scales=[]
for k in range(3,17):
 n=2**k;tr=Tree([0]*n);tr.update(0,n,(1,5));whole=len(tr.calls);tr.update(1,n-1,(0,7));part=len(tr.calls);res=tr.query(1,n-1);qc=len(tr.calls);assert res==7*(n-2)
 scales.append(dict(n=n,whole=whole,partial=part,query=qc,list_partial=n-2))
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);tf=FontProperties(fname=font.get_file(),size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#367b9f';green='#259887';orange='#ce6a31';gray='#dce3e6';purple='#8764a1'
meta=[]
def fg(title,sz=(7.2,4.5)):
 f,a=plt.subplots(figsize=sz,layout='constrained');a.set_title(title,fontproperties=tf,pad=12);return f,a
def save(f,num,role):
 path=assets/f'{num:02}.png';f.savefig(path,dpi=110);plt.close(f)
 with Image.open(path) as im:im.verify()
 with Image.open(path) as im:w,h=im.size
 meta.append(dict(path='assets/'+path.name,type='原创程序计算/教学图',role=role,width=w,height=h,minimum_font_px=23))
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def arrayplot(a,arr,selected=None):
 a.set_xlim(-.15,len(arr)+.15);a.set_ylim(-.7,1.4);a.axis('off')
 for i,v in enumerate(arr):
  a.add_patch(Rectangle((i,.1),.9,.75,fc=blue if selected and selected[0]<=i<selected[1] else gray));text(a,i+.45,.48,str(v),ha='center',va='center',color='white' if selected and selected[0]<=i<selected[1] else 'black');text(a,i+.45,-.23,str(i),ha='center')
def treeplot(a,snap,n,highlight=(),show_tags=False):
 dmax=max(x['depth'] for x in snap);a.set_xlim(-.25,n+.25);a.set_ylim(-.65,dmax+1.35);a.axis('off')
 # each node box covers its actual interval, avoid edges and overlaps from tiny leaf labels
 for nd in snap:
  l,r,d,S=nd['l'],nd['r'],nd['depth'],nd['total'];y=dmax-d
  color=blue if [l,r] in highlight else gray
  if show_tags and nd['tag']!=[1,0]:color=orange
  a.add_patch(Rectangle((l+.045,y+.07),r-l-.09,.72,fc=color,ec=purple if [l,r] in highlight and show_tags else 'white',lw=3 if [l,r] in highlight and show_tags else 1))
  label=str(S)
  if show_tags and nd['tag']!=[1,0]:
   A,B=nd['tag'];label+=f' | {"+"+str(B) if A and B>=0 else str(B) if A else "="+str(B)}'
  text(a,(l+r)/2,y+.43,label,ha='center',va='center',color='white' if color!=gray else 'black')
 for i in range(n):text(a,i+.5,-.23,str(i),ha='center')
f,ax=fg('整段加5：65536格与1个节点')
ax.barh([0,1],[scales[-1]['whole'],65536],color=[blue,orange]);ax.set_xscale('log');ax.set_xlim(.75,150000);ax.set_yticks([0,1],['懒标记树','逐格修改'],fontproperties=font);ax.set_xlabel('节点访问数／元素修改数（对数轴）',fontproperties=font);text(ax,1.2,0,'1',va='center');text(ax,70000,1,'65536',va='center');save(f,1,'实际整段更新的访问节点数与逐格修改数')
f,ax=fg('原数组与区间[2,6)',(7.2,3.1));arrayplot(ax,a,(2,6));save(f,2,'原数组、待查半开区间与索引')
f,ax=fg('每一行把相邻区间合在一起',(7.2,5.4));treeplot(ax,initial,8);save(f,3,'初始线段树每个区间的和')
f,ax=fg('区间[2,6)由两个完整节点拼出',(7.2,5.4));treeplot(ax,initial,8,[[2,4],[4,6]]);save(f,4,'实际区间查询命中的完整覆盖节点')
f,ax=fg('逐格加3后，逻辑数组的真值',(7.2,3.1));arrayplot(ax,[x+3 for x in a]);save(f,5,'全区间加3后的数学真值，供比对')
f,ax=fg('根节点记账，子节点暂不修改',(7.2,5.4));treeplot(ax,rootadd,8,show_tags=True);save(f,6,'整段加3后实际树快照，根总和及延迟标记')
f,ax=fg('下传一次：两个孩子接手+3',(7.2,5.4));treeplot(ax,pushed,8,show_tags=True);save(f,7,'仅执行根push后的实际中间快照')
f,ax=fg('局部查询：紫框为访问节点',(7.2,5.4));treeplot(ax,afterquery,8,trace1,show_tags=True);save(f,8,'局部查询后实际节点状态，蓝访问橙标记优先')
f,ax=fg('区间改成4：不是在原数上加4',(7.2,3.1));arrayplot(ax,[5,4,4,4,4,4,5,9],(2,6));save(f,9,'区间赋值后的实际逻辑数列')
f,ax=fg('两个覆盖节点挂上赋值标记',(7.2,5.4));treeplot(ax,assigned,8,show_tags=True);save(f,10,'赋值后真实延迟状态，旧子节点可暂不变')
f,ax=fg('后来右半段各减1',(7.2,3.1));arrayplot(ax,[5,4,4,4,3,3,4,8],(4,8));save(f,11,'右半段减1后的逻辑数组及受影响位置')
f,ax=fg('同一元素，不同操作顺序',(7.2,4.2));ax.axis('off');ax.set_xlim(0,8);ax.set_ylim(0,3)
for y,seq,labs in [(2,[10,4,7],['原值','设成4','加3']),(0.6,[10,13,4],['原值','加3','设成4'])]:
 for j,(v,l) in enumerate(zip(seq,labs)):
  x=.6+j*2.7;ax.add_patch(Rectangle((x,y),1.45,.58,fc=blue if j==0 else orange if j==2 else gray));text(ax,x+.725,y+.29,str(v),ha='center',va='center',color='white' if j!=1 else 'black');text(ax,x+.725,y-.22,l,ha='center',va='top')
  if j<2:ax.annotate('',(x+2.5,y+.3),(x+1.55,y+.3),arrowprops=dict(arrowstyle='->',lw=2,color=green))
save(f,12,'两种顺序应用赋值与加法的实际标量结果')
f,ax=fg('新标记覆盖还是叠加？',(7.2,4.4));ax.axis('off')
table=ax.table(cellText=[['加d+e','设v+e'],['设w','设w']],rowLabels=['后来加e','后来设w'],colLabels=['原来加d','原来设v'],loc='center',cellLoc='center');table.auto_set_font_size(False);table.set_fontsize(20);table.scale(1,2.4)
save(f,13,'仿射标记按新函数∘旧函数组合的四种准确情况')
f,ax=fg('7个元素也能分成真实区间',(7.2,5.4));treeplot(ax,Tree([1]*7).snap(),7);save(f,14,'非2次幂长度7，实际递归区间和展示不均匀分裂')
f,ax=fg('随机操作中的访问量',(7.2,4.7));x=[r['n'] for r in rows if r['n']>0];v=[r for r in rows if r['n']>0];ax.plot(x,[r['node_visits']/1000 for r in v],'-o',color=blue,label='树：节点访问');ax.plot(x,[r['list_elements']/1000 for r in v],'-o',color=orange,label='列表：处理元素');ax.set_xscale('log',base=2);ax.set_xticks([1,4,16,64,256],['1','4','16','64','256']);ax.set_xlabel('数组长度');ax.set_ylabel('每次操作平均计数');ax.legend(prop=font);save(f,15,'12000次随机操作中各长度列表处理元素与树访问数的均值')
f,ax=fg('近乎整段的区间：访问只缓慢增长',(7.2,4.7));assert all(s['partial']==s['query'] for s in scales);ax.plot([s['n'] for s in scales],[s['partial'] for s in scales],'-o',label='更新／查询 [1,n-1)',color=blue);ax.plot([s['n'] for s in scales],[s['whole'] for s in scales],'-o',label='树：更新整段',color=orange);ax.set_xscale('log',base=2);ax.set_xticks([8,128,2048,65536],['8','128','2048','65536']);ax.set_xlabel('数组长度');ax.set_ylabel('访问节点数');ax.legend(prop=font,loc='upper left');save(f,16,'实际从8至65536的全区间与近全区间访问次数')
result={'initial_array':a,'initial':initial,'q0':q0,'trace0':trace0,'root_add':rootadd,'root_calls':rootcalls,'pushed':pushed,'q1':q1,'trace1':trace1,'after_query':afterquery,'assign_snapshot':assigned,'assign_calls':assigncalls,'added_snapshot':added,'add_calls':addcalls,'q2':q2,'q3':q3,'random_rows':rows,'scales':scales,'seed':20270324}
(base/'results.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print('counts',sum(r['queries_verified'] for r in rows),sum(r['empty'] for r in rows),rows[-1],scales[-1],trace1)
