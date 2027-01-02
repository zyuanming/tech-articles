"""Ideal active-low keyboard matrix connectivity, not a hardware test."""
from pathlib import Path
from collections import Counter,defaultdict
import json,os,platform,math
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets'; OUT.mkdir(exist_ok=True)
FONT=next(p for p in [os.getenv('KEYBOARD_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if p and Path(p).is_file())
INDEX=int(os.getenv('KEYBOARD_FONT_INDEX','2'))
CMAP=TTFont(FONT,fontNumber=INDEX).getBestCmap()
def rows_from_bits(bits,n,m):return [(bits>>(r*m))&((1<<m)-1) for r in range(n)]
def bits_from_rows(rows,m):return sum(x<<(r*m) for r,x in enumerate(rows))
def scan_closure(bits,n,m):
    """Undirected fixed-point reachability: given one low row, find all connected columns."""
    row_edges=rows_from_bits(bits,n,m);out=[]
    for selected in range(n):
        rs=1<<selected;cs=0
        while True:
            c2=cs
            for r in range(n):
                if rs>>r&1:c2|=row_edges[r]
            r2=rs
            for r in range(n):
                if row_edges[r]&c2:r2|=1<<r
            if (r2,c2)==(rs,cs):break
            rs,cs=r2,c2
        out.append(cs)
    return bits_from_rows(out,m)
def scan_union_find(bits,n,m):
    """Independent undirected electrical-net oracle using union-find."""
    parent=list(range(n+m))
    def find(x):
        while x!=parent[x]:x=parent[x]
        return x
    for r in range(n):
        for c in range(m):
            if bits>>(r*m+c)&1:parent[find(r)]=find(n+c)
    return sum((1<<(r*m+c)) for r in range(n) for c in range(m) if find(r)==find(n+c))
def scan_diode(bits,n,m):
    """Directed conventional-current reachability: C -> R at every closed branch."""
    adj=[[] for _ in range(n+m)]
    for c in range(m):
        for r in range(n):
            if bits>>(r*m+c)&1:adj[n+c].append(r)
    out=0
    for c in range(m):
        reached={n+c};todo=[n+c]
        while todo:
            u=todo.pop()
            for v in adj[u]:
                if v not in reached:reached.add(v);todo.append(v)
        for r in range(n):
            if r in reached:out|=1<<(r*m+c)
    return out
def scan_floyd(bits,n,m,directed=False):
    """Independent tiny adjacency bit-matrix transitive-closure oracle."""
    reach=[1<<i for i in range(n+m)]
    for r in range(n):
        for c in range(m):
            if bits>>(r*m+c)&1:
                reach[n+c]|=1<<r
                if not directed:reach[r]|=1<<(n+c)
    for k in range(n+m):
        for i in range(n+m):
            if reach[i]>>k&1:reach[i]|=reach[k]
    return sum(1<<(r*m+c) for r in range(n) for c in range(m) if reach[n+c]>>r&1)
def block_rectangles(raw,n,m):
    """Toy conservative policy: suppress all corners of any observed all-pressed rectangle."""
    row_edges=rows_from_bits(raw,n,m);block=[0]*n
    for r in range(n):
        for s in range(r+1,n):
            both=row_edges[r]&row_edges[s]
            if both.bit_count()>=2:
                block[r]|=both;block[s]|=both
    return raw & ~bits_from_rows(block,m)
def grid(bits,n,m):return [[int(bool(bits>>(r*m+c)&1)) for c in range(m)] for r in range(n)]
def mask(n,m,edges):return sum(1<<(r*m+c) for r,c in edges)
def example(n,m,edges):
    b=mask(n,m,edges);o=scan_closure(b,n,m);p=scan_diode(b,n,m);q=block_rectangles(o,n,m)
    assert o==scan_union_find(b,n,m)==scan_floyd(b,n,m) and p==b==scan_floyd(b,n,m,True)
    return dict(rows=n,cols=m,truth=b,raw=o,diode=p,blocked=q,truth_grid=grid(b,n,m),raw_grid=grid(o,n,m),diode_grid=grid(p,n,m),blocked_grid=grid(q,n,m),phantom_count=(o&~b).bit_count())
main=example(2,2,[(0,0),(0,1),(1,0)])
assert main['truth']==7 and main['raw']==15 and main['diode']==7 and main['blocked']==0
collisions=[b for b in range(16) if scan_closure(b,2,2)==15]
assert collisions==[7,11,13,14,15]
chain=example(3,3,[(0,0),(1,0),(1,1),(2,1),(2,2)])
assert chain['raw']==511 and chain['phantom_count']==4
separate=example(3,3,[(0,0),(0,1),(2,2)])
assert separate['raw']==separate['truth']
def enumerate_all(n,m,full_floyd=False):
    groups=Counter();by_count=[dict(pressed=i,patterns=0,ghost_patterns=0,phantoms=0) for i in range(n*m+1)]
    stats=dict(rows=n,cols=m,patterns=1<<(n*m),patterns_with_ghost=0,total_phantom_keys=0,max_phantom_keys=0,raw_false_negative_keys=0,diode_false_positive_keys=0,diode_false_negative_keys=0,blocking_false_positive_keys=0,blocking_false_negative_keys=0,blocking_patterns_with_false_negative=0,full_floyd=full_floyd)
    for b in range(1<<(n*m)):
        raw=scan_closure(b,n,m);di=scan_diode(b,n,m)
        assert raw==scan_union_find(b,n,m)
        if full_floyd:assert raw==scan_floyd(b,n,m) and di==scan_floyd(b,n,m,True)
        assert (raw&b)==b and di==b
        bl=block_rectangles(raw,n,m)
        assert not(bl&~b)
        phantom=(raw&~b).bit_count();missing=(b&~bl).bit_count()
        groups[raw]+=1;k=b.bit_count();z=by_count[k];z['patterns']+=1
        z['ghost_patterns']+=bool(phantom);z['phantoms']+=phantom
        stats['patterns_with_ghost']+=bool(phantom);stats['total_phantom_keys']+=phantom
        stats['max_phantom_keys']=max(stats['max_phantom_keys'],phantom)
        stats['raw_false_negative_keys']+=(b&~raw).bit_count()
        stats['diode_false_positive_keys']+=(di&~b).bit_count();stats['diode_false_negative_keys']+=(b&~di).bit_count()
        stats['blocking_false_positive_keys']+=(bl&~b).bit_count();stats['blocking_false_negative_keys']+=missing
        stats['blocking_patterns_with_false_negative']+=bool(missing)
    stats['distinct_raw_outputs']=len(groups);stats['ambiguous_output_patterns']=sum(n>1 for n in groups.values())
    stats['physical_patterns_in_ambiguous_groups']=sum(n for n in groups.values() if n>1)
    stats['largest_group']=max(groups.values());stats['all_low_group']=groups[(1<<(n*m))-1]
    stats['by_count']=by_count
    return stats
small=enumerate_all(3,3,True)
large=enumerate_all(4,4,False)
# Explicit synthetic sampled-debounce state: commit change only on 3 consecutive contrary readings.
raw=[0,1,0,1,1,0,1,1,1,1,1]
stable=0;count=0;debounced=[]
for v in raw:
    if v==stable:count=0
    else:
        count+=1
        if count==3:stable=v;count=0
    debounced.append(stable)
assert debounced==[0,0,0,0,0,0,0,0,1,1,1]
res=dict(scope='ideal direct-current connectivity, closed switches perfect, active selected row low sink, other rows high impedance, weak pullups on all column sense nodes; ideal one-way diodes with negligible forward drop; static key states within scan',python=platform.python_version(),main=main,collision_2x2=collisions,chain=chain,separate=separate,small=small,large=large,debounce=dict(sample_ms=1,threshold=3,raw=raw,debounced=debounced))
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:res[k] for k in ['small','large','main','chain','debounce']},ensure_ascii=False,indent=2))
W=960
BG='#f8fafc'; INK='#172b42'; GRAY='#405771'; BLUE='#104a95'; ORANGE='#b54a08'; GREEN='#08684e'; PALE='#e7edf5'; GRID='#afbfce'
def rgb(c):
    return tuple(int(c[i:i+2],16) for i in (1,3,5)) if isinstance(c,str) else c
