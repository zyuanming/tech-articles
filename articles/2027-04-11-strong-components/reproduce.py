import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Circle,FancyArrowPatch,Rectangle
from graphlib import TopologicalSorter,CycleError
from collections import deque
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
title=font.copy();title.set_size(22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':18,'axes.unicode_minus':False})
B='#176a9b';O='#dd7737';P='#8055a2';D='#243749';G='#9ab0bd';R='#b43b49'
nodes=list('ABCDEFGHI')
edges=[('A','B'),('B','C'),('C','D'),('D','B'),('D','E'),('E','F'),('G','F'),('H','H'),('H','F')]
def graph(v,e):
 a={x:[] for x in v};b={x:[] for x in v}
 for x,y in dict.fromkeys(e):a[x].append(y);b[y].append(x)
 return a,b
def finish(nodes,a):
 seen=set();out=[];tree=[];events=[]
 for root in nodes:
  if root in seen:continue
  seen.add(root);stack=[(root,iter(a[root]))];events.append(['enter',root])
  while stack:
   x,it=stack[-1]
   try:y=next(it)
   except StopIteration:
    out.append(x);events.append(['exit',x]);stack.pop();continue
   if y not in seen:
    seen.add(y);tree.append([x,y]);events.append(['enter',y]);stack.append((y,iter(a[y])))
 return out,tree,events
def kosaraju(v,e):
 a,b=graph(v,e);out,tree,events=finish(v,a);seen=set();parts=[];second=[]
 for u in reversed(out):
  if u in seen:continue
  q=[u];seen.add(u);part=[]
  while q:
   x=q.pop();part.append(x)
   for y in reversed(b[x]):
    if y not in seen:seen.add(y);q.append(y)
  parts.append(part);second.append(dict(root=u,visited=part))
 return parts,out,tree,events,second
def reach(v,e):
 a,_=graph(v,e);ret={}
 for u in v:
  seen={u};q=[u]
  for x in q:
   for y in a[x]:
    if y not in seen:seen.add(y);q.append(y)
  ret[u]=seen
 return ret
def kahn(v,e):
 a,b=graph(v,e);ind={x:len(b[x]) for x in v};q=deque(x for x in v if ind[x]==0);o=[]
 while q:
  x=q.popleft();o.append(x)
  for y in a[x]:
   ind[y]-=1
   if ind[y]==0:q.append(y)
 return o,[x for x in v if x not in o]
def condense(parts,e):
 idx={x:i for i,g in enumerate(parts) for x in g}
 ce=list(dict.fromkeys((idx[x],idx[y]) for x,y in e if idx[x]!=idx[y]))
 return idx,ce
parts,post,tree,events,second=kosaraju(nodes,edges);idx,ce=condense(parts,edges)
order,remaining=kahn(nodes,edges)
rr=reach(nodes,edges);cycle=[x for x in nodes if len(parts[idx[x]])>1 or (x,x) in edges]
# actual Python graphlib API with prerequisites (reverse adjacency)
a,b=graph(nodes,edges);ts=TopologicalSorter(b)
try:ts.prepare();reported=None
except CycleError as x:reported=list(x.args[1])
done=[]
while ts.is_active():
 ready=ts.get_ready();assert ready
 # real safe toy tasks evaluate predecessors' output strings and return a record
 for x in ready:assert all(p in done for p in b[x]);done.append(x)
 ts.done(*ready)
assert set(done)==set(order)
# fix example edges D->B and H->H, remaining graph becomes DAG
fixed=[e for e in edges if e not in [('D','B'),('H','H')]]
fixed_order,fixed_rem=kahn(nodes,fixed)
_,pred=graph(nodes,fixed)
actual={}
for x in TopologicalSorter(pred).static_order():
 actual[x]=len(pred[x])+sum(actual[p] for p in pred[x])
assert len(actual)==len(nodes)
# compare with independent reachability oracle for arbitrary graphs; duplicates/self loops included
rng=np.random.default_rng(412);N=260;pair_checks=0;edge_checks=0;dag_n=0;cyc_n=0
for j in range(N):
 n=int(rng.integers(0,26));v=list(range(n));p=float(rng.choice([0,.03,.15,.4,.8]));e=[(x,y) for x in v for y in v if rng.random()<p]
 if j%3==0:e=[(x,y) for x,y in e if x<y]
 if e:e+=e[:min(3,len(e))]
 groups,_,_,_,_=kosaraju(v,e);ii,ee=condense(groups,e);reachs=reach(v,e)
 for x in v:
  for y in v:
   assert (ii[x]==ii[y])==(x in reachs[y] and y in reachs[x]);pair_checks+=1
 o,left=kahn(list(range(len(groups))),ee);assert not left
 for x,y in ee:assert o.index(x)<o.index(y);edge_checks+=1
 ordv,rem=kahn(v,e)
 if rem:cyc_n+=1
 else:dag_n+=1
 # all residual nodes are downstream from true cycles including themselves
 true={x for x in v if len(groups[ii[x]])>1 or (x,x) in e}
 residual=set().union(*(reachs[x] for x in true)) if true else set()
 assert residual==set(rem)
# two topological orders after hypothetical repair from exhaustive enumeration
from itertools import permutations
posorders=[]
for p in permutations(nodes):
 ii={x:i for i,x in enumerate(p)}
 if all(ii[x]<ii[y] for x,y in fixed):posorders.append(''.join(p))
result=dict(nodes=nodes,edges=edges,order=order,remaining=remaining,scc=parts,post=post,first_tree=tree,first_events=events,second=second,condense=ce,cycle_nodes=cycle,graphlib_reported_cycle=reported,graphlib_done=done,repair_edges_removed=[['D','B'],['H','H']],fixed_order=fixed_order,fixed_actual=actual,fixed_orders_count=len(posorders),fixed_order_samples=[posorders[0],posorders[-1]],trials=N,random_seed=412,pair_checks=pair_checks,edge_checks=edge_checks,dag_graphs=dag_n,cyclic_graphs=cyc_n)
(ROOT/'results.json').write_text(json.dumps(result,indent=2))
meta=[]
def fig(t,s=(7.2,4.7)):
 f,a=plt.subplots(figsize=s,dpi=110,layout='constrained');a.set_title(t,fontproperties=title);return f,a
def save(f,n,role):
 p=ROOT/'assets'/f'{n:02}.png';f.savefig(p);plt.close(f)
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path=f'assets/{n:02}.png',type='原创图算法实际计算/结构示意',role=role,width=w,height=h,minimum_font_px=23))
pos=dict(A=(0,2),B=(1.5,2),C=(2.55,3.2),D=(3.6,2),E=(5,2),F=(6.4,2),G=(5,3.2),H=(6.4,.35),I=(0,.35))
def arrow(a,p,q,c=D,lw=1.8,rad=0):
 p=np.asarray(p,float);q=np.asarray(q,float);v=(q-p)/np.linalg.norm(q-p);a.add_patch(FancyArrowPatch(p+.26*v,q-.26*v,arrowstyle='-|>',mutation_scale=17,connectionstyle=f'arc3,rad={rad}',shrinkA=0,shrinkB=0,color=c,lw=lw))
