import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle, FancyArrowPatch
from pathlib import Path
from PIL import Image
from dataclasses import dataclass
ROOT=Path(__file__).parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
title=font.copy();title.set_size(22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':18,'axes.unicode_minus':False})
B='#176a9b';O='#dd7737';P='#8055a2';D='#243749';G='#98a9b2';green='#39996b'
@dataclass
class Node:
    record:tuple
    l:object=None
    r:object=None
    h:int=1
    maxend:float=-float('inf')
    def __post_init__(self):self.maxend=self.record[1]
def key(r):return (r[0],r[2])
def height(n):return n.h if n else 0
def mx(n):return n.maxend if n else -float('inf')
def pull(n):
    n.h=1+max(height(n.l),height(n.r));n.maxend=max(n.record[1],mx(n.l),mx(n.r));return n
def rotate_right(n):
    q=n.l;n.l=q.r;q.r=pull(n);return pull(q)
def rotate_left(n):
    q=n.r;n.r=q.l;q.l=pull(n);return pull(q)
def balance(n):
    pull(n);b=height(n.l)-height(n.r)
    if b>1:
        if height(n.l.l)<height(n.l.r):n.l=rotate_left(n.l)
        return rotate_right(n)
    if b<-1:
        if height(n.r.r)<height(n.r.l):n.r=rotate_right(n.r)
        return rotate_left(n)
    return n
def insert(n,r):
    assert r[0]<r[1]
    if not n:return Node(r)
    if key(r)<key(n.record):n.l=insert(n.l,r)
    elif key(r)>key(n.record):n.r=insert(n.r,r)
    else:raise ValueError('duplicate key')
    return balance(n)
def delete(n,k):
    if not n:raise KeyError(k)
    if k<key(n.record):n.l=delete(n.l,k)
    elif k>key(n.record):n.r=delete(n.r,k)
    else:
        if not n.l:return n.r
        if not n.r:return n.l
        q=n.r
        while q.l:q=q.l
        n.record=q.record;n.r=delete(n.r,key(q.record))
    return balance(n)
def build(records):
    assert all(r[0]<=r[1] for r in records)
    assert len({r[2] for r in records})==len(records)
    rs=sorted((r for r in records if r[0]<r[1]),key=key)
    def rec(a,b):
        if a==b:return None
        m=(a+b)//2;n=Node(rs[m]);n.l=rec(a,m);n.r=rec(m+1,b);return pull(n)
    return rec(0,len(rs))
def overlaps(r,q):
    s,e,_=r;a,b=q
    return s<e and a<b and s<b and e>a
def query(node,q):
    a,b=q;found=[];trace=[]
    assert a<=b
    if a==b:return found,trace
    def walk(n):
        if n is None:return
        s,e,i=n.record
        if n.maxend<=a:trace.append([i,'max-prune']);return
        trace.append([i,'visit' if s<b else 'start-prune-right'])
        walk(n.l)
        if s>=b:return
        if e>a:found.append(i)
        walk(n.r)
    walk(node)
    return found,trace
def check(n,left=None,right=None):
    if not n:return []
    k=key(n.record);assert left is None or left<k;assert right is None or k<right
    a=check(n.l,left,k);b=check(n.r,k,right)
    assert n.h==1+max(height(n.l),height(n.r));assert abs(height(n.l)-height(n.r))<=1
    assert n.maxend==max(n.record[1],mx(n.l),mx(n.r));return a+[n.record]+b
records=[(0,20,'A'),(2,4,'B'),(5,8,'C'),(8,11,'D'),(10,14,'E'),(10,18,'F'),(15,17,'G'),(21,24,'H'),(30,32,'I'),(12,12,'J')]
root=build(records);q=(12,16);found,trace=query(root,q)
assert set(found)=={r[2] for r in records if overlaps(r,q)}
# dynamic actual AVL: force simple left rotation
rot=None
for r in [(0,3,'X'),(4,9,'Y')]:rot=insert(rot,r)
rot=insert(rot,(8,13,'Z'));assert rot.record[2]=='Y';check(rot)
# example deleting long clip from main, maximum changes in subtree (root remains)
mut=build(records);mut=delete(mut,(0,'A'));check(mut);after,atrace=query(mut,q)
# 3000 mixed updates and queries deterministic integer inputs; unique IDs
rng=np.random.default_rng(894);live={};dyn=None;nextid=0;ops={'insert':0,'delete':0,'query':0};checked=0;counts=[]
for j in range(3000):
    u=rng.random()
    if not live or u<.44:
        s=int(rng.integers(-100,201));e=s+int(rng.integers(1,80));rid=str(nextid);nextid+=1;r=(s,e,rid);dyn=insert(dyn,r);live[rid]=r;ops['insert']+=1
    elif u<.71:
        rid=str(rng.choice(list(live)));r=live.pop(rid);dyn=delete(dyn,key(r));ops['delete']+=1
    else:
        a=int(rng.integers(-150,250));b=a+int(rng.integers(0,100));f,t=query(dyn,(a,b));ref={r[2] for r in live.values() if overlaps(r,(a,b))}
        assert f==[r[2] for r in sorted(live.values(),key=key) if overlaps(r,(a,b))] and set(f)==ref and len(f)==len(ref);checked+=len(live);ops['query']+=1
    assert check(dyn)==sorted(live.values(),key=key)
# static large timeline sparse clips: starts grid, deterministic randomized length and queries
scales=[]
for n in [64,256,1024,4096]:
    rec=[(10*i,10*i+int(rng.integers(1,31)),str(i)) for i in range(n)]
    tr=build(rec);v=[];k=[]
    for _ in range(100):
        a=int(rng.integers(0,n*10));q2=(a,a+20);f,t=query(tr,q2)
        assert set(f)=={r[2] for r in rec if overlaps(r,q2)}
        v.append(len(t));k.append(len(f))
    scales.append(dict(n=n,mean_visits=float(np.mean(v)),max_visits=max(v),mean_hits=float(np.mean(k)),height=tr.h))
# worst: all records overlap and node checks exactly n
allrec=[(i,2000+i,str(i)) for i in range(1024)];alltr=build(allrec);allf,allt=query(alltr,(1024,1025))
# simple unbalanced right chain, with query near end requiring traversal n
chain=None
for i in reversed(range(128)):
    a=Node((i*10,i*10+5,str(i)),r=chain);chain=pull(a)
bal=build([(i*10,i*10+5,str(i)) for i in range(128)])
fq,tq=query(chain,(1270,1271));fb,tb=query(bal,(1270,1271));assert fq==fb
def dump(n):
    if not n:return None
    return dict(record=n.record,maxend=n.maxend,height=n.h,left=dump(n.l),right=dump(n.r))
boundary_examples=[(0,4,'a'),(4,8,'b'),(4,8,'c'),(4,4,'empty')]
be_tree=build(boundary_examples);boundary=[]
for a,b in [(0,4),(4,5),(4,4),(8,9)]:
 f,t=query(be_tree,(a,b));assert set(f)=={r[2] for r in boundary_examples if overlaps(r,(a,b))};boundary.append(dict(q=[a,b],found=f))
rotations=[]
for name,order in [('LL',[3,2,1]),('RR',[1,2,3]),('LR',[3,1,2]),('RL',[1,3,2])]:
 tr=None;rs=[]
 for j in order:
  rec=(j,j+10,str(j));rs.append(rec);tr=insert(tr,rec);assert check(tr)==sorted(rs,key=key)
 assert tr.record[0]==2
 rotations.append(dict(case=name,tree=dump(tr)))
 dd=build([(0,6,'a'),(2,9,'b'),(4,7,'c')]);dd=delete(dd,(2,'b'));assert check(dd)==[(0,6,'a'),(4,7,'c')]
result=dict(rotations=rotations,two_child_delete=dump(dd),boundary=boundary,records=records,query=q,found=found,trace=trace,tree=dump(root),after_delete=after,after_trace=atrace,after_tree=dump(mut),rotation_tree=dump(rot),random_seed=894,ops=ops,brute_record_checks=checked,scales=scales,all_overlap=dict(n=1024,hits=len(allf),visits=len(allt)),degenerate=dict(n=128,chain_height=chain.h,balanced_height=bal.h,chain_visits=len(tq),balanced_visits=len(tb)),empty=query(root,(12,12)))
(ROOT/'results.json').write_text(json.dumps(result,indent=2))
meta=[]
def fig(t,s=(7.2,4.7)):
 f,a=plt.subplots(figsize=s,dpi=110,layout='constrained');a.set_title(t,fontproperties=title);return f,a
def save(f,n,role):
 p=ROOT/'assets'/f'{n:02}.png';f.savefig(p);plt.close(f)
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path=f'assets/{n:02}.png',type='原创时间轴与实际数据结构仿真',role=role,width=w,height=h,minimum_font_px=23))
def intervals(a,rs,q=None,selected=None):
 for j,(s,e,i) in enumerate(rs):
  c=O if selected and i in selected else B
  if s<e:a.barh(j,e-s,left=s,height=.57,color=c,alpha=.85)
  else:a.scatter([s],[j],marker='x',color=G,s=55)
 if q:a.axvspan(*q,color=O,alpha=.15)
 a.set(yticks=range(len(rs)),yticklabels=[r[2] for r in rs],xlabel='时间（整数刻度）');a.invert_yaxis()
