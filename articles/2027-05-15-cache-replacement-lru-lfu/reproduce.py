"""Deterministic equal-size, read-only cache teaching simulator, no cache/network I/O."""
from pathlib import Path
from collections import OrderedDict, Counter
from itertools import product
import random,json,math
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.colors import ListedColormap
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
POL=['LRU','LFU','AGE','FIFO']
COL={'LRU':'#2573a6','LFU':'#cf672e','AGE':'#169076','FIFO':'#8056a6'}
def run(seq,c,policy='LRU',period=20):
    if type(c) is not int or c<0 or policy not in POL or type(period) is not int or period<=0: raise ValueError("invalid cache setting")
    resident=OrderedDict(); out=[]
    for t,k in enumerate(seq,1):
        if policy=='AGE' and (t-1)%period==0:
            for j in resident: resident[j]//=2
        hit=k in resident; victim=None
        if hit:
            resident[k]+=1
            if policy!='FIFO':resident.move_to_end(k)
        elif c:
            if len(resident)==c:
                victim=min(resident,key=resident.get) if policy in ('LFU','AGE') else next(iter(resident))
                del resident[victim]
            resident[k]=1
        out.append((hit,victim,tuple(resident.items())))
    return out
def oracle(seq,c,policy,period=20):
    """Independent membership/time ledger. Reconstruct counts from admission history."""
    live={};out=[]
    for t,k in enumerate(seq,1):
        def score(j):
            inserted,hist=live[j]
            count=0
            for i in range(inserted,t+1):
                if policy=='AGE' and (i-1)%period==0:count//=2
                if i in hist:count+=1
            return count
        hit=k in live;v=None
        if hit:live[k][1].append(t)
        elif c:
            if len(live)==c:
                if policy=='FIFO':v=min(live,key=lambda j:live[j][0])
                elif policy=='LRU':v=min(live,key=lambda j:live[j][1][-1])
                else:v=min(live,key=lambda j:(score(j),live[j][1][-1]))
                del live[v]
            live[k]=[t,[t]]
        order=sorted(live,key=lambda j:live[j][0] if policy=='FIFO' else live[j][1][-1])
        out.append((hit,v,tuple((j,score(j)) for j in order)))
    return out
def distances(seq):
    stack=[];out=[]
    for k in seq:
        d=stack.index(k) if k in stack else None
        out.append(d)
        if d is not None:stack.pop(d)
        stack.insert(0,k)
    return out
def hits(trace):return sum(e[0] for e in trace)
def block_hits(trace,n):return [hits(trace[i:i+n]) for i in range(0,len(trace),n)]
def check(seq,c,p,age):
    a=run(seq,c,p,age);b=oracle(seq,c,p,age);assert a==b
    assert all(len(e[2])<=c for e in a)
    if p=='LRU':
        d=distances(seq);assert [e[0] for e in a]==[x is not None and x<c for x in d]
    return len(seq)
def test():
    cases=events=0
    for n in range(8):
        for seq in product('ABC',repeat=n):
            for c in range(5):
                for p in POL: events+=check(seq,c,p,3);cases+=1
    rng=random.Random(751)
    for _ in range(100):
        seq=[rng.randrange(rng.randrange(1,10)) for _ in range(rng.randrange(0,100))]
        for c in [0,1,3,8]:
            for p in POL:events+=check(seq,c,p,rng.randrange(1,21));cases+=1
    for c in [-1,1.5,True]:
        try:run([],c);raise AssertionError('accepted invalid')
        except ValueError:pass
    return cases,events
MAIN=list('ABCABADEFABC')
SCAN=[]
for i in range(5):SCAN+=list('ABC')*8+[str(100+i*8+j) for j in range(8)]
SCAN+=list('ABC')*8
SHIFT=list('ABC')*40+list('DEF')*40
FIFO=list('123412512345')
tr={p:run(MAIN,3,p) for p in POL}
sr={p:run(SCAN,3,p) for p in POL}
sh={p:run(SHIFT,3,p) for p in POL}
d=distances(MAIN)
caps=list(range(0,17))
cap_hits={p:[hits(run(SCAN,c,p)) for c in caps] for p in POL}
ages=[1,5,10,20,40,80,120,240,10000]
age_hits=[hits(run(SHIFT,3,'AGE',a)[120:]) for a in ages]
cases,events=test()
res={'main':{p:tr[p] for p in POL},'main_hits':{p:hits(tr[p]) for p in POL},'distances':d,'scan_n':len(SCAN),'scan_hits':{p:hits(sr[p]) for p in POL},'scan_blocks':{p:block_hits(sr[p],32) for p in POL},'shift_hits':{p:[hits(sh[p][:120]),hits(sh[p][120:])] for p in POL},'shift_blocks':{p:block_hits(sh[p],12) for p in POL},'capacities':caps,'capacity_hits':cap_hits,'aging_periods':ages,'aging_second_half_hits':age_hits,'fifo_misses':{str(c):len(FIFO)-hits(run(FIFO,c,'FIFO')) for c in [3,4]},'tests':{'cases':cases,'events':events,'seed':751}}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print({k:v for k,v in res.items() if k!='main'})
# Figure utilities: original data/geometry only.
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
font_manager.fontManager.addfont(font)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':17,'axes.titlesize':20,'axes.labelsize':17,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False})
meta=[]
def fig(h=4.5):
    f,a=plt.subplots(figsize=(6.4,h),dpi=150);return f,a
