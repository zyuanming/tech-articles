"""Immutable integer range-minimum/earliest-index sparse table."""
from pathlib import Path
import itertools,random,json,math
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle,FancyArrowPatch
from matplotlib.colors import ListedColormap
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
class SparseTable:
    def __init__(self,values):
        a=tuple(values)
        if any(type(v) is not int for v in a):raise ValueError('integer samples only, not bool')
        self.a=a;self.rows=[];self.prep_comparisons=0;self.query_selections=0
        if not a:return
        self.rows.append(tuple(range(len(a))))
        half=1
        while 2*half<=len(a):
            prev=self.rows[-1];row=[]
            for i in range(len(a)-2*half+1):
                row.append(self.select(prev[i],prev[i+half]));self.prep_comparisons+=1
            self.rows.append(tuple(row));half*=2
        self.rows=tuple(self.rows)
    def select(self,i,j):
        return i if (self.a[i],i)<=(self.a[j],j) else j
    def argmin(self,l,r):
        if type(l) is not int or type(r) is not int or not 0<=l<r<=len(self.a):raise ValueError('require 0<=l<r<=n')
        k=(r-l).bit_length()-1;h=1<<k;row=self.rows[k]
        self.query_selections+=1
        return self.select(row[l],row[r-h])
    def query(self,l,r):
        j=self.argmin(l,r);return self.a[j],j
    @property
    def cells(self):return sum(map(len,self.rows))
def direct(a,l,r):
    """Independent direct scan; earliest tie is not overwritten."""
    best=l;count=0
    for i in range(l+1,r):
        count+=1
        if a[i]<a[best]:best=i
    return (a[best],best),count
def check(a,all_ranges=True,rng=None,q=100):
    a=tuple(a);s=SparseTable(a);n=len(a)
    assert s.cells==sum(n-(1<<k)+1 for k in range(n.bit_length()))
    assert s.prep_comparisons==s.cells-n
    prep=0
    for k,row in enumerate(s.rows):
        for i,j in enumerate(row):
            val,idx=direct(a,i,i+(1<<k))[0];assert j==idx;prep+=1
    ranges=[(l,r) for l in range(n) for r in range(l+1,n+1)] if all_ranges else [(l,rng.randrange(l+1,n+1)) for l in (rng.randrange(n) for _ in range(q))] if n else []
    for l,r in ranges:assert s.query(l,r)==direct(a,l,r)[0]
    return len(ranges),prep
cases=queries=entries=0
for n in range(9):
    for a in itertools.product([-1,0,1],repeat=n):
        q,p=check(a);cases+=1;queries+=q;entries+=p
rng=random.Random(530)
for _ in range(220):
    n=rng.randrange(0,130);a=[rng.randrange(-15,16) for _ in range(n)]
    q,p=check(a,False,rng,75);cases+=1;queries+=q;entries+=p
edge=[[],[8],[3,3,3,3],[-10**200,10**300,-10**200],[2**90+1,2**90,2**90+1],[*range(19)],[*range(19,0,-1)]]
for a in edge:
    q,p=check(a);cases+=1;queries+=q;entries+=p
for arr in [[1.5],[True],['a'],[float('nan')]]:
    try:SparseTable(arr);raise AssertionError('invalid sample accepted')
    except ValueError:pass
temp=SparseTable([1,2,3])
for obj,l,r in [(temp,1,1),(temp,2,1),(temp,-1,2),(temp,0,4),(temp,False,2),(temp,0,1.5),(SparseTable([]),0,1)]:
    try:obj.query(l,r);raise AssertionError('invalid range accepted')
    except ValueError:pass
source=[4,1,2];t=SparseTable(source);source[1]=90;assert t.query(0,3)==(1,1)
A=[8,6,7,3,5,3,9,4,2,6,2,8,5];st=SparseTable(A)
main_queries=[(2,9),(7,13),(0,13),(3,4),(2,6)]
main=[]
for l,r in main_queries:
    k=(r-l).bit_length()-1;h=1<<k;i=st.rows[k][l];j=st.rows[k][r-h]
    main.append({'range':[l,r],'k':k,'h':h,'left':[l,l+h],'right':[r-h,r],'left_idx':i,'right_idx':j,'result':st.query(l,r)})