def treeplot(a,n,styles=None,showmax=True):
    styles=styles or {};coords={};edges=[];rank=0;total_height=height(n)
    def walk(n,d=0):
        nonlocal rank
        if not n:return
        walk(n.l,d+1);x=rank;rank+=1;coords[n.record[2]]=(x,-d,n)
        if n.l:edges.append((n.record[2],n.l.record[2]))
        if n.r:edges.append((n.record[2],n.r.record[2]))
        walk(n.r,d+1)
    walk(n)
    for u,v in edges:
        x,y,_=coords[u];xx,yy,_=coords[v];a.plot([x,xx],[y,yy],color=G,lw=1.6)
    for i,(x,y,n) in coords.items():
        c=styles.get(i,'#dce9f2');a.add_patch(Rectangle((x-.47,y-.41),.94,.82,fc=c,ec=D,lw=1.1,zorder=3))
        s,e,_=n.record
        a.text(x,y+.23 if showmax else y+.13,i,ha='center',va='center',fontsize=17,zorder=4)
        a.text(x,y if showmax else y-.13,f'{s},{e}',ha='center',va='center',fontsize=17,zorder=4)
        if showmax:a.text(x,y-.23,f'M={n.maxend:g}',ha='center',va='center',fontsize=17,zorder=4)
    a.set(xlim=(-.55,rank-.45),ylim=(-max(total_height,1)+.55,.55));a.axis('off')
