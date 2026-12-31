from pathlib import Path
from collections import OrderedDict
import random,json
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
root=Path(__file__).resolve().parent;assets=root/'assets';assets.mkdir(exist_ok=True)
PAGE=4096;C=8;R=16;K=512;BYTES=8
# Synthetic offsets only. No real machine memory access, address discovery, timing or system config.
def orders(rows,cols=K,block=8,base=0):
 a=lambda r,c:base+(r*cols+c)*BYTES
 return dict(row=[a(r,c) for r in range(rows) for c in range(cols)],col=[a(r,c) for c in range(cols) for r in range(rows)],tile=[a(r,c) for start in range(0,rows,block) for c in range(cols) for r in range(start,min(start+block,rows))])
def model(addresses,page_size=PAGE,capacity=C,record=False):
 cache=OrderedDict();miss=0;hits=[];states=[]
 for addr in addresses:
  p=addr//page_size;hit=p in cache
  if hit:cache.move_to_end(p)
  else:
   miss+=1
   if len(cache)==capacity:cache.popitem(last=False)
   cache[p]=None
  hits.append(hit)
  if record:states.append(list(cache))
 return dict(misses=miss,hits=len(addresses)-miss,flags=hits,states=states,pages=[a//page_size for a in addresses])
def oracle(addresses,page_size,capacity):
 # independent reuse-distance model: each reference to a page is a hit iff
 # strictly fewer than capacity distinct pages were seen since its preceding reference.
 pages=[a//page_size for a in addresses];previous={};flags=[]
 for i,p in enumerate(pages):
  j=previous.get(p);flags.append(j is not None and len(set(pages[j+1:i]))<capacity);previous[p]=i
 return flags
o=orders(R);a={k:model(v,record=True) for k,v in o.items()}
for k,v in o.items():assert a[k]['flags']==oracle(v,PAGE,C)
assert sorted(o['row'])==sorted(o['col'])==sorted(o['tile']);assert [a[k]['misses'] for k in ['row','col','tile']]==[16,8192,16]
micro_pages=[0,1,2,0,3,1]
micro=model([p*PAGE for p in micro_pages],capacity=3,record=True);assert micro['flags']==oracle([p*PAGE for p in micro_pages],PAGE,3)
caps=[]
for cap in [1,2,4,8,16,32]:
 q={k:model(v,capacity=cap)['misses'] for k,v in o.items()};caps.append(dict(capacity=cap,**q))
small=orders(8);small_m={k:model(v)['misses'] for k,v in small.items()};assert small_m['row']==small_m['col']==8
pagesizes=[4096,16384,65536,2097152]
sizes=[]
for ps in pagesizes:
 r={k:model(v,page_size=ps)['misses'] for k,v in o.items()}
 sizes.append(dict(page_size=ps,reach=C*ps,**r))
# base alignment shifts a small sequence across two pages
edge_access=[4088,4096,4104];edge=model(edge_access,capacity=8)
rng=random.Random(20270329);rnd=[];total=0
for i in range(120):
 ps=rng.choice([64,256,1024,4096]);cap=rng.randrange(1,17);n=rng.randrange(5,200);seq=[rng.randrange(0,64*ps) for _ in range(n)]
 m=model(seq,ps,cap);assert m['flags']==oracle(seq,ps,cap);total+=n;rnd.append(dict(page_size=ps,capacity=cap,addresses=seq,misses=m['misses'],accesses=n))
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);tf=FontProperties(fname=font.get_file(),size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#367b9f';green='#259887';orange='#ce6a31';gray='#dce3e6';purple='#8764a1';dark='#263c49'
meta=[]
def fg(title,sz=(7.2,4.7)):
 f,a=plt.subplots(figsize=sz,layout='constrained');a.set_title(title,fontproperties=tf,pad=12);return f,a
def save(f,num,role):
 path=assets/f'{num:02}.png';f.savefig(path,dpi=110);plt.close(f)
 with Image.open(path) as im:im.verify()
 with Image.open(path) as im:w,h=im.size
 meta.append(dict(path='assets/'+path.name,type='原创虚拟地址教学模型',role=role,width=w,height=h,minimum_font_px=23))
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def box(a,x,y,w,h,s,c=gray,tc='black'):
 a.add_patch(Rectangle((x,y),w,h,fc=c,ec='white'));text(a,x+w/2,y+h/2,s,ha='center',va='center',color=tc)
f,ax=fg('同样8192次读取，翻译未命中相差很大');ax.barh([0,1],[a['row']['misses'],a['col']['misses']],color=[green,orange]);ax.set_xscale('log');ax.set_xlim(8,18000);ax.set_yticks([0,1],['逐行','逐列'],fontproperties=font);ax.set_xlabel('模型TLB未命中次数（对数轴）');text(ax,20,0,'16',va='center');text(ax,9000,1,'8192',va='center');save(f,1,'同一16×512数组偏移集合的实际LRU模型未命中次数')
f,ax=fg('地址分成页号和页内偏移',(7.2,3.6));ax.set_xlim(0,8);ax.set_ylim(0,2.4);ax.axis('off');box(ax,.3,1.05,3.1,.66,'虚拟页号 1',blue,'white');box(ax,3.4,1.05,4.25,.66,'页内偏移 24',gray);text(ax,4,.55,'4120 = 1 × 4096 + 24',ha='center');save(f,2,'抽象4KiB分页将地址4120分为页1及偏移24')
f,ax=fg('页表翻译页号，偏移不变',(7.2,4.6));ax.set_xlim(0,8);ax.set_ylim(0,3);ax.axis('off')
box(ax,.2,2.1,3.1,.6,'虚拟页 1',blue,'white');box(ax,4.7,2.1,3.1,.6,'虚拟偏移 24',gray)
box(ax,.2,.35,3.1,.6,'页框 7',green,'white');box(ax,4.7,.35,3.1,.6,'物理偏移 24',gray)
for x in [1.75,6.25]:ax.annotate('',(x,1.05),(x,2.03),arrowprops=dict(arrowstyle='->',lw=2,color=orange))
text(ax,1.75,1.48,'模型映射',ha='center');save(f,3,'假想页表把页1翻成页框7而保持偏移24')
f,ax=fg('两种缓存存的东西不同',(7.2,4.4));ax.axis('off');ax.set_xlim(0,8);ax.set_ylim(0,3)
box(ax,.25,2,3.5,.65,'TLB：地址翻译',blue,'white');box(ax,4.25,2,3.5,.65,'数据缓存：数据',green,'white')
box(ax,.25,1.1,3.5,.65,'页1 → 框7',gray);box(ax,4.25,1.1,3.5,.65,'值：42，19…',gray);text(ax,4,.3,'可以命中其中一个而未命中另一个',ha='center');save(f,4,'地址翻译缓存与数据缓存分别存的抽象内容')
f,ax=fg('八个翻译条目装满之后',(7.2,3.4));ax.axis('off');ax.set_xlim(0,8);ax.set_ylim(0,2.4)
for i in range(8):box(ax,i+.05,1,.88,.6,str(i),blue if i else orange,'white')
text(ax,.5,.67,'最旧',ha='center');text(ax,7.5,.67,'最新',ha='center');ax.annotate('新页8',xy=(.5,1.65),xytext=(2.1,2.05),fontproperties=font,arrowprops=dict(arrowstyle='->',color=orange));save(f,5,'抽象全相联LRU满8条目时新页8将替换最旧页0')
def matrix(ax,mode):
 ax.set_xlim(-.4,8.5);ax.set_ylim(17.65,-.4);ax.set_aspect(.45);ax.axis('off')
 for i in range(16):
  for j in range(8):box(ax,j,i,.95,.94,'',blue if (mode=='row' and i==0) or (mode=='col' and j==0) or (mode=='tile' and i<8 and j==0) else gray)
  text(ax,-.18,i+.45,str(i),ha='right',va='center')
 # sampled visual columns:8 representative entries, not full 512
 for i in range(16 if mode=='col' else 8):
  if mode=='row':
   if i<7:ax.annotate('',(i+1.35,.45),(i+.55,.45),arrowprops=dict(arrowstyle='->',color='white'))
  else:
   if i<(15 if mode=='col' else 7):ax.annotate('',(.45,i+1.4),(.45,i+.55),arrowprops=dict(arrowstyle='->',color='white'))
 text(ax,4,17.0,'每行512元素，图仅示意8列',ha='center')
f,ax=fg('逐行：先读完同一页中的元素',(7.2,5.8));matrix(ax,'row');save(f,6,'16行模型每行一页；横向访问顺序，8列示意')
f,ax=fg('逐列：每次换到另一个4KiB页',(7.2,5.8));matrix(ax,'col');save(f,7,'同一二维数组按列读，纵向依次跨16页')
def strip(ax,seq,flags):
 ax.axis('off');ax.set_xlim(0,8);ax.set_ylim(0,2.4)
 for i,(p,hit) in enumerate(zip(seq,flags)):
  j=i%8;y=1.35-i//8*.88;box(ax,j+.04,y,.91,.7,str(p),green if hit else orange,'white')
f,ax=fg('逐行前16次：只有第1次缺翻译',(7.2,3.8));strip(ax,a['row']['pages'][:16],a['row']['flags'][:16]);save(f,8,'实际逐行前16页号及命中标色')
f,ax=fg('逐列前16次：全是新页',(7.2,3.8));strip(ax,a['col']['pages'][:16],a['col']['flags'][:16]);save(f,9,'实际逐列前16页号，所有均冷未命中')
f,ax=fg('三条目小模型：重访会改变LRU顺序',(7.2,4.8));ax.axis('off');ax.set_xlim(0,7);ax.set_ylim(0,7.4)
for i,(p,hit,state) in enumerate(zip(micro_pages,micro['flags'],micro['states'])):
 y=6-i;box(ax,.25,y,.86,.68,str(p),green if hit else orange,'white')
 for j,z in enumerate(state):box(ax,2+j*1.28,y,1.15,.68,str(z),blue,'white')
text(ax,.7,6.85,'请求',ha='center');text(ax,3.78,6.85,'状态：最旧 → 最新',ha='center');save(f,10,'三条LRU容量微例实际状态及命中/未命中')
f,ax=fg('相同读取数：未命中逐渐拉开');ax.plot(np.cumsum(np.logical_not(a['row']['flags'])),color=green,lw=3,label='逐行');ax.plot(np.cumsum(np.logical_not(a['col']['flags'])),color=orange,lw=3,label='逐列');ax.set_xlabel('请求序号（从0开始）');ax.set_ylabel('累计未命中');ax.legend(prop=font);save(f,11,'8192次完整模拟的实际累计未命中')
f,ax=fg('分块：先处理上面8行',(7.2,5.8));matrix(ax,'tile')
# overlay highlight slab boundaries, retain vertical visual.
ax.add_patch(Rectangle((-.035,-.035),8.0,8.0,fill=False,ec=orange,lw=3));ax.add_patch(Rectangle((-.035,8),8,8,fill=False,ec=purple,lw=3));save(f,12,'实际8行分块的两组页，橙框先处理，再处理紫框')
f,ax=fg('本模型：容量足够时顺序不再影响未命中');cs=[r['capacity'] for r in caps];ax.plot(cs,[r['row'] for r in caps],'-o',label='逐行',color=green);ax.plot(cs,[r['col'] for r in caps],'-o',label='逐列',color=orange);ax.plot(cs,[r['tile'] for r in caps],'--s',label='8行分块',color=blue);ax.set_xscale('log',base=2);ax.set_xticks(cs,[str(n) for n in cs]);ax.set_yscale('log');ax.set_xlabel('TLB容量（条目）');ax.set_ylabel('未命中数（对数）');ax.legend(prop=font);save(f,13,'六种容量下同三种读取顺序实际未命中')
f,ax=fg('反例：只有8页时，两种顺序一样');ax.bar([0,1],[small_m['row'],small_m['col']],color=[green,orange]);ax.set_xticks([0,1],['逐行','逐列'],fontproperties=font);ax.set_ylabel('未命中数');ax.set_ylim(0,10)
for j in range(2):text(ax,j,8.25,'8',ha='center')
save(f,14,'8页工作集可容纳时两种顺序只有8次冷未命中')
f,ax=fg('大页：同一条翻译覆盖更多字节',(7.2,3.9));ax.axis('off');ax.set_xlim(0,8);ax.set_ylim(0,2.8)
for i in range(4):box(ax,i*1.85+.3,1.65,1.8,.6,f'4 KiB',blue,'white')
box(ax,.3,.52,7.35,.62,'模型重定义：16 KiB 单页',green,'white');save(f,15,'4个小页与1个同跨度大页的抽象覆盖比较')
f,ax=fg('8条翻译的理论覆盖容量');labels=['4 KiB','16 KiB','64 KiB','2 MiB'];vals=[r['reach']/1024 for r in sizes];ax.bar(range(4),vals,color=[blue,blue,green,purple]);ax.set_yscale('log');ax.set_xticks(range(4),labels);ax.set_ylabel('覆盖范围 KiB（对数）');ax.set_ylim(16,40000)
for i,v in enumerate(vals):text(ax,i,v*1.16,['32','128','512','16384'][i],ha='center')
save(f,16,'同容量下不同页大小的理论最大翻译覆盖，假设无重叠')
f,ax=fg('保持相同访存偏移，只改变页大小');xx=np.arange(4);w=.35;ax.bar(xx-w/2,[r['row'] for r in sizes],w,color=green,label='逐行');ax.bar(xx+w/2,[r['col'] for r in sizes],w,color=orange,label='逐列');ax.set_yscale('log');ax.set_ylim(.45,25000);ax.set_xticks(xx,labels);ax.set_ylabel('未命中数（对数）');ax.legend(prop=font);
for j,r in enumerate(sizes):
 for shift,key in [(-w/2,'row'),(w/2,'col')]:text(ax,j+shift,r[key]*1.28,str(r[key]),ha='center')
save(f,17,'同一64KiB偏移空间在4KiB/16KiB/64KiB/2MiB页大小的实际未命中')
f,ax=fg('只读一点点，大页可能浪费空间',(7.2,4.2));ax.axis('off');ax.set_xlim(0,8);ax.set_ylim(0,3)
box(ax,.4,1.75,1,.65,'4 KiB',blue,'white');box(ax,.4,.6,7.2,.65,'2 MiB 假想大页',gray);ax.add_patch(Rectangle((.4,.6),.075,.65,fc=orange));text(ax,4,2.05,'这里仅示意访问一个位置',ha='center');text(ax,4,.2,'并非等比例绘图，也非真实分配保证',ha='center');save(f,18,'稀疏触及一处，大页可能需要覆盖更多未使用字节示意')
res={'page_size':PAGE,'capacity':C,'rows':R,'cols':K,'bytes_per_element':BYTES,'orders':{k:{'misses':v['misses'],'hits':v['hits'],'first_16_pages':v['pages'][:16],'first_16_flags':v['flags'][:16],'page_trace':v['pages'],'hit_trace':v['flags']} for k,v in a.items()},'micro':{'pages':micro_pages,'states':micro['states'],'flags':micro['flags']},'capacity_sweep':caps,'small':small_m,'page_sizes':sizes,'boundary':{'offsets':edge_access,'pages':edge['pages'],'misses':edge['misses']},'random':rnd,'random_total':total,'seed':20270329}
(root/'results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n');(root/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print({k:{'hits':v['hits'],'misses':v['misses']} for k,v in a.items()},caps,small_m,sizes,total,micro['states'])