def save(f,n,role):
    f.tight_layout(pad=.8);p=OUT/f'{n:02d}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
    im=Image.open(p);im.verify();w,h=Image.open(p).size
    meta.append({'path':f'assets/{n:02d}.png','role':role,'type':'原创缓存模型及实际统计图','width':w,'height':h,'minimum_font_px':33})
def diagram(h=4.6):
    f,a=fig(h);a.set_xlim(0,6);a.set_ylim(0,h);a.axis('off');return f,a
def box(a,x,y,w,h,s,fc='#e8f2f8',ec='#486b7f',fs=17):
    a.add_patch(Rectangle((x,y),w,h,facecolor=fc,edgecolor=ec,linewidth=1.5));a.text(x+w/2,y+h/2,s,va='center',ha='center',fontsize=fs)
def arrow(a,x,y,xx,yy):
    a.add_patch(FancyArrowPatch((x,y),(xx,yy),arrowstyle='-|>',mutation_scale=17,color='#56636f',linewidth=1.6))
def tile_rows(f,a,trace,seq,indices,title,counts=False):
    # Vertical time; data-derived state, oldest→newest; use fixed column labels.
    a.axis('off');a.set_xlim(0,6);a.set_ylim(0,len(indices)+1.3)
    a.text(.18,len(indices)+.72,'请求',fontsize=17);a.text(1.4,len(indices)+.72,'结果',fontsize=17)
    a.text(3.95,len(indices)+.72,'旧 → 新' if not counts else '旧 → 新（计数）',ha='center',fontsize=17)
    for i,t in enumerate(indices):
        y=len(indices)-i-.1;hit,v,r=trace[t]
        a.text(.2,y+.28,f'{t+1}  {seq[t]}',va='center');a.text(1.3,y+.28,'命中' if hit else '缺 '+(str(v) if v else '—'),va='center',color='#16806a' if hit else '#a74c30')
        for j,(k,c) in enumerate(r):
            box(a,2.85+j*.93,y,.86,.58,str(k)+(f':{c}' if counts else ''),'#d8f1e7' if k==seq[t] else '#edf1f5',fs=16)
    a.set_title(title,pad=12)
# 1 measured scan contrast
f,a=fig();p=['LRU','LFU','AGE','FIFO'];v=[res['scan_hits'][k] for k in p]
bars=a.bar(p,v,color=[COL[k] for k in p]);a.bar_label(bars,padding=-25,color='white');a.set_ylim(0,len(SCAN)*1.12);a.set_ylabel('命中次数');a.set_title(f'同一批 {len(SCAN)} 次读取，缓存只放 3 项');a.axhline(len(SCAN)-len(set(SCAN)),ls='--',color='gray',lw=1);a.text(3.2,len(SCAN)-len(set(SCAN))+5,f'上限 {len(SCAN)-len(set(SCAN))}',ha='right',fontsize=16);save(f,1,'同轨迹策略差异实测')
# 2 system path
f,a=diagram(4.4);box(a,1.6,3.45,2.8,.6,'请求缩略图 X');arrow(a,3,3.45,3,2.95);box(a,1.2,2.25,3.6,.7,'缓存：A   B   C','#d9efe6');arrow(a,1.5,2.25,.9,1.7);arrow(a,4.5,2.25,5.1,1.7);box(a,.1,.95,2.1,.75,'在：直接返回');box(a,3.8,.95,2.1,.75,'不在：生成 X');arrow(a,4.85,.95,4.85,.5);a.text(4.85,.27,'满则先换出，再放入',ha='center',fontsize=16);save(f,2,'读取命中与缺失路径')
f,a=fig(6.0);tile_rows(f,a,tr['LRU'],MAIN,range(6),'LRU 前半：命中也改变顺序');save(f,3,'LRU热身与移动到队尾')
f,a=fig(6.0);tile_rows(f,a,tr['LRU'],MAIN,range(6,12),'LRU 后半：一次性项进入');save(f,4,'LRU后半三个常用项遭替换')
f,a=fig(6.0);tile_rows(f,a,tr['LFU'],MAIN,range(6),'LFU 前半：记录驻留期间次数',True);save(f,5,'驻留频次手算')
f,a=fig(6.0);tile_rows(f,a,tr['LFU'],MAIN,range(6,12),'LFU 后半：计数少者先出',True);save(f,6,'LFU冷扫描与计数平局')
# 7 compare order after t5
f,a=diagram(3.4);a.text(.2,2.85,'第5次请求 B 后',fontsize=20)
for y,p in [(1.95,'LRU'),(.85,'FIFO')]:
    a.text(.1,y+.32,p,va='center');r=tr[p][4][2]
    for j,(k,c) in enumerate(r):box(a,1.65+j*1.2,y,1.0,.66,k,fc='#d8f1e7' if k=='B' else '#edf1f5')
