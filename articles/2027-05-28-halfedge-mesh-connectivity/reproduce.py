"""Half-edge connectivity, explicit border twins, local flipping and independent checks."""
from pathlib import Path
from collections import defaultdict,Counter
from dataclasses import dataclass
import random,math,json,os
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('MESH_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PALE='#dce8eb';W=960;meta=[]
@dataclass
class H:
    o:int; n:int; t:int; f:int
class Mesh:
 def __init__(self,v,faces):
    self.v=v;self.h=[];self.fr=[];self.vr=[-1]*len(v);direct={};counts=Counter()
    for f,vs in enumerate(faces):
      if len(vs)!=3 or len(set(vs))!=3 or any(i<0 or i>=len(v) for i in vs):raise ValueError('invalid face')
      if self.orient(*vs)<=0:raise ValueError('nonpositive orientation')
      base=len(self.h); self.fr.append(base)
      for i,u in enumerate(vs):
        w=vs[(i+1)%3];idx=base+i;counts[tuple(sorted((u,w)))]+=1
        if counts[tuple(sorted((u,w)))]>2 or (u,w) in direct:raise ValueError('nonmanifold edge or winding')
        direct[(u,w)]=idx;self.h.append(H(u,base+(i+1)%3,-1,f));self.vr[u]=idx
    interior=len(self.h)
    for (u,w),i in list(direct.items()):
      j=direct.get((w,u),-1)
      if j==-1:
        j=len(self.h);self.h.append(H(w,-1,i,-1));self.vr[w]=j
      self.h[i].t=j
    b={}
    for i in range(interior,len(self.h)):
      u=self.h[i].o
      if u in b:raise ValueError('multiple boundary fans')
      b[u]=i
    for i in range(interior,len(self.h)):
      self.h[i].n=b[self.h[self.h[i].t].o]
    degrees=Counter(x.o for x in self.h)
    for u,s in enumerate(self.vr):
      if s!=-1 and len(self.ring(u))!=degrees[u]:raise ValueError('disconnected vertex fan')
 def orient(self,a,b,c):
    x,y=self.v[a];X,Y=self.v[b];u,v=self.v[c];return (X-x)*(v-y)-(Y-y)*(u-x)
 def target(self,i):return self.h[self.h[i].t].o
 def cycle(self,s):
    if s==-1:return []
    a=[];seen=set();i=s
    while i not in seen:
      a.append(i);seen.add(i);i=self.h[i].n
      if i<0 or len(a)>len(self.h):raise ValueError('broken ring')
    if i!=s:raise ValueError('not closed')
    return a
 def ring(self,v):
    s=self.vr[v];a=[];seen=set();i=s
    if s==-1:return a
    while i not in seen:
      if self.h[i].o!=v:raise ValueError('wrong origin')
      a.append(i);seen.add(i);i=self.h[self.h[i].t].n
      if len(a)>len(self.h):raise ValueError('not closed')
    if i!=s:raise ValueError('invalid ring')
    return a
 def face_vertices(self,f):return tuple(self.h[i].o for i in self.cycle(self.fr[f]))
 def boundaries(self):
    remain={i for i,x in enumerate(self.h) if x.f==-1};out=[]
    while remain:
      a=self.cycle(min(remain));assert set(a)<=remain;remain-=set(a);out.append(a)
    return out
 def adjacent(self,f):
    return {self.h[self.h[i].t].f for i in self.cycle(self.fr[f]) if self.h[self.h[i].t].f!=-1}
 def neighbor(self,v):return {self.target(i) for i in self.ring(v)}
 def flip(self,i):
    h=self.h;j=h[i].t
    if h[i].f<0 or h[j].f<0:raise ValueError('border edge')
    a=h[i].n;b=h[a].n;c=h[j].n;d=h[c].n
    if h[b].n!=i or h[d].n!=j:raise ValueError('not two triangles')
    u,v,w,z=h[i].o,h[j].o,h[b].o,h[d].o
    if len({u,v,w,z})!=4 or z in self.neighbor(w):raise ValueError('duplicate edge')
    if self.orient(w,z,v)<=0 or self.orient(z,w,u)<=0:raise ValueError('not convex')
    f,g=h[i].f,h[j].f
    if self.vr[u]==i:self.vr[u]=c
    if self.vr[v]==j:self.vr[v]=a
    # i becomes w->z; j becomes z->w; outside twins stay unchanged
    h[i].o=w;h[j].o=z
    for face,cycle in [(f,[i,d,a]),(g,[j,b,c])]:
      self.fr[face]=cycle[0]
      for x,y in zip(cycle,cycle[1:]+cycle[:1]):h[x].n=y;h[x].f=face
    return [i,j,a,b,c,d]
def ref(faces):
    e=defaultdict(set);n=defaultdict(set);fan=defaultdict(set)
    for f,vs in enumerate(faces):
      for a,b in zip(vs,vs[1:]+vs[:1]):
        e[tuple(sorted((a,b)))].add(f);n[a].add(b);n[b].add(a);fan[a].add(f)
    adj=defaultdict(set)
    for fs in e.values():
      for f in fs:adj[f]|=fs-{f}
    return e,n,fan,adj
def verify(m,faces=None):
    fs=[m.face_vertices(i) for i in range(len(m.fr))]
    if faces is not None:
      assert [set(f) for f in fs]==[set(f) for f in faces]
    E,N,F,A=ref(fs)
    assert all(m.orient(*f)>0 for f in fs)
    assert len(m.h)==2*len(E)
    for i,h in enumerate(m.h):
      assert m.h[h.t].t==i and m.target(i)==m.h[h.n].o
      assert m.h[h.n].f==h.f
      assert tuple(sorted((h.o,m.target(i)))) in E
    for f in range(len(m.fr)):
      assert len(m.cycle(m.fr[f]))==3 and m.adjacent(f)==A[f]
    for v in range(len(m.v)):
      r=m.ring(v);assert m.neighbor(v)==N[v] and len(r)==len(N[v]);assert {m.h[i].f for i in r if m.h[i].f!=-1}==F[v]
    b={tuple(sorted((m.h[i].o,m.target(i)))) for a in m.boundaries() for i in a}
    assert b=={e for e,fs in E.items() if len(fs)==1}
    return len(E),len(b)
def grid(n,hole=False):
    V=[(x,y) for y in range(n+1) for x in range(n+1)];fs=[]
    for y in range(n):
      for x in range(n):
        if hole and x==n//2 and y==n//2:continue
        a=y*(n+1)+x;b=a+1;c=a+n+2;d=a+n+1
        fs.extend([(a,b,c),(a,c,d)])
    return V,fs
V=[(0,0),(1,0),(1,1),(0,1)];F=[(0,1,2),(0,2,3)];m=Mesh(V,F);verify(m,F);orig=[vars(h).copy() for h in m.h];vr=m.vr[:];fr=m.fr[:]
ringA=m.ring(0);borders=m.boundaries();m.flip(2);verify(m);flipped=[vars(h).copy() for h in m.h];ff=[m.face_vertices(f) for f in range(2)];vflip=m.vr[:];m.flip(2);verify(m)
assert {frozenset(m.face_vertices(f)) for f in range(2)}=={frozenset(f) for f in F}
# actual local flip validation on randomly selected diagonals in small triangulations
rng=random.Random(20270102);checks=0
for _ in range(100):
    n=rng.randint(2,5);v,f=grid(n);q=Mesh(v,f);verify(q,f);pairs=[i for i,h in enumerate(q.h) if i<h.t and h.f>=0 and q.h[h.t].f>=0];rng.shuffle(pairs)
    for i in pairs:
      before={frozenset(q.face_vertices(j)) for j in range(len(q.fr))}
      try:q.flip(i)
      except ValueError:continue
      verify(q);q.flip(i);verify(q);assert before=={frozenset(q.face_vertices(j)) for j in range(len(q.fr))};checks+=1;break
assert checks==100
bigv,bigf=grid(64);big=Mesh(bigv,bigf);E,B=verify(big,bigf)
sample=random.Random(22).sample(range(len(bigv)),100)
scan=0;visits=0
for v in sample:
    neighbors=set()
    for f in bigf:
      scan+=1
      if v in f:neighbors.update(f);neighbors.discard(v)
    ring=big.ring(v);visits+=len(ring);assert neighbors==big.neighbor(v)
hv,hf=grid(4,True);hm=Mesh(hv,hf);verify(hm,hf)
errors={}
bad=[('winding',V,[(0,1,2),(0,3,2)]),('three_faces',[(0,0),(1,0),(0,1),(0,-1),(1,1)],[(0,1,2),(1,0,3),(0,1,4)]),('bowtie',[(0,0),(1,0),(0,1),(-1,0),(0,-1)],[(0,1,2),(0,3,4)])]
for name,v,f in bad:
    try:Mesh(v,f)
    except ValueError as ex:errors[name]=str(ex)
    else:raise AssertionError(name)
r={'toy':{'vertices':V,'faces':F,'original':orig,'vertex_representative':vr,'face_representative':fr,'A_ring':ringA,'boundary':borders,'flipped':flipped,'flipped_faces':ff,'flipped_vertex_rep':vflip},'grid':{'n':64,'V':len(bigv),'F':len(bigf),'E':E,'H':len(big.h),'boundary_edges':B,'query_vertices':sample,'scan_face_records':scan,'visited_halfedges':visits},'hole':{'boundaries':hm.boundaries(),'lengths':sorted(map(len,hm.boundaries()))},'tests':{'flip_roundtrip':checks,'rejected':errors}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,2400),BG);self.d=ImageDraw.Draw(self.im);self.box=[];self.sizes=[];self.text(title,44,26,46);self.y=100
    if sub:self.text(sub,44,self.y,34,GRAY);self.y+=72
 def text(self,s,x,y,size=36,c=INK):
    f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),str(s),font=f,anchor='lt')
    assert b[0]>=0 and b[2]<=W and b[1]>=0 and b[3]<2400,(s,b)
    assert all(b[2]<=a[0] or a[2]<=b[0] or b[3]<=a[1] or a[3]<=b[1] for a in self.box),(s,b)
    self.box.append(b);self.sizes.append(size);self.d.text((x,y),str(s),font=f,fill=c,anchor='lt')
 def line(self,pts,c=INK,width=4):self.d.line(pts,fill=c,width=width,joint='curve')
 def arrow(self,a,b,c=BLUE,width=6):
    self.line([a,b],c,width);dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy);ux=dx/l;uy=dy/l
    self.d.polygon([b,(b[0]-ux*20-uy*10,b[1]-uy*20+ux*10),(b[0]-ux*20+uy*10,b[1]-uy*20-ux*10)],fill=c)
 def table(self,heads,rows,widths):
    xs=[40]
    for w in widths:xs.append(xs[-1]+w)
    y=self.y
    for i,a in enumerate(heads):self.text(a,xs[i]+10,y,34,BLUE)
    y+=58
    for j,row in enumerate(rows):
      if j%2==0:self.d.rectangle((40,y-8,920,y+46),fill='#e8efee')
      for i,a in enumerate(row):self.text(a,xs[i]+10,y,34)
      y+=61
    self.y=y+12
 def note(self,s,c=INK):self.text(s,44,self.y,34,c);self.y+=55
 def square(self,fl=False,mode='none',highlight=()):
    t=self.y+100; bot=t+430
    pos=[(260,bot),(690,bot),(690,t),(260,t)]
    face=[(0,1,2),(0,2,3)] if not fl else ff
    for f,vs in enumerate(face):self.d.polygon([pos[v] for v in vs],fill=['#e2edf2','#f2e7dd'][f])
    for a,b in [(0,1),(1,2),(2,3),(3,0)]+([(1,3)] if fl else [(0,2)]):self.line([pos[a],pos[b]],INK,4)
    if mode=='face':
      for f,vs in enumerate(face):
       x=sum(pos[v][0] for v in vs)//3;y=sum(pos[v][1] for v in vs)//3;self.text('F'+str(f),x-24,y-20,40,BLUE if f==0 else ORANGE)
    data=flipped if fl else orig
    if mode in ('half','sel','all'):
      ids=list(range(6)) if mode=='half' else list(highlight) if mode=='sel' else list(range(10))
      for i in ids:
       h=data[i];a,b=pos[h['o']],pos[data[h['t']]['o']];dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy);ux=dx/l;uy=dy/l
       # inward offset for CCW interior, outward for boundary, y reversed
       offs=26;ox=uy*offs;oy=-ux*offs;aa=(a[0]+dx*.24+ox,a[1]+dy*.24+oy);bb=(a[0]+dx*.72+ox,a[1]+dy*.72+oy)
       color=GREEN if h['f']<0 else BLUE if h['f']==0 else ORANGE
       self.arrow(aa,bb,color)
       mid=(a[0]+dx*.48+ox+uy*29,a[1]+dy*.48+oy-ux*29)
       self.text('h'+str(i),int(mid[0])-21,int(mid[1])-15,34,color)
    for i,(x,y) in enumerate(pos):
      self.d.ellipse((x-8,y-8,x+8,y+8),fill=INK)
      self.text('ABCD'[i],x-10,y+17 if i<2 else y-48,38)
    self.y=bot+72
 def mesh(self,n,hole=False,focus=False):
    v,fs=grid(n,hole);left=250;top=self.y;step=min(120,420/n)
    P=lambda i:(left+v[i][0]*step,top+(n-v[i][1])*step)
    for f,vs in enumerate(fs):
      self.d.polygon([P(i) for i in vs],fill='#e3edf0' if f%2==0 else '#f0e6d8')
      self.line([P(i) for i in vs+vs[:1]],GRAY,2)
    if hole:
      for q in [(0,0,n,n),(n//2,n//2,n//2+1,n//2+1)]:
       a,b,c,d=q;self.d.rectangle((left+a*step,top+(n-d)*step,left+c*step,top+(n-b)*step),outline=GREEN,width=7)
    if focus:
      center=(n//2)*(n+1)+n//2;e,N,F,A=ref(fs);x,y=P(center)
      for j in N[center]:self.line([(x,y),P(j)],ORANGE,8)
      self.d.ellipse((x-10,y-10,x+10,y+10),fill=BLUE)
    self.y=top+n*step+30
 def save(self,n,role):
    hh=int(self.y+32);assert max(b[3] for b in self.box)<hh
    for b in self.box:
      p=self.im.crop(b);assert max(hi-lo for lo,hi in p.getextrema())>15,(role,b)
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'原创拓扑几何图及实算记录','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
def name(i):return 'ABCD'[i]
def row(i,d):
 h=d[i];return [f'h{i}',name(h['o'])+'→'+name(d[h['t']]['o']),f'h{h["n"]}',f'h{h["t"]}','边界' if h['f']<0 else f'F{h["f"]}']
s=Sheet('模型表面由许多三角形拼成','只看一个内部顶点周围');s.mesh(4,focus=True);s.note('橙线是这一顶点直接相连的边。');s.save(1,'真实规则模型中待查询的一环')
s=Sheet('最小例：两片三角形','以左下为 A，逆时针编号');s.square(mode='face');s.note('F0=(A,B,C)，F1=(A,C,D)');s.save(2,'贯穿四点两面几何')
s=Sheet('只存三角形的顶点编号','同一条 AC 在两行方向相反');s.table(['面','第1点','第2点','第3点'],[['F0','A','B','C'],['F1','A','C','D']],[150,220,220,240]);s.note('这两行没有直接指向彼此的编号。');s.save(3,'面顶点列表及共享边的发现问题')
s=Sheet('一个面里的三条有向半边','F0 蓝色，F1 橙色');s.square(mode='half');s.save(4,'真实六条内部半边的方向编号')
s=Sheet('同一条对角线配成一对','h2 与 h3 方向相反，互为 twin');s.square(mode='sel',highlight=(2,3));s.note('h2=C→A，h3=A→C。');s.save(5,'共享对角线的twin对应')
s=Sheet('一个面怎样走回起点','F0：h0→h1→h2→h0');s.square(mode='sel',highlight=(0,1,2));s.note('next 只在同一个面内移动。');s.save(6,'面环next连接')
s=Sheet('六条面内半边记录','origin/target、next、twin、face');s.table(['编号','方向','next','twin','面'],[row(i,orig) for i in range(6)],[120,215,175,175,175]);s.save(7,'实际六条半边字段表')
s=Sheet('四条外侧边界半边','绿色无实际面；仍有 next 与 twin');s.square(mode='sel',highlight=(6,7,8,9));s.note('h6→h9→h8→h7→h6');s.save(8,'显式边界环方向')
s=Sheet('边界也能按 next 绕一圈','外侧面字段取 −1');s.table(['编号','方向','next','twin'],[row(i,orig)[:4] for i in range(6,10)],[160,250,220,220]);s.save(9,'实际边界记录可手查')
s=Sheet('顶点 A 的一环','从 h0 走 twin 再走 next');s.square(mode='sel',highlight=(0,3,9));s.note('h0→h9→h3→h0');s.note('三个相邻顶点：B、D、C。');s.save(10,'同一起点的三条出边环')
s=Sheet('导航为何不离开原顶点','每次先翻转，再到后继');s.table(['起始','twin 后','next 后'],[[f'h{i} '+row(i,orig)[1],f'h{orig[i]["t"]} '+row(orig[i]["t"],orig)[1],f'h{orig[orig[i]["t"]]["n"]} '+row(orig[orig[i]["t"]]["n"],orig)[1]] for i in [0,9,3]],[280,285,285]);s.note('第三列的起点始终是 A。');s.save(11,'逐次twin-next实际追踪')
s=Sheet('翻边前先记下六个编号','h 为对角线，j 为其 twin');s.table(['别名','记录','几何方向'],[[a,f'h{i}',row(i,orig)[1]] for a,i in [('h',2),('j',3),('a',0),('b',1),('c',4),('d',5)]],[200,290,350]);s.note('a=next(h)，b=next(a)');s.note('c=next(j)，d=next(c)');s.save(12,'保存六个局部别名，避免改写指针后丢失编号')
s=Sheet('翻边后：对角线改为 BD','仍是六条半边，保留全部编号');s.square(fl=True,mode='half');s.note('h2=B→D，h3=D→B。');s.save(13,'真实翻边后的几何与编号')
s=Sheet('改前与改后的面环','无需重建整个网格');s.table(['面','原面环','新面环'],[['F0','h2,h0,h1','h2,h5,h0'],['F1','h3,h4,h5','h3,h1,h4']],[130,355,355]);s.note('旧外侧边界和成对编号不变。');s.save(14,'局部next环重接')
s=Sheet('翻边实际记录','对比图7：只有局部关系改变');s.table(['编号','方向','next','twin','面'],[row(i,flipped) for i in range(6)],[120,215,175,175,175]);s.save(15,'翻边后完整字段表与前表比较')
s=Sheet('不只有一个边界环','4×4格网，移除中间偏上的一个格');s.mesh(4,hole=True);s.note('外圈16条边，孔边4条边。');s.note('实际边界环长度：'+str(r['hole']['lengths']));s.save(16,'带孔网格真实边界环')
s=Sheet('三种不能直接装入的拓扑','模型的方向和流形检查拒绝它们');s.table(['情况','冲突'],[['同向共享边','两面使用同一方向'],['三面共边','一条边没有唯一对偶'],['蝴蝶结顶点','一环分成两个扇区']],[310,540]);s.note('不能随意择一对 twin 来掩盖错误。');s.save(17,'非流形及绕序错误的区别')
s=Sheet('拒绝蝴蝶结顶点','两个三角形只共享一个顶点');a=(480,s.y+225);p=[(700,s.y+25),(700,s.y+425),(260,s.y+425),(260,s.y+25)]
for q in [(p[0],p[1]),(p[2],p[3])]:
 s.d.polygon([a,*q],fill='#e3edf0');s.line([a,*q,a],INK,4)
s.d.ellipse((a[0]-13,a[1]-13,a[0]+13,a[1]+13),fill=ORANGE);s.y+=460;s.note('绕一次只能走遍一个扇区。');s.save(18,'非流形顶点的一环断裂几何')
s=Sheet('64×64格网的100次查询','比较访问记录数，不是实际耗时');s.table(['数值','结果'],[['顶点',str(len(bigv))],['三角形',str(len(bigf))],['无向边',str(E)],['显式半边',str(len(big.h))],['扫描面记录',f'{scan:,}'],['走访半边',f'{visits:,}']],[450,400]);s.note('一环只需访问该顶点实际出边。');s.save(19,'同一真实规则网格的操作计数')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False,indent=2))

