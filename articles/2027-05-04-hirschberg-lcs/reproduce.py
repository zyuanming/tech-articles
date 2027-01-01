"""Hirschberg LCS reconstruction; original numeric/text diagrams and independent checks."""
from pathlib import Path
from itertools import product
import random,json,os
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
def full(a,b):
    d=[[0]*(len(b)+1) for _ in range(len(a)+1)]
    for i,x in enumerate(a,1):
        for j,y in enumerate(b,1):d[i][j]=d[i-1][j-1]+1 if x==y else max(d[i-1][j],d[i][j-1])
    return d
def traceback(a,b,d):
    i,j=len(a),len(b);out=[];path=[(i,j)]
    while i>0 and j>0:
        if a[i-1]==b[j-1]:out.append(a[i-1]);i-=1;j-=1
        elif d[i-1][j]>=d[i][j-1]:i-=1
        else:j-=1
        path.append((i,j))
    return ''.join(reversed(out)),path
def is_sub(x,y):
    j=0
    for c in y:
        if j<len(x) and x[j]==c:j+=1
    return j==len(x)
def positions(x,y):
    j=0;pos=[]
    for i,c in enumerate(y):
        if j<len(x) and x[j]==c:pos.append(i);j+=1
    assert j==len(x);return pos
class Stats:
    def __init__(self):
        self.live=0;self.peak=0;self.updates=0;self.depth=0;self.levels={};self.trace=[]
    def add(self,n):self.live+=n;self.peak=max(self.peak,self.live)
    def drop(self,n):self.live-=n;assert self.live>=0
def score(a,al,ar,b,bl,br,rev,s):
    n=br-bl;s.add(2*(n+1));prev=[0]*(n+1);curr=[0]*(n+1)
    ia=range(ar-1,al-1,-1) if rev else range(al,ar)
    for i in ia:
        curr[0]=0
        for j in range(1,n+1):
            bj=br-j if rev else bl+j-1
            curr[j]=prev[j-1]+1 if a[i]==b[bj] else max(prev[j],curr[j-1])
            s.updates+=1
        prev,curr=curr,prev
    del curr;s.drop(n+1);return prev
def hirsch(a,b,trace=False,prefer_last=False):
    if len(b)>len(a):a,b=b,a
    s=Stats();out=[]
    def rec(al,ar,bl,br,depth):
        m=ar-al;n=br-bl;s.depth=max(s.depth,depth);r={'a':[al,ar],'b':[bl,br],'depth':depth}
        if trace:s.trace.append(r)
        if not m or not n:r['base']='empty';return
        if m==1:
            for j in range(bl,br):
                if a[al]==b[j]:out.append(a[al]);r['base']=a[al];r['match_j']=j;return
            r['base']='no match';return
        mid=al+m//2
        f=score(a,al,mid,b,bl,br,False,s)
        g=score(a,mid,ar,b,bl,br,True,s)
        # local j means length of B-left prefix; reverse row indexed by n-j.
        best=-1;jstar=0
        for j in range(n+1):
            val=f[j]+g[n-j]
            if val>best or (prefer_last and val==best):best=val;jstar=j
        s.levels[depth]=s.levels.get(depth,0)+m*n
        if trace:r.update({'mid':mid,'jstar':bl+jstar,'f':f[:],'g_reversed':g[::-1],'sum':[f[j]+g[n-j] for j in range(n+1)],'best':best})
        # Trace mode retains small illustrative copies, not used in measured spaces.
        del f,g;s.drop(2*(n+1));assert s.live==0
        rec(al,mid,bl,bl+jstar,depth+1);rec(mid,ar,bl+jstar,br,depth+1)
    rec(0,len(a),0,len(b),0);assert s.live==0
    return ''.join(out),s
A='ACBDAE';B='BADCAE';D=full(A,B);lcs,path=traceback(A,B,D);h,H=hirsch(A,B,True);last,_=hirsch(A,B,True,True)
assert len(h)==D[-1][-1] and is_sub(h,A) and is_sub(h,B) and h!=last
# independent exhaustive small strings: enumerate all subsequences of shortest string, no DP.
def brute(a,b):
    if len(a)>len(b):a,b=b,a
    best=0
    for mask in range(1<<len(a)):
        t=''.join(x for i,x in enumerate(a) if mask&(1<<i))
        if len(t)>best and is_sub(t,b):best=len(t)
    return best
all_example=sorted({''.join(c for i,c in enumerate(A) if mask&(1<<i)) for mask in range(1<<len(A)) if mask.bit_count()==D[-1][-1] and is_sub(''.join(c for i,c in enumerate(A) if mask&(1<<i)),B)})
assert all_example==['ACAE','ADAE','BDAE']
words=[''.join(p) for n in range(6) for p in product('AB',repeat=n)]
stats={'exhaustive_pairs':0,'random_pairs':0,'boundary_pairs':0,'seed':3151}
for a in words:
    for b in words:
        x,_=hirsch(a,b)
        assert len(x)==brute(a,b)==full(a,b)[-1][-1] and is_sub(x,a) and is_sub(x,b)
        stats['exhaustive_pairs']+=1
