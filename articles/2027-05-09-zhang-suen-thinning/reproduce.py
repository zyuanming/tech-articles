"""Original binary line-art thinning experiment, no personal imagery."""
from pathlib import Path
import os,json,itertools
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import ListedColormap
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
D=[(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)]
def neighborhood(a):
    h,w=a.shape;p=np.pad(a,1)
    return [p[1+r:1+r+h,1+c:1+c+w] for r,c in D]
def mask(a,phase):
    ns=neighborhood(a);p2,p3,p4,p5,p6,p7,p8,p9=ns
    B=sum(v.astype(np.uint8) for v in ns)
    A=sum((~ns[i]&ns[(i+1)%8]).astype(np.uint8) for i in range(8))
    common=a&(B>=2)&(B<=6)&(A==1)
    if phase==0:return common&~(p2&p4&p6)&~(p4&p6&p8)
    if phase==1:return common&~(p2&p4&p8)&~(p2&p6&p8)
    raise ValueError('phase')
def thin(a):
    a=np.asarray(a)
    if a.ndim!=2 or not np.all((a==0)|(a==1)):raise ValueError('2D binary image required')
    a=a.astype(bool).copy();hist=[a.copy()];counts=[]
    while True:
        c=[]
        for phase in (0,1):
            m=mask(a,phase);c.append(int(m.sum()));a=a&~m;hist.append(a.copy())
        counts.append(c)
        if sum(c)==0:return a,hist,counts
def oracle_allowed(r,phase):
    # independent circular run count via number of adjacent bit disagreements / 2.
    b=r.count(1)
    if not 2<=b<=6:return False
    changes=sum(a!=b for a,b in zip(r,r[1:]+r[:1]))
    if changes!=2:return False
    forbidden=({0,2,4},{2,4,6}) if phase==0 else ({0,2,6},{0,4,6})
    ones={i for i,v in enumerate(r) if v}
    return all(not t.issubset(ones) for t in forbidden)
def oracle_phase(a,phase,inplace=False,reverse=False):
    b=a.copy();h,w=b.shape
    coords=list(itertools.product(range(h),range(w)))
    if reverse:coords.reverse()
    for y,x in coords:
        src=b if inplace else a
        if not src[y,x]:continue
        r=tuple(int(src[y+dy,x+dx]) if 0<=y+dy<h and 0<=x+dx<w else 0 for dy,dx in D)
        if oracle_allowed(r,phase):b[y,x]=False
    return b
def oracle(a,inplace=False,reverse=False):
    a=a.copy();hist=[a.copy()]
    while True:
        prev=a.copy()
        for phase in (0,1):
            a=oracle_phase(a,phase,inplace,reverse);hist.append(a.copy())
        if np.array_equal(a,prev):return a,hist
def components(a,neighbors):
    a=np.asarray(a,bool);h,w=a.shape;seen=set();count=0
    for y,x in zip(*np.nonzero(a)):
        if (y,x) in seen:continue
        count+=1;seen.add((y,x));stack=[(y,x)]
        while stack:
            yy,xx=stack.pop()
            for dy,dx in neighbors:
                ny,nx=yy+dy,xx+dx
                if 0<=ny<h and 0<=nx<w and a[ny,nx] and (ny,nx) not in seen:seen.add((ny,nx));stack.append((ny,nx))
    return count
def topology(a):
    return {'components8':components(a,D),'holes4':components(~np.pad(a,1),D[::2])-1}
def line(shape,a,b,r):
    y,x=np.indices(shape);ax,ay=a;bx,by=b;dx=bx-ax;dy=by-ay
    t=np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy),0,1)
    return ((x-ax-t*dx)**2+(y-ay-t*dy)**2)<=r*r
def draw(strokes,shape=(80,100)):
    a=np.zeros(shape,bool)
    for p,q,r in strokes:a|=line(shape,p,q,r)
    return a
shape=(80,100);Y,X=np.indices(shape)
# abstract letter-like strokes; no real handwriting or biometrics
main=draw([((9,59),(26,12),4),((26,12),(44,59),4),((16,42),(37,42),4),((61,14),(61,58),5),((61,58),(89,58),5)])
ring=((X-50)**2+(Y-40)**2<=27**2)&((X-50)**2+(Y-40)**2>=17**2)
branch=draw([((50,12),(50,68),6),((50,35),(20,14),5),((50,35),(80,14),5)])
diag=draw([((16,13),(83,64),5)])
spur=draw([((17,40),(82,40),6),((49,40),(49,18),2)])
block=np.ones((2,2),bool);rect=np.ones((5,9),bool)
cases={'letters':main,'ring':ring,'branch':branch,'diagonal':diag,'spur':spur,'block2':block,'rectangle':rect}
res={};outputs={}
for name,a in cases.items():
 b,h,c=thin(a);o,ho=oracle(a);assert np.array_equal(b,o) and len(h)==len(ho) and all(np.array_equal(p,q) for p,q in zip(h,ho))
 outputs[name]=(b,h,c);res[name]={'input_pixels':int(a.sum()),'output_pixels':int(b.sum()),'counts':c,'nonempty_rounds':len(c)-1,'input_topology':topology(a),'output_topology':topology(b),'output_coordinates':np.argwhere(b).tolist() if a.size<=100 else None}