# Actual counted comparisons and cells, not timings.
sizes=[16,64,256,1024,4096,16384];work=[]
for n in sizes:
    arr=[rng.randrange(-10000,10001) for _ in range(n)];s=SparseTable(arr);counts=0;len_sum=0
    query_set=[]
    for _ in range(500):
        l=rng.randrange(n);r=rng.randrange(l+1,n+1);ans,c=direct(arr,l,r);assert s.query(l,r)==ans;counts+=c;len_sum+=r-l;query_set.append([l,r])
    # Actual select count in the exactly one-selection query method
    work.append({'n':n,'q':500,'direct_comparisons':counts,'sparse_pair_selections':s.query_selections,'length_sum':len_sum,'cells':s.cells,'prep_pair_selections':s.prep_comparisons,'index_bytes_at_uint32':4*s.cells})
updated=A.copy();updated[5]=5;new=SparseTable(updated);potential=[];changed=[]
for k,row in enumerate(st.rows):
    h=1<<k
    potential.append([int(i<=5<i+h) for i in range(len(row))])
    # record semantic answer change (even if stored index same) as well as changed index
    changed.append([int((A[j],j)!=(updated[new.rows[k][i]],new.rows[k][i])) for i,j in enumerate(row)])
timeline=(np.rint(58+9*np.sin(np.arange(120)*.13)+6*np.sin(np.arange(120)*.31))).astype(int)
timeline[20:26]-=22;timeline[55:62]-=18;timeline[95:103]-=25;tl=timeline.tolist();ts=SparseTable(tl);ranges=[(8,40),(44,80),(82,120)];answers=[ts.query(l,r) for l,r in ranges]
res={'main':{'array':A,'index_rows':st.rows,'minimum_rows':[[A[j] for j in row] for row in st.rows],'cells':st.cells,'prep_selections':st.prep_comparisons,'queries':main},'validation':{'seed':530,'arrays':cases,'queries':queries,'entries_checked':entries,'bad_arrays':4,'bad_ranges':7},'work':work,'update':{'array':updated,'index':5,'potential':potential,'changed_semantic':changed,'changed_indices':sum(a!=b for row1,row2 in zip(st.rows,new.rows) for a,b in zip(row1,row2)),'potential_count':sum(map(sum,potential)),'semantic_changed_count':sum(map(sum,changed))},'timeline':{'values':tl,'ranges':ranges,'answers':answers}}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');print(json.dumps(res,ensure_ascii=False,indent=2))
# Original model diagrams and counted results.
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';font_manager.fontManager.addfont(font)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':17,'axes.titlesize':20,'axes.labelsize':17,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False})
blue='#286fa5';orange='#cf7339';green='#198b72';purple='#7857a5';gray='#e6edf1'
meta=[]
def fig(h=4.5):return plt.subplots(figsize=(6.4,h),dpi=150)
def save(f,n,role):
    f.tight_layout(pad=.8);p=OUT/f'{n:02d}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f);w,h=Image.open(p).size
    meta.append({'path':f'assets/{n:02d}.png','role':role,'type':'原创数组算法示意和真实操作计数','width':w,'height':h,'minimum_font_px':33})
def diag(h=4.5,xlim=(0,13)):
    f,a=fig(h);a.set_xlim(*xlim);a.set_ylim(0,h);a.axis('off');return f,a
def cells(a,arr,y=.65,h=.65,x0=0,marked=(),indexes=True,fs=16):
    for i,v in enumerate(arr):
        c=blue if i in marked else gray
        a.add_patch(Rectangle((x0+i,y),.97,h,facecolor=c,edgecolor='white',lw=1))
        a.text(x0+i+.485,y+h/2,str(v),ha='center',va='center',fontsize=fs,color='white' if i in marked else '#273640')
        if indexes:a.text(x0+i+.5,y-.22,str(i),ha='center',va='center',fontsize=15)
def span(a,l,r,y,color,label=None):
    a.add_patch(Rectangle((l+.025,y),r-l-.05,.43,facecolor=color,edgecolor='none',alpha=.86))
    if label:a.text((l+r)/2,y+.215,label,ha='center',va='center',color='white',fontsize=16)