def lum(c):
    v=[x/255 for x in rgb(c)];return sum(w*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x,w in zip(v,[.2126,.7152,.0722]))
def contrast(a,b):
    l=sorted([lum(a),lum(b)]);return (l[1]+.05)/(l[0]+.05)
meta=[]
class Sheet:
    def __init__(self,title,sub=None):
        self.im=Image.new('RGB',(W,4000),BG);self.d=ImageDraw.Draw(self.im);self.boxes=[];self.y=34
        self.txt(40,self.y,title,43,INK);self.y+=68
        if sub:self.note(sub,GRAY)
    def txt(self,x,y,t,size=36,color=INK,anchor=None,back=BG,frame=None):
        t=str(t);assert size>=34 and all(ord(c) in CMAP or c.isspace() for c in t),(t,[c for c in t if ord(c) not in CMAP])
        font=ImageFont.truetype(FONT,size,index=INDEX)
        b=self.d.textbbox((x,y),t,font=font,anchor=anchor)
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=4000,(t,b)
        if frame:assert frame[0]+5<=b[0] and b[2]<=frame[2]-5 and frame[1]+5<=b[1] and b[3]<=frame[3]-5,(t,b,frame)
        for q in self.boxes:assert min(b[2],q[2])<=max(b[0],q[0]) or min(b[3],q[3])<=max(b[1],q[1]),(t,b,q)
        assert contrast(color,back)>=4.5,(color,back)
        before=self.im.crop(b).tobytes()
        self.d.text((x,y),t,fill=color,font=font,anchor=anchor)
        assert self.im.crop(b).tobytes()!=before,t
        self.boxes.append(b)
    def note(self,t,color=INK):
        self.txt(40,self.y,t,36,color);self.y+=58
    def line(self,xy,fill=GRID,width=4):
        self.d.line(xy,fill=fill,width=width)
    def box(self,b,fill=PALE,outline=GRID):
        self.d.rounded_rectangle(b,radius=15,fill=fill,outline=outline,width=3)
    def table(self,heads,rows,widths):
        for i,row in enumerate([heads]+rows):
            x=40; back=PALE if i%2 else BG
            if i%2:self.d.rectangle((40,self.y-3,920,self.y+52),fill=back)
            for t,w in zip(row,widths):
                self.txt(x+10,self.y,t,35,BLUE if i==0 else INK,back=back,frame=(x,self.y-5,x+w,self.y+55));x+=w
            self.y+=65
    def block(self,t,sub=None):
        h=115 if sub else 76;b=(70,self.y,890,self.y+h);self.box(b)
        self.txt(480,self.y+12,t,38,BLUE,'mt',PALE,b)
        if sub:self.txt(480,self.y+62,sub,35,INK,'mt',PALE,b)
        self.y+=h
    def down(self):
        self.line([(480,self.y+5),(480,self.y+44)],GRAY,7)
        self.d.polygon([(468,self.y+36),(492,self.y+36),(480,self.y+51)],fill=GRAY)
        self.y+=58
    def save(self,n,role):
        h=self.y+20;assert h<=4000 and max(b[3] for b in self.boxes)<h
        p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,h));im.save(HERE/p)
        meta.append({'path':p,'type':'原创键盘电路机制示意与理想模型实算','role':role,'width':im.width,'height':h,'minimum_font_px':34})
