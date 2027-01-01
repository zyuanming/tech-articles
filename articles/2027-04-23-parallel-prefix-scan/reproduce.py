from pathlib import Path
from itertools import product,accumulate
from operator import add
import json,os,platform,random
from PIL import Image, ImageDraw, ImageFont
HERE=Path(__file__).resolve().parent; OUT=HERE/'assets'; OUT.mkdir(exist_ok=True)
FONT=os.environ.get('SCAN_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BG='#f9f8f3'; INK='#26384a'; BLUE='#c5e2ee'; ORANGE='#f7d8aa'; GRAY='#e1e2e2'; GREEN='#cee8d3'
meta=[]

def hillis(a,op=add,e=0):
    if not a:return [],[],0,e
    old=list(a);steps=[old.copy()];d=1;work=0
    while d<len(a):
        new=[op(old[i-d],old[i]) if i>=d else old[i] for i in range(len(a))]
        work+=len(a)-d;old=new;steps.append(old.copy());d*=2
    return [e]+old[:-1],steps,work,old[-1]

def blelloch(a,op=add,e=0):
    if not a:return [],[],[],0,e,0
    m=1<<(len(a)-1).bit_length()
    t=list(a)+[e]*(m-len(a));up=[t.copy()];d=1;work=0
    while d<m:
        for r in range(2*d-1,m,2*d):t[r]=op(t[r-d],t[r]);work+=1
        up.append(t.copy());d*=2
    total=t[-1];t[-1]=e;down=[t.copy()]
    d=m//2
    while d:
        for r in range(2*d-1,m,2*d):
            l=r-d;left=t[l];p=t[r];t[l]=p;t[r]=op(p,left);work+=1
        down.append(t.copy());d//=2
    return t[:len(a)],up,down,work,total,m

def block_scan(a,B,op=add,e=0):
    assert B>0
    blocks=[a[i:i+B] for i in range(0,len(a),B)]
    scanned=[blelloch(b,op,e) for b in blocks]
    totals=[s[4] for s in scanned]
    prefixes=blelloch(totals,op,e)[0]
    return [op(p,x) for p,s in zip(prefixes,scanned) for x in s[0]], [s[0] for s in scanned],totals,prefixes

def compact(a,flags,scan):
    count=scan[-1]+flags[-1] if flags else 0
    out=[None]*count;seen=set()
    for i,f in enumerate(flags):
        if f:
            j=scan[i];assert 0<=j<count and j not in seen
            seen.add(j);out[j]=a[i]
    assert len(seen)==count
    return out

flags=[1,0,1,1,0,0,1,0];ids=list('ABCDEFGH')
E,H,hw,ht=hillis(flags);Q,U,D,bw,total,m=blelloch(flags)
assert E==Q and ht==total and compact(ids,flags,Q)==list('ACDG')
# Explicit intentionally wrong in-place order, only one offset round.
wrong=[1]*4
for i in range(1,4):wrong[i]+=wrong[i-1]
assert wrong==[1,2,3,4]
blockflags=[1,0,1,1,0,1,0,0,1,1]
glob,loc,tot,pref=block_scan(blockflags,4)
pad=blelloch(flags[:5])
# Actual binary64 example; output before fifth element differs by grouping.
float_input=[1e16,1.,-1e16,1.,0.]
float_seq=[0.]
for x in float_input[:-1]:float_seq.append(float_seq[-1]+x)
float_tree=blelloch(float_input)[0]
assert float_seq[-1]==1. and float_tree[-1]==0.
# Independent oracle computes each prefix directly via slicing, not reuse of scan routines.
cases=outputs=compaction_cases=block_cases=0
for n in range(11):
    for f in product((0,1),repeat=n):
        a=list(f);oracle=[sum(a[:i]) for i in range(n)]
        h=hillis(a)[0];b=blelloch(a)[0];assert h==b==oracle
        assert compact(list(range(n)),a,b)==[i for i,v in enumerate(a) if v]
        for size in [1,3,4,7]:
            assert block_scan(a,size)[0]==oracle;block_cases+=1
        cases+=1;outputs+=n;compaction_cases+=1
rng=random.Random(490)
random_cases=random_outputs=string_cases=string_outputs=0
for _ in range(500):
    n=rng.randrange(258);a=[rng.randint(-20,20) for _ in range(n)]
    oracle=[sum(a[:i]) for i in range(n)]
    assert hillis(a)[0]==blelloch(a)[0]==block_scan(a,17)[0]==oracle
    random_cases+=1;random_outputs+=n
for _ in range(100):
    n=rng.randrange(33);a=[rng.choice('ABC') for _ in range(n)]
    oracle=[''.join(a[:i]) for i in range(n)]
    assert hillis(a,add,'')[0]==blelloch(a,add,'')[0]==block_scan(a,7,add,'')[0]==oracle
    string_cases+=1;string_outputs+=n
# Noncommutative 2x2 integer matrix multiplication modulo 101.
def mm(a,b):
    return ((a[0]*b[0]+a[1]*b[2])%101,(a[0]*b[1]+a[1]*b[3])%101,(a[2]*b[0]+a[3]*b[2])%101,(a[2]*b[1]+a[3]*b[3])%101)
ident=(1,0,0,1)
assert mm((1,2,0,1),(1,0,3,1))!=mm((1,0,3,1),(1,2,0,1))
rng2=random.Random(491);matrix_cases=matrix_outputs=0
for _ in range(100):
    a=[tuple(rng2.randrange(101) for j in range(4)) for i in range(rng2.randrange(33))]
    oracle=[]
    for i in range(len(a)):
        p=ident
        for b in a[:i]:p=mm(p,b)
        oracle.append(p)
    assert hillis(a,mm,ident)[0]==blelloch(a,mm,ident)[0]==block_scan(a,7,mm,ident)[0]==oracle
    matrix_cases+=1;matrix_outputs+=len(a)
work=[]
for n in [8,32,128,1024]:
    _,hs,wh,_=hillis([1]*n);_,us,ds,wb,_,_=blelloch([1]*n)
    work.append(dict(n=n,sequential_work=n-1,sequential_rounds=n-1,hillis_work=wh,hillis_rounds=len(hs)-1,blelloch_work=wb,blelloch_rounds=len(us)+len(ds)-2))
results=dict(python=platform.python_version(),flags=flags,exclusive=E,compacted=compact(ids,flags,Q),hillis=H,hillis_work=hw,upsweep=U,downsweep=D,blelloch_work=bw,total=total,
             wrong_in_place=wrong,padding_input=flags[:5],padding_up=pad[1],padding_exclusive=pad[0],block_input=blockflags,block_local=loc,block_totals=tot,block_prefix=pref,block_global=glob,
             float_input=float_input,float_sequential=float_seq,float_tree=float_tree,work=work,
             checks=dict(flag_cases=cases,flag_prefixes=outputs,compaction_cases=compaction_cases,block_cases=block_cases,integer_cases=random_cases,integer_prefixes=random_outputs,string_cases=string_cases,string_prefixes=string_outputs,matrix_cases=matrix_cases,matrix_prefixes=matrix_outputs))
(HERE/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')

def font(size):return ImageFont.truetype(FONT,size)
def begin(title,h=420):
    im=Image.new('RGB',(960,h),BG);d=ImageDraw.Draw(im);txt(d,40,22,title,38);return im,d
def txt(d,x,y,s,size=34,color=INK):
    b=d.textbbox((x,y),s,font=font(size));assert b[2]<=955 and b[3]<=d._image.height,(s,b)
    d.text((x,y),s,font=font(size),fill=color)
def box(d,x,y,w,h,s,color=BLUE,size=36):
    d.rounded_rectangle((x,y,x+w,y+h),radius=10,fill=color,outline='#8295a1',width=2)
    f=font(size);b=d.textbbox((0,0),str(s),font=f);assert b[2]-b[0]<=w-6
    d.text((x+(w-b[2]+b[0])/2,y+(h-b[3]+b[1])/2-b[1]),str(s),font=f,fill=INK)
def row(d,vals,y,x=40,w=100,colors=None):
    for i,v in enumerate(vals):box(d,x+i*w,y,w-5,66,v,colors[i] if colors else BLUE,36)
def arrow(d,x1,y1,x2,y2,color='#546a78'):
    import math
    d.line((x1,y1,x2,y2),fill=color,width=4);a=math.atan2(y2-y1,x2-x1)
    d.polygon([(x2,y2),(x2-15*math.cos(a-.45),y2-15*math.sin(a-.45)),(x2-15*math.cos(a+.45),y2-15*math.sin(a+.45))],fill=color)
def finish(im,n,role):
    p=OUT/f'{n:02}.png';im.save(p,optimize=True)
    meta.append(dict(path=f'assets/{n:02}.png',role=role,type='原创程序实验或教学示意',width=im.width,height=im.height,minimum_font_px=34))
col=[GREEN if f else GRAY for f in flags]
im,d=begin('过滤后的对象：保留原有先后顺序',380)
row(d,ids,105,colors=col)
txt(d,40,185,'灰色丢弃，绿色保留')
arrow(d,235,240,235,280)
row(d,list('ACDG'),290,colors=[GREEN]*4)
finish(im,1,'紧凑化的具体输入及目标输出')
im,d=begin('每个对象独立生成 0 或 1',350)
row(d,ids,105,colors=col)
row(d,flags,205,colors=col)
txt(d,40,290,'1：保留；0：丢弃')
finish(im,2,'并行过滤谓词产生标记数组')
im,d=begin('排除自己，只数左边的 1',450)
row(d,flags,105,colors=col)
txt(d,40,185,'例如 D 前面有 A、C：2 个')
row(d,E,260,colors=col)
txt(d,40,350,'下排是 exclusive scan 的结果')
finish(im,3,'独占前缀和给出前面已保留对象数')
im,d=begin('只有 flag=1 的对象才写输出',435)
row(d,ids,100,colors=col)
for i,f in enumerate(flags):
    if f:
        j=E[i];arrow(d,40+i*100+47,170,40+j*100+47,290)
row(d,list('ACDG'),300,colors=[GREEN]*4)
for j in range(4):txt(d,67+j*100,372,str(j))
finish(im,4,'并行scatter的唯一紧凑化输出位置')
im,d=begin('顺序递推：下一格必须等上一格',380)
for i,v in enumerate(E):box(d,40+i*110,120,78,66,v,BLUE)
for i in range(7):arrow(d,40+i*110+80,153,40+(i+1)*110-2,153)
txt(d,40,220,'s[i+1] = s[i] + flag[i]')
txt(d,40,280,'从 0 出发，逐步累加')
finish(im,5,'顺序实现的依赖链')
im,d=begin('倍增扫描：每轮只读上一轮',570)
for i,(r,t) in enumerate(zip(H,['输入','距离 1','距离 2','距离 4'])):
    y=93+105*i;txt(d,40,y+16,t);row(d,r,y,x=205,w=91,colors=[GRAY if i and j<2**(i-1) else BLUE for j in range(8)])
txt(d,40,525,'最后是包含自己的 inclusive scan')
finish(im,6,'Hillis–Steele各轮实际数组内容')
im,d=begin('一次距离1扫描：原地读写会串轮',435)
row(d,[1]*4,100)
txt(d,460,112,'起始数组')
row(d,[1,2,2,2],205,colors=[GREEN]*4)
txt(d,460,217,'双缓冲正确')
row(d,wrong,310,colors=[ORANGE]*4)
txt(d,460,322,'从左到右原地写错')
finish(im,7,'同轮读取刚写值产生的错误反例')
im,d=begin('8 格输入：加法次数与同步轮数',440)
txt(d,40,95,'算法');txt(d,570,95,'加法次数');txt(d,760,95,'同步轮数')
for i,(label,w,s) in enumerate([('顺序（含自身）',7,7),('Hillis–Steele',hw,3),('Blelloch',bw,6)]):
    y=165+i*83
    txt(d,40,y,label);box(d,580,y-5,135,58,w,ORANGE);box(d,765,y-5,135,58,s,GREEN)
finish(im,8,'具体输入规模下work和span的区别')
im,d=begin('Blelloch 上扫：汇总子区间',570)
for i,(r,t) in enumerate(zip(U,['输入','跨度 2','跨度 4','跨度 8'])):
    y=93+105*i;txt(d,40,y+16,t);row(d,r,y,x=205,w=91,colors=[ORANGE if i and (j+1)%(2**i)==0 else BLUE for j in range(8)])
txt(d,40,525,'橙色：该轮写入，最右格存总数4')
finish(im,9,'上扫阶段数组状态和写入区间端点')
im,d=begin('下扫第一步：父前缀 0 分给两边',450)
box(d,310,105,340,78,'父前缀 p = 0',ORANGE)
box(d,65,275,340,80,'左前缀 p = 0',GREEN)
box(d,555,275,340,80,'右前缀 p+3 = 3',GREEN)
arrow(d,405,185,220,268);arrow(d,555,185,730,268)
txt(d,40,390,'左子树总数为3，必须先保存')
finish(im,10,'从根向左右孩子分发外部前缀')
im,d=begin('Blelloch 下扫：从总数到每格前缀',590)
for i,(r,t) in enumerate(zip(D,['根置0','跨度 8','跨度 4','跨度 2'])):
    y=93+105*i;txt(d,40,y+16,t)
    step=2**(4-i) if i else 8
    row(d,r,y,x=205,w=91,colors=[GREEN if (i==0 and j==7) or (i>0 and ((j+1)%step in (step//2,0))) else BLUE for j in range(8)])
txt(d,40,525,'末行就是 exclusive scan')
finish(im,11,'下扫阶段的每轮实际状态')
im,d=begin('非2的幂长度：补加法单位元0',410)
row(d,flags[:5]+[0]*3,105,colors=[BLUE]*5+[GRAY]*3)
txt(d,40,190,'原长5，补到8，灰格不属于输入')
row(d,pad[0],275,colors=[GREEN]*5)
txt(d,40,355,'最终只返回前5格')
finish(im,12,'补单位元与截断原长度')
im,d=begin('结合律不等于交换律',440)
box(d,40,120,420,76,'(AB)C = ABC',GREEN);box(d,500,120,420,76,'A(BC) = ABC',GREEN)
box(d,40,240,420,76,'AB',ORANGE);box(d,500,240,420,76,'BA',ORANGE)
txt(d,466,249,'≠',36)
txt(d,40,350,'拼接允许改括号，不允许调换顺序')
finish(im,13,'非交换字符串连接证明操作数顺序重要')
im,d=begin('浮点加法：改括号可能改结果',435)
txt(d,40,90,'输入：10^16，1，-10^16，1，0')
txt(d,40,160,'顺序：索引4的前缀')
box(d,650,148,160,70,str(float_seq[-1]),GREEN)
txt(d,40,263,'树形：索引4的前缀')
box(d,650,250,160,70,str(float_tree[-1]),ORANGE)
txt(d,40,365,'精确数学结果是2；两者均有舍入')
finish(im,14,'实际binary64改变运算结合次序的反例')
im,d=begin('长数组拆成块：各块局部前缀',635)
for i,(v,p) in enumerate(zip([blockflags[0:4],blockflags[4:8],blockflags[8:]],loc)):
    y=140+i*165
    txt(d,40,y+16,f'块{i}')
    row(d,v,y,x=200,w=95,colors=[BLUE]*len(v))
    row(d,p,y+68,x=200,w=95,colors=[GREEN]*len(p))
    txt(d,650,y+46,f'总数 {tot[i]}')
txt(d,40,88,'蓝：输入标记；绿：局部前缀')
finish(im,15,'分块扫描输入及各块局部前缀')
im,d=begin('块总数的前缀，就是块偏移',420)
txt(d,40,100,'各块总数')
row(d,tot,145,x=310,w=160)
txt(d,40,250,'块偏移')
row(d,pref,295,x=310,w=160,colors=[ORANGE]*3)
finish(im,16,'对块总数做第二次独占扫描')
im,d=begin('局部前缀加块偏移，得到全局下标',635)
for i,(p,v) in enumerate(zip(loc,pref)):
    y=140+i*165;txt(d,40,y+12,f'块{i} + {v}')
    row(d,p,y,x=250,w=95)
    row(d,[x+v for x in p],y+68,x=250,w=95,colors=[GREEN]*len(p))
txt(d,40,88,'蓝：局部前缀；绿：全局前缀')
finish(im,17,'跨块补偿得到全局独占前缀')
im,d=begin('规模1024：加法次数与同步轮数',510)
r=work[-1];txt(d,40,95,'算法');txt(d,570,95,'加法次数');txt(d,760,95,'同步轮数')
for i,(label,k) in enumerate([('顺序（含自身）','sequential'),('Hillis–Steele','hillis'),('Blelloch','blelloch')]):
    y=175+i*85
    txt(d,40,y,label);box(d,565,y-5,155,65,r[k+'_work'],ORANGE);box(d,765,y-5,155,65,r[k+'_rounds'],GREEN)
txt(d,40,440,'不是硬件耗时，也不是加速倍数')
finish(im,18,'1024元素实算操作数量和模型轮数')
im,d=begin('独立对照验证：每格都相等',588)
checks=results['checks']
for i,(a,b) in enumerate([('穷举二进制标记',checks['flag_cases']),('逐次紧凑化',checks['compaction_cases']),('分块扫描比较',checks['block_cases']),('随机整数数组',checks['integer_cases']),('非交换字符串',checks['string_cases']),('非交换矩阵',checks['matrix_cases'])]):
    y=92+i*78;txt(d,40,y,a);box(d,655,y-5,220,63,b,GREEN)
finish(im,19,'实际独立oracle验证覆盖的输入组数')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(results,ensure_ascii=False))