def draw(a,v=nodes,e=edges,pos=pos,colors=None,highlight_edges=(),fade=False,labels=None):
 colors=colors or {}
 for x,y in e:
  c=R if (x,y) in highlight_edges else (G if fade else D)
  if x==y:
   px,py=pos[x];a.add_patch(FancyArrowPatch((px-.18,py-.18),(px+.18,py-.18),arrowstyle='-|>',mutation_scale=15,connectionstyle='arc3,rad=1.9',color=c,lw=2))
  else:arrow(a,pos[x],pos[y],c,lw=2 if (x,y) in highlight_edges else 1.8)
 for x in v:
  p=pos[x];a.add_patch(Circle(p,.25,facecolor=colors.get(x,'#e4edf3'),edgecolor=D,lw=1.2,zorder=3));a.text(*p,labels.get(x,x) if labels else x,ha='center',va='center',fontsize=14 if labels and len(labels.get(x,x))>1 else 18,zorder=4)
 a.set_aspect('equal');a.autoscale();a.margins(.12);a.axis('off')
def sequence(a,seq,cols=None):
 for j,x in enumerate(seq):
  a.add_patch(Rectangle((j,0),.88,.8,fc=(cols or {}).get(x,'#d9e6ef'),ec=D,lw=1.3));a.text(j+.44,.4,x,ha='center',va='center')
 a.set(xlim=(-.2,len(seq)+.1),ylim=(-.45,1.3));a.axis('off')