#1 actual main values with query and min
f,a=fig();x=np.arange(len(A));b=a.bar(x,A,color=[green if i==8 else blue if 2<=i<9 else '#bcc8d0' for i in x]);a.bar_label(b,padding=3,fontsize=15);a.set_ylim(0,11);a.set_xticks(x);a.set_xlabel('时间段编号');a.set_ylabel('虚构亮度单位');a.set_title('查询第2至8段：最小值2，位置8');save(f,1,'贯穿主例固定时间线数据和实际范围最小')
#2 half open
f,a=diag(3.4);cells(a,A,y=1.5,marked=range(2,9));span(a,2,9,2.45,green,'[2, 9) 共7个');a.text(2,.83,'含2',ha='center');a.text(9,.83,'不含9',ha='center');a.text(6.5,.27,'长度 = 9 − 2',ha='center');save(f,2,'半开区间包含与排除边界')
#3 n5 all windows triangular
f,a=fig(5.1);n=5;M=np.zeros((n+1,n+1))
for l in range(n):
 for r in range(l+1,n+1):M[l,r]=1
a.imshow(M,cmap=ListedColormap(['#eef2f4','#6db39e']),vmin=0,vmax=1)
for l in range(n):
 for r in range(l+1,n+1):a.text(r,l,'✓',ha='center',va='center',color='#164837',fontsize=19)
a.set_xticks(range(n+1));a.set_yticks(range(n+1));a.set_xlabel('右端点 r（不含）');a.set_ylabel('左端点 l');a.set_title('5个数的所有15个非空查询区间');save(f,3,'所有区间预存的三角形数量')
#4 power length same start
f,a=diag(4.3);cells(a,A,y=.7)
for i,h in enumerate([1,2,4,8]):span(a,0,h,1.55+i*.55,blue,f'{h}')
a.text(10.45,3.4,'起点0固定\n段长1、2、4、8',fontsize=16,ha='center');save(f,4,'仅存以2的幂为长度的段')
#5 base row values and indices
f,a=diag(3.55);cells(a,A,y=2.15,indexes=False);cells(a,range(13),y=.8,indexes=False,marked=range(13))
a.text(6.5,3.1,'数据 A（长度1的范围）',ha='center');a.text(6.5,1.67,'每格自己的索引，就是最小位置',ha='center');save(f,5,'DP第0层存索引而非重复值')
#6 length2 all start values (min row)
f,a=diag(3.6);cells(a,A,y=2.25)
cells(a,[A[j] for j in st.rows[1]],y=.65,indexes=False,marked=range(12))
span(a,3,5,1.38,green,'比较');a.text(6.5,.28,'长度2层：展示每格所指索引的值',ha='center',fontsize=15);save(f,6,'长度2格与原数组相邻重叠')
#7 recurrence length4 at 2 (idx3)
f,a=diag(4.2,xlim=(0,9));cells(a,A[:8],y=.8)
span(a,2,4,1.75,blue,'最小3');span(a,4,6,1.75,orange,'最小3');span(a,2,6,2.55,green,'合并后最小3，位置3')
a.text(4,3.45,'长度4 = 两个长度2',ha='center');save(f,7,'长度4的递推与并列索引')
#8 ragged table, values@index text large mobile maybe 13 columns too dense use 2 rows separate values and indices? show values only all layers, text 16.
f,a=fig(5.0);a.set_xlim(-1.7,13);a.set_ylim(0,5.3);a.axis('off')
for i in range(13):a.text(i+.5,4.85,str(i),ha='center',fontsize=15)
for k,row in enumerate(st.rows):
    y=3.9-k*1.05;a.text(-.15,y+.35,f'L={1<<k}',ha='right',va='center',fontsize=16)
    for i,j in enumerate(row):
        a.add_patch(Rectangle((i,y),.96,.7,facecolor=('#d4e9f2' if k%2==0 else '#d8eee6'),edgecolor='white'));a.text(i+.48,y+.35,str(A[j]),ha='center',va='center',fontsize=16)