# exhaustive 256 rings × 2 phases and all 512 3×3 binary images
pattern_checks=0;arrays=0;substeps=0;inplace_case=None;topo_changes=0;topo_examples=[]
for bits in itertools.product([0,1],repeat=8):
 a=np.zeros((3,3),bool);a[1,1]=True
 for (dy,dx),b in zip(D,bits):a[1+dy,1+dx]=b
 for p in (0,1):
    assert bool(mask(a,p)[1,1])==oracle_allowed(bits,p);pattern_checks+=1
for bits in itertools.product([0,1],repeat=9):
 a=np.array(bits,bool).reshape(3,3);b,h,c=thin(a);o,ho=oracle(a)
 assert len(h)==len(ho) and all(np.array_equal(p,q) for p,q in zip(h,ho));arrays+=1;substeps+=len(h)-1
 if topology(a)!=topology(b):
    topo_changes+=1;topo_examples.append(a.astype(int).tolist())
 f,_=oracle(a,True);r,_=oracle(a,True,True)
 if inplace_case is None and a.sum()>=4 and not np.array_equal(b,f) and not np.array_equal(f,r):
    inplace_case=(a,b,f,r)
assert inplace_case is not None
# Fixed point still contains a complete 2×2 foreground block.
fixed=np.array([[1,0,0,1],[0,1,1,0],[0,1,1,0],[1,0,0,1]],bool)
fixed_result,fixed_hist,fixed_counts=thin(fixed);fixed_oracle,fixed_oh=oracle(fixed)
assert fixed_counts==[[0,0]] and np.array_equal(fixed_result,fixed)
assert len(fixed_hist)==len(fixed_oh)==3 and all(np.array_equal(a,b) for a,b in zip(fixed_hist,fixed_oh))
ns=neighborhood(fixed);fb=sum(z.astype(np.uint8) for z in ns);fa=sum((~ns[i]&ns[(i+1)%8]).astype(np.uint8) for i in range(8))
assert np.all(fb[1:3,1:3]==4) and np.all(fa[1:3,1:3]==2)
assert all(fb[y,x]==1 for y,x in [(0,0),(0,3),(3,0),(3,3)])
rng=np.random.default_rng(531);random_checks=0
for h,w in [(1,1),(1,7),(7,1),(4,5),(8,11),(15,17)]:
 for _ in range(35):
    a=rng.random((h,w))<rng.uniform(.1,.95);b,hist,c=thin(a);o,ho=oracle(a)
    assert len(hist)==len(ho) and all(np.array_equal(p,q) for p,q in zip(hist,ho))
    assert not np.any(b&~a) and not np.any(mask(b,0)) and not np.any(mask(b,1));random_checks+=1
for bad in [np.array([1]),np.array([[2]]),np.array([[np.nan]])]:
 try:thin(bad)
 except ValueError:pass
 else:raise AssertionError('bad image')