colors={x:('#d4eac9' if x in order else '#efd0ce' if x in cycle else '#f6ddaf') for x in nodes}
f,a=fig('九个任务，实际有六个不能继续')
draw(a,colors=colors);a.text(3.2,-.85,'绿：已完成　红：在环内　橙：环下游',ha='center',fontsize=17);a.set(xlim=(-.6,7),ylim=(-1.1,3.9));save(f,1,'主图实际可执行与环内或下游停滞区别')
f,a=fig('箭头：前置任务 → 后续任务')
draw(a,v=['A','B','C'],e=[('A','B'),('B','C')],pos={'A':(0,0),'B':(1.9,0),'C':(3.8,0)})
a.text(0,-.7,'生成接口',ha='center');a.text(1.9,-.7,'处理定义',ha='center');a.text(3.8,-.7,'读取定义',ha='center');a.set(xlim=(-.7,4.5),ylim=(-1.1,.7));save(f,2,'依赖箭头约定的三任务示意')
f,a=fig('实际无法继续的六个节点')
draw(a,v=remaining,e=[(x,y) for x,y in edges if x in remaining and y in remaining],colors={x:colors[x] for x in remaining});save(f,3,'Kahn队列耗尽后的残余子图')
f,a=fig('环内与下游：能出发，却不能回来')
draw(a,v=['B','C','D','E','F'],e=[('B','C'),('C','D'),('D','B'),('D','E'),('E','F')],colors={x:colors[x] for x in 'BCDEF'},highlight_edges=[('B','C'),('C','D'),('D','B')]);save(f,4,'三环与单向下游路径对比')
f,a=fig('可达关系并不一定对称')
mat=np.array([[int(y in rr[x]) for y in nodes] for x in nodes]);a.imshow(mat,cmap='Blues',vmin=0,vmax=1);a.set(xticks=range(9),xticklabels=nodes,yticks=range(9),yticklabels=nodes,xlabel='到达节点',ylabel='出发节点')
for y in range(9):
 for x in range(9):a.text(x,y,str(mat[y,x]),ha='center',va='center',fontsize=16,color='white' if mat[y,x] else D)
save(f,5,'主图全81格实际有向可达矩阵')
f,a=fig('只有互相可达，才能归入同组')
mut=mat*mat.T;a.imshow(mut,cmap='Purples',vmin=0,vmax=1);a.set(xticks=range(9),xticklabels=nodes,yticks=range(9),yticklabels=nodes,xlabel='另一个节点',ylabel='节点')
for y in range(9):
 for x in range(9):a.text(x,y,str(mut[y,x]),ha='center',va='center',fontsize=16,color='white' if mut[y,x] else D)
