"""Stable-ID reorder: independent move graph, brute LIS, DP and O(n log n) planner."""
from pathlib import Path
from bisect import bisect_left
from collections import deque,Counter
from itertools import combinations
from math import factorial
import os,json,random,platform
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets'; OUT.mkdir(exist_ok=True)
FONT=next(p for p in [os.getenv('LIS_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if p and Path(p).is_file())
INDEX=int(os.getenv('LIS_FONT_INDEX','2'))
CMAP=TTFont(FONT,fontNumber=INDEX).getBestCmap()
def mapping(old,new):
    if len(set(old))!=len(old) or len(set(new))!=len(new):
        raise ValueError('IDs must be unique')
    if set(old)!=set(new):
        raise ValueError('reorder requires same ID set')
    pos={key:i for i,key in enumerate(old)}
    return [pos[key] for key in new]
def lis_indices(xs,trace=False):
    """Strict LIS; return indices in input xs; never reconstruct from tail values alone."""
    tails=[];ends=[];prev=[-1]*len(xs);steps=[]
    for i,v in enumerate(xs):
        k=bisect_left(tails,v)
        if k:prev[i]=ends[k-1]
        if k==len(tails):tails.append(v);ends.append(i)
        else:tails[k]=v;ends[k]=i
        if trace:steps.append(dict(i=i,value=v,slot=k,prev=prev[i],tails=list(tails),ends=list(ends)))
    path=[]
    j=ends[-1] if ends else -1
    while j!=-1:path.append(j);j=prev[j]
    path.reverse()
    return path,steps,prev
def dp_length(xs):
    d=[]
    for i,x in enumerate(xs):
        d.append(1+max((d[j] for j in range(i) if xs[j]<x),default=0))
    return max(d,default=0),d
def brute_length(xs):
    for k in range(len(xs),-1,-1):
        for idx in combinations(range(len(xs)),k):
            if all(xs[i]<xs[j] for i,j in zip(idx,idx[1:])):return k
    raise AssertionError('empty always exists')
def plan(old,new):
    x=mapping(old,new)
    path,_,_=lis_indices(x)
    keep={new[i] for i in path}
    work=list(old);moves=[]
    placed=set(keep)
    assert [v for v in work if v in placed]==[v for v in new if v in placed]
    for j in range(len(new)-1,-1,-1):
        v=new[j]
        if v in keep:continue
        a=new[j+1] if j+1<len(new) else None
        old_i=work.index(v); before=list(work)
        work.pop(old_i)
        to_i=work.index(a) if j+1<len(new) else len(work)
        work.insert(to_i,v)
        assert work!=before # a maximal LIS suffices to rule out redundant no-op
        placed.add(v)
        assert [v for v in work if v in placed]==[v for v in new if v in placed]
        moves.append(dict(id=v,before_id=a,append=(j+1==len(new)),from_index=old_i,to_index=to_i,state=list(work)))
    assert work==list(new) and len(moves)==len(new)-len(path)
    return [new[i] for i in path],moves
def bfs_dist(n):
    """Graph oracle: all tuples, all single remove/insert actions, shortest path by BFS."""
    src=tuple(range(n));d={src:0};q=deque([src])
    while q:
        u=q.popleft()
        for i in range(n):
            remain=u[:i]+u[i+1:]
            for j in range(n):
                v=remain[:j]+(u[i],)+remain[j:]
                if v not in d:
                    d[v]=d[u]+1;q.append(v)
    assert len(d)==factorial(n)
    return d
def check_path(xs,path):
    assert all(i<j and xs[i]<xs[j] for i,j in zip(path,path[1:]))
old=list('ABCDEFGH');new=list('DABGCEFH');x=mapping(old,new)
path,steps,prev=lis_indices(x,True);L,d=dp_length(x);keep,moves=plan(old,new)
assert keep==list('ABCEFH') and L==6 and [m['id'] for m in moves]==list('GD')
assert [m['state'] for m in moves]==[list('ABGCDEFH'),new]
counter=[2,5,3,4,0,1]
cpath,ctrace,cprev=lis_indices(counter,True)
assert [counter[i] for i in cpath]==[2,3,4] and ctrace[-1]['tails']==[0,1,4]
multi=list('BADC');multi_old=list('ABCD')
mpath,_,_=lis_indices(mapping(multi_old,multi)); assert len(mpath)==2
reverse_n=6;rev=list(range(reverse_n-1,-1,-1));adj_swaps=sum(a>b for i,a in enumerate(rev) for b in rev[i+1:])
assert adj_swaps==15
summary=[];all_checks=0; histogram={}
for n in range(8):
    dmap=bfs_dist(n); counts=Counter(dmap.values())
    for target,dist in dmap.items():
        xs=list(target);p,_,_=lis_indices(xs);check_path(xs,p)
        assert len(p)==brute_length(xs)==dp_length(xs)[0]
        k,m=plan(list(range(n)),xs)
        assert dist==len(m)==n-len(p)==n-len(k)
    all_checks+=len(dmap)
    summary.append(dict(n=n,permutations=len(dmap),max_distance=max(dmap.values())))
    if n==7:histogram=dict(sorted(counts.items()))
assert all_checks==5914
rng=random.Random(20270102);rand_summary=[]
for n in [8,16,32,64]:
    count=100;min_l=n;max_l=0
    for _ in range(count):
        o=list(range(n));t=o[:];rng.shuffle(o);rng.shuffle(t);xs=mapping(o,t)
        p,_,_=lis_indices(xs);check_path(xs,p);assert len(p)==dp_length(xs)[0]
        k,m=plan(o,t);assert len(m)==n-len(k)==n-len(p)
        min_l=min(min_l,len(p));max_l=max(max_l,len(p))
    rand_summary.append(dict(n=n,cases=count,min_lis=min_l,max_lis=max_l))
# Strict/nondecreasing distinction independent of valid ID mapping.
equal_seq=[2,2,2];assert len(lis_indices(equal_seq)[0])==1
bad=[(['A','A'],['A','A']),(['A','B'],['A','A']),(['A','B'],['A','C']),(['A','B'],['A'])]
for o,t in bad:
    try:mapping(o,t)
    except ValueError:pass
    else:raise AssertionError('bad reorder accepted')
mixed_old=list('ABCDE');mixed_new=list('DAXCE')
common=set(mixed_old)&set(mixed_new)
common_old=[v for v in mixed_old if v in common];common_new=[v for v in mixed_new if v in common]
mixed_keep,mixed_moves=plan(common_old,common_new);assert mixed_keep==list('ACE') and len(mixed_moves)==1
work=mixed_old[:];work.remove('B');work=mixed_moves[-1]['state'][:];work.insert(work.index('C'),'X');assert work==mixed_new
res=dict(python=platform.python_version(),seed=20270102,old=old,new=new,mapping=x,lis_positions=path,keep=keep,moves=moves,dp=d,steps=steps,prev=prev,counter=counter,counter_steps=ctrace,counter_path=cpath,counter_prev=cprev,small_exhaustive=summary,all_cases=all_checks,n7_histogram=histogram,random_checks=rand_summary,invalid_cases=len(bad),reverse_n=reverse_n,reverse_adjacent_swaps=adj_swaps,reverse_arbitrary_moves=reverse_n-1,mixed_old=mixed_old,mixed_new=mixed_new,mixed_common_old=common_old,mixed_common_new=common_new,mixed_keep=mixed_keep,mixed_moves=mixed_moves)
(HERE/'results.json').write_text(json.dumps(res,indent=2)+'\n')
W=960
BG='#f8fafc'; INK='#172b42'; GRAY='#405771'; BLUE='#104a95'; ORANGE='#b54a08'; GREEN='#08684e'; PALE='#e7edf5'; GRID='#afbfce'
def rgb(c):
    return tuple(int(c[i:i+2],16) for i in (1,3,5)) if isinstance(c,str) else c
def lum(c):
    v=[x/255 for x in rgb(c)];return sum(w*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x,w in zip(v,[.2126,.7152,.0722]))
def contrast(a,b):
    l=sorted([lum(a),lum(b)]);return (l[1]+.05)/(l[0]+.05)
meta=[]
class Sheet:
    def __init__(self,title,sub=None):
        self.im=Image.new('RGB',(W,4000),BG);self.d=ImageDraw.Draw(self.im);self.boxes=[];self.y=34
        self.txt(40,self.y,title,43,INK);self.y+=68
        if sub:self.note(sub,GRAY)
    def txt(self,x,y,t,size=36,color=INK,anchor=None,back=BG,frame=None):
        t=str(t);assert size>=34 and all(ord(c) in CMAP or c.isspace() for c in t),(t,[c for c in t if ord(c) not in CMAP])
        font=ImageFont.truetype(FONT,size,index=INDEX)
        b=self.d.textbbox((x,y),t,font=font,anchor=anchor)
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=4000,(t,b)
        if frame:assert frame[0]+5<=b[0] and b[2]<=frame[2]-5 and frame[1]+5<=b[1] and b[3]<=frame[3]-5,(t,b,frame)
        for q in self.boxes:assert min(b[2],q[2])<=max(b[0],q[0]) or min(b[3],q[3])<=max(b[1],q[1]),(t,b,q)
        assert contrast(color,back)>=4.5,(color,back)
        before=self.im.crop(b).tobytes()
        self.d.text((x,y),t,fill=color,font=font,anchor=anchor)
        assert self.im.crop(b).tobytes()!=before,t
        self.boxes.append(b)
    def note(self,t,color=INK):
        self.txt(40,self.y,t,36,color);self.y+=58
    def line(self,xy,fill=GRID,width=4):
        self.d.line(xy,fill=fill,width=width)
    def box(self,b,fill=PALE,outline=GRID):
        self.d.rounded_rectangle(b,radius=15,fill=fill,outline=outline,width=3)
    def table(self,heads,rows,widths):
        for i,row in enumerate([heads]+rows):
            x=40; back=PALE if i%2 else BG
            if i%2:self.d.rectangle((40,self.y-3,920,self.y+52),fill=back)
            for t,w in zip(row,widths):
                self.txt(x+10,self.y,t,35,BLUE if i==0 else INK,back=back,frame=(x,self.y-5,x+w,self.y+55));x+=w
            self.y+=65
    def block(self,t,sub=None):
        h=115 if sub else 76;b=(70,self.y,890,self.y+h);self.box(b)
        self.txt(480,self.y+12,t,38,BLUE,'mt',PALE,b)
        if sub:self.txt(480,self.y+62,sub,35,INK,'mt',PALE,b)
        self.y+=h
    def down(self):
        self.line([(480,self.y+5),(480,self.y+44)],GRAY,7)
        self.d.polygon([(468,self.y+36),(492,self.y+36),(480,self.y+51)],fill=GRAY)
        self.y+=58
    def save(self,n,role):
        h=self.y+20;assert h<=4000 and max(b[3] for b in self.boxes)<h
        p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,h));im.save(HERE/p)
        meta.append({'path':p,'type':'原创列表重排机制示意及实际计算','role':role,'width':im.width,'height':h,'minimum_font_px':34})
# Shared sheet primitives enforce text geometry, contrast, glyph coverage, nonempty ink.
def tile_row(f,label,items,high=(),sub=None):
    f.note(label)
    n=len(items);sp=10;w=(880-(n-1)*sp)//max(1,n); y=f.y
    for i,v in enumerate(items):
        x=40+i*(w+sp);fill='#d9f0e6' if v in high else PALE
        frame=(x,y,x+w,y+72);f.box(frame,fill=fill)
        f.txt(x+w/2,y+10,v,38,GREEN if v in high else INK,'mt',fill,frame)
    f.y=y+91
    if sub:f.note(sub,GRAY)
def label_row(f,label,items,indices=()):
    f.note(label)
    n=len(items);w=880/n;y=f.y
    for i,v in enumerate(items):
        x=40+i*w;fill='#d9f0e6' if i in indices else PALE
        frame=(x+4,y,x+w-4,y+76);f.box(frame,fill=fill)
        f.txt(x+w/2,y+10,v,38,GREEN if i in indices else INK,'mt',fill,frame)
    f.y=y+96
f=Sheet('八项列表重新排序，只要移动两项','原创列表演算，绿色表示不被抽出的项目。')
tile_row(f,'原始顺序',old,keep)
tile_row(f,'第一步：G 插到 C 前',moves[0]['state'],keep)
tile_row(f,'第二步：D 插到 A 前',moves[1]['state'],keep)
f.note('绿色项目的相对顺序从头到尾没有变化。')
f.save(1,'同一八项列表的两次最少抽插操作')
f=Sheet('坐标会变，身份不必跟着变','两个同名项目，仍然是不同对象。')
for i,(title,key) in enumerate([('咖啡','id = A'),('咖啡','id = B'),('茶','id = C')]):
    yy=f.y;b=(48,yy,910,yy+96);f.box(b,fill=PALE)
    f.txt(80,yy+16,title,40,INK,back=PALE,frame=b);f.txt(650,yy+20,key,36,BLUE,back=PALE,frame=b)
    f.y+=112
f.note('记住身份 A，而不是它现在占第几行。')
f.save(2,'同名显示标题和唯一稳定身份的区别')
f=Sheet('每个新位置，写下这个 ID 的旧下标','下标从0开始，按新顺序读取旧下标。')
label_row(f,'旧身份顺序',old)
label_row(f,'旧位置编号',list(range(8)))
label_row(f,'新身份顺序',new)
label_row(f,'映射得到的序列',x,path)
f.save(3,'八项置换在目标顺序下映射旧索引')
f=Sheet('子序列可以跳过号码，顺序不能倒着读','本例绿色位置构成一个最长递增子序列。')
label_row(f,'完整序列',x,path)
label_row(f,'只读取绿色位置的值',[x[i] for i in path])
tile_row(f,'对应保留的身份',keep,keep)
f.note('保留长度为6，不要求这6项原本相邻。')
f.save(4,'子序列位置、递增值和对应保留身份')
f=Sheet('不交叉的连线就是共同相对顺序','只连出保留项目；纵向两排是旧、新位置。')
xx=lambda i:95+i*110
yy=f.y+30
for i,v in enumerate(old):f.txt(xx(i),yy,v,38,GREEN if v in keep else GRAY,'mt')
for v in keep:f.line([(xx(old.index(v)),yy+70),(xx(new.index(v)),yy+305)],GREEN,7)
for i,v in enumerate(new):f.txt(xx(i),yy+330,v,38,GREEN if v in keep else GRAY,'mt')
f.y=yy+405;f.note('若同时留下 D 与 A，它们的连线会交叉。')
f.save(5,'相对次序不变对应非交叉身份匹配')
f=Sheet('一次抽插，就能改变许多位置编号','A 移到末尾。')
tile_row(f,'原始顺序',list('ABCDEF'),list('BCDEF'))
tile_row(f,'只抽出 A，插到末尾',list('BCDEFA'),list('BCDEF'))
f.note('B 到 F 的位置全变了，却没有被抽出。')
f.save(6,'位置变化数量与主动抽插次数不是一回事')
f=Sheet('慢办法：每项尝试接在更早的小数后面','d[i] 是必须以第 i 项结尾的最长长度。')
label_row(f,'输入旧下标',x)
label_row(f,'逐项算出的 d[i]',d)
f.note('例如 x[5]=4，能接到 x[4]=2 的后面。')
f.note('d[4]=3，所以 d[5]=4。')
f.save(7,'实际二次动态规划长度数组及一次转移')
f=Sheet('同样长度，挑较小的结尾会更有余地','两条合法长度2子序列，都来自前四输入。')
tile_row(f,'长度2，以 6 结尾',[0,6])
tile_row(f,'长度2，以 1 结尾',[0,1],[0,1])
f.note('下一个数是2：可以接1，接不了6。')
tile_row(f,'较小结尾可以扩展成长度3',[0,1,2],[0,1,2])
f.save(8,'同长度最小结尾的支配关系')
f=Sheet('八次更新，维护每种长度的最小结尾','括号里是当前 tails，不是固定的一条路径。')
f.table(['读入','位置 k','更新后的 tails'],[[z['value'],z['slot'],' '.join(map(str,z['tails']))] for z in steps],[190,210,480])
f.note('k 从0开始，第 k 项对应长度 k+1。')
f.save(9,'实际主例的 tails 每一步更新记录')
f=Sheet('寻找第一个不小于 2 的槽位','当前 tails = [0,1,6]，找 lower_bound。')
f.table(['区间 [lo,hi)','mid','值','动作'],[['[0,3)',1,1,'lo = 2'],['[2,3)',2,6,'hi = 2'],['[2,2)','—','—','停止']],[290,150,140,290])
tile_row(f,'替换找到的第2号槽',[0,1,2],[2])
f.save(10,'主例实际 lower_bound 二分区间收缩')
f=Sheet('tails 不是答案本身：一个真实反例','最后记录的较小数来自输入的末尾。')
label_row(f,'原序列位置',list(range(len(counter))))
label_row(f,'原序列数值',counter)
label_row(f,'最终 tails 数值',ctrace[-1]['tails'])
f.note('0、1 的位置分别是4、5；4 的位置是3。')
f.note('4 出现得更早，不能把 0、1、4 当路径。')
f.save(11,'尾值表可能不是合法原序列子序列')
f=Sheet('另存前驱，才能从最后一个端点回溯','反例 [2,5,3,4,0,1]，前驱指向输入下标。')
f.table(['位置 i','数值','前驱下标'],[[i,v,('无' if cprev[i]<0 else cprev[i])] for i,v in enumerate(counter)],[230,230,420])
f.note('最终最长端点3，回溯 3、2、0。')
tile_row(f,'反转回溯路径的数值',[counter[i] for i in cpath],[2,3,4])
f.save(12,'实际反例前驱记录和回溯序列')
f=Sheet('倒序移动：只检查已处理项目的相对顺序','绿色为原始锚点，暂时忽略未处理的移动项。')
tile_row(f,'原始锚点的投影',keep,keep)
f.note('先处理 G：在 C 前插入 G。',ORANGE)
tile_row(f,'忽略仍未处理的 D', [v for v in moves[0]['state'] if v!='D'],keep)
f.note('再处理 D：在 A 前插入 D。',ORANGE)
tile_row(f,'全部处理完的投影',moves[-1]['state'],keep)
f.note('每一层投影都与目标的同组身份顺序一致。')
f.save(13,'倒序插入保持已处理集合在目标中的投影顺序')
f=Sheet('旧索引不能直接用于第二次移动','G 移过以后，D 的旧索引3已经失效。')
label_row(f,'当前下标',list(range(8)))
label_row(f,'G 移动后的顺序',moves[0]['state'],[3,4])
f.note('此时下标3是 C；D 已经到了下标4。')
f.note('此处绿色仅突出索引变动，不表示保留锚点。')
f.note('实际计划按 ID 找到 D，再执行抽出。')
f.save(14,'第一次操作后旧来源索引失效的真实状态')
f=Sheet('先说清怎么算一步，再比较最少次数','6项倒序，目标回到从小到大。')
tile_row(f,'原始逆序',rev)
tile_row(f,'目标顺序',list(range(reverse_n)))
f.table(['一步的规则','最少次数'],[['只允许相邻交换',adj_swaps],['任意抽出后再插入',reverse_n-1]],[600,280])
f.save(15,'实际逆序例的相邻交换与任意抽插计数差异')
f=Sheet('7项全排列的最短距离分布','BFS 独立检查，共 5040 个目标排列。')
y0=f.y;maxc=max(histogram.values());bars=[]
for dist,cnt in histogram.items():
    yy=f.y+14;f.txt(55,yy,str(dist),34,INK);width=600*cnt/maxc;bars.append((cnt,width))
    f.d.rectangle((125,yy+5,125+width,yy+44),fill='#4880b4')
    f.txt(900,yy,f'{cnt}',35,INK,'rt')
    f.y+=65
assert sorted(bars)==sorted(bars,key=lambda x:x[1])
f.note('左边是最少抽插次数，右边是排列数量。')
f.save(16,'独立最短路径搜索所得七项距离分布')
f=Sheet('全排列穷举交叉验证','BFS、暴力枚举子序列、DP、tails 和执行计划。')
f.table(['项数','目标排列数','最大最短距离'],[[z['n'],z['permutations'],z['max_distance']] for z in summary],[220,300,360])
f.note(f'总共 {all_checks} 个目标，全部一致。',GREEN)
f.save(17,'实际全排列搜索的规模和通过结果')
f=Sheet('删除和插入先作为独立变化','当 ID 集合不同，先取出共同项目。')
tile_row(f,'原列表',mixed_old,list(common))
tile_row(f,'目标列表',mixed_new,list(common))
tile_row(f,'旧公共顺序',common_old,mixed_keep)
tile_row(f,'新公共顺序',common_new,mixed_keep)
f.note('删除 B、移动 D、插入 X，各一次。')
f.save(18,'集合变化时公共稳定 ID 投影及单独操作')
f=Sheet('最优移动集合可能不唯一','目标顺序 B,A,D,C，对应旧下标1,0,3,2。')
tile_row(f,'原始',multi_old)
tile_row(f,'目标（选择一）',multi,list('BD'))
tile_row(f,'目标（选择二）',multi,list('AC'))
f.note('两种选择都保留2项，均需抽插2次。')
f.save(19,'多个最长递增子序列与可选的最少移动集合')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
for m in meta:
    with Image.open(HERE/m['path']) as im:assert im.size==(m['width'],m['height'])
print(json.dumps(res,ensure_ascii=False,indent=2))