a.text(3.15,.3,'左＝下次满时先出',ha='center');save(f,7,'FIFO与LRU的秩序分歧')
# 8 reuse distances
f,a=fig(5.7);x=np.arange(1,13);vals=[6 if z is None else z for z in d];b=a.bar(x,vals,color=['#a0aab3' if z is None else '#2573a6' for z in d]);a.set_xticks(x,MAIN);a.set_ylim(0,6.8);a.set_yticks(range(7),['0','1','2','3','4','5','首次']);a.axhline(2.5,color='#cf672e',ls='--');a.set_ylabel('重访距离');a.set_xlabel('请求序列（从左到右）');a.set_title('容量3：距离0、1、2命中');save(f,8,'主例每次请求实际重访距离')
# 9 stack inclusions after 7
f,a=diagram(4.5);order=[] 
for k in MAIN[:7]:
    if k in order:order.remove(k)
    order.insert(0,k)
a.text(.2,3.9,'第7次访问后，全历史最近顺序',fontsize=19)
for i,k in enumerate(order):box(a,.5+i*1.2,3.03,1.0,.58,k)
for i,c in enumerate([1,2,3,4]):
    yy=2.4-i*.62;a.plot([.5,.5+c*1.2-.2],[yy,yy],lw=4,color=COL['LRU']);a.text(.5+c*1.2-.16,yy,f' C={c}',va='center',fontsize=16)
a.text(.5,.2,'左边最近，容量只取前缀',fontsize=17);save(f,9,'同历史不同容量的嵌套关系')
# 10 distance histogram scan
sd=distances(SCAN);h=Counter(sd);key=sorted(k for k in h if k is not None)
f,a=fig();lab=[str(k) for k in key]+['首次'];v=[h[k] for k in key]+[h[None]];bars=a.bar(lab,v,color=['#2573a6']*len(key)+['#a0aab3']);a.bar_label(bars,padding=3);a.set_ylim(0,max(v)*1.22);a.set_xlabel('重访距离');a.set_ylabel('次数');a.set_title('扫描轨迹的重访距离分布');save(f,10,'容量曲线的来源：重访直方图')
# 11 capacity curves
f,a=fig(5.2)
for p in POL:a.plot(caps,cap_hits[p],'-o',ms=4,label=p,color=COL[p],alpha=.8)
a.set_xlabel('容量（项）');a.set_ylabel('命中次数');a.set_xticks([0,3,6,9,12,16]);a.legend(ncol=2,loc='lower right');a.set_title('同一序列，扩容如何改变命中');save(f,13,'多容量与多策略真实对照')
# 12 first scan timeline all model phases
f,a=fig(3.7);a.set_xlim(0,len(SCAN));a.set_ylim(0,2);a.set_yticks([])
for i in range(5):
    a.add_patch(Rectangle((32*i,.5),24,.8,color='#2573a6'));a.add_patch(Rectangle((32*i+24,.5),8,.8,color='#d98a58'))
a.add_patch(Rectangle((160,.5),24,.8,color='#2573a6'));a.set_xticks([0,32,64,96,128,160,184]);a.set_xlabel('已处理请求数');a.set_title('五轮冷热交替，最后再访热点');a.text(5,1.65,'蓝＝ABC热点    橙＝一次性项',fontsize=16);save(f,11,'长轨迹真实生成结构')
# 13 per block heatmap first transition
f,a=fig(4.0);data=np.array([[int(z[0]) for z in sr[p][20:40]] for p in POL]);a.imshow(data,aspect='auto',cmap=ListedColormap(['#e69a74','#55ae96']),vmin=0,vmax=1)
a.set_yticks(range(4),POL);a.set_xticks([0,3,11,19],['21','24','32','40']);a.axvline(3.5,color='white',lw=3);a.axvline(11.5,color='white',lw=3);a.set_xlabel('请求编号');a.set_title('首次扫描前后：绿命中，橙缺失');save(f,12,'扫描进入退出时实际命中')
# 14 phase shift
f,a=fig(5.0)
for p in POL:a.plot(np.arange(12,241,12),res['shift_blocks'][p],'-o',ms=4,label=p,color=COL[p],alpha=.8)
a.axvline(120,color='gray',ls='--');a.set_xticks([0,60,120,180,240]);a.set_ylim(-.5,13);a.set_ylabel('每12次的命中数');a.set_xlabel('累计请求数');a.legend(ncol=2,loc='lower left');a.set_title('热点在第120次之后彻底切换');save(f,14,'热点迁移时实际逐块命中')
# 15 old item scores after migration
f,a=fig(5.2)
for p,ls in [('LFU','--'),('AGE','-')]:
    trace=sh[p]
    for k,col in [('B','#2573a6'),('C','#cf672e')]:
        vals=[dict(ev[2]).get(k,np.nan) for ev in trace]
        a.step(range(1,241),vals,where='post',ls=ls,color=col,label=f'{p} {k}',lw=2)
