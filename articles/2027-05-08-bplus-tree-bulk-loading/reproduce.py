"""Teaching B+ tree bulk loading and insertion, not a storage engine."""
from dataclasses import dataclass,field
from bisect import bisect_left,bisect_right
from pathlib import Path
import math,random,json,os
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle,FancyArrowPatch
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
@dataclass(eq=False)
class Page:
    id:int
    keys:list[int]=field(default_factory=list)
    children:list['Page']=field(default_factory=list)
    next:'Page|None'=None
    low:int|None=None
    @property
    def leaf(self):return not self.children
def groups(n,maximum,minimum,target):
    # Caller handles single root page. Nonroot groups must obey both bounds.
    if not (n>maximum and 1<=minimum<=target<=maximum):raise ValueError('invalid group request')
    q=min((n+target-1)//target,n//minimum)
    assert q>0
    a,r=divmod(n,q)
    out=[a+(i<r) for i in range(q)]
    assert sum(out)==n and min(out)>=minimum and max(out)<=maximum
    return out
class Tree:
    def __init__(self,L=3,F=4):
        if L<2 or F<3:raise ValueError('capacities')
        self.L=L;self.F=F;self.ml=(L+1)//2;self.mf=(F+1)//2
        self.pages=0;self.splits=0;self.changed=0;self.visits=0;self.dirty=set()
        self.root=self.new()
    def new(self,keys=None,children=None):
        self.pages+=1;p=Page(self.pages,list(keys or []),list(children or []));self.sync(p);self.dirty.add(p.id);return p
    def sync(self,p):
        if p.children:p.keys=[c.low for c in p.children[1:]];p.low=p.children[0].low
        else:p.low=p.keys[0] if p.keys else None
    def insert(self,key):
        self.dirty.clear()
        def rec(p):
            self.visits+=1
            if p.leaf:
                i=bisect_left(p.keys,key)
                if i<len(p.keys) and p.keys[i]==key:raise ValueError('duplicate key')
                p.keys.insert(i,key);self.sync(p);self.dirty.add(p.id)
                if len(p.keys)<=self.L:return None
                cut=len(p.keys)//2;right=self.new(p.keys[cut:]);p.keys=p.keys[:cut]
                right.next=p.next;p.next=right;self.sync(p);self.splits+=1;return right
            i=bisect_right(p.keys,key);oldkeys=p.keys[:];oldlow=p.low
            right=rec(p.children[i])
            if right is not None:p.children.insert(i+1,right)
            self.sync(p)
            if right is not None or p.keys!=oldkeys or p.low!=oldlow:self.dirty.add(p.id)
            if len(p.children)<=self.F:return None
            cut=len(p.children)//2;right=self.new(children=p.children[cut:]);p.children=p.children[:cut]
            self.sync(p);self.splits+=1;self.dirty.add(p.id);return right
        right=rec(self.root)
        if right:self.root=self.new(children=[self.root,right])
        self.changed+=len(self.dirty)
    @classmethod
    def bulk(cls,keys,L=3,F=4,leaf_target=None,internal_target=None):
        t=cls(L,F);t.pages=0;t.dirty.clear() # initial empty root not counted in bulk construction
        T=L if leaf_target is None else leaf_target;U=F if internal_target is None else internal_target
        if not(t.ml<=T<=L and t.mf<=U<=F):raise ValueError('fill target')
        keys=list(keys)
        if any(a>=b for a,b in zip(keys,keys[1:])):raise ValueError('need sorted unique keys')
        if len(keys)<=L:t.root=t.new(keys);t.changed=1;return t
        pos=0;layer=[]
        for size in groups(len(keys),L,t.ml,T):
            layer.append(t.new(keys[pos:pos+size]));pos+=size
        for a,b in zip(layer,layer[1:]):a.next=b
        while len(layer)>F:
            pos=0;higher=[]
            for size in groups(len(layer),F,t.mf,U):
                higher.append(t.new(children=layer[pos:pos+size]));pos+=size
            layer=higher
        t.root=t.new(children=layer);t.changed=t.pages;return t
    def descend(self,key):
        p=self.root;v=1
        while not p.leaf:p=p.children[bisect_right(p.keys,key)];v+=1
        return p,v
    def find(self,key):
        p,v=self.descend(key);i=bisect_left(p.keys,key)
        return i<len(p.keys) and p.keys[i]==key,v
    def range(self,lo,hi):
        if lo>=hi:return [],0
        p,v=self.descend(lo);out=[];i=bisect_left(p.keys,lo)
        while p:
            for k in p.keys[i:]:
                if k>=hi:return out,v
                out.append(k)
            p=p.next;i=0
            if p:v+=1
        return out,v
    def verify(self,expected):
        all_leaves=[];seen=set();depths=set();levels={}
        def rec(p,depth,root=False):
            assert p.id not in seen;seen.add(p.id);levels.setdefault(depth,[]).append(p)
            if p.leaf:
                assert p.keys==sorted(set(p.keys))
                assert (0 if root else self.ml)<=len(p.keys)<=self.L
                assert p.low==(p.keys[0] if p.keys else None)
                all_leaves.append(p);depths.add(depth)
                return p.keys
            assert (2 if root else self.mf)<=len(p.children)<=self.F
            a=[rec(c,depth+1) for c in p.children]
            assert all(a) and all(v[-1]<w[0] for v,w in zip(a,a[1:]))
            assert p.keys==[c[0] for c in a[1:]] and p.low==a[0][0]
            return [k for v in a for k in v]
        assert rec(self.root,0,True)==expected
        assert len(depths)==1 and len(seen)==self.pages
        assert all(p.next is q for p,q in zip(all_leaves,all_leaves[1:])) and all_leaves[-1].next is None
        p=all_leaves[0];chain=[];chain_seen=set()
        while p:
            assert p.id not in chain_seen;chain_seen.add(p.id);chain.extend(p.keys);p=p.next
        assert chain==expected and len(chain_seen)==len(all_leaves)
        return all_leaves,levels
def stats(t,keys):
    leaves,lv=t.verify(keys)
    occ=[len(p.keys) for p in leaves]
    return {'pages':t.pages,'leaves':len(leaves),'internal':t.pages-len(leaves),'height':len(lv),'leaf_fill':len(keys)/(len(leaves)*t.L),'leaf_sizes':occ,'splits':t.splits,'changed':t.changed,'insert_path_visits':t.visits}
def build_inserts(keys,L,F):
    t=Tree(L,F)
    for k in keys:t.insert(k)
    return t
def verify_queries(t,keys,queries,ranges):
    for k in queries:
        i=bisect_left(keys,k);want=i<len(keys) and keys[i]==k
        assert t.find(k)[0]==want
    for a,b in ranges:
        want=keys[bisect_left(keys,a):bisect_left(keys,b)] if a<b else []
        assert t.range(a,b)[0]==want
# deterministic complete small boundary coverage
rng=random.Random(264);builds=0;points=0;ranges_test=0;group_cases=0
for L,F in [(2,3),(3,4),(4,5),(5,6),(8,9)]:
 for n in range(61):
    keys=sorted(rng.sample(range(-300,300),n));perm=keys[:];rng.shuffle(perm)
    qs=list(range(-305,306,13))+keys
    rr=[tuple(rng.sample(range(-320,321),2)) for _ in range(20)]+[(0,0),(-400,400)]
    for T,U in [(L,F),((L+1)//2,(F+1)//2)]:
        t=Tree.bulk(keys,L,F,T,U);t.verify(keys);verify_queries(t,keys,qs,rr);builds+=1;points+=len(qs);ranges_test+=len(rr)
    t=build_inserts(perm,L,F);t.verify(keys);verify_queries(t,keys,qs,rr);builds+=1;points+=len(qs);ranges_test+=len(rr)
for maximum in range(2,30):
 for n in range(maximum+1,140):
    for target in range((maximum+1)//2,maximum+1):
        groups(n,maximum,(maximum+1)//2,target);group_cases+=1
for bad in [[1,1],[2,1]]:
    try:Tree.bulk(bad)
    except ValueError:pass
    else:raise AssertionError('bad keys')
t=Tree.bulk([1])
try:t.insert(1)
except ValueError:pass
else:raise AssertionError('duplicate')
# Main 100k keys, leave odd integers for second-stage inserts.
n=100000;keys=list(range(0,2*n,2));order=keys[:];rng=random.Random(901);rng.shuffle(order)
L,F=126,252;T=math.floor(.8*L)
trees=[build_inserts(keys,L,F),build_inserts(order,L,F),Tree.bulk(keys,L,F),Tree.bulk(keys,L,F,T)]
labels=['顺序逐条','随机逐条','批量满装','批量80%']
before=[stats(t,keys) for t in trees]
qs=[rng.randrange(-100,2*n+100) for _ in range(2000)]
rr=[(a,a+rng.randrange(0,800)) for a in [rng.randrange(-100,2*n+100) for _ in range(1000)]]
for t in trees:verify_queries(t,keys,qs,rr)
samples=[(1234,7890),(12340,12400),(199980,200010)]
qr=[{'range':[a,b],'records':len(trees[0].range(a,b)[0]),'visits':[t.range(a,b)[1] for t in trees]} for a,b in samples]
qpoint=[t.find(10000)[1] for t in trees]
newkeys=rng.sample(range(1,2*n,2),10000);allkeys=sorted(keys+newkeys)
after=[]
for t,old in zip(trees,before):
    for k in newkeys:t.insert(k)
    z=stats(t,allkeys);verify_queries(t,allkeys,qs,rr);z['added_splits']=z['splits']-old['splits'];z['added_changed']=z['changed']-old['changed'];after.append(z)
res={'main':{'initial':n,'new':len(newkeys),'leaf_capacity':L,'internal_capacity':F,'target80':T,'seed':901,'labels':labels,'before':before,'after':after,'query_ranges':qr,'point_visits':qpoint},'oracle':{'small_builds':builds,'small_point_checks':points,'small_range_checks':ranges_test,'group_configs':group_cases,'large_point_checks':4*2*len(qs),'large_range_checks':4*2*len(rr),'duplicate_rejections':3}}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
# Draw original diagrams and actual model plots.
FONT=os.getenv('BPLUS_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':15,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
META=[];blue='#3478a8';orange='#ca603d';green='#42836f';gray='#78889b'
def fig(r=1,c=1,h=4.6):return plt.subplots(r,c,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
 f.tight_layout(pad=.7);p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
 with Image.open(p) as im:META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创B+树模型及数值图','width':im.width,'height':im.height,'minimum_font_px':33})
def canvas(a,w=12,h=6):a.set(xlim=(0,w),ylim=(0,h));a.axis('off')
def box(a,x,y,w,h,t,c=blue,fs=18):
 a.add_patch(Rectangle((x,y),w,h,facecolor='white',edgecolor=c,lw=2));a.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=fs,color='#253747')
def arrow(a,x,y,X,Y,c=gray):a.add_patch(FancyArrowPatch((x,y),(X,Y),arrowstyle='-|>',mutation_scale=14,lw=1.5,color=c))
def row(a,blocks,y,h=.8,w=2.35):
 gap=(12-len(blocks)*w)/(len(blocks)+1)
 for i,b in enumerate(blocks):box(a,gap+(w+gap)*i,y,w,h,str(b),blue,16)
def plotbars(a,key,title,z=before):
 v=[r[key] for r in z];a.bar(range(4),v,color=[blue,orange,green,gray]);a.set_xticks(range(4),labels,rotation=13);a.set_title(title);a.grid(axis='y',alpha=.2)
f,ax=fig(h=5.2);a=ax[0,0];canvas(a)
box(a,.5,4.4,5,1,'逐条定位并修改',orange);box(a,6.5,4.4,5,1,'先排序再批量装页',green)
for y,t in [(3,'根 → 叶'),(1.5,'分裂 → 父页')]:box(a,1,y,4,1,t,orange)
arrow(a,3,4.4,3,4);arrow(a,3,3,3,2.5)
for y,t in [(3,'连续生成叶页'),(1.5,'自底向上建父页')]:box(a,7,y,4,1,t,green)
arrow(a,9,4.4,9,4);arrow(a,9,3,9,2.5)
save(f,1,'两种创建相同索引的实际工作顺序')
f,ax=fig(h=4.4);a=ax[0,0];canvas(a)
box(a,4.4,4.3,3.2,1,'30 | 60',orange)
for i,t in enumerate(['10 20','30 40','60 70']):
 x=1+i*4;box(a,x,1.2,2.3,1,t,blue);arrow(a,6,4.3,x+1.15,2.2)
 if i<2:arrow(a,x+2.3,1.7,x+4,1.7,green)
a.text(6,.55,'内部键是右孩子最小键；叶子保存记录',ha='center',fontsize=17)
save(f,2,'B+树内部路标与叶页数据作用')
f,ax=fig(h=4.5);a=ax[0,0];canvas(a)
box(a,1.3,4.1,6,.8,'旧页：10 20 30',blue,17);box(a,8,4.1,2.7,.8,'待插 40',orange,17);a.text(6,5.4,'单页插入第4条会超容量',ha='center')
row(a,['10 20','30 40'],1.2,w=4);a.text(6,.45,'普通插入分裂成两个合法叶页',ha='center')
arrow(a,6,3.8,6,2.3)
save(f,3,'逐条插入的常规溢出分裂')
f,ax=fig(h=4.3);a=ax[0,0];canvas(a)
row(a,['8 2 9','1 4 6','7 3 5'],4.3,w=3.4);a.text(6,5.55,'排序示意：9条无序记录',ha='center')
row(a,['1 2 3','4 5 6','7 8 9'],1.1,w=3.4);a.text(6,.4,'先排序，随后连续消费',ha='center')
arrow(a,6,4.2,6,2.2)
save(f,4,'先排序再按键连续消费的输入流')
f,ax=fig(h=5);a=ax[0,0];canvas(a)
row(a,['1 2 3','4 5 6','7 8 9','10'],4.3,w=2.45);a.text(6,5.55,'贪心装满：尾页1条不合法',ha='center')
row(a,['1 2 3','4 5 6','7 8','9 10'],1.2,w=2.45);a.text(6,.45,'均衡装页：3、3、2、2',ha='center')
arrow(a,6,4.2,6,2.2)
save(f,5,'十条数据的尾页不足与均衡分组')
f,ax=fig(h=4.8);a=ax[0,0];canvas(a)
for i,(t,col) in enumerate([('20条 / 目标3条',blue),('q=min(7,10)=7',orange),('20=7×2+6',green),('6页3条，1页2条',blue)]):
 box(a,1,4.8-i*1.35,10,.9,t,col)
 if i<3:arrow(a,6,4.8-i*1.35,6,4.35-i*1.35)
save(f,6,'二十条记录精确计算组数和余数')
f,ax=fig(h=7.1);a=ax[0,0];canvas(a,12,8.7)
for i,t in enumerate(['1 2 3','4 5 6','7 8 9','10 11 12','13 14 15','16 17 18','19 20']):
 y=7.6-i*1.1;box(a,2,y,4.5,.66,t,blue,17);a.text(1.7,y+.33,f'L{i+1}',ha='right',va='center',fontsize=16)
 if i<6:arrow(a,4.25,y,4.25,y-.44,green)
 else:
  arrow(a,4.25,y,4.25,y-.42,green);a.text(4.25,y-.62,'空（None）',ha='center',va='center',fontsize=16)
a.text(9,4.3,'叶页链\n按键顺序',ha='center',va='center',color=green)
save(f,7,'二十条记录生成的完整七叶页链')
f,ax=fig(h=5);a=ax[0,0];canvas(a)
box(a,1,4.3,5,1,'A：4 | 7 | 10',orange);box(a,6.5,4.3,4.5,1,'B：16 | 19',orange)
for i,t in enumerate(['L1','L2','L3','L4','L5','L6','L7']):
 x=.15+i*1.7;box(a,x,1.4,1.5,.8,t,blue,15);arrow(a,3.5 if i<4 else 8.75,4.3,x+.75,2.2)
a.text(6,.6,'7个孩子均衡为4、3（不是4、3条记录）',ha='center',fontsize=17)
save(f,8,'七叶页作为孩子，分为两个内部父页')
f,ax=fig(h=4.5);a=ax[0,0];canvas(a)
box(a,4.3,4.35,3.4,.9,'根：13',green)
for x,t in [(1,'A：4 | 7 | 10'),(6.5,'B：16 | 19')]:
 box(a,x,1.6,4.5,1,t,orange);arrow(a,6,4.35,x+2.25,2.6)
a.text(3.25,.8,'最小键1',ha='center');a.text(8.75,.8,'最小键13',ha='center')
save(f,9,'根页从两个父页的子树最小键得到13')
f,ax=fig(h=5.1);a=ax[0,0];canvas(a)
box(a,4.3,4.7,3.4,.8,'13',green);box(a,1,3.05,4.5,.8,'4 | 7 | 10',orange);box(a,6.5,3.05,4.5,.8,'16 | 19',orange)
arrow(a,6,4.7,8.75,3.85,green)
for x,t in [(3.6,'13 14 15'),(6.45,'16 17 18'),(9.3,'19 20')]:
 box(a,x,1.2,2.5,.8,t,blue,16);arrow(a,8.75,3.05,x+1.25,2,green if x==3.6 else gray)
a.text(6,.45,'查13：相等路标走右 → 首个孩子',ha='center')
save(f,10,'点查13的三页路径及等号归右')
f,ax=fig(h=4.7);a=ax[0,0];canvas(a)
row(a,['7 8 9','10 11 12','13 14 15','16 17 18'],2.4,w=2.6)
for i in range(3):arrow(a,.5+2.9*i+2.35,2.8,.5+2.9*(i+1),2.8,green)
a.text(6,4.6,'范围 [8,16)：只需首次从根定位',ha='center')
a.text(6,1.4,'8,9 → 10,11,12 → 13,14,15 → 遇16停止',ha='center',fontsize=16)
save(f,11,'范围跨叶及遇到右端停止')
f,ax=fig(h=4.8);a=ax[0,0];canvas(a)
for i,(n,c) in enumerate([(126,blue),(100,green)]):
 y=4.3-i*2.2;a.add_patch(Rectangle((.8,y),10,1,facecolor='white',edgecolor=gray));a.add_patch(Rectangle((.8,y),10*n/126,1,facecolor=c,alpha=.75));a.text(5.8,y+.5,f'{n} / 126',ha='center',va='center');a.text(5.8,y-.45,'满装' if i==0 else '80%目标：每页约26空位',ha='center')
save(f,12,'同页容量下满装和留空间的差别')
f,ax=fig(h=4.6);a=ax[0,0];plotbars(a,'leaves','初始10万键：实际模型叶页数');save(f,13,'四种构建策略实际叶页数')
f,ax=fig(h=4.6);a=ax[0,0];plotbars(a,'leaf_fill','初始10万键：平均叶页占用率');a.set_ylim(0,1.05);save(f,14,'四种构建策略实际页填充率')
f,ax=fig(h=4.6);a=ax[0,0];plotbars(a,'changed','构建阶段：逻辑修改页计数');a.set_yscale('log');save(f,15,'逻辑修改页总次数对比（对数坐标）')
f,ax=fig(h=4.6);a=ax[0,0];plotbars(a,'splits','构建阶段：实际分裂次数');save(f,16,'逐条构建与批量构建实际分裂次数')
f,ax=fig(h=4.7);a=ax[0,0];plotbars(a,'added_splits','再插入同一批1万随机奇数键',after);save(f,17,'后续随机写入触发的实际新增分裂')
f,ax=fig(h=4.9);a=ax[0,0]
for i,z in enumerate(after):
 vals=np.bincount(z['leaf_sizes'],minlength=L+1);a.plot(np.arange(L+1),vals,label=labels[i],lw=1.8,c=[blue,orange,green,gray][i])
a.set(xlabel='后续插入后单叶页键数',ylabel='叶页数',title='写入后的实际占用分布');a.legend();a.grid(alpha=.2);save(f,18,'后续写入后实际叶页占用分布')
f,ax=fig(h=5.2);a=ax[0,0];canvas(a)
row(a,['1 4 8','2 5 9','3 6 7'],4.3,w=3.4);a.text(6,5.55,'各内存块独立排序后写成有序段',ha='center')
for x in [2.4,6,9.6]:arrow(a,x,4.3,6,2.55)
box(a,2,1.4,8,1.1,'多路归并：1 2 3 4 5 6 7 8 9',green,16)
a.text(6,.5,'排序完成后才送入批量建树',ha='center');save(f,19,'内存不足时外部排序的多路归并输入')
f,ax=fig(h=4.4);a=ax[0,0];a.axis('off')
for yy,t in [(.93,'独立有序列表和递归不变量'),(.73,f'小树构建 {builds} 组'),(.54,f'组数边界 {group_cases} 组'),(.35,f'点查 {points+4*2*len(qs):,} 次'),(.16,f'范围 {ranges_test+4*2*len(rr):,} 次')]:a.text(.5,yy,t,ha='center',fontsize=18)
save(f,20,'小树边界及实际大树独立查询核验')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'before':[{k:v for k,v in z.items() if k!='leaf_sizes'} for z in before],'after':[{k:v for k,v in z.items() if k!='leaf_sizes'} for z in after],'query_ranges':qr,'point_visits':qpoint,'oracle':res['oracle']},ensure_ascii=False))
