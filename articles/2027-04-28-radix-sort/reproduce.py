"""独立教学模型：稳定 LSD radix sort 和图形，可复算，不测速度。"""
from pathlib import Path
from random import Random
from itertools import product
import json, os
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'assets'; OUT.mkdir(exist_ok=True)
FONT=os.environ.get('RADIX_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
def digit_pass(items,b,place):
    count=[0]*b
    for key,tag in items: count[(key//place)%b]+=1
    start=[]; p=0
    for c in count: start.append(p);p+=c
    cursor=start[:]; out=[None]*len(items);trace=[]
    for item in items:
        j=(item[0]//place)%b; pos=cursor[j]
        assert out[pos] is None
        out[pos]=item;cursor[j]+=1;trace.append((item,j,pos))
    assert all(x is not None for x in out)
    return out,count,start,trace
def radix(items,w,r,signed=False):
    if not (1<=r<=16 and 1<=w<=64): raise ValueError('width')
    lo,hi=(-(1<<(w-1)),1<<(w-1)) if signed else (0,1<<w)
    if any(not lo<=k<hi for k,t in items): raise ValueError('key out of range')
    mask=(1<<w)-1; sign=1<<(w-1)
    a=[(((k&mask)^sign) if signed else k,(k,t)) for k,t in items]
    b=1<<r
    for shift in range(0,w,r):
        a,_,_,_=digit_pass(a,b,1<<shift)
    return [payload for key,payload in a]
keys=[472,105,231,412,105,220,419,42]
A=list(zip(keys,'ABCDEFGH'));passes=[A];detail=[]
for place in (1,10,100):
    a,c,s,t=digit_pass(passes[-1],10,place);passes.append(a);detail.append((c,s,t))
assert passes[-1]==sorted(A,key=lambda x:x[0])
# Unstable second pass: append in reverse order to buckets.
bad=sorted(reversed(passes[1]),key=lambda x:x[0]//10%10)
bad_final=sorted(bad,key=lambda x:x[0]//100)
assert bad_final!=passes[-1]
rng=Random(947); stats={'random_cases':0,'random_records':0,'exhaustive_cases':0,'exhaustive_records':0,'boundary_cases':0,'boundary_records':0}
def check(a,w,r,sg,category):
    assert radix(a,w,r,sg)==sorted(a,key=lambda x:x[0])
    stats[category+'_cases']+=1;stats[category+'_records']+=len(a)
for sg in (False,True):
    for w in (1,4,8,17,32,64):
        lo,hi=(-(1<<(w-1)),1<<(w-1)) if sg else (0,1<<w)
        for r in (1,4,8,16):
            for case in ([],[lo],[hi-1,lo,hi-1,lo],[0]*12,list(range(lo,min(lo+8,hi)))[::-1]):
                check([(v,i) for i,v in enumerate(case)],w,r,sg,'boundary')
            for _ in range(5):
                a=[(rng.randrange(lo,hi) if rng.random()<.7 else lo,i) for i in range(rng.randrange(0,160))]
                check(a,w,r,sg,'random')
for length in range(6):
    for seq in product(range(4),repeat=length):
        check([(v,i) for i,v in enumerate(seq)],2,1,False,'exhaustive')
reject=0
for a,w,r,sg in [([(256,0)],8,4,False),([(-1,0)],8,4,False),([(128,0)],8,4,True),([(-129,0)],8,4,True),([],0,4,False),([],8,0,False)]:
    try: radix(a,w,r,sg)
    except ValueError: reject+=1
assert reject==6
N=100000;cost=[]
for r in (4,8,16):
    b=1<<r;d=(32+r-1)//r
    cost.append({'r':r,'b':b,'d':d,'hist_visits':N*d,'scatter_visits':N*d,'bucket_visits':b*d,'total':d*(2*N+b),'one_table_bytes':4*b})
# Counter experiment actual calls, using same 100000 random 32-bit keys.
large=[(rng.getrandbits(32),i) for i in range(N)]
for row in cost:
    a=large[:];observed=[0,0,0]
    for shift in range(0,32,row['r']):
        a,c,s,t=digit_pass(a,row['b'],1<<shift)
        observed[0]+=sum(c);observed[1]+=len(t);observed[2]+=len(s)
    assert a==sorted(large,key=lambda x:x[0])
    assert observed==[row['hist_visits'],row['scatter_visits'],row['bucket_visits']]
    row['observed']=observed
R={'seed':947,'input':A,'passes':passes,'first_counts':detail[0][0],'first_starts':detail[0][1],'first_trace':detail[0][2],'unstable_second':bad,'unstable_final':bad_final,'tests':stats,'invalid_rejected':reject,'cost_n':N,'cost':cost}
(ROOT/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
# Figures: large Chinese labels, all generated from same real examples/results.
BG='#faf9f5'; INK='#26394e'; MUT='#69798a'; BLUE='#3075a6'; ORANGE='#c65a30'; GREEN='#348267'; LIGHT='#dbeaf3'; YELLOW='#fae5ba'
META=[]
def make(h,title):
    im=Image.new('RGB',(960,h),BG); dr=ImageDraw.Draw(im); tx(dr,(480,46),title,39,INK,'mm'); return im,dr
def tx(dr,xy,s,size=34,c=INK,anchor='mm'):
    f=ImageFont.truetype(FONT,size); box=dr.textbbox(xy,str(s),font=f,anchor=anchor)
    assert box[0]>=0 and box[1]>=0 and box[2]<=960 and box[3]<=dr._image.height, (s,box)
    dr.text(xy,str(s),font=f,fill=c,anchor=anchor)
def box(dr,x,y,w,h,fill=LIGHT):
    dr.rounded_rectangle((x,y,x+w,y+h),radius=12,fill=fill,outline='#b0bfcc',width=2)
def row(dr,y,items,focus=None):
    for i,(k,v) in enumerate(items):
        x=24+i*114;box(dr,x,y,108,108)
        txt=f'{k:03}'
        for j,ch in enumerate(txt):
            tx(dr,(x+25+j*29,y+31),ch,38,ORANGE if j==focus else INK)
        tx(dr,(x+54,y+79),v,34,MUT)
def save(im,i,role):
    p=OUT/f'{i:02}.png';im.save(p);META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创教学图与程序实际结果','width':im.width,'height':im.height,'minimum_font_px':34})
def pair(i,title,a,b,lab1,lab2,role,focus=None):
    im,d=make(430,title);tx(d,(480,105),lab1);row(d,136,a,focus);tx(d,(480,268),lab2);row(d,300,b,focus);save(im,i,role)
pair(1,'同一批记录的排序前后',A,passes[3],'输入顺序','按数字升序，保留同键记录先后','首屏目标：整条记录随键移动')
im,d=make(350,'键相同，记录可以不同')
for i,(k,v) in enumerate([A[1],A[4]]):
    x=90+i*440;box(d,x,105,340,170);tx(d,(x+170,150),f'键：{k}',44);tx(d,(x+170,212),f'记录 {v}',38,ORANGE)
tx(d,(480,310),'稳定排序：B 仍在 E 前');save(im,2,'同键不同记录与稳定性')
im,d=make(365,'三位十进制数字的位权')
for i,(ch,lab) in enumerate(zip('472',['百位 ×100','十位 ×10','个位 ×1'])):
    x=70+i*300;box(d,x,100,220,135);tx(d,(x+110,160),ch,69,BLUE);tx(d,(x+110,278),lab)
tx(d,(480,331),'472 = 4×100 + 7×10 + 2');save(im,3,'十进制位权与低位先处理')
im,d=make(570,'按个位依次入桶')
# two rows of five buckets
for j in range(10):
    x=22+(j%5)*188;y=104+(j//5)*220
    box(d,x,y,176,195);tx(d,(x+88,y+27),f'桶 {j}',36,BLUE)
    for i,(k,v) in enumerate([q for q in A if q[0]%10==j]):tx(d,(x+88,y+72+i*42),f'{k:03} {v}',34)
save(im,4,'十个桶分布与同桶到达次序')
pair(5,'第一轮：只按个位',A,passes[1],'进入第一轮','个位升序，同桶保持次序','低位第一次排序',2)
pair(6,'第二轮：只按十位',passes[1],passes[2],'上一轮结果','十位升序，个位次序留在同桶内','第二轮保持低位关系',1)
pair(7,'第三轮：只按百位',passes[2],passes[3],'上一轮结果','百位升序，整个整数有序','最高位确定最终输出',0)
pair(8,'如果第二轮反向取同桶记录',passes[3],bad_final,'正确稳定结果','错误：419在412前；105 E在B前','不稳定导致错误键顺序')
im,d=make(430,'为什么同一个桶必须保留低位')
for j,(prefix,a) in enumerate([(2,[(220,'F'),(231,'C')]),(4,[(412,'D'),(419,'G')])]):
    y=110+j*133;box(d,50,y,860,110);tx(d,(190,y+54),f'较高位 {prefix}',35,BLUE);tx(d,(475,y+54),f'{a[0][0]%100:02}',45,ORANGE);tx(d,(670,y+54),f'{a[1][0]%100:02}',45,ORANGE)
tx(d,(480,394),'先比高位；同高位再比较已排好的低位');save(im,9,'归纳证明：高位相同依赖低位有序')
im,d=make(365,'第一轮：每一个桶有几条记录')
c,s,t=detail[0]
for j,v in enumerate(c):
    x=25+j*92;tx(d,(x+43,122),j,34);box(d,x,162,86,100);tx(d,(x+43,212),v,44,BLUE)
tx(d,(480,316),f'计数之和 = {sum(c)}');save(im,10,'第一轮直方图计数')
im,d=make(390,'起始位置：前面所有桶的总记录数')
for j in range(10):
    x=25+j*92;tx(d,(x+43,117),j);box(d,x,152,86,80);tx(d,(x+43,192),s[j],42,BLUE);tx(d,(x+43,274),c[j],34,MUT)
tx(d,(480,338),'蓝色：起始下标；灰色：桶内记录数');save(im,11,'排他前缀和映射为输出槽')
im,d=make(585,'依原输入顺序写入唯一输出槽')
for i,(item,j,pos) in enumerate(t):
    y=110+i*52;tx(d,(155,y),f'{item[0]:03} {item[1]}');tx(d,(479,y),f'桶 {j}',34,BLUE);tx(d,(795,y),f'槽 {pos}',34,ORANGE)
tx(d,(480,552),'每写入一条，当前桶游标加1');save(im,12,'逐记录scatter写入轨迹')
im,d=make(390,'用两个数组轮流做读端和写端')
for j,(lab1,lab2) in enumerate([('读 A','写 B'),('写 A','读 B')]):
    y=110+j*120;box(d,65,y,350,94);box(d,545,y,350,94);tx(d,(240,y+47),lab1,42,BLUE);tx(d,(720,y+47),lab2,42,ORANGE);tx(d,(480,y+47),'→' if j==0 else '←',46)
tx(d,(480,365),'每轮写完，再交换角色');save(im,13,'双缓冲避免覆盖尚未读取的元素')
im,d=make(400,'只靠大小比较，须区分六种排列')
perms=['ABC','ACB','BAC','BCA','CAB','CBA']
tx(d,(480,115),'3个不同键：3×2×1 = 6')
for i,p in enumerate(perms):
    x=24+i*154;box(d,x,190,144,104);tx(d,(x+72,242),p,40,BLUE)
tx(d,(480,346),'两次二选一最多区分4种，不够');save(im,14,'比较模型下界的三个键反证')
im,d=make(346,'32位键可以按字节取4轮')
for i,lab in enumerate(['31…24','23…16','15…8','7…0']):
    x=35+i*225;box(d,x,115,213,112,YELLOW if i==3 else LIGHT);tx(d,(x+106,162),lab,34);tx(d,(x+106,205),f'第 {4-i} 轮',34,ORANGE if i==3 else BLUE)
tx(d,(480,300),'低位字节先处理，基数256');save(im,15,'固定宽键的二进制分组位置')
im,d=make(445,'同一批10万键的实际访问计数')
mx=max(x['total'] for x in cost)
for i,z in enumerate(cost):
    y=110+i*104;tx(d,(116,y+30),f'r={z["r"]}');w=510*z['total']/mx;d.rectangle((223,y,223+w,y+53),fill=BLUE);tx(d,(830,y+28),f'{z["total"]:,}',34)
tx(d,(480,418),'仅计数、scatter、前缀三类遍历；非耗时');save(im,16,'不同基数的真实循环访问次数对照')
im,d=make(470,'一个4字节计数表需要多少空间')
for i,z in enumerate(cost):
    y=106+i*109;box(d,40,y,880,85);tx(d,(230,y+42),f'{z["b"]:,} 个桶',36);tx(d,(715,y+42),f'{z["one_table_bytes"]:,} B',37,BLUE)
tx(d,(480,446),'仅单表，未计输出缓存及对象开销');save(im,17,'桶量随基数指数增长的字节代价')
im,d=make(495,'四位二补码：翻转最高位')
for j,k in enumerate([-8,-1,0,7]):
    y=117+j*80;u=k&15; tx(d,(140,y),k,40);tx(d,(400,y),f'{u:04b}',42,BLUE);tx(d,(700,y),f'{u^8:04b} = {u^8}',40,ORANGE)
tx(d,(480,447),'左：数值；中：原位型；右：排序键');save(im,18,'二补码符号位翻转保持有符号升序')
im,d=make(410,'数字左补零，字符串右补结束标记')
tx(d,(480,110),'整数：7、42 → 007、042')
tx(d,(480,184),'字符串：a、ab → a⊥、ab',38,BLUE)
tx(d,(480,255),'⊥ 小于所有正常字符')
tx(d,(480,347),'故 a < ab；不能左补零',38,ORANGE);save(im,19,'变长字符串与数值补齐规则区别')
im,d=make(475,'独立 sorted 对照：全部一致')
for i,(cat,lab) in enumerate([('random','固定随机'),('exhaustive','短序列穷举'),('boundary','边界与重复')]):
    y=105+i*103;box(d,25,y,910,83);tx(d,(180,y+42),lab,36);tx(d,(495,y+42),f'{stats[cat+"_cases"]:,} 组',35,BLUE);tx(d,(775,y+42),f'{stats[cat+"_records"]:,} 条',35)
tx(d,(480,444),f'另有 {reject} 个非法输入正确拒绝');save(im,20,'独立 oracle 验证的实际覆盖量')
(ROOT/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'stats':stats,'cost':cost,'passes':passes,'bad':bad_final,'first':detail[0]},ensure_ascii=False))