TRUE='#d9f0e6';FALSE='#f8e1bf';EMPTY=PALE
def keys(f,g,label,truth=None,side=118,coords=True):
    n=len(g);m=len(g[0]);f.note(label)
    left=130 if coords else 150;top=f.y+(48 if coords else 5)
    if coords:
        for c in range(m):f.txt(left+c*side+side/2,f.y+3,f'C{c}',35,GRAY,'mt')
        for r in range(n):f.txt(left-20,top+r*side+side/2,f'R{r}',35,GRAY,'rm')
    for r,row in enumerate(g):
        for c,v in enumerate(row):
            x=left+c*side;y=top+r*side;b=(x+4,y+4,x+side-4,y+side-4)
            fill=FALSE if v and truth is not None and not truth[r][c] else TRUE if v else EMPTY
            f.box(b,fill=fill);textlit='1' if v else '0'
            f.txt(x+side/2,y+20,textlit,40,'#873709' if fill==FALSE else GREEN if v else GRAY,'mt',fill,b)
    f.y=top+n*side+20
def arrow(f,a,b,col=BLUE,width=6,head=18):
    f.line([a,b],col,width);dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy);ux=dx/l;uy=dy/l
    f.d.polygon([b,(b[0]-head*ux+head*.55*uy,b[1]-head*uy-head*.55*ux),(b[0]-head*ux-head*.55*uy,b[1]-head*uy+head*.55*ux)],fill=col)
