"""Fixed-size persistent vector using immutable 4-slot nodes and path copying."""
from dataclasses import dataclass
from pathlib import Path
import os,json,random,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next(f for f in [os.getenv('PV_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file())
def integer(v,lo,hi):
    if isinstance(v,(bool,np.bool_)) or not isinstance(v,(int,np.integer)):raise ValueError('integer required')
    v=int(v)
    if not lo<=v<=hi:raise ValueError('outside range')
    return v
@dataclass(frozen=True,eq=False)
class _Node:
    slots:tuple
@dataclass(frozen=True,eq=False)
class Vector:
    n:int
    depth:int # number of node levels, 0 only when empty
    _root:object
    @classmethod
    def build(cls,values):
        if type(values) not in (list,tuple) or len(values)>65536:raise ValueError('finite list/tuple, at most 65536')
        data=[integer(v,-10**9,10**9) for v in values];n=len(data)
        if not n:return cls(0,0,None)
        capacity=4;depth=1
        while capacity<n:capacity*=4;depth+=1
        data.extend([None]*(capacity-n))
        level=[_Node(tuple(data[i:i+4])) for i in range(0,capacity,4)]
        while len(level)>1:level=[_Node(tuple(level[i:i+4])) for i in range(0,len(level),4)]
        return cls(n,depth,level[0])
    def get(self,i):
        i=integer(i,0,self.n-1);node=self._root
        for shift in range(2*(self.depth-1),0,-2):node=node.slots[(i>>shift)&3]
        return node.slots[i&3]
    def set(self,i,value):
        i=integer(i,0,self.n-1);value=integer(value,-10**9,10**9)
        def copy(node,shift):
            slot=(i>>shift)&3
            if shift==0:
                if node.slots[slot]==value:return node
                a=list(node.slots);a[slot]=value;return _Node(tuple(a))
            child=copy(node.slots[slot],shift-2)
            if child is node.slots[slot]:return node
            a=list(node.slots);a[slot]=child;return _Node(tuple(a))
        root=copy(self._root,2*(self.depth-1))
        return self if root is self._root else Vector(self.n,self.depth,root)
def nodes(v):
    out=set()
    def walk(n,d):
        if n in out:return
        out.add(n)
        if d>1:
            for c in n.slots:walk(c,d-1)
    if v.n:walk(v._root,v.depth)
    return out
def path(v,i):
    i=integer(i,0,v.n-1);n=v._root;out=[]
    for shift in range(2*(v.depth-1),-1,-2):
      j=(i>>shift)&3;out.append((n,j))
      if shift:n=n.slots[j]
    return out
def contents(v):return [v.get(i) for i in range(v.n)]
v0=Vector.build(list(range(64)));v1=v0.set(45,999);v2=v0.set(46,888);v3=v1.set(5,777)
assert v0.get(45)==45 and v1.get(45)==999 and v2.get(45)==45 and v2.get(46)==888 and v3.get(45)==999 and v3.get(5)==777
assert v1.set(45,999) is v1
assert len(nodes(v0))==21 and len(nodes(v1)-nodes(v0))==3 and len(nodes(v1)&nodes(v0))==18
assert len(set.union(*(nodes(v) for v in [v0,v1,v2,v3])))==30
retention=[]
for ids in [[0,1,2,3],[1,3],[3],[0,2],[]]:
    ns=set()
    for i in ids:ns|=nodes([v0,v1,v2,v3][i])
    retention.append({'versions':ids,'unique_nodes':len(ns),'node_slots':4*len(ns)})
# Observed number of allocated path nodes & logical slots for each array length.
scales=[]
for n in [1,4,16,64,256,1024,4096,16384,65536]:
    a=Vector.build(list(range(n)));b=a.set(n//2,-1);an,bn=nodes(a),nodes(b)
    assert len(bn-an)==a.depth and len(an&bn)==len(an)-a.depth
    scales.append({'n':n,'depth':a.depth,'total_nodes':len(an),'new_nodes':len(bn-an),'copied_slots':4*len(bn-an),'flat_copy_slots':n,'shared_nodes':len(an&bn)})
# Random branching history, independent full-list copy; all retained versions verified.
rng=random.Random(20270102);runs=[];branches=[];checks=0
for n in [1,3,16,64,127]:
    original=[rng.randrange(-1000,1001) for _ in range(n)];vecs=[Vector.build(original)];refs=[original[:]]
    delta=0;noops=0;depth=vecs[0].depth
    for _ in range(220):
        parent=rng.randrange(len(vecs));i=rng.randrange(n)
        new=refs[parent][i] if rng.randrange(5)==0 else rng.randrange(-1000,1001)
        p=vecs[parent];v=p.set(i,new);f=refs[parent][:];f[i]=new
        a,b=nodes(p),nodes(v)
        if new==refs[parent][i]:
            assert p is v and a==b;noops+=1
        else:
            assert len(b-a)==depth and len(a&b)==len(a)-depth;delta+=depth
        assert contents(v)==f and contents(p)==refs[parent]
        vecs.append(v);refs.append(f)
        for __ in range(3):
            k=rng.randrange(len(vecs));idx=rng.randrange(n);assert vecs[k].get(idx)==refs[k][idx];checks+=1
    for a,b in zip(vecs,refs):assert contents(a)==b
    allnodes=set.union(*(nodes(v) for v in vecs))
    assert len(allnodes)==len(nodes(vecs[0]))+delta
    runs.append({'n':n,'versions':len(vecs),'no_ops':noops,'actual_updates':220-noops,'all_nodes':len(allnodes),'unique_slots':4*len(allnodes),'flat_all_slots':len(refs)*n,'all_version_element_checks':len(vecs)*n})
# Source mutable list copied on build, supported scalar numeric types strict.
src=[1,2,3];v=Vector.build(src);src[0]=99;assert v.get(0)==1
z=Vector.build([]);assert z.n==0 and z._root is None and nodes(z)==set()
padded=Vector.build([7,8,9,10,11]);assert padded.depth==2 and contents(padded)==[7,8,9,10,11] and len(nodes(padded))==5
bad=[lambda:v.get(-1),lambda:v.get(3),lambda:v.get(True),lambda:v.get(1.),lambda:v.set(1,False),lambda:v.set(1,[]),lambda:v.set(1,1.1),lambda:v.set(1,10**10),lambda:v.set(np.uint64(2**64-1),3),lambda:Vector.build([True]),lambda:Vector.build(np.array([1,2])),lambda:Vector.build(range(3)),lambda:z.get(0),lambda:z.set(0,2),lambda:Vector.build([10**100]),lambda:Vector.build([1]*65537)]
for f in bad:
    try:f()
    except ValueError:pass
    else:raise AssertionError('illegal accepted')
assert Vector.build([np.uint32(1)]).set(np.uint64(0),np.int64(2)).get(np.uint32(0))==2
r={'example':{'depth':v0.depth,'old_nodes':len(nodes(v0)),'new_nodes':len(nodes(v1)-nodes(v0)),'shared_nodes':len(nodes(v1)&nodes(v0)),'index45_base4':[j for _,j in path(v0,45)],'values':[[v.get(i) for i in [5,45,46]] for v in [v0,v1,v2,v3]],'retention':retention},'scale':scales,'random':{'runs':runs,'query_checks':checks,'all_version_element_checks':sum(z['all_version_element_checks'] for z in runs),'invalid_rejected':len(bad),'empty_padding_source_mutation_unsigned_passed':True}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,1800),BG);self.d=ImageDraw.Draw(self.im);self.y=38;self.txt(40,self.y,title,43,INK);self.y+=74
    if sub:self.txt(40,self.y,sub,32,GRAY);self.y+=65
 def txt(self,x,y,t,size=36,color=INK,anchor=None):self.d.text((x,y),str(t),font=ImageFont.truetype(FONT,size),fill=color,anchor=anchor)
 def note(self,t,color=GRAY):self.txt(40,self.y,t,34,color);self.y+=58
 def line(self,xy,fill=GRAY,width=4):self.d.line(xy,fill=fill,width=width)
 def table(self,heads,rows,widths):
    for rowi,row in enumerate([heads]+rows):
      x=40
      if rowi%2:self.d.rectangle((40,self.y-4,920,self.y+53),fill=PALE)
      for val,w in zip(row,widths):self.txt(x+10,self.y,str(val),34,BLUE if not rowi else INK);x+=w
      self.y+=65
 def node(self,x,y,t,co=BLUE,w=165,h=70):
    self.d.rounded_rectangle((x-w//2,y-h//2,x+w//2,y+h//2),radius=10,fill=PALE,outline=co,width=4);self.txt(x,y,t,34,co,'mm')
 def save(self,n,role):
    p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,self.y+28));im.save(HERE/p);meta.append({'path':p,'type':'原创持久向量教学图与实算结果','role':role,'width':im.width,'height':im.height,'minimum_font_px':32})
def flat(s,vals,label,focus=None):
    s.note(label,INK)
    for i,v in enumerate(vals):
      x=47+(i%8)*108;y=s.y+(i//8)*79;co=ORANGE if i==focus else BLUE
      s.d.rectangle((x,y,x+103,y+68),outline=co,width=3,fill=PALE);s.txt(x+51,y+34,v,34,co,'mm')
    s.y+=math.ceil(len(vals)/8)*79+18
def four(s,values,mark=None):
    for i,v in enumerate(values):
      x=40+i*220;co=ORANGE if mark==i else BLUE
      s.d.rounded_rectangle((x,s.y,x+206,s.y+84),radius=8,outline=co,width=4,fill=PALE);s.txt(x+103,s.y+42,v,34,co,'mm')
    s.y+=110
def pathpic(s,labels,highlight=True):
    x=480;ys=[s.y+44+i*145 for i in range(len(labels))]
    for i in range(len(ys)-1):s.line([(x,ys[i]+40),(x,ys[i+1]-40)],ORANGE if highlight else BLUE,7)
    for y,label in zip(ys,labels):s.node(x,y,label,ORANGE if highlight else BLUE,w=330,h=76)
    s.y=ys[-1]+78
s=Sheet('改一个位置，旧版本仍然可以查','64 元素；版本实际只差索引45。');s.table(['版本','索引5','索引45','索引46'],[['V0',5,45,46],['V1',5,999,46]],[180,230,230,220]);s.note('所有索引从0开始。');s.note('实际新增3个节点，共享原18个节点。');s.save(1,'开头版本不变及实际节点共享')
s=Sheet('平坦数组复制：每份都有64个槽','示意局部，只画原数组40…47。');flat(s,list(range(40,48)),'V0');flat(s,[40,41,42,43,44,999,46,47],'V1',5);s.note('完整复制需要64个元素槽；只改一格。');s.save(2,'全量复制对照')
s=Sheet('16个元素，拆成一个四叉树','每个叶节点有4个槽，根有4个子指针。');top=s.y+55;bot=top+190;xs=[135,365,595,825];s.node(480,top,'根',BLUE,180)
for i,x in enumerate(xs):
 s.line([(480,top+35),(x,bot-34)],BLUE,4);s.node(x,bot,f'{4*i}…{4*i+3}',BLUE,180)
s.y=bot+75;s.note('总共1+4=5个节点；顶点不是元素本身。');s.save(3,'16元素分支树结构')
s=Sheet('64元素：根、中间节点、叶','每条分支先覆盖16个元素，再覆盖4个。');four(s,['0–15','16–31','32–47','48–63'],2);s.note('选中32–47的中间节点：');four(s,['32–35','36–39','40–43','44–47'],3);s.note('再进入叶：');four(s,['44','45','46','47'],1);s.save(4,'64元素三层分支索引')
s=Sheet('索引45怎么拆成三段？','45=2×16+3×4+1；四进制231。');s.table(['二进制','四进制','职责'],[['10',2,'根选子2'],['11',3,'中间选子3'],['01',1,'叶选槽1']],[260,240,340]);s.note('二进制101101：每2位是一个四进制数。');s.save(5,'索引位切分')
s=Sheet('读取只沿着一条路径','实际 get(45)=45，不访问其他叶。');pathpic(s,['根：选2','中间：选3','叶：选1']);s.note('根及中间存引用，叶存具体整数。');s.save(6,'实际读取路径')
s=Sheet('从叶开始复制：旧值还在','索引45=叶槽1。');s.note('原叶 L');four(s,['44','45','46','47']);s.note('新叶 L′');four(s,['44','999','46','47'],1);s.note('原叶的四个槽完全未变。');s.save(7,'叶复制并改一个槽')
s=Sheet('父节点也要复制','旧中间节点不能改，否则旧根会看到新叶。');s.note('旧中间 I：');four(s,['L0','L1','L2','L3']);s.note('新中间 I′：');four(s,['L0','L1','L2','L3′'],3);s.note('前三个叶引用仍指向同一对象。');s.save(8,'父节点局部替换引用')
s=Sheet('最后复制根的4槽元组','只有槽2换成新的中间节点。');s.note('旧根 R：');four(s,['I0','I1','I2','I3']);s.note('新根 R′：');four(s,['I0','I1','I2′','I3'],2);s.note('原根仍然到达原来的I2与L3。');s.save(9,'根节点局部替换引用')
s=Sheet('两个根，共享没有改动的节点','实际64元素修改后：3新、18共享。');root_y=s.y+55;y2=root_y+140;y3=y2;s.node(245,root_y,'V0 根',BLUE,210);s.node(715,root_y,'V1 根',ORANGE,210);s.node(245,y2,'旧 I2',BLUE,210);s.node(715,y2,'新 I2′',ORANGE,210);s.node(480,y3,'共享 I0',GREEN,260)
for x,co in [(245,BLUE),(715,ORANGE)]:
 s.line([(x,root_y+35),(x,y2-35)],co,6);s.line([(x,root_y+35),(480,y3-35)],GREEN,5)
s.y=y3+85;s.note('仅画部分根分支；I0为同一个对象。');s.save(10,'两版本共享同一子树')
s=Sheet('节点数和槽位数，分开记账','64元素完整树：1+4+16=21节点。');s.table(['项目','原版','新建','共享'],[['节点',21,3,18],['4槽',84,12,72]],[280,180,180,180]);s.note('两版合计24节点、96节点槽。');s.save(11,'完整树实际节点数和槽数')
s=Sheet('不是只改最新版本','V2从V0改46；V3从V1改5。');top=s.y+55;mid=top+145;end=mid+145
for a,b in [((480,top),(250,mid)),((480,top),(710,mid)),((250,mid),(250,end))]:s.line([a,b],BLUE,5)
for x,y,t in [(480,top,'V0'),(250,mid,'V1'),(710,mid,'V2'),(250,end,'V3')]:s.node(x,y,t,BLUE if t=='V0' else ORANGE)
s.y=end+75;s.note('连线表示版本派生，不是节点指针。');s.save(12,'多分支版本历史')
s=Sheet('分支版本互不污染','实际程序查询三个被修改过的索引。');s.table(['版本','索引5','索引45','索引46'],[[f'V{i}',*row] for i,row in enumerate(r['example']['values'])],[200,220,220,220]);s.note('V2继承V0，不继承V1的999。');s.save(13,'真实多分支版本数据')
s=Sheet('同值更新，根甚至不必改变','V1.set(45,999) 返回 V1 自身。');s.node(240,s.y+50,'旧 V1',BLUE,240);s.node(720,s.y+50,'返回 V1',GREEN,240);s.line([(240,s.y+88),(480,s.y+180)],BLUE,6);s.line([(720,s.y+88),(480,s.y+180)],GREEN,6);s.node(480,s.y+220,'同一个根',GREEN,260);s.y+=280;s.note('实际对象身份相同；新增节点为0。');s.save(14,'同值更新复用整个树')
s=Sheet('保留历史，就保留可达节点','统计不同保留根集合的真实唯一节点。');s.table(['仍保留','唯一节点','节点槽'],[[','.join('V'+str(i) for i in z['versions']) or '无',z['unique_nodes'],z['node_slots']] for z in retention],[370,250,250]);s.note('只统计可达结构，不是实际进程内存。');s.save(15,'真实根可达性与历史释放')
s=Sheet('长度不是4的幂，末尾仍有空位','n=5，容量16；合法索引0…4。');flat(s,['7','8','9','10','11']+['·']*11,'叶节点槽的逻辑展开');s.note('· 为内部填充None，不是可读元素。');s.save(16,'非满树与逻辑长度边界')
s=Sheet('数组越大，路径增长越慢','每次真实改一值，比较新增逻辑槽。');s.table(['n','新节点','新增逻辑槽','平坦数组槽'],[[z['n'],z['new_nodes'],z['copied_slots'],z['flat_copy_slots']] for z in scales],[160,170,260,270]);s.save(17,'实际不同容量路径复制量')
s=Sheet('随机分支历史：保留221条记录','每组220次更新；同值可共用向量。');s.table(['n','同值','树独立槽','平坦槽'],[[z['n'],z['no_ops'],z['unique_slots'],z['flat_all_slots']] for z in runs],[150,170,270,270]);s.note('逻辑槽数，不含对象头、根引用与内存对齐。');s.save(18,'随机多版本共享量实测')
s=Sheet('独立平坦数组参考核对','从随机旧版本取父，每次完整数组复制。');s.table(['验证','结果'],[['随机更新总数',220*len(runs)],['历史随机读取',checks],['最终逐历史条目值核对',r['random']['all_version_element_checks']],['非法输入拒绝',len(bad)],['空/填充/无符号/原列表','通过']],[590,270]);s.save(19,'独立多版本参考与边界验证')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False))