save(f,6,'双向可达实际矩阵与SCC分组依据')
f,a=fig('单节点也可能是强连通分量')
draw(a,v=['H','I'],e=[('H','H')],pos={'H':(0,0),'I':(2.1,0)},colors={'H':'#efd0ce','I':'#d4eac9'})
a.text(0,.7,'有自环',ha='center');a.text(2.1,.7,'无自环',ha='center');a.set(xlim=(-.7,2.8),ylim=(-1,.95));save(f,7,'单点SCC与真正自环的区别')
f,a=fig('第一次DFS：沿原图走到不能再走')
draw(a,highlight_edges=[tuple(x) for x in tree],fade=True);save(f,8,'实际第一次遍历的DFS树边')
f,a=fig('退出顺序不是进入顺序')
sequence(a,post);a.text(len(post)/2,-.3,'先退出 → 后退出',ha='center');save(f,9,'实际第一次DFS的完成顺序')
f,a=fig('把每一条有向边反过来')
draw(a,e=[(y,x) for x,y in edges]);save(f,10,'主图的实际反向图')
f,a=fig('从后退出的节点先开始第二次DFS')
sequence(a,list(reversed(post)));a.text(len(post)/2,-.3,'先尝试 → 后尝试',ha='center');save(f,11,'第二遍DFS根节点访问顺序')
f,a=fig('第二遍得到的分组，画回原图')
palette=['#cae5cd','#d4e6ee','#f2c8cb','#e5d1ef','#f7dba5','#c7dae5','#d5d7eb']
grpcolor={x:palette[j%len(palette)] for j,g in enumerate(parts) for x in g}
draw(a,colors=grpcolor);a.text(3.2,-.85,'B、C、D同组，其余自成一组',ha='center');a.set(xlim=(-.6,7),ylim=(-1.1,3.9));save(f,12,'实际Kosaraju分量颜色展示')
f,a=fig('将每个强连通分量收成一个节点')
labels=[''.join(sorted(g)) for g in parts];ps={i:(sum(pos[x][0] for x in g)/len(g),sum(pos[x][1] for x in g)/len(g)) for i,g in enumerate(parts)}
draw(a,v=list(range(len(parts))),e=ce,pos=ps,colors={i:palette[i%len(palette)] for i in range(len(parts))},labels={i:labels[i] for i in range(len(parts))});save(f,13,'实际SCC缩点图及跨组边去重')
f,a=fig('双向可达的三节点不必两两直接连边')
draw(a,v=['B','C','D'],e=[('B','C'),('C','D'),('D','B')],pos={'B':(0,0),'C':(1.4,1.5),'D':(2.8,0)},colors={x:'#f2c8cb' for x in 'BCD'},highlight_edges=[('B','C'),('C','D')]);a.text(1.4,-.65,'B可经C到D，D直接回B',ha='center');a.set(xlim=(-.6,3.4),ylim=(-.9,2));save(f,14,'SCC互达不要求直接双向边')
f,a=fig('相同依赖边重复录入：先统一口径')
draw(a,v=['X','Y'],e=[('X','Y')],pos={'X':(0,0),'Y':(2.4,0)});a.text(1.2,.6,'X→Y，X→Y',ha='center');a.text(1.2,-.65,'集合语义：只算1条',ha='center');a.set(xlim=(-.6,3),ylim=(-.9,.9));save(f,15,'重复边按集合归一的合法边界')
f,a=fig('假设两个循环依赖都被解除')
draw(a,e=fixed,colors={x:'#d4eac9' for x in nodes});save(f,16,'明确删除D→B与H自环后实际DAG')
f,a=fig('修正后的依赖图不只有一种合法顺序')
for j,p in enumerate([posorders[0],posorders[-1]]): 
 for k,x in enumerate(p):
  a.add_patch(Rectangle((k,1.25-j*1.05),.88,.7,fc='#d4eac9',ec=D));a.text(k+.44,1.6-j*1.05,x,ha='center',va='center')
a.text(4.4,-.2,f'穷举得到 {len(posorders)} 种合法顺序',ha='center');a.set(xlim=(-.2,9.1),ylim=(-.5,2.3));a.axis('off');save(f,17,'修复图的两个真实不同合法排列与穷举计数')
f,a=fig('260组随机图：互达与分量判断一致')
a.bar([0,1],[dag_n,cyc_n],color=[B,O]);a.set(xticks=[0,1],xticklabels=['无环图','有环图'],ylabel='组数',ylim=(0,max(dag_n,cyc_n)*1.22))
for i,y in enumerate([dag_n,cyc_n]):a.text(i,y+4,str(y),ha='center')
save(f,18,'随机图独立交叉验证的有环无环实际分组数量')
(ROOT/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print(json.dumps(result,indent=2))