def node(f,x,y,name,fill=PALE):
    box=(x-85,y-42,x+85,y+42);f.box(box,fill=fill)
    f.txt(x,y-18,name,38,BLUE if fill==PALE else GREEN,'mt',fill,box)
def matrix_nodes(f,mode='plain'):
    # Nodes in perimeter order C1,R0,C0,R1; edges B,A,C around three sides.
    xL,xR=210,750; yT=f.y+80; yB=yT+260
    nodes={'R0':(xL,yT),'C0':(xR,yT),'C1':(xL,yB),'R1':(xR,yB)}
    for key,(x,y) in nodes.items():node(f,x,y,key,TRUE if (mode in ('r1','diode') and key=='R1') or (mode=='r0' and key=='R0') else PALE)
    # draw wires between box boundaries, labels outside their strokes.
    a=(xL+86,yT);b=(xR-86,yT)
    c=(xR,yT+43);d=(xR,yB-43)
    e=(xL,yB-43);g=(xL,yT+43)
    if mode=='r0':
        arrow(f,b,a,GREEN);arrow(f,e,g,GREEN);f.line([c,d],GRID,5)
    elif mode=='r1':
        arrow(f,e,g,ORANGE);arrow(f,a,b,ORANGE);arrow(f,c,d,ORANGE)
    elif mode=='diode':
        arrow(f,b,a,BLUE);arrow(f,e,g,BLUE);arrow(f,c,d,GREEN)
    else:
        f.line([a,b],BLUE,6);f.line([c,d],BLUE,6);f.line([e,g],BLUE,6)
    f.txt(480,yT-64,'A 闭合',36,INK,'mt')
    f.txt(xL+42,(yT+yB)/2-40,'B 闭合',36,INK)
    f.txt(xR-42,(yT+yB)/2-40,'C 闭合',36,INK,'rt')
    # Dashed missing D underneath, not wired.
    for x in range(xL+90,xR-90,23):f.line([(x,yB),(min(x+12,xR-90),yB)],GRID,3)
    f.txt(480,yB+18,'D 断开',36,GRAY,'mt')
    f.y=yB+85
