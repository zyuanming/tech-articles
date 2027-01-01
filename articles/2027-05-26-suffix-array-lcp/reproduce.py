"""Suffix array prefix doubling, binary prefix search, Kasai and independent tests."""
from pathlib import Path
from itertools import product,combinations
from PIL import Image,ImageDraw,ImageFont
import numpy as np
import math,json,os
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('SUFFIX_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None)
if FONT is None:raise RuntimeError('Chinese font required')
W=960;BG='#f7f5ef';INK='#193243';BLUE='#247ca2';ORANGE='#c95538';GREEN='#168a75';PALE='#e1eded';meta=[]
def suffix_array(s,trace=False):
    n=len(s)
    if n==0:return [],[],[]
    alphabet={v:i for i,v in enumerate(sorted(set(s)))}
    rank=[alphabet[v] for v in s];sa=sorted(range(n),key=rank.__getitem__);k=1;hist=[]
    initial=rank[:]
    while k<n and max(rank)<n-1:
        keys=[(rank[i],rank[i+k] if i+k<n else -1) for i in range(n)]
        sa=sorted(range(n),key=keys.__getitem__)
        new=[0]*n;group=0
        for j in range(1,n):
            if keys[sa[j]]!=keys[sa[j-1]]:group+=1
            new[sa[j]]=group
        if trace:hist.append({'k':k,'keys':keys,'sorted':sa[:],'rank':new[:]})
        rank=new;k*=2
    return sa,initial,hist
def prefix_compare(s,i,p):
    j=0;c=0
    while j<len(p) and i+j<len(s):
        c+=1
        if s[i+j]!=p[j]:return (-1 if s[i+j]<p[j] else 1),c
        j+=1
    return (0 if j==len(p) else -1),c
def findrange(s,sa,p):
    if not p:return None,list(range(len(s)+1)),0,[]
    n=len(sa);total=0;logs=[]
    def bound(upper):
        nonlocal total
        l,r=0,n;log=[]
        while l<r:
            mid=(l+r)//2;v,c=prefix_compare(s,sa[mid],p);total+=c
            old=[l,r]
            if v<0 or (upper and v==0):l=mid+1
            else:r=mid
            log.append({'lo':old[0],'hi':old[1],'mid':mid,'offset':sa[mid],'cmp':v,'after':[l,r],'comparisons':c})
        logs.append(log);return l
    a=bound(False);b=bound(True)
    return [a,b],sa[a:b],total,logs
def reference_search(s,p):
    if not p:return list(range(len(s)+1)),0
    out=[];c=0
    for i in range(len(s)-len(p)+1):
        j=0
        while j<len(p):
            c+=1
            if s[i+j]!=p[j]:break
            j+=1
        if j==len(p):out.append(i)
    return out,c
def naive_lcp(s,sa):
    out=[0]*len(sa);comp=0
    for r in range(1,len(sa)):
        i,j=sa[r],sa[r-1];h=0
        while i+h<len(s) and j+h<len(s):
            comp+=1
            if s[i+h]!=s[j+h]:break
            h+=1
        out[r]=h
    return out,comp
def kasai(s,sa,trace=False):
    n=len(s);inv=[0]*n
    for r,i in enumerate(sa):inv[i]=r
    out=[0]*n;h=0;comp=0;logs=[]
    for i in range(n):
        r=inv[i]
        if r==0:
            if trace:logs.append({'i':i,'rank':r,'predecessor':None,'start':h,'lcp':0,'next_h':0,'comparisons':0})
            h=0;continue
        j=sa[r-1];start=h;count=0
        while i+h<n and j+h<n:
            comp+=1;count+=1
            if s[i+h]!=s[j+h]:break
            h+=1
        out[r]=h
        if trace:logs.append({'i':i,'rank':r,'predecessor':j,'start':start,'lcp':h,'next_h':max(h-1,0),'comparisons':count})
        h=max(0,h-1)
    return out,inv,comp,logs
def brute_longest(s):
    best=0
    for i,j in combinations(range(len(s)),2):
        v=0
        while i+v<len(s) and j+v<len(s) and s[i+v]==s[j+v]:v+=1
        best=max(best,v)
    return best
class Sheet:
    def __init__(self):self.im=Image.new('RGB',(W,5000),BG);self.d=ImageDraw.Draw(self.im);self.y=27;self.boxes=[];self.sizes=[]
    def txt(self,s,x,y,size=40,fill=INK):
        f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),s,font=f,anchor='lt')
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=5000,(s,b)
        assert all(b[2]<=c[0] or c[2]<=b[0] or b[3]<=c[1] or c[3]<=b[1] for c in self.boxes),(s,b)
        self.boxes.append(b);self.sizes.append(size);self.d.text((x,y),s,font=f,fill=fill,anchor='lt')
    def line(self,s,size=40,fill=INK):self.txt(s,35,self.y,size,fill);self.y+=size+27
    def title(self,s):self.line(s,48)
    def table(self,rows,colors=None):
        n=len(rows[0]);cell=890//n
        for j,row in enumerate(rows):
            for k,v in enumerate(row):
                s=str(v);x=35+k*cell;co=colors[j] if colors else PALE;self.d.rectangle((x,self.y,x+cell-3,self.y+65),fill=co)
                f=ImageFont.truetype(FONT,34);assert self.d.textlength(s,font=f)<cell-17,(s,cell)
                if s:self.txt(s,x+9,self.y+12,34)
            self.y+=69
        self.y+=25
    def rowchars(self,s,spans=(),labels=None,align_left=False):
        cell=min(118,880//len(s));l=60 if align_left else (W-cell*len(s))//2
        for j,c in enumerate(s):
            x=l+j*cell;fill='#e1eded'
            if spans and any(a<=j<b for a,b in spans):fill='#a7dccc'
            self.d.rectangle((x,self.y,x+cell-3,self.y+cell-3),fill=fill)
            self.txt(str(c),x+cell//2-12,self.y+cell//2-21,40)
            self.txt(str(j if labels is None else labels[j]),x+cell//2-13,self.y+cell+10,33)
        self.y+=cell+71
    def bars(self,items,mx):
        for name,v,col in items:
            self.line(f'{name}：{v:,}',38);size=round(880*v/mx)
            self.d.rectangle((40,self.y,920,self.y+35),fill='#dce6e8');self.d.rectangle((40,self.y,40+size,self.y+35),fill=col);self.y+=60
    def end(self,n,role):
        im=self.im.crop((0,0,W,self.y+4));p=OUT/f'{n:02d}.png';im.save(p,optimize=True)
        for b in self.boxes:
            assert b[3]<im.height
            a=np.asarray(im.crop(b));assert len(np.unique(a.reshape(-1,3),axis=0))>2,b
        with Image.open(p) as z:assert z.size==im.size
        meta.append(dict(path=f'assets/{n:02d}.png',type='原创数据结构示意与实算结果',role=role,width=im.width,height=im.height,minimum_font_px=min(self.sizes)))
S=b'banana';A,initial,hist=suffix_array(S,True);L,inv,kcmp,kl=kasai(S,A,True)
assert A==[5,3,1,0,4,2] and L==[0,1,3,0,0,2]
r,loc,c,logs=findrange(S,A,b'ana');assert r==[1,3] and loc==[3,1]
R={'toy':{'text':S.decode(),'suffix_array':A,'initial_rank':initial,'doubling':hist,'query':{'p':'ana','range':r,'offsets':loc,'comparisons':c,'trace':logs},'lcp':L,'inverse':inv,'kasai':kl,'kasai_comparisons':kcmp}}
s=Sheet();s.title('同一个 ana，在文本里出现两次');s.line('第一次：从字节偏移 1 开始',40);s.rowchars('banana',[(1,4)]);s.line('第二次：从字节偏移 3 开始',40);s.rowchars('banana',[(3,6)]);s.line('位置 3 的 a 被两次匹配共同使用',38);s.end(1,'实际重叠匹配的位置与字节边界')
s=Sheet();s.title('后缀是从起点一直读到末尾');s.table([['起点 i','后缀（仅展示）','长度'],*[ [i,S[i:].decode(),len(S)-i] for i in range(len(S))]],['#c8dde6']+['#e1eded']*6);s.line('本文只存非空后缀的起点，共 6 个',37);s.end(2,'banana六个非空后缀和长度')
s=Sheet();s.title('按字节字典序排好六个后缀');s.table([['排序位置 r','SA[r]','后缀'],*[ [r,i,S[i:].decode()] for r,i in enumerate(A)]],['#c8dde6']+['#e1eded']*6);s.line('真正存的是 5, 3, 1, 0, 4, 2',40);s.end(3,'实际后缀数组与原始文本位置映射')
s=Sheet();s.title('所有以 ana 开头的后缀相邻');s.table([['排名','后缀','与 ana 比'],*[ [r,S[i:].decode(),'-1' if prefix_compare(S,i,b'ana')[0]<0 else '0' if prefix_compare(S,i,b'ana')[0]==0 else '+1'] for r,i in enumerate(A)]],['#c8dde6','#e1eded','#a7dccc','#a7dccc','#e1eded','#e1eded','#e1eded']);s.line('绿色区间 [1,3)，不包括右端 3',38);s.end(4,'实际查询的前缀三态有序集合')
for n,lg,title,cap in [(5,logs[0],'左边界：遇到 0 仍向左找','结果 lo=1，第一条匹配'),(6,logs[1],'右边界：遇到 0 继续向右找','结果 lo=3，第一条大于模式')]:
    s=Sheet();s.title(title);s.table([['旧区间','mid','比较','新区间'],*[ [f'[{z["lo"]},{z["hi"]})',z['mid'],z['cmp'],f'[{z["after"][0]},{z["after"][1]})'] for z in lg]],['#c8dde6']+['#e1eded']*3);s.line(cap,40);s.end(n,'实际二分'+('下界' if n==5 else '上界')+'逐步缩小区间')
edge=[]
for p in (b'xyz',b'aa',b'a',b'',b'banana'):
    q,loc,_,_=findrange(S,A,p);edge.append({'pattern':p.decode(),'range':q,'positions':loc})
R['query_edges']=edge
s=Sheet();s.title('没有匹配和空模式，分别处理');s.table([['模式','区间','匹配数'],*[ [z['pattern'] or '空模式','单独返回' if z['range'] is None else f'[{z["range"][0]},{z["range"][1]})',len(z['positions'])] for z in edge]],['#c8dde6']+['#e1eded']*5);s.line('空模式返回 0—6 共 7 个边界',38);s.end(7,'无命中及空串约定真实例子')
s=Sheet();s.title('先把一个字节缩成一个秩');s.table([['字母','a','b','n'],['秩',0,1,2]],['#c8dde6','#a7dccc']);
s.table([['起点 i',*[i for i in range(6)]],['秩',*initial]],['#c8dde6',PALE]);s.line('相同首字节共享同一个秩',39);s.end(8,'单字节初始排名和起点数组')
for n,h in enumerate(hist,9):
    k=h['k'];s=Sheet();s.title(f'第 {n-8} 轮：比较 {2*k} 字节前缀');s.table([['起点','左半秩','右半秩','新秩'],*[ [i,*h['keys'][i],h['rank'][i]] for i in range(6)]],['#c8dde6']+['#e1eded']*6);s.line('排序后起点：'+', '.join(map(str,h['sorted'])),39);s.line('不存在的右半段秩为 −1',37);s.end(n,'倍增两段秩构建第'+str(n-8)+'轮实算')
s=Sheet();s.title('相邻后缀的公共前缀有多长');s.table([['排名','后缀','LCP'],*[ [r,S[i:].decode(),L[r]] for r,i in enumerate(A)]],['#c8dde6','#e1eded','#e1eded','#a7dccc','#e1eded','#e1eded','#e1eded']);s.line('最大值 3，对应 ana 的两次出现',38);s.end(11,'实际相邻LCP数组及最大重复片段')
s=Sheet();s.title('最长重复不一定互不重叠');s.line('aaaaa 中第一个长度 4 的重复',39);s.rowchars('aaaaa',[(0,4)]);s.line('第二个长度 4 的重复',39);s.rowchars('aaaaa',[(1,5)]);s.line('若不许重叠，最长只能是长度 2',36);s.end(12,'允许重叠与禁止重叠的最长重复不同')
s=Sheet();s.title('逆排名告诉原文起点的前驱');s.table([['原文 i','rank[i]','前驱起点'],*[ [a['i'],a['rank'],'无' if a['predecessor'] is None else a['predecessor']] for a in kl]],['#c8dde6']+['#e1eded']*6);s.line('用原文顺序扫描，而不是排序顺序',38);s.end(13,'实际逆排名映射与Kasai前驱定位')
s=Sheet();s.title('从 anana/ana 平移一格');s.line('i=1 与 j=3，共前缀 ana',39);s.rowchars('anana',[(0,3)],labels=[1,2,3,4,5],align_left=True);s.rowchars('ana',[(0,3)],labels=[3,4,5],align_left=True);s.line('i+1=2 与 j+1=4，至少共用 na',37);s.rowchars('nana',[(0,2)],labels=[2,3,4,5],align_left=True);s.rowchars('na',[(0,2)],labels=[4,5],align_left=True);s.end(14,'去掉首字节后长度3的共前缀变为至少2')
s=Sheet();s.title('Kasai 逐字节扫描的真实记录');s.table([['起点 i','已知 h','LCP','新增比较'],*[ [z['i'],z['start'],z['lcp'],z['comparisons']] for z in kl]],['#c8dde6']+['#e1eded']*6);s.line('i=2 与 3 的已有前缀，无需重比',38);s.end(15,'实际逐原文起点复用h与新增比较计数')
# large deterministic data, measured operations (not hardware timing)
rng=np.random.default_rng(20270102);data=bytes(rng.integers(97,101,32768,dtype=np.uint8));sa,_,rounds=suffix_array(data,True)
Q=[]
for i in range(24):
    j=int(rng.integers(0,len(data)-7));Q.append(data[j:j+8]);Q.append(data[j:j+7]+b'z')
bcount=0;scount=0;hits=[]
for p in Q:
    ra,found,c,_=findrange(data,sa,p);ref,cc=reference_search(data,p);assert sorted(found)==ref
    bcount+=c;scount+=cc;hits.append(len(found))
R['large']={'seed':20270102,'n':len(data),'sha256':__import__('hashlib').sha256(data).hexdigest(),'patterns':[p.decode() for p in Q],'length':8,'queries':len(Q),'hits':hits,'binary_byte_comparisons':bcount,'scan_byte_comparisons':scount,'doubling_rounds':len(rounds),'index_bytes_32bit':4*len(data),'materialized_suffix_payload':len(data)*(len(data)+1)//2}
s=Sheet();s.title('查询 48 个模式，实际比较多少字节？');s.line('固定 32768 字节文本，模式各 8 字节',36);s.bars([('朴素逐位置扫描',scount,ORANGE),('已构建后缀数组查询',bcount,GREEN)],scount);s.line('条长同尺度，二者均找出相同位置',37);s.line(f'比较次数约相差 {scount/bcount:.1f} 倍',38);s.line('仅计查询比较，不含预处理耗时',37);s.end(16,'同批48模式的真实字节比较计数')
s=Sheet();s.title('概念上的后缀，不是完整副本');s.table([['表示方式','n=32768 时的字节'],['全部后缀文字',f'{R["large"]["materialized_suffix_payload"]:,}'],['32 位起点数组',f'{R["large"]["index_bytes_32bit"]:,}']],['#c8dde6',PALE,'#a7dccc']);s.line('原始文本另存一次：32768 字节',38);s.line('仅净数据体积，不含对象或工作区',37);s.end(17,'平方级后缀副本与线性紧凑数组空间算术')
# Unicode and arbitrary byte boundaries
u='香蕉香蕉';ub=u.encode('utf-8');ua,_,_=suffix_array(ub);u1=findrange(ub,ua,'香蕉'.encode());u2=findrange(ub,ua,b'\x99')
assert sorted(u1[1])==[0,6] and sorted(u2[1])==[2,8]
R['utf8']={'text':u,'hex':ub.hex(),'whole_offsets':sorted(u1[1]),'inside_byte_offsets':sorted(u2[1]),'codepoint_offsets':[0,2]}
s=Sheet();s.title('UTF-8 字节偏移并不等于字数');s.table([['字符','字节偏移','UTF-8'],['香','0—2','E9 A6 99'],['蕉','3—5','E8 95 89'],['香','6—8','E9 A6 99'],['蕉','9—11','E8 95 89']],['#c8dde6']+['#e1eded']*4);s.line('找“香蕉”：字节起点 0、6',39);s.line('原始字节 99 命中 2、8，位于字内',36);s.end(18,'UTF-8字符与字节偏移以及内部匹配的实算')
z=bytes([0,255,0]);za,zi,zh=suffix_array(z,True);assert za==[2,0,1]
R['sentinel']={'text_hex':z.hex(),'suffix_array':za,'initial_rank':zi,'rounds':zh}
s=Sheet();s.title('边界秩 −1 不是一个输入字节');s.table([['起点','后缀十六进制'],*[ [i,z[i:].hex(' ').upper()] for i in za]],['#c8dde6']+['#e1eded']*3);s.line('原文含 00 和 FF，仍能排序',39);s.line('缺失右半段才用 −1，不占原文',37);s.end(19,'任意二进制字节不与人工边界秩冲突')
repeated=b'a'*4096;rsa,_,_=suffix_array(repeated);rl,na=naive_lcp(repeated,rsa);rk,_,ka,_=kasai(repeated,rsa);assert rl==rk and max(rl)==4095
R['repeat_lcp']={'n':4096,'naive_comparisons':na,'kasai_comparisons':ka,'max_lcp':max(rl)}
s=Sheet();s.title('重复文本让普通 LCP 重比很多次');s.line('实际输入：4096 个连续的 a',39);s.bars([('相邻后缀逐个从头比',na,ORANGE),('Kasai 复用已知前缀',ka,GREEN)],na);s.line(f'相差 {na/ka:g} 倍；条长同尺度',37);s.line('最长公共前缀均为4095 字节',37);s.end(20,'重复串的朴素相邻LCP与Kasai真实比较次数')
# Exhaustive binary short texts and all binary patterns length <=4; random arbitrary byte tests.
texts=0;queries=0;random_cases=0
def check(s,ps):
    global queries
    a,_,_=suffix_array(s);ref=sorted(range(len(s)),key=lambda i:s[i:]);assert a==ref
    l,_,_,_=kasai(s,a);nl,_=naive_lcp(s,ref);assert l==nl
    assert max(l,default=0)==brute_longest(s)
    for p in ps:
        _,f,_,_=findrange(s,a,p);r,_=reference_search(s,p);assert sorted(f)==r;queries+=1
ps=[bytes(v) for n in range(5) for v in product(range(2),repeat=n)]
for n in range(9):
    for v in product(range(2),repeat=n):
        check(bytes(v),ps);texts+=1
rng2=np.random.default_rng(2001)
for j in range(200):
    p=bytes(rng2.choice(np.array([0,1,127,128,255],np.uint8),size=int(rng2.integers(0,71))))
    ss=[b'']
    for k in range(11):
        if k%2 and p:
            i=int(rng2.integers(0,len(p)));ss.append(p[i:i+int(rng2.integers(1,9))])
        else:ss.append(bytes(rng2.choice(np.array([0,1,127,128,255],np.uint8),size=int(rng2.integers(1,9)))))
    check(p,ss);random_cases+=1
R['oracle']={'binary_texts':texts,'random_texts':random_cases,'queries':queries}
(HERE/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n');(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(R,ensure_ascii=False,indent=2))