a.text(6.3,.15,'空白＝该长度已越出数组，不建格',ha='center',fontsize=16);save(f,8,'真实全部四层最小值表与非法尾格')
#9 bit lengths
f,a=fig();lengths=np.arange(1,14);ks=[int(v).bit_length()-1 for v in lengths];a.step(lengths,ks,where='post',color=blue,lw=2.5);a.scatter(lengths,ks,c=blue);a.set_xticks(range(1,14,2));a.set_yticks(range(4));a.set_xlabel('查询长度 m');a.set_ylabel('k = floor(log2 m)');a.set_title('由查询长度选层');save(f,9,'整数对数层级阶梯')
#10 query overlap actual
f,a=diag(4.1);cells(a,A,y=.62,marked=[8])
span(a,2,6,1.5,blue,'左段：3');span(a,5,9,2.05,orange,'右段：2');a.add_patch(Rectangle((5.02,1.42),.96,1.14,fill=False,edgecolor='#7e51ad',lw=2.8))
a.text(5.5,2.8,'重复位置5',ha='center',color=purple);a.text(6.5,3.54,'取两段最小值 = 2（位置8）',ha='center');save(f,10,'主查询两长度4段覆盖7项')
#11 lengths exact and near twice
f,a=diag(4.0,xlim=(0,8));span(a,0,4,2.8,blue,'左4');span(a,0,4,2.25,orange,'右4');a.text(6,2.6,'m=4 重合',ha='center')
span(a,0,4,1.44,blue,'左4');span(a,3,7,.89,orange,'右4');a.text(3.5,.3,'m=7 重叠1；无空隙',ha='center');save(f,11,'长度为幂与接近两倍时的覆盖边界')
#12 tie
f,a=diag(3.6,xlim=(6.8,13.2));cells(a,A[7:13],y=.95,x0=7,indexes=False,marked=[1,3]);a.set_xlim(6.8,13.2)
for i in range(7,13):a.text(i+.5,.6,str(i),ha='center',fontsize=16)
span(a,7,11,1.84,blue,'左段最小2 @8');span(a,9,13,2.37,orange,'右段最小2 @10')
a.text(9.5,3.15,'同为2，采用最早位置8',ha='center');save(f,12,'重复最小值确定性索引')
#13 sum counterexample actual main
f,a=diag(3.9,xlim=(1.9,9.1));cells(a,A[2:9],y=.85,x0=2,indexes=False,marked=[3]);span(a,2,6,1.75,blue,'左和18');span(a,5,9,2.3,orange,'右和18')
a.text(5.5,3.15,'18+18=36；实际总和33',ha='center');a.text(5.5,.42,'重叠的3被加了两次',ha='center',fontsize=17);save(f,13,'非幂等加法不可直接重叠')
#14 disjoint power chunks
f,a=diag(3.8,xlim=(1.85,9.15));cells(a,A[2:9],y=.85,x0=2,indexes=False)
span(a,2,6,1.85,blue,'4项');span(a,6,8,1.85,orange,'2项');span(a,8,9,1.85,green,'1');a.text(5.5,3.0,'7 = 4 + 2 + 1（无重叠）',ha='center');a.text(5.5,.42,'按二进制拆成互不重叠段',ha='center');save(f,14,'普通稀疏表亦可非重叠拼接')
#15 actual cell counts
f,a=fig(5.1);ns=np.array(sizes);ss=np.array([w['cells'] for w in work]);a.plot(ns,ns*(ns+1)//2,'--o',color=orange,label='所有区间表');a.plot(ns,ss,'-o',color=green,label='实际稀疏表');a.plot(ns,ns,'--o',color=blue,label='原数组项数');a.set_xscale('log',base=2);a.set_yscale('log');a.set_xticks(ns,[str(k) for k in ns],rotation=35);a.set_xlabel('数组长度 n');a.set_ylabel('存储项数（对数）');a.legend();a.set_title('各容量实际预存格数');save(f,15,'真实稀疏表格数对比理论全表')
#16 scan op comparison
f,a=fig(4.8);a.plot(ns,[w['direct_comparisons'] for w in work],'-o',color=orange,label='直接扫描比较');a.plot(ns,[w['sparse_pair_selections'] for w in work],'-o',color=green,label='稀疏表二选一');a.set_xscale('log',base=2);a.set_yscale('log');a.set_xticks(ns,[str(k) for k in ns],rotation=35);a.set_xlabel('数组长度 n');a.set_ylabel('每500次查询的模型计数');a.legend();a.set_title('不同长度、同数量的真实查询');save(f,16,'实际查询比较与候选选择次数')
#17 cost cumulative for n1024 based actual avg
w=work[3];Q=np.arange(0,101,5);avg=w['direct_comparisons']/w['q']
f,a=fig();a.plot(Q,Q*avg,'-o',ms=4,label='直接扫描',color=orange);a.plot(Q,w['prep_pair_selections']+Q,'-o',ms=4,label='建表+查询',color=green);a.set_xlabel('假设复用查询次数');a.set_ylabel('比较/二选一模型计数');a.set_title('n=1024按本次平均扫描成本估算');threshold=w['prep_pair_selections']/(avg-1);a.scatter([threshold],[threshold*avg],c=purple,s=48,zorder=5);a.annotate(f'{threshold:.2f} 次',(threshold,threshold*avg),(17,threshold*avg+4100),arrowprops={'arrowstyle':'->'},fontsize=16);a.legend();save(f,17,'实际样本平均与建表成本的取舍')
#18 update affected
f,a=fig(7.4);a.set_xlim(-1.6,13);a.set_ylim(0,8.0);a.axis('off')
for i in range(13):a.text(i+.5,7.5,str(i),ha='center',fontsize=15)
detail=[]
for k,row in enumerate(st.rows):
 y=6.55-k*1.0;a.text(-.15,y+.35,f'L={1<<k}',ha='right',fontsize=16)
 for i,j in enumerate(row):
    newj=new.rows[k][i]
    c=orange if changed[k][i] else '#c3dceb' if potential[k][i] else '#edf1f4'
    a.add_patch(Rectangle((i,y),.96,.68,fc=c,ec='white'));a.text(i+.48,y+.34,str(updated[newj]),ha='center',va='center',fontsize=16,color='white' if changed[k][i] else '#26333f')
    if changed[k][i]:detail.append((k,i,A[j],j,updated[newj],newj))
a.text(6.5,2.91,'橙：答案变化　浅蓝：包含修改位置但答案未变',ha='center',fontsize=16)
a.text(6.5,2.42,'四个橙格：旧值@索引 → 新值@索引',ha='center',fontsize=17)
for idx,(k,i,old,j,val,newj) in enumerate(detail):
    y=1.95-idx*.49
    a.text(.5,y,f'(k={k}, i={i})',va='center',fontsize=16)
    a.text(6.55,y,f'{old}@{j} → {val}@{newj}',va='center',fontsize=17,color=orange)
    a.text(11.05,y,'变索引' if j!=newj else '同索引',va='center',ha='center',fontsize=15)
save(f,18,'修改一项后各表格实际受影响情况与四个旧新值索引')
#19 segment tree update path schematic
f,a=diag(4.8,xlim=(0,8))
for dep in range(4):
  h=8>>dep;y=4.0-dep*1.05
  for j in range(1<<dep):
    l=j*h;r=l+h;c=orange if l<=5<r else '#d5e9f1'
    a.add_patch(Rectangle((l+.045,y),h-.09,.62,fc=c,ec='white'))
    a.text((l+r)/2,y+.31,str(l) if h==1 else f'[{l},{r})',ha='center',va='center',fontsize=15,color='white' if c==orange else '#26333f')
a.text(4,.3,'改索引5，只需向上更新覆盖它的节点',ha='center',fontsize=16);save(f,19,'线段树动态更新与稀疏表不同')
#20 actual larger synthetic brightness trace
f,a=fig(5.2);a.plot(range(len(tl)),tl,c=blue,lw=2)
for (l,r),(val,idx),col in zip(ranges,answers,[orange,green,purple]):
 a.axvspan(l-.5,r-.5,color=col,alpha=.11);a.scatter(idx,val,c=col,s=50,zorder=5);a.annotate(f'{val} @ {idx}',(idx,val),(idx-10 if idx>90 else idx+3,val-9),color=col,fontsize=16,arrowprops={'arrowstyle':'->','color':col})
a.set_xlabel('虚构时间段编号');a.set_ylabel('亮度模型值');a.set_ylim(10,80);a.set_title('120段固定数据上的三次实际RMQ');save(f,20,'实际模拟时间线查询的三个局部最小值')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
