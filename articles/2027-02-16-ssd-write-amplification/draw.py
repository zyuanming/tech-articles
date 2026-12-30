from pathlib import Path
import json,random,collections
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).parent;meta=[];bg='#f4f3ed';ink='#263e51';blue='#337d95';orange='#d27a48';green='#348b72';light='#d3dfe0';gray='#b8bfc4'
def begin(title,h=680):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),bg);d=ImageDraw.Draw(im);tx(450,35,title,43,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);bb=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert bb[0]>=0 and bb[1]>=0 and bb[2]<=900 and bb[3]<=H,(t,bb);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def box(x,y,w,h,c):d.rectangle((x,y,x+w,y+h),fill=c)
def ln(a,b,c=ink,w=5):d.line([a,b],fill=c,width=w)
def save(n,role):
 p=f'assets/{n:02}.png';im.save(r/p);meta.append(dict(path=p,width=900,height=H,min_font_px=34,role=role))
def photo(path,role):
 i=Image.open(r/path);i.load();meta.append(dict(path=path,width=i.width,height=i.height,role=role))
# Toy FTL stores (logical id, version) in page records, stale pages retain previous bytes.
class FTL:
 P=4
 def __init__(self,blocks,logical):
  self.B=blocks;self.L=logical;self.pages=[[None]*self.P for _ in range(blocks)];self.map={};self.ver=[0]*logical
  self.host=self.copy=0;self.erase=[0]*blocks;self.hist=collections.Counter();self.series=[]
  for l in range(logical):self.program((l,0))
  self.check()
 def program(self,item,exclude=-1):
  for b in range(self.B):
   if b==exclude:continue
   for p,v in enumerate(self.pages[b]):
    if v is None:
     assert all(x is not None for x in self.pages[b][:p])
     self.pages[b][p]=item;self.map[item[0]]=(b,p);return (b,p)
  raise RuntimeError('no free page')
 def live(self,b,p):
  item=self.pages[b][p]
  return item is not None and self.map[item[0]]==(b,p)
 def free(self):return sum(p is None for B in self.pages for p in B)
 def check(self):
  assert len(self.map)==self.L
  for l,(b,p) in self.map.items():assert self.pages[b][p]==(l,self.ver[l])
  assert sum(self.live(b,p) for b in range(self.B) for p in range(self.P))==self.L
 def update(self,l,auto=True):
  self.ver[l]+=1;self.program((l,self.ver[l]));self.host+=1;self.check()
  if auto:
   # reclaim blocks containing stale pages, most stale first, then lower block ID; threshold P free pages.
   if self.free()<=self.P:
    opts=[]
    for b,row in enumerate(self.pages):
     live=sum(self.live(b,p) for p in range(self.P));unused=row.count(None);stale=self.P-live-unused
     if stale>0 and self.free()-unused>=live:opts.append((-stale,b))
    if opts:
     _,b=min(opts)
     self.migrate(b);self.erase_block(b)
  self.series.append([self.host,self.copy,self.free()]);self.check()
 def migrate(self,b):
  valid=[self.pages[b][p] for p in range(self.P) if self.live(b,p)]
  self.hist[len(valid)]+=1
  for x in valid:self.program(x,exclude=b);self.copy+=1
  self.check()
 def erase_block(self,b):
  assert not any(self.live(b,p) for p in range(self.P))
  self.pages[b]=[None]*self.P;self.erase[b]+=1;self.check()
 def snapshot(self):
  return [[None if it is None else {'id':it[0],'version':it[1],'live':self.live(b,p)} for p,it in enumerate(row)] for b,row in enumerate(self.pages)]
f=FTL(3,8);snap=[f.snapshot()];f.update(0,False);snap.append(f.snapshot());f.update(1,False);snap.append(f.snapshot());f.migrate(0);snap.append(f.snapshot());f.erase_block(0);snap.append(f.snapshot())
assert (f.host,f.copy,sum(f.erase))==(2,2,1)
rng=random.Random(20261231)
work={'uniform':[rng.randrange(16) for _ in range(2000)],'hot':[rng.randrange(4) for _ in range(2000)]}
results={}
for n in (5,6,8):
 for label,commands in work.items():
  a=FTL(n,16)
  for l in commands:a.update(l)
  results[f'{label}_{n}']={'host':a.host,'copy':a.copy,'physical_programs':a.host+a.copy,'waf':(a.host+a.copy)/a.host,'erase_by_block':a.erase,'victim_live_hist':a.hist,'series':a.series,'last_mapping':a.map,'final_versions':a.ver,'final_pages':a.snapshot()}
photo('originals/photos/ssd.jpg','真实固态硬盘外壳与接口')
photo('originals/photos/nand.jpg','真实拆解Samsung SSD，照片侧有NAND和接口器件')
begin('闪存页面和擦除块不是一个单位')
for b in range(3):
 x=60+b*280;tx(x+110,130,f'块 {b}',36);box(x,180,220,350,gray)
 for p in range(4):box(x+12,193+p*82,196,70,light);tx(x+110,227+p*82,f'页 {p}',34)
tx(450,615,'读/编程按页，擦除是整块操作（示意）',34);save(3,'三块每四页的教学物理布局')
begin('单层单元的简化状态约束')
for i,(a,b,l,c) in enumerate([('1','0','可编程写成0',green),('0','1','通常需先擦除',orange)]):
 y=180+i*210;box(75,y-40,130,100,blue);tx(140,y+10,a,48,'#fff');ln((240,y+10),(550,y+10),c,8);d.polygon([(550,y+10),(525,y-9),(525,y+29)],fill=c);box(595,y-40,130,100,blue);tx(660,y+10,b,48,'#fff');tx(400,y-55,l,36,c)