f,a=fig('时间轴：哪些片段与选区重叠？',(7.2,5.2));intervals(a,records,q,found);save(f,1,'实际时间轴样本与命中片段')
f,a=fig('首尾相接，不代表时间有交叠')
for j,(s,e,i) in enumerate([(0,4,'A'),(4,8,'B'),(3,6,'C')]):
 a.plot([s,e],[j,j],color=B if i!='C' else O,lw=5);a.scatter([s],[j],c=B if i!='C' else O,s=70,zorder=3);a.scatter([e],[j],facecolors='white',edgecolors=B if i!='C' else O,s=70,zorder=3)
a.axvline(4,ls='--',color=G);a.set(yticks=[0,1,2],yticklabels=['A[0,4)','B[4,8)','C[3,6)'],xlabel='时间',xlim=(-.3,8.3),ylim=(-.5,2.5));a.invert_yaxis();save(f,2,'半开区间连接和真实交叠的边界示意')
f,a=fig('只按起点查，会漏掉长片段A')
intervals(a,records[:7],q,found);a.axvline(12,color=P,ls='--');save(f,3,'仅检索起点在选区之内无法找到较早开始的交叠段')
f,a=fig('按起点排序，相同起点按编号排序')
for j,r in enumerate(sorted(records[:-1],key=key)):
 a.add_patch(Rectangle((j%5,(j//5)*1.1),.92,.8,fc='#dce9f2' if r[0]!=10 else '#f5d9b9',ec=D));a.text(j%5+.46,(j//5)*1.1+.4,f'{r[2]}\n{r[0]}',ha='center',va='center')
a.set(xlim=(-.1,5.1),ylim=(2.2,-.2));a.axis('off');save(f,4,'排序键使用起点与ID，两个起点10记录均保留')
f,a=fig('按起点组织成平衡二叉搜索树')
treeplot(a,root,showmax=False);save(f,5,'实际中位数构建的搜索树结构')
f,a=fig('每个节点多存一个子树的最晚结束时间')
treeplot(a,root);save(f,6,'完整树各节点实际maxEnd注释')
f,a=fig('M从左右子树与自身结束时间取最大')
# selected subtree C incl A/B/D actual max
n=root.l;assert n.record[2]=='C'
vals=[n.record[1],mx(n.l),mx(n.r)];a.bar(range(3),vals,color=[B,O,P]);a.set(xticks=range(3),xticklabels=['C自身结束','左子树M','右子树M'],ylabel='时间',ylim=(0,23))
for j,z in enumerate(vals):a.text(j,z+.5,f'{z:g}',ha='center')
save(f,7,'C节点实际maxEnd由子树20传递')
f,a=fig('最晚结束≤12：整组都在选区之前')
intervals(a,[(2,4,'B'),(5,8,'C'),(8,11,'D')],q);a.axvline(11,color=B,ls='--');a.axvline(12,color=O,ls='--');save(f,8,'所有结束不晚于查询起点的安全剪枝示意')
f,a=fig('若起点≥16，右子树无需再找')
intervals(a,[(21,24,'H'),(30,32,'I')],q);a.axvline(16,color=O,ls='--');save(f,9,'按起点顺序省去右子树的实际片段')
styles={i:'#f5d9b9' if v=='visit' else '#ddd' if v=='max-prune' else '#d7d3eb' for i,v in trace}
for i in found:styles[i]='#cfe7d7'
f,a=fig('实际查询经过的节点')
treeplot(a,root,styles);save(f,10,'查询12..16实际访问命中、剪枝节点')
f,a=fig('结果：A、E、F与G都相交')
intervals(a,[r for r in records if r[2] in found],q,found);save(f,11,'实际结果的四个片段与查询范围')
f,a=fig('删除长片段A后，左侧M随之减少')
treeplot(a,mut);save(f,12,'实际AVL删除并更新子树maxEnd')
f,a=fig('删除后，同一查询少了三个检查')
a.bar([0,1],[len(trace),len(atrace)],color=[O,B]);a.set(xticks=[0,1],xticklabels=['删除前','删除后'],ylabel='检查节点数',ylim=(0,max(len(trace),len(atrace))*1.25))
for i,n in enumerate([len(trace),len(atrace)]):a.text(i,n+.2,str(n),ha='center')
save(f,13,'删除长片段后实际剪枝检查数变化')
f,a=fig('左旋后，节点的M也要重新计算')
treeplot(a,rot);save(f,14,'实际AVL插入X/Y/Z后旋转树及M')
f,a=fig('稀疏时间轴：检查数量接近树高的量级')
ns=[r['n'] for r in scales];a.plot(ns,[r['mean_visits'] for r in scales],'-o',color=B,label='树平均检查');a.plot(ns,ns,'--',color=O,label='逐条扫描');a.set(xscale='log',yscale='log',xlabel='片段数',ylabel='检查数');a.legend();save(f,15,'静态稀疏数据100次查询的实际平均访问数')
f,a=fig('所有片段都相交，仍需返回全部')
a.bar([0,1],[len(allt),len(allf)],color=[B,O]);a.set(xticks=[0,1],xticklabels=['检查节点','命中片段'],ylabel='数量',ylim=(0,1250))
for i,y in enumerate([len(allt),len(allf)]):a.text(i,y+23,str(y),ha='center')
save(f,16,'全重叠最坏情形的1024检查与1024输出')
f,a=fig('同128个片段：链形树与平衡树')
a.bar([0,1],[len(tq),len(tb)],color=[O,B]);a.set(xticks=[0,1],xticklabels=['退化链','平衡树'],ylabel='检查节点数',ylim=(0,145))
for i,y in enumerate([len(tq),len(tb)]):a.text(i,y+3,str(y),ha='center')
save(f,17,'同一次末端查询不平衡与平衡树的实际节点检查数')
f,a=fig('3000次混合操作后的实际核验')
a.bar(range(3),list(ops.values()),color=[B,O,P]);a.set(xticks=range(3),xticklabels=['插入','删除','查询'],ylabel='次数',ylim=(0,max(ops.values())*1.17))
for i,y in enumerate(ops.values()):a.text(i,y+25,str(y),ha='center')
save(f,18,'实际随机AVL操作及朴素结果对照类别统计')
(ROOT/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print(json.dumps(result,indent=2))
