from pathlib import Path
from dataclasses import dataclass
import random, json, os, platform
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
OUT=HERE/'assets'; OUT.mkdir(exist_ok=True)
FONT=os.environ.get('PIECE_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BG='#f9f8f3'; INK='#26384a'; BLUE='#c5e2ee'; ORANGE='#f7d8aa'; GRAY='#e1e2e2'; GREEN='#cee8d3'
meta=[]

@dataclass(frozen=True)
class Piece:
    src: str
    start: int
    length: int

class Table:
    def __init__(self,s):
        self.original=s
        self.add=[]
        self.pieces=[Piece('O',0,len(s))] if s else []
        self.n=len(s)
        self.visits=0
        self.normalize_visits=0
    def split(self,pos):
        assert 0<=pos<=self.n
        if pos==self.n:return len(self.pieces)
        acc=0
        for i,p in enumerate(self.pieces):
            self.visits+=1
            if pos==acc:return i
            if pos<acc+p.length:
                d=pos-acc
                self.pieces[i:i+1]=[Piece(p.src,p.start,d),Piece(p.src,p.start+d,p.length-d)]
                return i+1
            acc+=p.length
        raise AssertionError(pos)
    def normalize(self):
        out=[]
        for p in self.pieces:
            self.normalize_visits+=1
            if out and out[-1].src==p.src and out[-1].start+out[-1].length==p.start:
                q=out.pop()
                out.append(Piece(p.src,q.start,q.length+p.length))
            else:out.append(p)
        self.pieces=out
    def insert(self,pos,s):
        assert 0<=pos<=self.n
        if not s:return
        j=self.split(pos)
        start=len(self.add)
        self.add.extend(s)
        self.pieces.insert(j,Piece('A',start,len(s)))
        self.n+=len(s)
        self.normalize()
    def delete(self,lo,hi):
        assert 0<=lo<=hi<=self.n
        if lo==hi:return
        i=self.split(lo)
        j=self.split(hi)
        del self.pieces[i:j]
        self.n-=hi-lo
        self.normalize()
    def materialize(self):
        return ''.join(''.join(self.add[p.start:p.start+p.length]) if p.src=='A' else self.original[p.start:p.start+p.length] for p in self.pieces)
    def check(self):
        assert sum(p.length for p in self.pieces)==self.n
        for i,p in enumerate(self.pieces):
            assert 0<=p.start<p.start+p.length<=len(self.original if p.src=='O' else self.add)
            if i:
                q=self.pieces[i-1]
                assert not(q.src==p.src and q.start+q.length==p.start)
    def state(self):
        return dict(text=self.materialize(),original=self.original,added=''.join(self.add),pieces=[[p.src,p.start,p.length] for p in self.pieces])

def example():
    t=Table('ABCDEFGH'); ss=[t.state()]
    t.insert(3,'xy');ss.append(t.state())
    t.insert(5,'z');ss.append(t.state())
    t.delete(2,7);ss.append(t.state())
    t.insert(2,'Q');ss.append(t.state())
    t.delete(2,3);ss.append(t.state())
    assert [s['text'] for s in ss]==['ABCDEFGH','ABCxyDEFGH','ABCxyzDEFGH','ABEFGH','ABQEFGH','ABEFGH']
    return ss

def random_edits(n,steps=1000):
    rng=random.Random(9100+n)
    ref=('AB中🙂'*(n//4+1))[:n]
    t=Table(ref)
    tail_moves=0; inserts=deletes=added=deleted=0; peak=1
    for k in range(steps):
        if rng.random()<.60 or not ref:
            p=rng.randrange(len(ref)+1); s=''.join(rng.choice('ab中🙂') for _ in range(rng.randint(1,5)))
            tail_moves+=len(ref)-p
            ref=ref[:p]+s+ref[p:]
            t.insert(p,s);inserts+=1;added+=len(s)
        else:
            p=rng.randrange(len(ref)); q=min(len(ref),p+rng.randint(1,5))
            tail_moves+=len(ref)-q
            ref=ref[:p]+ref[q:]
            t.delete(p,q);deletes+=1;deleted+=q-p
        t.check();assert ref==t.materialize()
        peak=max(peak,len(t.pieces))
    return dict(initial=n,operations=steps,insert_ops=inserts,delete_ops=deletes,added=added,deleted=deleted,final=len(ref),tail_moves=tail_moves,split_visits=t.visits,normalize_visits=t.normalize_visits,final_pieces=len(t.pieces),peak_pieces=peak)

def fragmentation(scattered):
    t=Table('a'*2000);rng=random.Random(22)
    for i in range(600):
        t.insert(rng.randrange(t.n+1) if scattered else 1000+i,'x')
    t.check();assert len(t.materialize())==2600 and t.materialize().count('x')==600
    return dict(pieces=len(t.pieces),added=len(t.add),length=t.n)
ss=example()
rows=[random_edits(n) for n in (100,10000,100000)]
fr={k:fragmentation(k=='scattered') for k in ('sequential','scattered')}
empty=Table('ABCDEFGH')
empty.delete(0,8)
assert empty.n==0 and empty.pieces==[] and empty.materialize()==''
empty.insert(0,'xy')
empty.delete(0,2)
empty.insert(0,'R')
empty.check()
assert empty.materialize()=='R' and empty.pieces==[Piece('A',2,1)] and ''.join(empty.add)=='xyR'
results=dict(python=platform.python_version(),example=ss,random_edits=rows,fragmentation=fr,empty_reinsert=empty.state())
(HERE/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')

# Each original teaching figure draws a distinct concrete operation or outcome.
def font(size): return ImageFont.truetype(FONT,size)
def begin(title,h=460):
    im=Image.new('RGB',(960,h),BG);d=ImageDraw.Draw(im)
    d.text((40,25),title,font=font(38),fill=INK)
    return im,d
def txt(d,x,y,s,size=34,color=INK):
    assert d.textbbox((x,y),s,font=font(size))[2]<=955,(x,s)
    d.text((x,y),s,font=font(size),fill=color)
def box(d,x,y,w,h,s,color=BLUE,size=36):
    d.rounded_rectangle((x,y,x+w,y+h),radius=10,fill=color,outline='#8295a1',width=2)
    f=font(size); b=d.textbbox((0,0),s,font=f)
    assert b[2]-b[0]<=w-8,(s,w)
    d.text((x+(w-b[2]+b[0])/2,y+(h-b[3]+b[1])/2-b[1]),s,font=f,fill=INK)
def arrow(d,x1,y1,x2,y2,color='#546a78'):
    import math
    d.line((x1,y1,x2,y2),fill=color,width=4)
    a=math.atan2(y2-y1,x2-x1)
    d.polygon([(x2,y2),(x2-16*math.cos(a-.45),y2-16*math.sin(a-.45)),(x2-16*math.cos(a+.45),y2-16*math.sin(a+.45))],fill=color)
def chars(d,s,y,x=40,colors=None,w=72):
    for i,c in enumerate(s):
        box(d,x+i*w,y,w-5,68,c,colors[i] if colors else BLUE,38)
def pieces(d,ps,y,x=40,w=210):
    for i,(src,start,n) in enumerate(ps):
        box(d,x+i*w,y,w-10,76,f'{src}({start},{n})',BLUE if src=='O' else ORANGE,34)
def finish(im,n,role):
    p=OUT/f'{n:02}.png';im.save(p,optimize=True)
    meta.append(dict(path=f'assets/{n:02}.png',role=role,type='原创教学示意或实际数值实验',width=im.width,height=im.height,minimum_font_px=34))

im,d=begin('连续数组：在 D 前插入 xy',440)
chars(d,'ABCDEFGH',108); chars(d,'ABCxyDEFGH',270,colors=[BLUE]*3+[ORANGE]*2+[BLUE]*5)
for i in range(3,8): arrow(d,40+i*72+34,180,40+(i+2)*72+34,264)
txt(d,40,366,'后缀 5 格都要挪位置')
finish(im,1,'连续数组中后缀实际位置变化')
im,d=begin('两块存储：原始区与追加区',350)
txt(d,40,90,'O 原始区（不改动）');chars(d,ss[0]['original'],140)
txt(d,40,230,'A 追加区（此时为空）')
d.rounded_rectangle((40,278,210,326),radius=9,outline='#8295a1',width=2)
finish(im,2,'初始存储缓冲区的不同约定')
im,d=begin('一个引用如何表示原始八格',380)
chars(d,'ABCDEFGH',110)
for i in range(8):txt(d,68+i*72,185,str(i))
pieces(d,ss[0]['pieces'],260)
txt(d,285,277,'从 O 的 0 开始，长 8 格')
finish(im,3,'引用三元组与物理偏移量对应')
im,d=begin('插入 xy：不搬 D 到 H',445)
txt(d,40,95,'原始引用：');pieces(d,ss[0]['pieces'],145)
arrow(d,145,224,145,265)
txt(d,40,270,'切分并插入追加区引用：')
pieces(d,ss[1]['pieces'],322)
finish(im,4,'插入时单引用切分为三段')
im,d=begin('连续输入 z：追加区相邻才能合并',430)
pieces(d,ss[1]['pieces'],105)
txt(d,40,200,'A 中 xy 后紧接新写入的 z')
chars(d,'xyz',250,colors=[ORANGE]*3)
arrow(d,270,282,445,282);box(d,460,244,250,76,'A(0,3)',ORANGE)
txt(d,40,355,'逻辑文本：ABCxyzDEFGH')
finish(im,5,'连续输入时物理相邻的引用合并')
im,d=begin('删除 [2,7)：跨过三个片段',460)
chars(d,ss[2]['text'],105,colors=[BLUE]*2+[GRAY]*5+[BLUE]*4)
for i in range(11):txt(d,60+i*72,182,str(i))
txt(d,40,245,'删除 CxyzD 后，只保留两段：')
pieces(d,ss[3]['pieces'],300)
txt(d,40,397,'逻辑文本：ABEFGH')
finish(im,6,'跨多个引用删除的半开区间')
im,d=begin('删除的是引用，不是旧存储',430)
txt(d,40,90,'O 原始区'); chars(d,'ABCDEFGH',140,colors=[BLUE]*2+[GRAY]*2+[BLUE]*4)
txt(d,40,232,'A 追加区');chars(d,'xyz',280,colors=[GRAY]*3)
txt(d,40,375,'灰色：当前不再引用，但字符仍在')
finish(im,7,'逻辑删除与物理保留的区别')
im,d=begin('删除 Q 后也不能跨空洞合并',395)
pieces(d,ss[4]['pieces'],105)
arrow(d,350,185,350,230)
pieces(d,ss[5]['pieces'],245)
txt(d,40,340,'O 的偏移 2、3 已被删除，不能重新接上')
finish(im,8,'相同来源也须物理连续方可合并')
im,d=begin('查逻辑位置 7：先跳过前两段',420)
pieces(d,ss[2]['pieces'],105)
txt(d,40,200,'长度分别为 3、3、5')
txt(d,40,255,'7 - 3 - 3 = 1')
txt(d,40,305,'O(3,5) 内偏移 1 → O[4] = E')
finish(im,9,'线性查找时按长度扣减定位')
im,d=begin('用子树长度定位（教学树）',560)
box(d,320,100,320,90,'A(0,3) | 左长3',ORANGE)
box(d,60,287,320,90,'O(0,3) | 左长0')
box(d,580,287,320,90,'O(3,5) | 左长0')
arrow(d,400,195,210,280);arrow(d,560,195,740,280)
txt(d,40,420,'位置 7 ≥ 左长3 + 本段3')
txt(d,40,477,'去右边，携带剩余位置 1')
finish(im,10,'按子树长度在有序二叉树中查找')
im,d=begin('树更新：只沿祖先维护计数',560)
box(d,320,100,320,95,'A(0,4) | 总长12',ORANGE)
box(d,60,290,320,90,'O(0,3) | 总长3')
box(d,580,290,320,90,'O(3,5) | 总长5')
arrow(d,220,283,405,201);arrow(d,740,283,565,201)
txt(d,40,420,'根片段从 3 增至 4；左、右段不改')
txt(d,40,478,'更深树则沿修改节点的祖先更新')
finish(im,11,'局部长度变化时维护子树长度')
im,d=begin('换行计数与字符计数是两回事',410)
box(d,40,105,410,88,'abc\\nxy',BLUE)
box(d,480,105,410,88,'z\\npqr',ORANGE)
txt(d,40,212,'6 个码点，1 个 LF')
txt(d,480,212,'5 个码点，1 个 LF')
txt(d,40,290,'第 2 个 LF 必在右片段')
txt(d,40,343,'右片段第 1 个 LF 在逻辑偏移 7')
finish(im,12,'用换行计数跨过片段查行')
im,d=begin('A、中、笑脸：不是三字节',470)
for i,(c,b,u) in enumerate(zip('A中🙂',[1,3,4],[1,1,2])):
    y=110+i*99
    box(d,40,y,170,76,['A','中','U+1F642'][i],BLUE,34)
    txt(d,212,y+5,f'码点 1   UTF-8 {b} 字节');txt(d,212,y+42,f'UTF-16 {u} 个代码单元')
txt(d,40,415,'合计：3 码点、8 字节、4 个 UTF-16 单元')
finish(im,13,'码点、UTF-8字节及UTF-16代码单元对照')
im,d=begin('随机编辑：与独立字符串逐步核对',465)
txt(d,40,95,'初始码点数       插入次数   删除次数')
for i,r in enumerate(rows):
    y=162+83*i
    d.rounded_rectangle((40,y,920,y+66),9,fill=BLUE if i%2==0 else GREEN)
    txt(d,60,y+10,f"{r['initial']:>6}                 {r['insert_ops']:>4}              {r['delete_ops']:>4}")
txt(d,40,410,'每组 1000 次，每次全文相等')
finish(im,14,'独立字符串对照实验的实际操作构成')
im,d=begin('计数对照：每组 1000 次修改',560)
txt(d,40,95,'初始码点数    连续模型尾部移动格数')
for i,r in enumerate(rows):
    y=155+i*110
    txt(d,40,y,f"{r['initial']:>6}：{r['tail_moves']:,}")
    txt(d,40,y+47,f"查找访问 {r['split_visits']:,}；合并扫描 {r['normalize_visits']:,}")
txt(d,40,510,'不同工作单位，不能当作时间倍率')
finish(im,15,'实际操作计数与片段表自身开销')
im,d=begin('同样写入 600 个 x，碎片数很不同',390)
for i,(k,label) in enumerate([('sequential','连续输入'),('scattered','随机位置')]):
    y=120+i*105
    n=fr[k]['pieces'];txt(d,40,y,f'{label}：{n} 段')
    d.rectangle((40,y+50,40+int(850*n/max(v['pieces'] for v in fr.values())),y+80),fill=ORANGE)
txt(d,40,337,'原始 2000 格；最终均 2600 格')
finish(im,16,'连续与散乱插入造成片段数量差别')
im,d=begin('重建缓冲区：历史无引用才可回收',560)
txt(d,40,92,'重建前（示例最终状态）')
txt(d,40,150,'O');chars(d,'ABCDEFGH',135,x=125,w=72,colors=[BLUE]*2+[GRAY]*2+[BLUE]*4)
txt(d,40,235,'A');chars(d,'xyzQ',220,x=125,w=72,colors=[GRAY]*4)
arrow(d,350,290,350,358)
txt(d,40,370,'重建后：新原始区')
chars(d,'ABEFGH',440)
finish(im,17,'保留当前内容重新打包与释放旧存储')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(results,ensure_ascii=False))