def single_circuit(f,closed):
    f.note('按下：开关闭合' if closed else '未按：开关断开')
    y=f.y+15
    f.txt(230,y,'VDD',35,INK,'mt');f.line([(230,y+46),(230,y+65)],GRAY,5)
    b=(178,y+65,282,y+143);f.box(b);f.txt(230,y+84,'R',38,BLUE,'mt',PALE,b)
    f.line([(230,y+143),(230,y+182),(395,y+182)],BLUE,6)
    f.d.ellipse((222,y+174,238,y+190),fill=BLUE)
    f.txt(45,y+198,'列输入 C0',35,BLUE)
    f.line([(395,y+182),(445,y+182)],GRAY,5);f.d.ellipse((438,y+175,452,y+189),fill=GRAY)
    f.d.ellipse((568,y+175,582,y+189),fill=GRAY)
    f.line([(445,y+182),(575,y+182 if closed else y+120)],GREEN if closed else GRAY,6)
    f.line([(575,y+182),(825,y+182)],GRAY,5)
    f.txt(825,y+198,'行 R0 = 低',35,INK,'rt')
    if closed:arrow(f,(320,y+182),(390,y+182),GREEN)
    f.y=y+266;f.note('读到低电平 L；有从上拉到低行的通路。' if closed else '读到高电平 H；上拉维持高电平。')
f=Sheet('只按三键，读数却像按下四键','2×2原创建模：A、B、C实际闭合，D未按。')
keys(f,main['truth_grid'],'真实开关状态（1=按下）')
keys(f,main['raw_grid'],'无二极管扫描结果（1=读低）',main['truth_grid'])
f.note('橙色：新增的假按键 D，并非真实闭合。')
f.save(1,'真实三键与四低位扫描结果的模型对比')
f=Sheet('同样9个开关，两种接线需要的引脚不同','只计算矩阵信号GPIO，不计电源等其他功能。')
f.table(['规模','每键独立输入','矩阵行+列'],[['3×3',9,'3+3 = 6'],['8×13',104,'8+13 = 21']],[225,335,320])
f.note('矩阵复用行与列，再逐行判断哪个交点闭合。')
f.note('104只是容量示例，不是某款键盘的真实布线。')
f.save(2,'独立按键与矩阵GPIO数量的具体比较')
f=Sheet('一个开关：为什么按下会从高变低？','R 是上拉电阻；选择行用低电平作电流汇。')
single_circuit(f,False);single_circuit(f,True)
f.save(3,'单键上拉输入与低行驱动的两种电路状态')
f=Sheet('每一轮只把一条行线主动拉低','假定仅 C 键（R1,C0）闭合。')
f.table(['轮次','R0驱动','R1驱动','C0,C1'],[['扫描R0','低','高阻','H,H'],['扫描R1','高阻','低','L,H']],[250,220,220,190])
f.note('高阻：输出不主动拉高或拉低。')
f.note('C0、C1始终作为带上拉的输入。')
f.save(4,'按行选择低电平和其他行高阻的真实单键模型读数')
f=Sheet('闭合开关才把两条线接通','以A、B、C按下的三边图表示电气连接。')
matrix_nodes(f,'plain')
f.note('节点是整条行线或列线；相交不等于连接。')
f.save(5,'将三闭合开关表示为行列二分连接图')
f=Sheet('扫描R0时，两列都有直接通路','R0为低；R1高阻（不主动输出高）。')
matrix_nodes(f,'r0')
f.note('绿色电流方向：C0、C1各经闭合键到R0。')
f.note('这一行真实与读数都是 1、1。')
f.save(6,'扫描第0行的两条直接拉低路径')
f=Sheet('扫描R1时，C1仍能走到低行','只看橙色通路；R0是高阻，可以作为中间节点。')
matrix_nodes(f,'r1')
f.note('C1 → B → R0 → A → C0 → C → R1。')
f.note('D本身断开，却不妨碍这条旁路。')
f.save(7,'三闭合开关形成第四假键的完整电流通路')
f=Sheet('五种真实状态得到同一读数','2×2任何三个角闭合，或四个全部闭合。')
for b in collisions:
    label='全按' if b==15 else '缺'+ 'ABCD'[[i for i in range(4) if not b>>i&1][0]]
    f.note(label)
    bits=grid(b,2,2);x0=240;y=f.y-3
    for i,v in enumerate(sum(bits,[])):
        x=x0+i*112;box=(x,y,x+100,y+57);fill=TRUE if v else PALE;f.box(box,fill);f.txt(x+50,y+8,'ABCD'[i]+':'+str(v),34,INK,'mt',fill,box)
    f.y=y+80
