"""Safe single-threaded numerical object-slot accounting model.
No real kernel/heap operations, addresses, memory accesses or timing benchmarks.
"""
from pathlib import Path
import os,json,random
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
PAGE=4096;HEADER=80;ALIGN=16;SIZE=50
def ceil_align(n,a):return ((n+a-1)//a)*a
START=ceil_align(HEADER,ALIGN);STRIDE=ceil_align(SIZE,ALIGN);CAP=(PAGE-START)//STRIDE;TAIL=PAGE-START-CAP*STRIDE
assert (START,STRIDE,CAP,TAIL)==(80,64,62,48)
ALL=(1<<CAP)-1
class Cache:
    def __init__(self,keep=1):
        self.keep=keep;self.pages={};self.states={k:set() for k in ('empty','partial','full')}
        self.handles={};self.next_page=0;self.next_handle=1;self.acquired=0;self.returned=0
    def reclass(self,p):
        for s in self.states.values():s.discard(p)
        mask=self.pages[p];k='empty' if mask==0 else 'full' if mask==ALL else 'partial'
        self.states[k].add(p)
    def allocate(self):
        candidates=self.states['partial'] or self.states['empty']
        if not candidates:
            p=self.next_page;self.next_page+=1;self.pages[p]=0;self.acquired+=1;self.reclass(p)
        else:p=min(candidates)
        mask=self.pages[p]
        i=next(i for i in range(CAP) if not mask&(1<<i))
        self.pages[p]=mask|(1<<i);h=self.next_handle;self.next_handle+=1;self.handles[h]=(p,i);self.reclass(p)
        return h,p,i
    def release(self,h):
        # A handle represents a live logical allocation; rejected IDs never change the ledger.
        if h not in self.handles:return False
        p,i=self.handles.pop(h)
        assert self.pages[p]&(1<<i);self.pages[p]&=~(1<<i);self.reclass(p);self.trim(self.keep)
        return True
    def trim(self,keep=0):
        while len(self.states['empty'])>keep:
            p=max(self.states['empty']);self.states['empty'].remove(p);assert self.pages.pop(p)==0;self.returned+=1
    def summary(self):
        l=len(self.handles);p=len(self.pages)
        r={'live':l,'pages':p,'acquired':self.acquired,'returned':self.returned,'used_by_page':{str(i):v.bit_count() for i,v in sorted(self.pages.items())},'reserved_bytes':p*PAGE,'payload_bytes':l*SIZE,'live_padding_bytes':l*(STRIDE-SIZE),'free_slot_bytes':(p*CAP-l)*STRIDE,'header_bytes':p*START,'tail_bytes':p*TAIL}
        assert r['reserved_bytes']==sum(r[k] for k in ('payload_bytes','live_padding_bytes','free_slot_bytes','header_bytes','tail_bytes'))
        return r
# independent oracle: Python list of occupancy (no bitmap, no explicit state set)
class Ledger:
    def __init__(self,keep=1):
        self.keep=keep;self.pages={};self.live={};self.pnext=0;self.hnext=1;self.acq=0;self.ret=0
    def allocate(self):
        candidates=[p for p,s in self.pages.items() if any(v is not None for v in s) and any(v is None for v in s)]
        if not candidates:candidates=[p for p,s in self.pages.items() if all(v is None for v in s)]
        if candidates:p=min(candidates)
        else:p=self.pnext;self.pnext+=1;self.pages[p]=[None]*CAP;self.acq+=1
        i=self.pages[p].index(None);h=self.hnext;self.hnext+=1;self.pages[p][i]=h;self.live[h]=(p,i);return h,p,i
    def release(self,h):
        if h not in self.live:return False
        p,i=self.live.pop(h);assert self.pages[p][i]==h;self.pages[p][i]=None;self.trim(self.keep);return True
    def trim(self,keep=0):
        empty=sorted(p for p,s in self.pages.items() if all(v is None for v in s))
        for p in reversed(empty[keep:]):del self.pages[p];self.ret+=1
def compare(a,b):
    assert a.handles==b.live and set(a.pages)==set(b.pages) and a.acquired==b.acq and a.returned==b.ret
    assert a.acquired-a.returned==len(a.pages)
    assert not (a.states['empty']&a.states['partial'] or a.states['empty']&a.states['full'] or a.states['partial']&a.states['full'])
    assert set.union(*a.states.values())==set(a.pages)
    for p,slots in b.pages.items():
        indices={i for i,h in enumerate(slots) if h is not None}
        assert indices=={i for i in range(CAP) if a.pages[p]&(1<<i)}
        k=len(indices)
        assert START+TAIL+k*SIZE+k*(STRIDE-SIZE)+(CAP-k)*STRIDE==PAGE
        assert {i for h,(pp,i) in a.handles.items() if pp==p}==indices
        kind='empty' if len(indices)==0 else 'full' if len(indices)==CAP else 'partial'
        assert p in a.states[kind]
        for i in indices:
            assert (p*PAGE+START+i*STRIDE)%ALIGN==0
            assert START+i*STRIDE+SIZE<=PAGE-TAIL
    assert len(set(a.handles.values()))==len(a.handles)
    assert all(p in a.pages and 0<=i<CAP and a.pages[p]&(1<<i) and b.pages[p][i]==h for h,(p,i) in a.handles.items())
    a.summary()
def allocate(a,b):
    z=a.allocate();assert z==b.allocate();compare(a,b);return z
def release(a,b,h):
    r=a.release(h);assert r==b.release(h);compare(a,b);return r
a,b=Cache(),Ledger();checkpoints=[];stale=[]
def snap(label):
    d=a.summary();d['label']=label;d['occupied']={str(p):[int(bool(mask&(1<<i))) for i in range(CAP)] for p,mask in sorted(a.pages.items())};checkpoints.append(d)
snap('开始')
old=[allocate(a,b) for _ in range(150)];snap('分配150')
for h,p,i in old[:10]:assert release(a,b,h);stale.append(h)
snap('释放P0十个')
for h,p,i in old[124:]:assert release(a,b,h);stale.append(h)
snap('释放P2全部')
again=[allocate(a,b) for _ in range(12)];snap('再次分配12')
assert [(p,i) for h,p,i in again]==[(0,i) for i in range(10)]+[(2,0),(2,1)]
assert not release(a,b,stale[0])
for h in list(a.handles):assert release(a,b,h)
snap('全部释放')
a.trim();b.trim();compare(a,b);snap('回收空页')
# Same number of live objects, radically different page occupancies.
s1,t1=Cache(0),Ledger(0);packed=[allocate(s1,t1) for _ in range(62)]
s2,t2=Cache(0),Ledger(0);all3=[allocate(s2,t2) for _ in range(186)]
keepids={all3[0][0],all3[62][0],all3[124][0]}
for h,p,i in all3:
    if h not in keepids:release(s2,t2,h)
packed3,lp3=Cache(0),Ledger(0)
for i in range(3):allocate(packed3,lp3)
frag={'packed3':packed3.summary(),'spread3':s2.summary()}
# deterministic oracle tests for different free-page policies
stats={'operations':0,'allocate':0,'release':0,'invalid':0,'trim':0,'peak_live':0,'runs':3,'seed':2247}
rng=random.Random(stats['seed'])
for keep in (0,1,2):
    a,b=Cache(keep),Ledger(keep);dead=[]
    for step in range(1500):
        q=rng.random()
        if not a.handles or (q<.53 and len(a.handles)<250):allocate(a,b);stats['allocate']+=1
        elif q<.94:
            h=rng.choice(sorted(a.handles));assert release(a,b,h);dead.append(h);stats['release']+=1
        elif q<.98 and dead:
            assert not release(a,b,rng.choice(dead));stats['invalid']+=1
        else:a.trim(0);b.trim(0);compare(a,b);stats['trim']+=1
        stats['operations']+=1;stats['peak_live']=max(stats['peak_live'],len(a.handles))
    for h in list(a.handles):release(a,b,h);stats['release']+=1;stats['operations']+=1
    a.trim();b.trim();compare(a,b);stats['trim']+=1;stats['operations']+=1
    assert not a.pages
res={'page_bytes':PAGE,'header_bytes':HEADER,'alignment_bytes':ALIGN,'object_bytes':SIZE,'slot_stride_bytes':STRIDE,'slots':CAP,'tail_bytes':TAIL,'checkpoints':checkpoints,'reallocated_locations':again,'one_page_per_object_baseline_bytes_at150':150*PAGE,'fragmentation':frag,'random_tests':stats,'fixed_invalid_rejected':1}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
# Drawings. The model addresses are just numbered page offsets, not real pointer addresses.
FONT=os.getenv('SLAB_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BG='#faf9f5';INK='#26394e';MUT='#69798a';BLUE='#3075a6';ORANGE='#c65a30';GREEN='#348267';LIGHT='#dbeaf3';FREE='#e7e9eb';YELLOW='#fae5ba'
META=[]
def tx(dr,xy,s,size=34,c=INK,anchor='mm'):
    f=ImageFont.truetype(FONT,size);bb=dr.textbbox(xy,str(s),font=f,anchor=anchor);assert bb[0]>=0 and bb[1]>=0 and bb[2]<=960 and bb[3]<=dr._image.height,(s,bb)
    dr.text(xy,str(s),font=f,fill=c,anchor=anchor)
def make(h,title):
    im=Image.new('RGB',(960,h),BG);dr=ImageDraw.Draw(im);tx(dr,(480,45),title,39);return im,dr
def box(dr,x,y,w,h,c=LIGHT):
    dr.rounded_rectangle((x,y,x+w,y+h),radius=12,fill=c,outline='#adbac5',width=2)
def save(im,i,role):
    p=OUT/f'{i:02}.png';im.save(p);META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创分配模型与实际数值示意','width':im.width,'height':im.height,'minimum_font_px':34})
def pagemap(d,x,y,occ,lab):
    # 62 slots in 2 rows of 31; header and tail shown separately in Fig 4
    tx(d,(x+400,y),lab,34,BLUE)
    for i,v in enumerate(occ):
        xx=x+(i%31)*26;yy=y+34+(i//31)*35
        d.rectangle((xx,yy,xx+24,yy+29),fill=BLUE if v else FREE,outline='#a0a9b2',width=1)
def mapcheckpoint(i,title,j,role):
    z=checkpoints[j];im,d=make(120+len(z['occupied'])*145+55,title)
    for r,(p,occ) in enumerate(z['occupied'].items()):pagemap(d,77,105+r*145,occ,f'P{p}：已用 {sum(occ)}/{CAP}')
    tx(d,(480,120+len(z['occupied'])*145+15),'蓝：在用槽；灰：空闲槽')
    save(im,i,role)
im,d=make(390,'150个50字节对象，页数相差多少')
for y,label,v,c in [(112,'逐对象整页',150,ORANGE),(250,'页内切槽',3,BLUE)]:
    tx(d,(192,y+34),label,38);tx(d,(718,y+34),f'{v} 页',43,c);box(d,40,y+73,880,36);d.rectangle((45,y+78,45+int(870*v/150),y+104),fill=c)
save(im,1,'同一对象数的整页模型和切槽模型页数比较')
im,d=make(300,'页分配和对象分配是两种粒度')
for x,lab in [(45,'页分配器'),(555,'对象缓存')]:box(d,x,100,360,110);tx(d,(x+180,155),lab,42,BLUE)
tx(d,(480,155),'→',48);tx(d,(480,262),'整页供给；缓存管理页内同尺寸槽')
save(im,2,'页层和对象层之间的分工')
im,d=make(390,'50字节对象为何使用64字节槽')
box(d,60,112,656,125,BLUE);box(d,719,112,181,125,YELLOW)
tx(d,(388,176),'对象区 50 B',44,'white');tx(d,(810,161),'余量',34);tx(d,(810,207),'14 B',35)
tx(d,(480,303),'16字节对齐：ceil(50/16)×16=64')
tx(d,(480,357),'示意比例按两区字节数近似绘出')
save(im,3,'对齐导致对象请求大小与槽步长不同')
im,d=make(435,'一页4096字节的完整账本')
for i,(lab,n,c) in enumerate([('页头',80,GREEN),('62槽',3968,BLUE),('页尾',48,ORANGE)]):
    y=110+i*90;box(d,35,y,890,70);tx(d,(205,y+35),lab,37,c);tx(d,(720,y+35),f'{n:,} B',40)
tx(d,(480,373),'80 + 62×64 + 48 = 4096');tx(d,(480,412),'条目等宽列账，非空间比例')
save(im,4,'页头、全部槽及页尾的确定性空间分解')
im,d=make(365,'槽位置如何从页内偏移算出')
for i,v in enumerate([80,144,208,3984]):
    x=30+i*231;box(d,x,110,215,118);tx(d,(x+107,144),['槽0','槽1','槽2','槽61'][i],34,BLUE);tx(d,(x+107,198),f'{v} B',40)
tx(d,(480,285),'offset(i) = 80 + 64×i');tx(d,(480,332),'末槽结束偏移4048，余48字节')
save(im,5,'槽起点、固定跨度和最后一个槽边界')
# illustrative two metadata structures
im,d=make(385,'位图：每个槽对应一位')
for i,v in enumerate([1,0,1,1,0,0,1,0]):
    x=28+i*113;tx(d,(x+53,111),i,34);box(d,x,150,107,92,BLUE if v else FREE);tx(d,(x+53,196),v,44,'white' if v else INK)
tx(d,(480,284),'1=已占用，0=空闲（只画前8槽）');tx(d,(480,345),'62位可用8字节记录')
save(im,6,'抽象位图与槽编号对应关系')
im,d=make(370,'空闲槽列表：前8槽中剩余1、4、5、7')
for i,v in enumerate([1,4,5,7]):
    x=38+i*228;box(d,x,120,156,105);tx(d,(x+78,172),str(v),48,BLUE)
    if i<3:tx(d,(x+192,172),'→',38)
tx(d,(480,284),'头部记下一处可用槽；不是用户对象链');tx(d,(480,335),'本实验使用位图，不存实际指针')
save(im,7,'空闲列表作为另一种逻辑分配表示')
im,d=make(580,'同一对象缓存内的三种页状态')
for i,(lab,occ) in enumerate([('空页：0', [0]*CAP),('部分：26', [1]*26+[0]*(CAP-26)),('满页：62',[1]*CAP)]):pagemap(d,77,107+i*138,occ,lab)
tx(d,(480,552),'蓝：在用槽；灰：空闲槽')
save(im,8,'空、部分使用、满页状态以占用数界定')
im,d=make(440,'分配优先使用部分页')
for i,(label,c) in enumerate([('有部分页：选最小页号',BLUE),('否则有空页：复用',GREEN),('都没有：申请新页',ORANGE)]):
    y=102+i*95;box(d,50,y,860,76);tx(d,(480,y+38),label,37,c)
tx(d,(480,415),'选定页后，从最低空闲槽取一个')
save(im,9,'本模型确定性选择策略')
mapcheckpoint(10,'分配150个对象后',1,'实际三页占用62、62、26')
mapcheckpoint(11,'释放P0的前十个槽后',2,'实际满页转部分页与空闲孔')
mapcheckpoint(12,'释放P2的全部对象后',3,'空页保留一页的实际状态')
mapcheckpoint(13,'再分配12个对象后',4,'实际复用P0十个槽及P2两个槽')
im,d=make(475,'150对象时，12288字节去了哪里')
z=checkpoints[1]
for i,(lab,k,c) in enumerate([('在用对象','payload_bytes',BLUE),('在用槽余量','live_padding_bytes',ORANGE),('空闲槽','free_slot_bytes',MUT),('页头','header_bytes',GREEN),('页尾','tail_bytes',GREEN)]):
    y=100+i*67;tx(d,(175,y+24),lab,34,c);tx(d,(731,y+24),f'{z[k]:,} B',38);d.rectangle((334,y+12,334+max(1,int(280*z[k]/7500)),y+36),fill=c)
tx(d,(480,450),'总和 = 12,288 B；仅教学页内账本')
save(im,14,'实际有效载荷、内部余量、空闲槽和头尾费用')
im,d=make(445,'同样3个在用对象，页占用不同')
for j,(z,lab) in enumerate([(frag['packed3'],'集中于1页'),(frag['spread3'],'散在3页')]):
    y=105+j*145;tx(d,(172,y+39),lab,35,BLUE)
    for j2,(p,cnt) in enumerate(z['used_by_page'].items()):
        x=340+j2*184;box(d,x,y,160,76);tx(d,(x+80,y+38),f'{cnt} 槽',40)
    tx(d,(731,y+108),f'{z["reserved_bytes"]:,} B',35,ORANGE)
tx(d,(480,417),'只要页中仍有在用槽，就不能整页返还')
save(im,15,'页内碎片使相同存活对象数占住不同页数')
im,d=make(385,'旧分配结束，同一槽可供新对象用')
for i,(lab,v,c) in enumerate([('旧对象','ID 1',BLUE),('空闲槽','无在用ID',MUT),('新对象','ID 151',GREEN)]):
    x=25+i*313;box(d,x,110,286,140);tx(d,(x+143,151),lab,36,c);tx(d,(x+143,210),v,38)
tx(d,(480,306),'三个阶段均为P0的槽0');tx(d,(480,352),'旧ID不再对应活跃对象')
save(im,16,'对象生命周期与槽生命周期区分')
im,d=make(410,'全部释放后，可能仍留一个空页')
for idx,(j,lab) in enumerate([(5,'全部对象释放'),(6,'显式回收空页')]):
    z=checkpoints[j];y=108+idx*134;box(d,35,y,890,103);tx(d,(250,y+33),lab,36);tx(d,(250,y+77),f'在用 {z["live"]}',34,BLUE);tx(d,(735,y+51),f'{z["reserved_bytes"]:,} B',42,ORANGE)
tx(d,(480,386),'缓存保留和对象是否存活是两个指标')
save(im,17,'实际全部释放与缓存回收的不同页保留')
im,d=make(390,'并发缓存的取舍（概念示意）')
for j in range(2):
    x=45+j*465;box(d,x,105,405,102);tx(d,(x+202,156),f'CPU{j} 本地缓存',38,BLUE);tx(d,(x+202,243),'↓ ↑',42)
box(d,240,275,480,78);tx(d,(480,314),'共享对象缓存 / 页层',38,GREEN)
save(im,18,'线程或CPU本地缓存降低共享竞争的概念与额外保留')
im,d=make(485,'页级保留和有效载荷并非同一条线')
for j,z in enumerate(checkpoints[1:]):
    y=104+j*56;tx(d,(180,y),['150对象','释放10','释放26','再分配12','全释放','回收'][j],34)
    tx(d,(510,y),f'{z["payload_bytes"]:,} B',34,BLUE);tx(d,(804,y),f'{z["reserved_bytes"]:,} B',34,ORANGE)
tx(d,(480,455),'蓝：存活对象字节；橙：模型保留页字节')
save(im,19,'确定性生命周期的实时有效字节与整页保留账本')
im,d=make(495,'独立槽位账本逐操作验证')
for i,(lab,k) in enumerate([('分配','allocate'),('释放','release'),('无效ID拒绝','invalid'),('回收指令调用','trim')]):
    y=103+i*80;box(d,40,y,880,64);tx(d,(235,y+32),lab,36);tx(d,(735,y+32),f'{stats[k]:,}',40,BLUE)
tx(d,(480,465),f'{stats["operations"]:,}次操作全部核对')
save(im,20,'三种保留策略随机操作与独立oracle实际覆盖')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