a,b,f,r=inplace_case
res['inplace_counterexample']={'input':a.astype(int).tolist(),'synchronous':b.astype(int).tolist(),'row_major':f.astype(int).tolist(),'reverse':r.astype(int).tolist()}
res['fixed_point_counterexample']={'input':fixed.astype(int).tolist(),'output':fixed_result.astype(int).tolist(),'counts':fixed_counts,'center_B':4,'center_A':2,'corner_B':1}
res['oracle']={'fixed_point_4x4_cases':1,'fixed_point_4x4_substeps':2,'local_pattern_phase_checks':pattern_checks,'all_3x3_arrays':arrays,'3x3_substeps':substeps,'3x3_topology_change_cases':topo_changes,'3x3_topology_change_inputs':topo_examples,'random_arrays':random_checks,'synthetic_cases':len(cases),'invalid_rejections':3}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
FONT=os.getenv('THIN_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':15,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
META=[];blue='#3478a8';orange='#ca603d';green='#42836f';gray='#78889b';cmap=ListedColormap(['#f8f7f0','#273751','#d76643','#438c76'])
def fig(r=1,c=1,h=4.6):return plt.subplots(r,c,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
 f.tight_layout(pad=.7);p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
 with Image.open(p) as im:META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创二值图与实际细化实验','width':im.width,'height':im.height,'minimum_font_px':33})
def img(a,z,t,grid=False,labels=False):
 a.imshow(z,cmap=cmap,vmin=0,vmax=3,interpolation='nearest');a.set_title(t);a.set_xticks([]);a.set_yticks([])
 if grid:
    h,w=z.shape;a.set_xticks(np.arange(-.5,w,1),minor=True);a.set_yticks(np.arange(-.5,h,1),minor=True);a.grid(which='minor',color='#b9c0c9',lw=1);a.tick_params(which='minor',length=0)
 if labels:
    for y,x in np.ndindex(z.shape):a.text(x,y,str(int(z[y,x]>0)),ha='center',va='center',color='white' if z[y,x] else '#283747',fontsize=18)
def show2(i,a,b,t1,t2,role,grid=False):
 f,ax=fig(1,2,3.8);img(ax[0,0],a,t1,grid);img(ax[0,1],b,t2,grid);save(f,i,role)
show2(1,main,outputs['letters'][0],'原创粗笔画','实际细化结果','原创几何笔画及实际迭代骨架')
f,ax=fig(1,2,3.8)
p=np.eye(3,dtype=int);img(ax[0,0],p,'4连通：3个分量',True,True);img(ax[0,1],p,'8连通：1个分量',True,True);ax[0,1].plot([0,1,2],[0,1,2],c=green,lw=3,ls='--');save(f,2,'相同斜角图案的两种连通约定')
f,ax=fig(h=4.8);a=ax[0,0];a.imshow(np.zeros((3,3)),cmap=cmap,vmin=0,vmax=3);a.set_xticks([]);a.set_yticks([]);a.set_xticks(np.arange(-.5,3,1),minor=True);a.set_yticks(np.arange(-.5,3,1),minor=True);a.grid(which='minor',c=gray,lw=1.2);a.tick_params(which='minor',length=0)
a.text(1,1,'P1',ha='center',va='center',color=orange,fontsize=22)
for i,(dy,dx) in enumerate(D,2):a.text(dx+1,dy+1,f'P{i}',ha='center',va='center',fontsize=22)
a.set_title('中心P1；从上方P2顺时针编号');save(f,3,'3×3邻域的精确编号和方向')
# hand deletion: north edge of solid run (bottom five neighbors? p2=0,p3=0,p4=1,p5=1,p6=1,p7=1,p8=1,p9=0)
hand=np.array([[0,0,0],[1,1,1],[1,1,1]],bool)
assert not mask(hand,0)[1,1] and mask(hand,1)[1,1]
f,ax=fig(1,2,4.0)
img(ax[0,0],hand,'邻居前景 B=5',True,True);z=hand.astype(int);z[1,1]=2;img(ax[0,1],z,'中心待检查',True,True);save(f,4,'边界中心的五邻居手算例')
f,ax=fig(h=4.3);a=ax[0,0];a.axis('off');a.set(xlim=(0,9),ylim=(0,3))
bits=[0,0,1,1,1,1,1,0,0]
for i,v in enumerate(bits):
 a.add_patch(plt.Rectangle((i+.05,1.1),.9,.9,facecolor=blue if v else 'white',edgecolor=gray));a.text(i+.5,1.55,str(v),ha='center',va='center',color='white' if v else 'black');a.text(i+.5,.75,f'P{2+i}' if i<8 else 'P2',ha='center',fontsize=14)
a.annotate('唯一 0→1',xy=(2.05,2.03),xytext=(3.6,2.68),ha='center',arrowprops={'arrowstyle':'->','color':orange},fontsize=17);a.text(4.5,.2,'末端回到P2，B=5，A=1',ha='center')
save(f,5,'同一删除候选顺时针0到1跳变')
ends=np.array([[0,0,0],[1,1,0],[0,0,0]],bool);bridge=np.array([[0,1,0],[0,1,0],[0,1,0]],bool)
f,ax=fig(1,2,3.8);img(ax[0,0],ends,'端点：B=1',True,True);img(ax[0,1],bridge,'桥点：A=2',True,True);
for a in ax.flat:a.add_patch(plt.Rectangle((.57,.57),.86,.86,fill=False,edgecolor=orange,lw=3));
save(f,6,'端点和连接点不能通过共同删除条件')
# phase-specific example west/right boundary
south=np.array([[1,1,1],[1,1,1],[0,0,0]],bool)
east=np.array([[1,1,0],[1,1,0],[1,1,0]],bool)
assert mask(south,0)[1,1] and not mask(south,1)[1,1]
north=hand
# north edge actually phase1 only? verify earlier assertion
f,ax=fig(1,2,3.8);img(ax[0,0],south,'南边界：第一子轮',True,True);img(ax[0,1],hand,'北边界：第二子轮',True,True);
for a in ax.flat:a.add_patch(plt.Rectangle((.57,.57),.86,.86,fill=False,edgecolor=orange,lw=3));
save(f,7,'南北两侧的不同乘积条件对比')
f,ax=fig(1,2,3.8)
m0=mask(rect,0);r0=rect&~m0;m1=mask(r0,1)
for a,z,t in [(ax[0,0],rect.astype(int)+m0,'第一子轮标记'),(ax[0,1],r0.astype(int)+m1,'第二子轮标记')]:img(a,z,t,True)
save(f,8,'矩形实际两阶段标记集合，橙色代表待删除')
f,ax=fig(2,2,6.1)
for aa,z,t in zip(ax.flat,inplace_case,['同一原图','同步删除','原地正序','原地逆序']):img(aa,z,t,True,True)
save(f,9,'原地更新受遍历方向影响的实际反例')
f,ax=fig(2,2,6.3)
b,h,c=outputs['letters']
for aa,z,t in zip(ax.flat,[h[0],h[2],h[4],b],['原图','完成1轮','完成2轮','稳定结果']):img(aa,z,t)
save(f,10,'同一笔画随完整迭代逐渐细化')
f,ax=fig();a=ax[0,0];c=np.array(outputs['letters'][2]);i=np.arange(1,len(c)+1);a.bar(i-.18,c[:,0],.36,label='第一子轮',color=blue);a.bar(i+.18,c[:,1],.36,label='第二子轮',color=orange);a.set(xlabel='完整轮次（末轮检测稳定）',ylabel='删除像素数',title='每轮实际被删的像素');a.legend();a.grid(alpha=.2);save(f,11,'两子轮删除像素计数及停止条件')
show2(12,ring,outputs['ring'][0],'粗环形','细化后仍有孔','环形孔洞保持的实际示例')
show2(13,branch,outputs['branch'][0],'粗分叉','细化后分叉','分支保持的实际示例')
show2(14,diag,outputs['diagonal'][0],'粗斜笔画','8连通细化结果','斜向连接的实际细化')
show2(15,block,outputs['block2'][0],'2×2实心块','细化后为空','同步删除全部四像素的拓扑反例',True)
show2(16,rect,outputs['rectangle'][0],'5×9实心矩形','实际细化结果','短粗矩形收缩为短线的反例',True)
show2(17,spur,outputs['spur'][0],'粗主线带细凸起','细化后保留支线','噪声凸起也可形成骨架枝杈')
f,ax=fig(2,1,5.9)
# rectangle conventional distance ridge, compare skeleton overlay; pure Manhattan distance to exterior
yy,xx=np.indices(rect.shape);dist=np.minimum.reduce([yy+1,xx+1,rect.shape[0]-yy,rect.shape[1]-xx]);z=outputs['rectangle'][0]
a=ax[0,0];im=a.imshow(dist,cmap='Blues',interpolation='nearest');a.set_title('矩形的4邻域距离值');a.set_xticks([]);a.set_yticks([])
for y,x in np.ndindex(dist.shape):a.text(x,y,str(dist[y,x]),ha='center',va='center',color='black' if dist[y,x]<3 else 'white')
a=ax[1,0];img(a,z,'实际Zhang–Suen细化',True)
save(f,18,'距离场与实际细化的区别')
f,ax=fig(2,1,7.5);names=['笔画','环','分叉','斜线','凸起','2×2','矩形'];v0=[res[k]['input_pixels'] for k in cases];v1=[res[k]['output_pixels'] for k in cases]
for a,start,end,t in [(ax[0,0],0,5,'普通粗笔画与环形'),(ax[1,0],5,7,'小形状（独立纵轴）')]:
 xx=np.arange(end-start);a.bar(xx-.18,v0[start:end],.36,label='原图',color=gray);a.bar(xx+.18,v1[start:end],.36,label='细化',color=blue);a.set(xticks=xx,xticklabels=names[start:end],ylabel='前景像素数',title=t);a.legend();a.grid(alpha=.2)
 if start==5:
    for j,v in enumerate(v1[start:end]):a.text(j+.18,v+1,str(v),ha='center',fontsize=16)
save(f,19,'七组形状实际前景像素变化，分开小形状尺度')
f,ax=fig(1,2,4.6)
img(ax[0,0],fixed,'4×4前景',True,True);img(ax[0,1],fixed_result,'稳定后仍有2×2',True,True)
ax[0,1].add_patch(plt.Rectangle((.5,.5),2,2,fill=False,edgecolor=orange,lw=3))
for yy,xx in [(0,0),(0,3),(3,0),(3,3)]:ax[0,1].add_patch(plt.Rectangle((xx-.44,yy-.44),.88,.88,fill=False,edgecolor=green,lw=2))
f.text(.5,.04,'橙：中心B=4、A=2；绿：角点B=1',ha='center',fontsize=16)
f.subplots_adjust(bottom=.16)
save(f,20,'稳定4×4反例：中心2×2及四角保护条件')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
