"""Educational 32-bit Roaring-like array/bitmap model; run storage estimates only."""
from pathlib import Path
from collections import defaultdict,Counter
from bisect import bisect_right,bisect_left
import random,math,json,os
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('ROAR_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PALE='#dce8eb';W=960;meta=[]
MAX=2**32-1;LIM=65536;TH=4096
def split(x):
    if not isinstance(x,int) or not 0<=x<=MAX:raise ValueError('need uint32')
    return x>>16,x&65535
def bits(vals):
    w=[0]*1024
    for v in vals:w[v//64]|=1<<(v%64)
    return w
def enumer(w):
    out=[]
    for i,word in enumerate(w):
      while word:
        b=word&-word;out.append(i*64+b.bit_length()-1);word^=b
    return out
def card(c):return len(c[1]) if c[0]=='A' else sum(w.bit_count() for w in c[1])
def lows(c):return c[1] if c[0]=='A' else enumer(c[1])
def cnt(vals):
    a=sorted(set(vals));return ('A',a) if len(a)<=TH else ('B',bits(a))
def from_words(w):return ('A',enumer(w)) if sum(x.bit_count() for x in w)<=TH else ('B',w)
def build(xs):
    d=defaultdict(list)
    for x in xs:h,l=split(x);d[h].append(l)
    return [(h,cnt(d[h])) for h in sorted(d)]
def flatten(m):return [(h<<16)|l for h,c in m for l in lows(c)]
def stats():return {'key_comparisons':0,'array_comparisons':0,'word_operations':0,'mixed_bit_tests_or_sets':0}
def op(a,b,union,ct):
    ka,va=a;kb,vb=b
    if ka==kb=='A':
      i=j=0;z=[]
      while i<len(va) and j<len(vb):
        ct['array_comparisons']+=1
        if va[i]==vb[j]:z.append(va[i]);i+=1;j+=1
        elif va[i]<vb[j]:
          if union:z.append(va[i])
          i+=1
        else:
          if union:z.append(vb[j])
          j+=1
      if union:z.extend(va[i:]);z.extend(vb[j:])
      return cnt(z)
    if ka==kb=='B':
      ct['word_operations']+=1024
      return from_words([x|y if union else x&y for x,y in zip(va,vb)])
    if ka=='B':va,vb=vb,va
    ct['mixed_bit_tests_or_sets']+=len(va)
    if union:
      w=vb.copy()
      for x in va:w[x//64]|=1<<(x%64)
      return from_words(w)
    return cnt([x for x in va if vb[x//64]&(1<<(x%64))])
def combine(a,b,union=False):
    i=j=0;out=[];ct=stats()
    while i<len(a) and j<len(b):
      x,ca=a[i];y,cb=b[j];ct['key_comparisons']+=1
      if x==y:
        c=op(ca,cb,union,ct)
        if card(c):out.append((x,c))
        i+=1;j+=1
      elif x<y:
        if union:out.append(a[i])
        i+=1
      else:
        if union:out.append(b[j])
        j+=1
    if union:out.extend(a[i:]);out.extend(b[j:])
    return out,ct
def rank(m,x):
    h,l=split(x);ans=0
    for key,c in m:
      if key<h:ans+=card(c)
      elif key==h:
        if c[0]=='A':ans+=bisect_right(c[1],l)
        else:
          q,r=divmod(l,64);ans+=sum(w.bit_count() for w in c[1][:q])+(c[1][q]&((1<<(r+1))-1)).bit_count()
        break
      else:break
    return ans
def select(m,k):
    if not isinstance(k,int) or k<0:raise IndexError('zero-based select out of range')
    for h,c in m:
      n=card(c)
      if k>=n:
        k-=n;continue
      if c[0]=='A':return (h<<16)|c[1][k]
      for q,word in enumerate(c[1]):
        n=word.bit_count()
        if k>=n:k-=n;continue
        for _ in range(k):word&=word-1
        return (h<<16)|(q*64+(word&-word).bit_length()-1)
      raise AssertionError('inconsistent cardinality')
    raise IndexError('zero-based select out of range')
def contains(m,x):
    h,l=split(x);i=bisect_left([k for k,c in m],h)
    if i==len(m) or m[i][0]!=h:return False
    c=m[i][1]
    if c[0]=='A':
      j=bisect_left(c[1],l);return j<len(c[1]) and c[1][j]==l
    return bool(c[1][l//64]&(1<<(l%64)))
def runs(a):return 0 if not a else 1+sum(v!=u+1 for u,v in zip(a,a[1:]))
def sizes(m):
    n=len(m);counts=Counter();counts_run=Counter();p=pr=0
    for h,c in m:
      a=lows(c);v=2*len(a) if c[0]=='A' else 8192;rv=2+4*runs(a)
      p+=v;counts[c[0]]+=1
      if rv<v:pr+=rv;counts_run['R']+=1
      else:pr+=v;counts_run[c[0]]+=1
    no_run=8+8*n+p
    run_size=4+(n+7)//8+4*n+(4*n if n>=4 else 0)+pr if counts_run['R'] else no_run
    return {'cardinality':sum(card(c) for h,c in m),'groups':n,'array':counts['A'],'bitmap':counts['B'],'payload_AB':p,'portable_AB_size':no_run,'run_groups':counts_run['R'],'payload_run_choice':pr,'portable_run_choice_size':run_size}
A=[1,3,7,65535,65536,65538,65545,MAX];B=[3,5,65535,65538,65544,131076,MAX-1,MAX]
a=build(A+[3]);b=build(B);ic,ict=combine(a,b);uc,uct=combine(a,b,True)
denseA=[10*LIM+i for i in range(0,12000,2)];denseB=[10*LIM+i for i in range(6000,18000,2)];da=build(denseA);db=build(denseB);di,dic=combine(da,db);du,duc=combine(da,db,True)
mix=[10*LIM+i for i in [0,1,64,11998,12000,65535]];mi,mic=combine(da,build(mix));mu,muc=combine(da,build(mix),True)
assert set(flatten(di))==set(denseA)&set(denseB) and set(flatten(du))==set(denseA)|set(denseB)
assert set(flatten(mi))==set(denseA)&set(mix) and set(flatten(mu))==set(denseA)|set(mix)
def merge_count(A,B):
    a,b=sorted(A),sorted(B);i=j=ct=0;out=[]
    while i<len(a) and j<len(b):
      ct+=1
      if a[i]==b[j]:out.append(a[i]);i+=1;j+=1
      elif a[i]<b[j]:i+=1
      else:j+=1
    return ct,out
mc,_=merge_count(denseA,denseB)
rng=random.Random(20270102)
dists={
 'uniform':rng.sample(range(2**32),1000),
 'cluster':rng.sample(range(65536),1000),
 'dense':rng.sample(range(65536),50000),
 'runs':list(range(65536+100,65536+12100))+list(range(100*65536+300,100*65536+12300)),
 'mixed':list(range(2*65536+1000,2*65536+11000))+[3*65536+i for i in rng.sample(range(65536),12000)]+[h*65536+i for h in [10,20,30,40,50,60,70,80] for i in rng.sample(range(65536),30)]}
diststats={n:sizes(build(x)) for n,x in dists.items()}
rr=random.Random(45);cases=queries=select_queries=select_rejections=0
for _ in range(120):
    keys=rr.sample(range(65536),rr.randint(0,12));A0=[(h<<16)|l for h in keys for l in rr.sample(range(LIM),rr.randint(0,180))]
    B0=[(h<<16)|l for h in keys for l in rr.sample(range(LIM),rr.randint(0,180))]
    if _%10==0:A0+=list(range(4097));B0+=list(range(2048,6145))
    if _%15==0:A0+=[0,MAX,65535,65536];B0+=[MAX,65536,0]
    x=build(A0+A0[:5]);y=build(B0);c,_=combine(x,y);d,_=combine(x,y,True);assert set(flatten(c))==set(A0)&set(B0);assert set(flatten(d))==set(A0)|set(B0)
    ref=sorted(set(A0));qx=[rr.randrange(2**32) for _ in range(10)]+[0,MAX]+ref[:4]
    for v in qx:
      assert rank(x,v)==sum(i<=v for i in ref) and contains(x,v)==(v in ref);queries+=1
    if ref:
      candidates={0,len(ref)-1,len(ref)//2,rr.randrange(len(ref))}
      cumulative=0
      for key,container in x:
        cumulative+=card(container)
        if cumulative<len(ref):candidates.add(cumulative)
      for k in candidates:assert select(x,k)==ref[k];select_queries+=1
    for k in [-1,len(ref)]:
      try:select(x,k)
      except IndexError:select_rejections+=1
      else:raise AssertionError(k)
    cases+=1
assert select(a,4)==65536
select_queries+=1
for n in [0,1,4095,4096,4097,65536]:
    q=build(range(n));assert len(flatten(q))==n
    if q:
      assert q[0][1][0]==('A' if n<=4096 else 'B')
      for k in {0,n-1,n//2}:assert select(q,k)==k;select_queries+=1
    for k in [-1,n]:
      try:select(q,k)
      except IndexError:select_rejections+=1
      else:raise AssertionError(k)
for v in [-1,2**32]:
    try:split(v)
    except ValueError:pass
    else:raise AssertionError(v)
r={'toy':{'A':A,'B':B,'A_high_low':[[x,*split(x)] for x in A],'A_groups':[[h,lows(c)] for h,c in a],'B_groups':[[h,lows(c)] for h,c in b],'intersection':flatten(ic),'union':flatten(uc),'intersection_counts':ict,'union_counts':uct,'ranks':[[q,rank(a,q)] for q in [0,3,65535,65536,65538,MAX]]},'dense':{'A':len(denseA),'B':len(denseB),'intersection':card(di[0][1]),'intersection_type':di[0][1][0],'union':card(du[0][1]),'union_type':du[0][1][0],'intersection_counts':dic,'union_counts':duc,'sorted32_comparisons':mc,'mixed_intersection':flatten(mi),'mixed_union':card(mu[0][1]),'mixed_intersection_counts':mic,'mixed_union_counts':muc},'distributions':diststats,'oracle':{'set_pairs':cases,'membership_rank_queries':queries,'select_queries':select_queries,'select_rejections':select_rejections,'extra_sizes':[0,1,4095,4096,4097,65536]}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,2400),BG);self.d=ImageDraw.Draw(self.im);self.box=[];self.sizes=[];self.text(title,44,26,46);self.y=100
    if sub:self.text(sub,44,self.y,34,GRAY);self.y+=72
 def text(self,s,x,y,size=36,c=INK):
    f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),str(s),font=f,anchor='lt');assert b[0]>=0 and b[2]<=W and b[1]>=0 and b[3]<2400,(s,b)
    assert all(b[2]<=a[0] or a[2]<=b[0] or b[3]<=a[1] or a[3]<=b[1] for a in self.box),(s,b)
    self.box.append(b);self.sizes.append(size);self.d.text((x,y),str(s),font=f,fill=c,anchor='lt')
 def note(self,s,c=INK):self.text(s,44,self.y,34,c);self.y+=55
 def table(self,heads,rows,widths):
    xs=[40]
    for ww in widths:xs.append(xs[-1]+ww)
    yy=self.y
    for i,a in enumerate(heads):self.text(a,xs[i]+8,yy,34,BLUE)
    yy+=56
    for j,row in enumerate(rows):
      if j%2==0:self.d.rectangle((40,yy-8,920,yy+46),fill='#e8efee')
      for i,a in enumerate(row):self.text(str(a),xs[i]+8,yy,34)
      yy+=61
    self.y=yy+12
 def cells(self,labels,on=None):
    n=len(labels);size=min(130,860//n);left=(W-size*n)//2
    for j,v in enumerate(labels):
      x=left+j*size;c=BLUE if on is not None and on[j] else PALE
      self.d.rounded_rectangle((x,self.y,x+size-5,self.y+60),radius=5,fill=c,outline=GRAY,width=2);st=str(v);self.text(st,int(x+(size-5-ImageFont.truetype(FONT,35).getlength(st))/2),self.y+13,35,'white' if on is not None and on[j] else INK)
    self.y+=86
 def save(self,n,role):
    hh=int(self.y+32);assert max(b[3] for b in self.box)<hh
    for b in self.box:assert max(hi-lo for lo,hi in self.im.crop(b).getextrema())>15,(role,b)
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'原创数据结构和实际计算图','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
s=Sheet('编号很大，不代表集合很大','8个命中的用户ID，跨度到2³²−1');s.table(['分组','实际 ID'],[['很小','1、3、7、65,535'],['稍大','65,536、65,538、65,545'],['最大','4,294,967,295']],[220,630]);s.note('普通32位全域位图需要512 MiB。');s.save(1,'少量ID覆盖整个32位范围的问题')
s=Sheet('32位无符号整数拆成两半','例如65,538 = 1×65,536+2');s.note('高16位（分组编号）',BLUE);s.cells(['0000','0000','0000','0001']);s.note('低16位（组内位置）',ORANGE);s.cells(['0000','0000','0000','0010']);s.note('每个四位框是二进制，不是十进制。');s.save(2,'真实编号高低16位按二进制拆分')
s=Sheet('贯穿集合A的拆分结果','高16位作为键，低16位作为值');s.table(['原 ID','high','low'],[[f'{x:,}',h,l] for x,h,l in r['toy']['A_high_low']],[410,200,240]);s.save(3,'八个真实ID跨边界拆分')
s=Sheet('只存出现过的高位组','A只需三个容器，空组不创建');s.table(['键','组内低位数组'],[[h,', '.join(map(str,lows(c)))] for h,c in a],[190,660]);s.note('重复添加3，基数仍是8。');s.save(4,'实际A组索引及去重')
s=Sheet('稀疏容器用有序小数组','键0：只保存4个16位低值');s.cells([1,3,7,65535]);s.note('共4×2=8字节净数据。');s.note('关键是每项只需16位，而非32位。');s.save(5,'稀疏组的实际16位数组布局')
s=Sheet('稠密容器用65,536个比特','每个64位机器字包含64个候选位置');s.note('低值65：字编号1、位编号1');s.cells(['字0','字1','字2','…','字1023']);s.note('字1的低8位，位0在右侧。');s.cells([0,0,0,0,0,0,1,0],[0,0,0,0,0,0,1,0]);s.note('只画出一个机器字的最低8位。');s.save(6,'位图区块及64位字的寻址操作')
s=Sheet('4096不是经验拍脑袋','不含容器头，仅比较净数据字节');s.table(['基数','16位数组','位图'],[[f'{n:,}',f'{n*2:,}',f'{8192:,}'] for n in [1000,4095,4096,4097,65536]],[220,300,330]);s.note('≤4096用数组；>4096用位图。');s.save(7,'容量阈值的精确字节推导')
s=Sheet('合并时先比较高位键','A键0、1、65535；B键0、1、2、65535');s.table(['比较','键相同？','交集动作'],[['0 ↔ 0','是','处理组0'],['1 ↔ 1','是','处理组1'],['65535 ↔ 2','否','跳过B组2'],['65535 ↔ 65535','是','处理末组']],[350,190,310]);s.note(f'实际比较 {ict["key_comparisons"]} 次键。');s.save(8,'实际高位归并与跳过空匹配')
s=Sheet('数组与数组求交集','键0：A=[1,3,7,65535]，B=[3,5,65535]');s.table(['A当前','B当前','结果'],[['1','3','A向右'],['3','3','共同3'],['7','5','B向右'],['7','65535','A向右'],['65535','65535','共同65535']],[240,280,330]);s.note('组0交集为[3,65535]。');s.save(9,'实际两指针数组交集逐步追踪')
s=Sheet('数组并集：相等项只保留一次','键0，同一组的所有低值');s.cells([1,3,5,7,65535]);s.note('原A四项，原B三项，共同两项。');s.note('并集基数 = 4+3−2 = 5。');s.save(10,'同一数组容器并集及去重')
s=Sheet('位图交并：对齐相同位','仅演示8位小窗口，位7在左、位0在右');s.note('A 的低8位');s.cells([1,0,0,0,1,0,1,0],[1,0,0,0,1,0,1,0]);s.note('B 的低8位');s.cells([0,0,1,0,1,0,0,0],[0,0,1,0,1,0,0,0]);s.note('AND（交）');s.cells([0,0,0,0,1,0,0,0],[0,0,0,0,1,0,0,0]);s.note('OR（并）');s.cells([1,0,1,0,1,0,1,0],[1,0,1,0,1,0,1,0]);s.save(11,'8位实际逻辑操作对应集合')
s=Sheet('稠密两组求交后变稀','键10，两组6000项；均为偶数低值');s.table(['集合','低值范围','基数'],[['A','0…11998','6000'],['B','6000…17998','6000'],['交集','6000…11998','3000'],['并集','0…17998','9000']],[190,450,200]);s.note('交集改为数组，净数据6000字节。');s.note('并集保留位图，8192字节。');s.save(12,'实际稠密运算后容器类型重新决策')
s=Sheet('数组与位图相交','只测试数组中的6个低值');s.table(['数组低值','位图有？'],[[str(v),'有' if v in set(range(0,12000,2)) else '无'] for v in [0,1,64,11998,12000,65535]],[400,440]);s.note('实际交集3项：[0,64,11998]。');s.save(13,'真实混合容器按小数组探测')
s=Sheet('rank：不大于给定编号的数量','A的原始8个ID，0起始键');s.table(['查询 ID','rank'],[[f'{q:,}',v] for q,v in r['toy']['ranks']],[550,290]);s.note('rank(65538)=6，包含65538本身。');s.note(f'select(4) = {select(a,4)}（零基排名）。');s.save(14,'真实包含式rank跨组累计')
s=Sheet('连续编号还可存成游程','低值11、12、13、14、15、20');s.table(['起点','长度减1','代表值'],[['11','4','11…15'],['20','0','20']],[240,290,310]);s.note('2字节游程数 + 2×4字节 = 10字节。');s.note('普通数组需12字节。');s.save(15,'run容器起点与长度减一实际编码')
s=Sheet('连续与交替：游程差异巨大','同在一个16位组；基数50000/32768');s.table(['内容','游程数','run净字节'],[['0…49999','1','6'],['0,2,…65534','32768','131074']],[310,230,310]);s.note('位图都只需8192字节。');s.note('写入端通常应避免超过2047段游程。');s.save(16,'连续和交替分布的run反例')
s=Sheet('分布不同，存储成本不同','实际模拟；A/B为数组/位图容器');s.table(['分布','ID数','32位数组','A/B格式'],[[n,f'{v["cardinality"]:,}',f'{4*v["cardinality"]:,}',f'{v["portable_AB_size"]:,}'] for n,v in zip(['全域散布','单组稀疏','单组稠密','两组连续','混合'],diststats.values())],[240,170,210,230]);s.save(17,'五种分布的实际整数集合及无run序列化大小')
s=Sheet('加入游程选择后的大小','A/B/R为数组/位图/游程；含格式头');s.table(['分布','A/B格式','A/B/R格式'],[[n,f'{v["portable_AB_size"]:,}',f'{v["portable_run_choice_size"]:,}'] for n,v in zip(['全域散布','单组稀疏','单组稠密','两组连续','混合'],diststats.values())],[270,280,300]);s.note('这不是Python对象内存或实测文件。');s.save(18,'实际分布加入run选择后估算开销')
s=Sheet('两组稠密数据：访问量对照','6000对6000；相同实际交集3000');s.table(['模型','所计操作','次数'],[['有序32位数组','ID比较',f'{mc:,}'],['位图容器','64位AND',f'{dic["word_operations"]:,}'],['高位归并','键比较',str(dic['key_comparisons'])]],[270,330,250]);s.note('不含基数计数、结果转换、内存分配。');s.note('这是不同操作类型，不是运行时间。');s.save(19,'实际比较计数的模型界限')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False,indent=2))