tx(450,635,'简化SLC逻辑比特，不代表多层单元状态全貌',34);save(4,'教学SLC 1→0编程与0→1擦除约束')
photo('originals/photos/controller.jpg','真实Intel固态硬盘控制器可见')
def grid(title,s,foot):
 begin(title)
 for b,row in enumerate(s):
  x=75+b*275;tx(x+105,135,f'物理块{b}',34)
  for p,it in enumerate(row):
   y=190+p*86
   if it is None:c=light;l='空'
   elif it['live']:c=green;l=f"{chr(65+it['id'])}{it['version']}"
   else:c=gray;l=f"{chr(65+it['id'])}{it['version']}旧址"
   box(x,y,215,75,c);tx(x+107,y+37,l,37,'#fff' if c==green else ink)
 tx(450,575,'绿有效｜灰失效位置｜浅色未编程页',34)
 tx(450,635,foot,34)
grid('8个逻辑页先放在两个块中',snap[0],'A0…H0是第一版数据；块2为空');save(6,'初始真实FTL模拟3×4布局')
grid('改写A，数据写到另一个空页',snap[1],'A1替代A0；逻辑A指向块2页0');save(7,'一次原本逻辑改写后的真实模型')
grid('再改写B，块0留下两份有效数据',snap[2],'块2剩两个空页；块0中C0、D0有效');save(8,'第二次逻辑改写后旧版与有效页')
grid('回收前，要搬走仍然有效的两页',snap[3],'C0、D0已复制到块2，地址映射随之更新');save(9,'迁移有效页后实际映射状态')
grid('旧块没有有效页，才能整块擦除',snap[4],'块0的四个页都恢复可编程空态');save(10,'真实模型擦除后四空页、所有逻辑映射有效')
begin('主机只写2页，闪存却编程4页')
for i,(label,n,c) in enumerate([('主机写入',2,blue),('搬迁编程',2,orange),('闪存总写入',4,green)]):
 y=180+i*150;tx(150,y,label,34)
 for j in range(n):box(300+j*105,y-35,85,70,c)
 tx(810,y,n,42)
tx(450,650,'本次写放大＝(2+2)÷2＝2',38);save(11,'真实2主机写2搬迁的单次回收模型WAF')
begin('给相同16个逻辑页更多物理页')
for i,n in enumerate((5,6,8)):
 y=150+i*155;tx(117,y,f'{n}块',34)
 for j in range(n):
  x=250+j*75;box(x,y-30,65,60,green if j<4 else light);tx(x+32,y,j,34,'#fff' if j<4 else ink)
 tx(450,y+60,f'物理{n*4}页；逻辑16页',34)
tx(450,630,'绿：初始占用的4块；浅：初始额外空间',34);save(12,'实际批量实验三种物理空间配置')
begin('2000次逻辑改写，写放大差别很大')
m=max(v['waf'] for v in results.values())
for i,n in enumerate((5,6,8)):
 for j,(lab,c) in enumerate([('uniform',blue),('hot',orange)]):
  y=140+i*170+j*64;val=results[f'{lab}_{n}']['waf'];tx(110,y,f'{n}块',34);box(205,y-20,480*val/m,40,c);tx(795,y,f'{val:.3f}',34)
tx(450,645,'蓝：均匀改写16页；橙：只改写前4页',34);save(13,'真实六组模型2000次写入放大比')
begin('额外搬迁与回收块中有效页有关')
a=results['uniform_5']['victim_live_hist'];b=results['uniform_8']['victim_live_hist'];mx=max(max(a.values()),max(b.values()))
for j in range(4):
 x=130+j*180
 for i,(data,c) in enumerate([(a,blue),(b,orange)]):
  val=data.get(j,0)
  if val:box(x+i*65,475-275*val/mx,59,275*val/mx,c)
  tx(x+i*65+30,445-275*val/mx,val,34)
 tx(x+62,525,j,34)
tx(450,125,'横轴：每次被回收块的有效页数',34);tx(450,610,'纵向表示次数｜蓝5块、橙8块（均匀改写）',34);save(14,'真实GC受选块有效页数量分布')
begin('同样写500页，实际编程累计不同')
for t in (0,100,200,300,400,500):
 x=115+680*t/500;tx(x,590,t,34)
for v in (0,250,500,750,1000,1250,1500,1750,2000):
 if v in (0,500,1000,1500,2000):
  y=540-380*v/2000;ln((115,y),(795,y),light,2);tx(54,y,v,34)
for key,c in [('uniform_5',blue),('uniform_8',orange)]:
 a=results[key]['series'][:500];d.line([(115+680*x/500,540-380*(x+y)/2000) for x,y,z in a],fill=c,width=7)
ln((115,540),(795,540-380*500/2000),green,5)
tx(450,115,'累计闪存页编程次数',34);tx(450,650,'主机累积写页｜蓝5块；橙8块；绿无额外写',34);save(15,'真实逐次累计物理编程曲线与无放大基线')
(r/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(r/'calculation.json').write_text(json.dumps({'simple':{'snapshots':snap,'host':f.host,'copy':f.copy,'erase':f.erase,'mapping':f.map},'random_seed':20261231,'commands':work,'cases':results},indent=2))
print({k:(v['host'],v['copy'],v['waf'],v['victim_live_hist'],sum(v['erase_by_block'])) for k,v in results.items()})