f.note('这五行输入，扫描结果均为 A、B、C、D = 1。')
f.save(8,'2×2扫描映射的五个物理状态冲突')
f=Sheet('不止四键：整个连通分量可能被填满','3×3长链实际五个开关闭合。')
keys(f,chain['truth_grid'],'真实状态',side=100)
keys(f,chain['raw_grid'],'无二极管扫描',chain['truth_grid'],side=100)
f.note('所有3条行、3条列都连通；虚增4键。')
f.save(9,'跨三行三列的五边连通链闭包')
f=Sheet('不同连通分量不会凭空相接','3×3示例：R0连接C0、C1，R2连接C2。')
keys(f,separate['truth_grid'],'真实状态',side=100)
keys(f,separate['raw_grid'],'无二极管扫描',separate['truth_grid'],side=100)
f.note('两个分量各无缺失行列交点，结果无虚增。')
f.save(10,'不相连两组按键的无ghost反例')
f=Sheet('每个开关串联一个正确方向的二极管','本接法：列接阳极方向，行接近阴极方向。')
y=f.y+24
f.txt(65,y,'列 C',36,INK);f.txt(895,y,'行 R',36,INK,'rt')
f.line([(95,y+115),(260,y+115)],GRAY,6)
f.d.ellipse((252,y+107,268,y+123),fill=GRAY)
f.line([(260,y+115),(355,y+115)],GREEN,7);f.d.ellipse((347,y+107,363,y+123),fill=GRAY)
f.line([(355,y+115),(460,y+115)],GRAY,5)
f.d.polygon([(460,y+68),(460,y+162),(556,y+115)],fill=BLUE)
f.line([(556,y+63),(556,y+167)],BLUE,10);f.line([(556,y+115),(865,y+115)],GRAY,6)
f.txt(300,y+175,'闭合开关',35,INK,'mt')
f.txt(390,y+230,'阳极 A',35,BLUE,'mt')
f.txt(670,y+230,'阴极 K（横杠）',35,BLUE,'mt')
arrow(f,(100,y+310),(850,y+310),GREEN)
f.txt(480,y+333,'允许的常规电流方向：C 到 R',36,GREEN,'mt')
f.y=y+410;f.note('真实电流还受正向压降、上拉和输入阈值影响。')
f.save(11,'本扫描电路每个串联二极管的导通方向与阴极')
f=Sheet('二极管切断那条需要反向经过A的旁路','扫描R1：只有列到行单向路径可到低行。')
matrix_nodes(f,'diode')
f.note('蓝箭头为允许方向，不表示有实际电流。')
f.note('A只允许 C0→R0，不允许 R0→C0。')
f.note('C0经 C 直达低R1；C1无路径到R1。')
f.save(12,'逐键有向边阻断鬼键旁路并保留真实按键')
f=Sheet('加理想二极管后，两轮读数都正确','同一稳定的A、B、C真实按下组合。')
f.table(['轮次','真实','无二极管','有二极管'],[['R0','1,1','1,1','1,1'],['R1','1,0','1,1','1,0']],[220,220,220,220])
f.note('1=读低映射为按下状态；0=读高。')
f.note('D读数恢复为0；模型没有虚报或漏报。')
f.save(13,'同一2×2矩阵的两次完整扫描真值与修复')
f=Sheet('把3×3的所有512种按法都算一遍','按真实闭合键数量分组；均为静态理想组合。')
f.table(['按下键数','组合数','有虚报的组合'],[[z['pressed'],z['patterns'],z['ghost_patterns']] for z in small['by_count']],[280,280,320])
f.note(f'无二极管：{small["patterns_with_ghost"]}组有虚报。')
f.note('不是日常使用中发生鬼键的概率。')
f.save(14,'三乘三512种真实组合按按键数归类的实际结果')
f=Sheet('4×4完整穷举，共65536种实际状态','固定点扫描、独立并查集、有向图扫描验证。')
f.table(['统计','无二极管','理想二极管'],[['有虚报组合',large['patterns_with_ghost'],0],['累计虚报键',large['total_phantom_keys'],0],['累计漏报键',large['raw_false_negative_keys'],0],['原始输出种类',large['distinct_raw_outputs'],large['patterns']]],[380,250,250])
f.note(f'无二极管最多单组合虚增{large["max_phantom_keys"]}键。')
f.note(f'全低读数本身可来自{large["all_low_group"]}个真实组合。')
f.save(15,'四乘四全65536种扫描模型的实际错误计数')
f=Sheet('发现歧义就阻止报告，也会漏掉真键','玩具策略：把全低矩形四角都压掉。')
keys(f,main['raw_grid'],'无二极管原始读数',main['truth_grid'],side=105)
keys(f,main['blocked_grid'],'该阻挡策略最终保留',main['truth_grid'],side=105)
f.note(f'3×3穷举：{small["blocking_patterns_with_false_negative"]}组至少漏掉一真键。')
f.note('此极端策略零虚报，不是QMK默认策略。')
f.save(16,'抑制歧义的玩具阻挡策略及真实漏报代价')
f=Sheet('扫描读对了，还要看HID报告怎么装','USB HID Boot键盘典型8字节输入报告布局。')
f.block('字节0：8个修饰键位')
f.y+=10;f.block('字节1：保留字段')
f.y+=10;f.block('字节2至7：六个普通按键Usage槽')
f.y+=16;f.note('Report Protocol可定义其他报告结构。')
f.note('六槽不是整个USB协议一律最多六个键。')
f.save(17,'Boot键盘报告字段与一般Report Protocol区别')
f=Sheet('抖动处理的是时间，不是鬼键通路','人工每1 ms采样；连续3次相反值才更新。')
for lab,values in [('原始',raw),('消抖后',debounced)]:
    f.note(lab);y=f.y;w=80
    for i,v in enumerate(values):
        x=40+i*w;b=(x+3,y,x+w-3,y+66);fill=TRUE if v else PALE;f.box(b,fill);f.txt(x+w/2,y+10,v,36,GREEN if v else GRAY,'mt',fill,b)
    f.y=y+82