a.set_xlabel('请求编号');a.set_ylabel('驻留项计数');a.axvline(120,color='gray',ls=':');a.set_title('切换后，已无访问的旧项计数');a.legend(ncol=1,loc='center right');save(f,15,'旧热点计数及衰减')
# 16 period sweep
f,a=fig(4.8);x=np.arange(len(ages));bars=a.bar(x,age_hits,color=COL['AGE']);a.set_xticks(x,[str(z) if z<10000 else '10000' for z in ages],rotation=40);a.bar_label(bars,padding=2,fontsize=15);a.set_ylim(0,132);a.set_ylabel('后120次命中');a.set_xlabel('每隔多少次请求衰减');a.set_title('衰减周期改变适应速度');save(f,16,'真实衰减周期扫描')
# 17 FIFO anomaly states grid after misses
f,a=fig(4.5);arr=np.array([[int(e[0]) for e in run(FIFO,c,'FIFO')] for c in [3,4]]);a.imshow(arr,aspect='auto',cmap=ListedColormap(['#e69a74','#55ae96']),vmin=0,vmax=1)
a.set_xticks(range(12),FIFO);a.set_yticks([0,1],['3项','4项']);a.set_xlabel('访问顺序（绿命中，橙缺失）');a.set_title('FIFO：3项缺9次，4项缺10次');save(f,17,'Belady反常的实际短序列')
#18 hash list structure
f,a=diagram(4.8);a.text(.3,4.35,'字典：键 → 双向链表节点',fontsize=19)
for j,k in enumerate('CAB'):box(a,.65+j*1.8,3.36,1.1,.6,k)
for j,k in enumerate('CAB'):
    x=.65+j*1.8;arrow(a,x+.55,3.36,x+.55,2.55);box(a,x,1.93,1.1,.62,k)
for j in range(2):
    x=.65+j*1.8;arrow(a,x+1.1,2.35,x+1.8,2.35);arrow(a,x+1.8,2.12,x+1.1,2.12)
a.text(.4,1.4,'最旧',fontsize=17);a.text(4.66,1.4,'最新',fontsize=17)
a.text(3,.62,'命中 A：摘下中间节点，移到尾端',ha='center',fontsize=17);save(f,18,'LRU字典与双向链表逻辑结构')
#19 byte budget
f,a=fig(4.0)
for i,(parts,cols) in enumerate([([1,1,1],['#2573a6']*3),([1,2],['#2573a6','#cf672e'])]):
    left=0
    for j,(w,col) in enumerate(zip(parts,cols)):
        a.barh(i,w,left=left,color=col,edgecolor='white');a.text(left+w/2,i,f'{w} MB',ha='center',va='center',color='white',fontsize=17);left+=w
a.set_yticks([0,1],['原3项','保留1项＋新1项']);a.set_xlim(0,3);a.set_xticks([0,1,2,3]);a.set_xlabel('占用预算（MB）');a.set_title('每项大小不同，3 MB不是3项');save(f,19,'字节容量与条目数分离')
#20 actual count vs hypothetical expense
f,a=fig(4.8);labels=['方案甲','方案乙'];cheap=[1,3];exp=[1,0];x=np.arange(2)
a.bar(x,cheap,width=.48,color='#2573a6',label='轻缺失 ×1ms');a.bar(x,np.array(exp)*50,bottom=cheap,width=.48,color='#cf672e',label='重缺失 ×50ms');a.set_ylim(0,59);a.text(0,52,'51 ms',ha='center');a.text(1,4,'3 ms',ha='center')
a.set_xticks(x,labels);a.set_ylabel('假设累计缺失代价（ms）');a.legend(loc='upper right');a.set_title('缺失2次不一定比缺失3次便宜');save(f,20,'命中率并非总耗时的具体反例')
(HERE/'figure-metadata.json').write_text(json.dumps(sorted(meta,key=lambda row:row["path"]),ensure_ascii=False,indent=2)+'\n')