rng=random.Random(stats['seed'])
for _ in range(400):
    a=''.join(rng.choice('ABCDE') for _ in range(rng.randrange(0,35)))
    b=''.join(rng.choice('ABCDE') for _ in range(rng.randrange(0,35)))
    x,_=hirsch(a,b);assert len(x)==full(a,b)[-1][-1] and is_sub(x,a) and is_sub(x,b);stats['random_pairs']+=1
edges=[('',''),('',A),(A,''),('A','BANANA'),('Z','BANANA'),('AAAAAA','AAA'),('ABC','XYZ'),('A','A'),('ABCDE','E'),('B','ABCDE')]
for a,b in edges:
    x,_=hirsch(a,b);assert len(x)==full(a,b)[-1][-1] and is_sub(x,a) and is_sub(x,b);stats['boundary_pairs']+=1
am=''.join(rng.choice('ABCDE') for _ in range(1200));bm=''.join(rng.choice('ABCDE') for _ in range(600))
large,ls=hirsch(am,bm);assert len(large)==full(am,bm)[-1][-1] and is_sub(large,am) and is_sub(large,bm)
res={'A':A,'B':B,'dp':D,'full_traceback':lcs,'full_path':path,'hirsch':h,'last_tie':last,'all_example_lcs':all_example,'trace':H.trace,'small_stats':{'updates':H.updates,'peak_cells':H.peak,'depth':H.depth,'work_by_depth':H.levels},'large':{'m':len(am),'n':len(bm),'lcs_length':len(large),'dp_cells':(len(am)+1)*(len(bm)+1),'dp_updates':len(am)*len(bm),'peak_row_cells':ls.peak,'hirsch_updates':ls.updates,'depth':ls.depth,'work_by_depth':ls.levels},'tests':stats}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
# Graphics, large Chinese text at mobile width. Trace copies used only for the small demonstration.
FONT=os.getenv('LCS_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BG='#faf9f5';INK='#26394e';MUT='#69798a';BLUE='#3075a6';ORANGE='#c65a30';GREEN='#348267';LIGHT='#dbeaf3';FREE='#e7e9eb';YELLOW='#fae5ba'
META=[]
def tx(d,xy,s,size=34,c=INK,anchor='mm'):
    f=ImageFont.truetype(FONT,size);bb=d.textbbox(xy,str(s),font=f,anchor=anchor);assert 0<=bb[0] and 0<=bb[1] and bb[2]<=960 and bb[3]<=d._image.height,(s,bb)
    d.text(xy,str(s),font=f,fill=c,anchor=anchor)
def make(h,title):
    im=Image.new('RGB',(960,h),BG);d=ImageDraw.Draw(im);tx(d,(480,45),title,39);return im,d
def box(d,x,y,w,h,c=LIGHT):
    d.rounded_rectangle((x,y,x+w,y+h),radius=12,fill=c,outline='#adbac5',width=2)
def save(im,i,role):
    p=OUT/f'{i:02}.png';im.save(p);META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创算法图与实际数值结果','width':im.width,'height':im.height,'minimum_font_px':34})
def charrow(d,y,string,selected=(),label='',split=None):
    tx(d,(56,y+46),label,35,BLUE)
    for i,c in enumerate(string):
        x=125+i*131;box(d,x,y,112,93,YELLOW if i in selected else LIGHT);tx(d,(x+56,y+46),c,48,ORANGE if i in selected else INK)
    if split is not None:
        x=115+split*131;d.line((x,y-15,x,y+108),fill=GREEN,width=4)
def rowvals(d,y,vals,lab,c=BLUE):
    tx(d,(66,y+35),lab,34,c)
    for i,v in enumerate(vals):
        x=132+i*115;box(d,x,y,104,68);tx(d,(x+52,y+34),v,42,c)
im,d=make(370,'允许跳过字符，但不能颠倒顺序')
charrow(d,100,A,positions(h,A),'A')
charrow(d,218,B,positions(h,B),'B')
tx(d,(480,342),f'共同子序列 {h}，长度 {len(h)}')
save(im,1,'实际LCS的两个字符串字符匹配位置')
im,d=make(450,'子串要连续，子序列可以跳过')
charrow(d,100,A,[4,5],'A')
tx(d,(480,224),'连续子串 AE（长度2）')
charrow(d,278,A,positions(h,A),'A')
tx(d,(480,420),'非连续子序列 BDAE（长度4）')
save(im,2,'同一原串的连续与非连续匹配区别')
def dpfig(i,title,showpath=False):
    im,d=make(810,title);x0=155;y0=170;w=99;hh=82
    for j,c in enumerate('∅'+B):tx(d,(x0+j*w+45,124),c,36,BLUE)
    for ii,c in enumerate('∅'+A):
        tx(d,(95,y0+ii*hh+36),c,36,BLUE)
        for j,v in enumerate(D[ii]):
            x=x0+j*w;y=y0+ii*hh;box(d,x,y,91,73,YELLOW if showpath and (ii,j) in path else LIGHT);tx(d,(x+46,y+36),v,41)
    if showpath:
        for (aa,bb),(cc,ee) in zip(path,path[1:]):
            d.line((x0+bb*w+46,y0+aa*hh+36,x0+ee*w+46,y0+cc*hh+36),fill=ORANGE,width=4)
        for ii,j in path:
            x=x0+j*w+46;y=y0+ii*hh+36;d.ellipse((x-20,y-25,x+20,y+25),fill=YELLOW);tx(d,(x,y),D[ii][j],41)
    tx(d,(480,780),'行：A前缀；列：B前缀（含空前缀）')
    save(im,i,'实际LCS全DP表与回溯路径' if showpath else '实际全表各前缀长度')
dpfig(3,'6×6字符的完整DP：7×7单元')
im,d=make(430,'计算单元格：匹配与不匹配')
for j,(lab,v) in enumerate([('A首字A vs B第2字A','D[1,2] = D[0,1]+1 = 1'),('A第2字C vs B第3字D','D[2,3] = max(1,1) = 1')]):
    y=100+j*151;box(d,50,y,860,116);tx(d,(480,y+33),lab,36,BLUE);tx(d,(480,y+80),v,36)
tx(d,(480,405),'根据左、上与左上已有状态更新')
save(im,4,'两个实际DP递推单元的手算')
dpfig(5,'从右下往左上寻找匹配字符',True)
im,d=make(365,'滚动两行：读旧行与当前行左边')
rowvals(d,110,D[1],'旧行');rowvals(d,218,D[2],'新行',ORANGE)
tx(d,(480,338),'算完C这一行后，即可覆盖旧的A行')
save(im,6,'两行DP在A前两个字符上的真实状态')
im,d=make(420,'只知道最后一行，找不到所有回溯来源')
for i in range(3):
    for j in range(7):box(d,132+j*115,110+i*39,104,30,FREE)
rowvals(d,245,D[-1],'末行')
tx(d,(480,357),'灰色：被丢弃的历史行')
tx(d,(480,398),'保留长度4，不直接保留完整匹配路径')
save(im,7,'滚动行丢弃可回溯的历史信息')
im,d=make(370,'先对A在中间切一刀')
charrow(d,115,A,(), 'A',3)
tx(d,(318,250),'左 ACB',40,BLUE);tx(d,(700,250),'右 DAE',40,ORANGE)
tx(d,(480,332),'B的切分位置j还未知')
save(im,8,'输入A的中点与未知B切点')
top=H.trace[0];Frow=top['f'];Grow=top['g_reversed'];Srow=top['sum']
im,d=make(370,'正向行：ACB与B各长度前缀')
for j in range(7):tx(d,(184+j*115,112),j,34,MUT)
rowvals(d,152,Frow,'F')
tx(d,(480,274),'F[4]=2：ACB与BADC')
tx(d,(480,332),'切点j=0…6均已一次求出')
save(im,9,'正向DP最终行的实际前缀长度')
im,d=make(505,'反向行：DAE与B各后缀')
charrow(d,98,B[::-1],(), '反B')
for j in range(7):tx(d,(184+j*115,215),j,34,MUT)
rowvals(d,240,Grow[::-1],'R',BLUE)
rowvals(d,330,Grow,'G',ORANGE)
tx(d,(480,468),'下标换算 G[j]=R[6−j]')
save(im,10,'反向计算重新下标映射为B各后缀长度')
im,d=make(485,'合并前后行：最大值决定切点')
for j in range(7):tx(d,(184+j*115,107),j,34,MUT)
rowvals(d,136,Frow,'F');rowvals(d,225,Grow,'G',ORANGE)
for j,v in enumerate(Srow):
    x=132+j*115;box(d,x,314,104,68,YELLOW if v==max(Srow) else LIGHT);tx(d,(x+52,348),v,42,ORANGE if v==max(Srow) else INK)
tx(d,(66,348),'和',34);tx(d,(480,440),'最大为4；并列j=1、2、4，选最小1')
save(im,11,'各候选切分的实际目标值与并列最大')
im,d=make(430,'切点1把B分成不重叠的前后两段')
charrow(d,104,A,(), 'A',3)
charrow(d,229,B,(), 'B',1)
tx(d,(480,394),'左子问题 ACB / B；右 DAE / ADCAE')
save(im,12,'确定切分后两组合法半开范围')
im,d=make(440,'一层递归：左段完成后再算右段')
box(d,270,100,420,90);tx(d,(480,145),'ACBDAE / BADCAE',39)
d.line((480,190,245,267),fill=BLUE,width=4);d.line((480,190,715,267),fill=ORANGE,width=4)
for x,lab in [(65,'ACB / B'),(535,'DAE / ADCAE')]:box(d,x,270,360,93);tx(d,(x+180,316),lab,38)
tx(d,(480,410),'左递归与右递归共享同一短列预算')
save(im,13,'实际递归两子问题的执行顺序')
im,d=make(360,'两部分答案直接拼接')
box(d,80,120,250,100);tx(d,(205,170),h[0],54,BLUE)
tx(d,(480,170),'+',49)
box(d,630,120,250,100);tx(d,(755,170),h[1:],54,ORANGE)
tx(d,(480,279),f'最终 {h}（长度4）',48)
tx(d,(480,332),'先左后右，顺序不变')
save(im,14,'真实两个递归输出拼为共同子序列')
im,d=make(435,'递归何时停止？')
for i,(lab,ans) in enumerate([('A段为空或B段为空','空串'),('A段只有A，B中含A','A'),('A段只有Z，B中无Z','空串')]):
    y=105+i*103;box(d,35,y,890,84);tx(d,(305,y+42),lab,36);tx(d,(759,y+42),ans,40,BLUE)
tx(d,(480,409),'单字符时只需顺序扫描B范围')
save(im,15,'空范围与单字符的三种终止情形')
im,d=make(440,'根节点的行缓冲峰值（n=6）')
for i,(lab,vals) in enumerate([('计算F',[1,1,0]),('保留F，再计算R',[1,1,1]),('释放F、R再递归',[0,0,0])]):
    y=100+i*100;tx(d,(215,y+30),lab,34)
    for j,v in enumerate(vals):box(d,450+j*143,y,130,63,BLUE if v else FREE);tx(d,(515+j*143,y+31),'7格' if v else '空',34,'white' if v else MUT)
tx(d,(480,413),'最大3×7=21个逻辑DP单元')
save(im,16,'临时行的逻辑生命周期和峰值空间')
im,d=make(435,'实际小例各层DP更新次数')
levels=H.levels;mx=max(levels.values())
for i,(lv,v) in enumerate(levels.items()):
    y=110+i*90;tx(d,(125,y+24),f'深度{lv}',35);d.rectangle((255,y,255+510*v/mx,y+48),fill=BLUE);tx(d,(830,y+24),str(v),40)
tx(d,(480,413),'每层面积下降；全程仍是O(mn)')
save(im,17,'实际递归各层DP计算面积的下降')
im,d=make(505,'1200×600：存储与更新分开比较')
z=res['large']
for j,(lab,k1,k2) in enumerate([('峰值逻辑单元','dp_cells','peak_row_cells'),('DP更新总数','dp_updates','hirsch_updates')]):
    y=105+j*176;tx(d,(480,y),lab,38,BLUE)
    tx(d,(250,y+50),f'{z[k1]:,}',42);tx(d,(714,y+50),f'{z[k2]:,}',42,ORANGE)
    tx(d,(250,y+96),'整表法',34,MUT);tx(d,(714,y+96),'Hirschberg',34,MUT)
tx(d,(480,477),'只计逻辑单元与更新，不测真实RSS或耗时')
save(im,18,'大输入实际行峰值与DP更新工作量')
im,d=make(390,'并列最优，不必是同一条子序列')
box(d,45,115,410,130);box(d,505,115,410,130)
tx(d,(250,150),'选最小切点',36,BLUE);tx(d,(250,207),h,47)
tx(d,(710,150),'选最大切点',36,ORANGE);tx(d,(710,207),last,47)
tx(d,(480,302),'此处展示两种并列规则的输出');tx(d,(480,360),'穷举还有第三条 ADAE（同为长度4）')
save(im,19,'不同合法并列规则产生不同但等长答案')
im,d=make(430,'独立长度与子序列性质检验')
for i,(lab,k) in enumerate([('二值短串穷举','exhaustive_pairs'),('固定随机对','random_pairs'),('特殊边界对','boundary_pairs')]):
    y=103+i*91;box(d,35,y,890,76);tx(d,(260,y+38),lab,37);tx(d,(730,y+38),f'{stats[k]:,} 组',39,BLUE)
tx(d,(480,401),'全通过；另验证1200×600实例')
save(im,20,'独立穷举和完整DP随机验证实际覆盖')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