f.note('编号0到10；第8 ms第一次稳定报告为1。')
f.note('若鬼键读数一直为1，等3次仍会接受。')
f.save(18,'真实合成抖动时间序列及三次一致消抖结果')
f=Sheet('从物理开关到电脑输入，至少有这些层','各层可能有独立限制，不能全归因于USB。')
f.block('键帽与开关','真实机械闭合、弹跳')
f.down();f.block('电气矩阵扫描','逐行读列；电路可串通或由二极管隔离')
f.down();f.block('固件确认状态并映射按键','消抖、按键策略、Usage映射')
f.down();f.block('HID报告与主机','描述符、报告协议和应用输入处理')
f.save(19,'电气、固件、报告及主机的分层职责')
f=Sheet('未选择的行是高阻，不是强推高','假设A、C闭合：R0和R1都能经C0接通。')
f.note('安全教学假设：R0高阻，R1主动低',GREEN)
f.block('R0（高阻） ─ C0 ─ R1（低）','高阻行可以经网络被拉低')
f.y+=28
f.note('错误假设：R0强推高，R1强推低',ORANGE)
f.block('R0（高） ─ C0 ─ R1（低）','闭合开关连接相反驱动，可能发生争用')
f.note('不要将后者当成可直接试验的接法。')
f.save(20,'高阻未选行与对立推挽驱动的电气差别')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
for m in meta:
    with Image.open(HERE/m['path']) as im:assert im.size==(m['width'],m['height'])
