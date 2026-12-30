"""Uniform-grid spatial hashing broad phase on integer-coordinate discs; exact independent pair oracle."""
from pathlib import Path
import itertools,collections,math,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle,Rectangle
from PIL import Image
P=Path(__file__).resolve().parent;O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';font_manager.fontManager.addfont(font);plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False})
BLUE='#176b91';GREEN='#237b5b';ORANGE='#ad5b29';RED='#a53c46';GRAY='#657481';DARK='#34454e';PURPLE='#8253ac'
def cover(d,s):
 x,y,r=map(int,d);return list(itertools.product(range((x-r)//s,(x+r)//s+1),range((y-r)//s,(y+r)//s+1)))
def bucket_grid(ds,s):
 cells=collections.defaultdict(list)
 for i,d in enumerate(ds):
  for k in cover(d,s):cells[k].append(i)
 occurrences=[tuple(sorted(p)) for ids in cells.values() for p in itertools.combinations(ids,2)]
 return cells,occurrences,set(occurrences)
def narrow(ds,pairs):
 return {tuple(p) for p in pairs if math.hypot(ds[p[0]][0]-ds[p[1]][0],ds[p[0]][1]-ds[p[1]][1])<=ds[p[0]][2]+ds[p[1]][2]}
def oracle(ds):
 # independent integer squared-distance exhaustive reference, no grid or sqrt.
 out=set()
 for i,j in itertools.combinations(range(len(ds)),2):
  x,y,r=map(int,ds[i]);u,v,t=map(int,ds[j]);
  if (x-u)**2+(y-v)**2<=(r+t)**2:out.add((i,j))
 return out
def stats(ds,s):
 cells,occ,pairs=bucket_grid(ds,s);hits=narrow(ds,pairs);ref=oracle(ds);assert hits==ref
 return {'s':s,'memberships':sum(map(len,cells.values())),'nonempty_cells':len(cells),'raw_pairs':len(occ),'unique_candidates':len(pairs),'real_hits':len(hits),'max_cell_occupancy':max(map(len,cells.values())),'all_pairs':len(ds)*(len(ds)-1)//2},cells,occ,pairs,hits
rng=np.random.default_rng(20261231);ds=np.column_stack((rng.integers(40,961,size=(200,2)),rng.integers(8,23,size=200))).tolist();S=64;main,cells,occ,pairs,hits=stats(ds,S)
# Selected small examples for exact boundary and duplicate treatment.
center_case=[[9,5,2],[11,5,2]];tc=[[9,5,1],[11,5,1]];dup=[[9,9,3],[11,10,3]];falsecase=[[2,2,1],[8,8,1]];big=[15,15,13]
_,dupcells,dupocc,duppairs,duphits=stats(dup,10);assert len(dupocc)==4 and len(duppairs)==1
assert oracle(center_case)==oracle(tc)=={(0,1)};assert not oracle(falsecase)
# Same 200 radii and scene but distribute centres inside a single 64×64 cell.
cluster=np.column_stack((rng.integers(515,521,size=(200,2)),np.array(ds)[:,2])).tolist();cl,clcells,clocc,clpairs,clhits=stats(cluster,S);assert cl['unique_candidates']==19900
sweep=[]
for s in [8,16,32,64,128,256,512,1024]:sweep.append(stats(ds,s)[0])
# Broad phase duplicate and collision handling, negative coordinates, varied sizes, exact boundary contacts.
checks=[];total=0
for z in range(40):
 n=30+z%11;rng2=np.random.default_rng(20261231+z);dd=np.column_stack((rng2.integers(-60,61,size=(n,2)),rng2.integers(1,26,size=n))).tolist();dd.extend([[9,5,1],[11,5,1],[-1,-1,1],[1,-1,1]])
 refs=oracle(dd)
 for s in [3,10,17,64]:
  m,_,_,p,h=stats(dd,s);assert h==refs;total+=m['all_pairs'];checks.append({'case':z,'n':len(dd),**m})
# A toy finite hash, full keys retained; two different cell keys collide intentionally.
hash_keys=[(0,0),(4,0),(1,0),(0,1)];H=lambda c:(31*c[0]+c[1])%4;assert H(hash_keys[0])==H(hash_keys[1]);
R={'seed':20261231,'main':{'objects':ds,'stats':main,'hits':[list(p) for p in sorted(hits)]},'sweep':sweep,'cluster':{'objects':cluster,'stats':cl},'examples':{'center_cross':{'objects':center_case,'cover':[cover(d,10) for d in center_case]},'tangent':{'objects':tc,'cover':[cover(d,10) for d in tc]},'duplicate':{'objects':dup,'shared_cells':[list(k) for k,v in dupcells.items() if len(v)==2],'raw_pair_count':len(dupocc),'unique_pair_count':len(duppairs)},'nonhit_same_cell':falsecase,'large_object':{'object':big,'cover':cover(big,10)},'hash':{'keys':hash_keys,'buckets':[H(c) for c in hash_keys]}},'random':{'cases':checks,'all_pairs_logical_tests':total},'versions':{'numpy':np.__version__,'matplotlib':matplotlib.__version__}}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(main);print(cl);print(sweep);print('oracle random total:',total)
meta=[]
def fig(t,w=6.4,h=4.8):
 f,a=plt.subplots(figsize=(w,h));a.set_title(t,pad=11);return f,a
def blank(t,w=6.4,h=3.6):
 f,a=fig(t,w,h);a.set(xlim=(0,1),ylim=(0,1));a.axis('off');return f,a
def axes_grid(a,s,box):
 x0,x1,y0,y1=box;a.set(xlim=(x0,x1),ylim=(y0,y1),aspect='equal');a.set_xticks(range(math.ceil(x0/s)*s,math.floor(x1/s)*s+1,s));a.set_yticks(range(math.ceil(y0/s)*s,math.floor(y1/s)*s+1,s));a.grid(color=GRAY,alpha=.72,linewidth=1.25);a.tick_params(labelsize=14)
def circles(a,objs,labels=False,boxes=False):
 for i,(x,y,r) in enumerate(objs):
  c=[BLUE,ORANGE,PURPLE,GREEN][i%4] if labels else BLUE;a.add_patch(Circle((x,y),r,facecolor=c,edgecolor=c,alpha=.22,lw=1.2));a.add_patch(Circle((x,y),r,fill=False,edgecolor=c,lw=1.4));a.scatter(x,y,s=10 if not labels else 30,c=c)
  if boxes:a.add_patch(Rectangle((x-r,y-r),2*r,2*r,fill=False,edgecolor=c,linestyle='--',lw=1.4))
  if labels:a.text(x,y+r+.7,chr(65+i),color=c,ha='center',fontsize=19)
def highlight(a,keys,s,col=ORANGE):
 for x,y in keys:a.add_patch(Rectangle((x*s,y*s),s,s,facecolor=col,edgecolor='none',alpha=.12,zorder=-1))
def scene(a,ds):
 a.set(xlim=(0,1000),ylim=(0,1000),aspect='equal');a.set_xticks([0,500,1000]);a.set_yticks([0,500,1000]);circles(a,ds)
def save(f,n,role):
 f.tight_layout(pad=.7);p=O/f'{n:02}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
 with Image.open(p) as im:im.load();meta.append({'path':'assets/'+p.name,'width':im.width,'height':im.height,'role':role,'type':'原创离散网格及几何数值实验图','minimum_font_px':31})
# 1 primary scene and actual count, not timings
f,a=fig('200个圆盘：大多数相距很远',6.4,6.1);scene(a,ds);a.set_xlabel(f'全比较 {main["all_pairs"]} 对 → 网格候选 {main["unique_candidates"]} 对',color=DARK,fontsize=18);save(f,1,'固定随机200圆盘真实场景和候选相对全对计数')
# 2 exhaustive four objects example count
f,a=blank('4个物体：共有6个不同的无序对',6.4,3.8);pts=[(.22,.78),(.78,.78),(.22,.22),(.78,.22)]
for i,j in itertools.combinations(range(4),2):a.plot([pts[i][0],pts[j][0]],[pts[i][1],pts[j][1]],color=GRAY,lw=2,alpha=.65)
for i,(x,y) in enumerate(pts):a.scatter(x,y,c=BLUE,s=700,zorder=3);a.text(x,y,chr(65+i),color='white',ha='center',va='center',fontsize=22,zorder=4)
save(f,2,'无序对组合数由四物体六对直观解释')
# 3 coarse bounding box covers four cells
f,a=fig('AABB包围盒必须登记所有碰到的格',6.4,5.0);axes_grid(a,10,(0,30,0,30));d=[[9,9,3]];highlight(a,cover(d[0],10),10);circles(a,d,True,True);save(f,3,'圆盘AABB实际覆盖四个网格，橙色格均登记')
# 4 center-only missed cross boundary
f,a=fig('只按圆心分格，会漏掉跨格相交',6.4,3.8);axes_grid(a,10,(0,20,0,10));circles(a,center_case,True,True);save(f,4,'圆心落两不同格却重叠的真实几何反例')
# 5 large AABB many cells
f,a=fig('物体比网格大：一个物体可占9格',6.4,5.0);axes_grid(a,10,(0,30,0,30));highlight(a,cover(big,10),10);circles(a,[big],True,True);save(f,5,'半径13大圆盘覆盖3乘3共9个格，无固定4格假设')
# 6 negative coordinate mapping
f,a=fig('负坐标：应向下取整，而不是向零截断',6.4,3.6);a.set(xlim=(-21,21),ylim=(-.8,1.2));a.set_yticks([]);a.set_xticks([-20,-10,0,10,20]);a.axhline(0,c=GRAY)
for i in range(-2,2):a.add_patch(Rectangle((i*10,0),10,.46,facecolor='#eaf1f3',edgecolor=BLUE));a.text(i*10+5,.23,f'格 {i}',ha='center',va='center',fontsize=18)
a.scatter(-1,0,s=100,c=ORANGE,zorder=5);a.annotate('x=−1 → 格−1',xy=(-1,0),xytext=(-14,-.55),color=ORANGE,arrowprops=dict(arrowstyle='->',color=ORANGE));save(f,6,'x=-1除10向下取整得到-1的实际边界坐标')
# 7 touch line closed bounds
f,a=fig('恰好接触格线：不能把右端点漏掉',6.4,4.0);axes_grid(a,10,(6,14,1,9));highlight(a,[(1,0)],10);circles(a,tc,True,True);a.scatter(10,5,c=RED,s=85,zorder=6);a.text(10,2.2,'x=10',ha='center',color=RED,fontsize=18);save(f,7,'闭区间AABB将切点x10对应格登记，两个圆相切也保留')
# 8 duplicate physical grids
f,a=fig('同一对圆，会在4个格里反复出现',6.4,5.0);axes_grid(a,10,(0,20,0,20));highlight(a,[k for k,v in dupcells.items() if len(v)==2],10);circles(a,dup,True,True);save(f,8,'两圆AABB共同覆盖四格造成4次原始pair产生')
# 9 list pair dedup
f,a=blank('物体对排序为(A,B)，放入集合去重',6.4,4.0)
for i,k in enumerate(sorted(k for k,v in dupcells.items() if len(v)==2)):
 y=.83-i*.21;a.text(.13,y,str(k),ha='center',va='center',color=GRAY);a.text(.38,y,'(A,B)',ha='center',va='center',color=BLUE);a.annotate('',xy=(.70,.50),xytext=(.48,y),arrowprops=dict(arrowstyle='-|>',color=GRAY,lw=1.6))
a.add_patch(Rectangle((.70,.37),.26,.26,edgecolor=GREEN,facecolor='#e4f4ed',lw=2));a.text(.83,.50,'(A,B)',ha='center',va='center',color=GREEN,fontsize=22);save(f,9,'实际四格重复对按ID归一集合仅保留一对')
# 10 false positive narrow
f,a=fig('在同一格，不代表真的碰撞',6.4,4.8);axes_grid(a,10,(-.5,10.5,-.5,11));circles(a,falsecase,True,True);a.plot([2,8],[2,8],ls='--',color=RED);a.text(3.8,6.25,'中心距≈8.49',color=RED,ha='center');save(f,10,'同格两小圆中心距√72大于半径和2，实际未碰撞')
# 11 candidate edges vs true edges in same 200 scene
f,axs=plt.subplots(1,2,figsize=(7.2,4.2))
for a,ps,t,col in zip(axs,[pairs,hits],[f'候选：{len(pairs)}对',f'相交：{len(hits)}对'],[ORANGE,RED]):
 a.set(xlim=(0,1000),ylim=(0,1000),aspect='equal');a.set_xticks([]);a.set_yticks([]);a.scatter(np.array(ds)[:,0],np.array(ds)[:,1],s=4,c=GRAY)
 for i,j in ps:a.plot([ds[i][0],ds[j][0]],[ds[i][1],ds[j][1]],c=col,lw=.8)
 a.set_title(t,fontsize=22)
save(f,11,'同一200圆盘候选边与真实接触边集合对照')
# 12 finite hash collision example
f,a=blank('哈希桶号码相同，完整格坐标却不同',6.4,3.8);
for i,(k,v) in enumerate(zip(hash_keys,[H(c) for c in hash_keys])):
 y=.82-i*.21;a.text(.16,y,str(k),ha='center',va='center',color=BLUE);a.annotate('',xy=(.60,.78-v*.20),xytext=(.32,y),arrowprops=dict(arrowstyle='->',color=GRAY,lw=1.8))
# label one collision
for v in range(4):
 a.add_patch(Rectangle((.60,.71-v*.20),.26,.13,fill=False,edgecolor=ORANGE,lw=1.5));a.text(.72,.78-v*.20,f'桶{v}',ha='center',va='center',color=ORANGE,fontsize=19)
save(f,12,'玩具哈希(31i+j)%4让不同完整坐标碰入同桶，需分辨键')
# 13 s sweep candidate count
f,a=fig('格子越大，候选对通常会增加',6.4,4.0);xs=[z['s'] for z in sweep];ys=[z['unique_candidates'] for z in sweep];a.semilogx(xs,ys,'o-',base=2,c=ORANGE,lw=2.5);a.set_xticks(xs,[str(x) for x in xs]);a.set(xlabel='格长 s',ylabel='唯一候选对数',yscale='log');a.grid(alpha=.2);save(f,13,'实际同场景随网格大小变化的候选数量')
# 14 membership counts
f,a=fig('格子越小，登记条目可能大幅增加',6.4,4.0);ys=[z['memberships'] for z in sweep];a.semilogx(xs,ys,'o-',base=2,c=BLUE,lw=2.5);a.set_xticks(xs,[str(x) for x in xs]);a.set(xlabel='格长 s',ylabel='物体—格登记数');a.grid(alpha=.2);save(f,14,'实际同场景网格大小与物体登记开销的代理计数')
# 15 raw vs unique counts same sweep
f,a=fig('登记跨格后，去重也有工作量',6.4,4.1);a.semilogx(xs,[z['raw_pairs'] for z in sweep],'o-',base=2,c=RED,label='原始对次数');a.semilogx(xs,[z['unique_candidates'] for z in sweep],'o-',base=2,c=GREEN,label='唯一候选');a.set_xticks(xs,[str(x) for x in xs]);a.set(xlabel='格长 s',ylabel='对数',yscale='log');a.legend(frameon=False,fontsize=16);a.grid(alpha=.2);save(f,15,'实际各格生成原始重复对与唯一候选差别')
# 16 clustered scene zoom
f,a=fig('圆心集中在6×6个整数坐标位置',6.4,5.3);axes_grid(a,64,(480,576,480,576));circles(a,cluster);a.add_patch(Rectangle((515,515),5,5,fill=False,edgecolor=RED,lw=2));a.set_xlabel('放大局部；所有圆心落同一格',fontsize=17);save(f,16,'同200半径但圆心限制在515至520的6×6整数坐标点（跨度5）的最坏例')
# 17 counts compare
f,a=fig('聚集后，一个格就足以出现全部物体对',6.4,4.0);vals=[main['unique_candidates'],cl['unique_candidates'],main['all_pairs']];a.barh([0,1,2],vals,color=[BLUE,ORANGE,GRAY]);a.set_yticks([0,1,2],['分散网格','聚集网格','全对枚举']);a.set_xlim(0,23500);a.set_xlabel('唯一候选/全对数');
for y,v in enumerate(vals):a.text(v+270,y,str(v),va='center',fontsize=18)
save(f,17,'实际分散与密集场景候选数及全对上限比较')
# 18 validation random
f,a=fig('160次网格配置与独立全对基准核对',6.4,4.0);a.plot(range(1,len(checks)+1),[z['unique_candidates'] for z in checks],c=ORANGE,lw=1.2,label='候选');a.plot(range(1,len(checks)+1),[z['real_hits'] for z in checks],c=RED,lw=1.5,label='真实相交');a.set(xlabel='试验编号',ylabel='物体对数');a.legend(frameon=False,fontsize=15,loc='upper center',bbox_to_anchor=(.5,-.24),ncol=2);a.grid(alpha=.15);save(f,18,'40组不同负正坐标/尺寸场景各4格长真实候选和相交量；oracle完全一致')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
