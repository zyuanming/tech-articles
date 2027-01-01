"""Two-pass labeling of synthetic binary masks; independent flood traversal oracle."""
from pathlib import Path
from collections import deque
import itertools,json,os
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import ListedColormap,BoundaryNorm
from matplotlib.patches import Rectangle
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
D4=[(-1,0),(0,-1),(1,0),(0,1)];D8=D4+[(-1,-1),(-1,1),(1,-1),(1,1)]
PREV={4:[(-1,0),(0,-1)],8:[(-1,-1),(-1,0),(-1,1),(0,-1)]}
class Union:
 def __init__(self):self.parent=[0];self.size=[0];self.merges=0
 def new(self):
    i=len(self.parent);self.parent.append(i);self.size.append(1);return i
 def find(self,x):
    while self.parent[x]!=x:
        self.parent[x]=self.parent[self.parent[x]];x=self.parent[x]
    return x
 def union(self,a,b):
    a=self.find(a);b=self.find(b)
    if a==b:return False
    if self.size[a]<self.size[b]:a,b=b,a
    self.parent[b]=a;self.size[a]+=self.size[b];self.merges+=1;return True
def summarize(s):
 a,x0,y0,x1,y1,sx,sy=s
 return {'area':a,'bbox':[x0,y0,x1+1,y1+1],'sum_x':sx,'sum_y':sy,'centroid':[sx/a,sy/a]}
def ccl(mask,conn=4,trace=False):
 a=np.asarray(mask)
 if a.ndim!=2 or not np.all((a==0)|(a==1)) or conn not in PREV:raise ValueError('2D binary mask, connectivity 4 or 8')
 h,w=a.shape;lab=np.zeros((h,w),np.int64);sets=Union();events=[]
 for y in range(h):
    for x in range(w):
        if not a[y,x]:continue
        seen={int(lab[y+dy,x+dx]) for dy,dx in PREV[conn] if 0<=y+dy<h and 0<=x+dx<w and lab[y+dy,x+dx]>0}
        if not seen:lab[y,x]=sets.new()
        else:
            c=min(seen);lab[y,x]=c
            for t in sorted(seen):
                if sets.union(c,t) and trace:events.append({'pixel':[x,y],'pair':[c,t],'parent':sets.parent.copy()})
 pre=lab.copy() if trace else None
 roots=[sets.find(i) for i in range(1,len(sets.parent))]
 ids={};stats={}
 for y in range(h):
    for x in range(w):
        if not lab[y,x]:continue
        root=roots[int(lab[y,x])-1]
        if root not in ids:ids[root]=len(ids)+1
        k=ids[root];lab[y,x]=k
        if k not in stats:stats[k]=[0,x,y,x,y,0,0]
        z=stats[k];z[0]+=1;z[1]=min(z[1],x);z[2]=min(z[2],y);z[3]=max(z[3],x);z[4]=max(z[4],y);z[5]+=x;z[6]+=y
 return lab,{k:summarize(v) for k,v in stats.items()},{'provisional_count':len(roots),'merges':sets.merges,'roots':roots,'root_to_id':ids,'events':events},pre
def bfs(a,conn):
 h,w=a.shape;lab=np.zeros((h,w),np.int64);stats={};k=0
 for y in range(h):
    for x in range(w):
        if not a[y,x] or lab[y,x]:continue
        k+=1;lab[y,x]=k;q=deque([(y,x)]);xs=[];ys=[]
        while q:
            yy,xx=q.popleft();xs.append(xx);ys.append(yy)
            for dy,dx in (D4 if conn==4 else D8):
                ny,nx=yy+dy,xx+dx
                if 0<=ny<h and 0<=nx<w and a[ny,nx] and not lab[ny,nx]:
                    lab[ny,nx]=k;q.append((ny,nx))
        area=len(xs);stats[k]={'area':area,'bbox':[min(xs),min(ys),max(xs)+1,max(ys)+1],'sum_x':sum(xs),'sum_y':sum(ys),'centroid':[sum(xs)/area,sum(ys)/area]}
 return lab,stats
HAND=np.array([[0,1,0,0,1,0,0,0],[0,1,0,0,1,0,0,0],[0,1,0,0,1,0,1,1],[0,1,0,0,1,0,0,0],[0,1,1,1,1,0,0,0],[0,0,0,0,0,0,0,1]],bool)
hl,hs,hm,hp=ccl(HAND,4,True)
assert hm['provisional_count']==4 and hm['merges']==1 and hs[1]=={'area':12,'bbox':[1,0,5,5],'sum_x':30,'sum_y':28,'centroid':[2.5,28/12]}
# independent exact row-major BFS labels + statistics at varied shape
ex=0;px=0;random_cases=0;stat_count=0;test_hist={4:{},8:{}}
for h,w in [(3,4),(4,4)]:
 for bits in range(1<<(h*w)):
    a=np.array([(bits>>i)&1 for i in range(h*w)],bool).reshape(h,w)
    for conn in [4,8]:
        l,s,m,_=ccl(a,conn);r,rs=bfs(a,conn)
        assert np.array_equal(l,r) and s==rs and len(s)==m['provisional_count']-m['merges']
        assert sum(v['area'] for v in s.values())==int(a.sum())
        assert m['provisional_count']<=((h*w+1)//2 if conn==4 else ((h+1)//2)*((w+1)//2))
        ex+=1;px+=a.size;stat_count+=len(s)
        if (h,w)==(4,4):test_hist[conn][len(s)]=test_hist[conn].get(len(s),0)+1
rng=np.random.default_rng(727);random_px=0
for _ in range(180):
 h,w=map(int,rng.integers(1,41,size=2));a=rng.random((h,w))<rng.uniform(.01,.99)
 for conn in (4,8):
    l,s,m,_=ccl(a,conn);r,rs=bfs(a,conn);assert np.array_equal(l,r) and s==rs and len(s)==m['provisional_count']-m['merges']
    assert sum(z['area'] for z in s.values())==int(a.sum())
    assert m['provisional_count']<=((h*w+1)//2 if conn==4 else ((h+1)//2)*((w+1)//2))
    random_cases+=1;random_px+=a.size;stat_count+=len(s)
for a,c in [(np.zeros(3),4),(np.array([[2]]),4),(np.array([[np.nan]]),8),(np.ones((2,2)),5)]:
 try:ccl(a,c)
 except ValueError:pass
 else:raise AssertionError('invalid input')
assert ccl(np.zeros((0,3)),4)[0].shape==(0,3)
assert ccl(np.zeros((3,3)),4)[1]=={} and ccl(np.ones((3,3)),8)[1][1]['area']==9
# Synthetic geometric input and threshold-dependent bridges. No photographs.
Y,X=np.indices((96,144));mask=np.zeros_like(X,bool)
mask|=(X-28)**2+(Y-25)**2<=15**2
mask|=((X>=70)&(X<100)&(Y>=9)&(Y<36))
mask|=((X-111)**2+(Y-69)**2<=19**2)&((X-111)**2+(Y-69)**2>=10**2)
mask|=((X>=14)&(X<=23)&(Y>=52)&(Y<=79))|((X>=23)&(X<=51)&(Y>=72)&(Y<=79))
mask[45,59]=True;mask[83,71]=True;mask[84,72]=True
ml,ms,mm,mp=ccl(mask,4,True);ml8,ms8,mm8,_=ccl(mask,8)
gray_image=0.12+0.62*np.exp(-((X-45)**2+(Y-48)**2)/(2*15**2))+0.66*np.exp(-((X-95)**2+(Y-48)**2)/(2*15**2))
gray_image=np.clip(gray_image,0,1)
thresholds=[.35,.5,.7];th=[]
for t in thresholds:
 m=gray_image>=t;l,s,meta,_=ccl(m,8);th.append((m,l,s,meta))
# exact checkerboard + spaced grid maxima
cy,cx=np.indices((7,9));check=(cy+cx)%2==0;spaced=(cy%2==0)&(cx%2==0)
check4=ccl(check,4);check8=ccl(check,8);sp8=ccl(spaced,8)
assert check4[2]['provisional_count']==32 and sp8[2]['provisional_count']==20
diag=np.eye(4,dtype=bool);d4=ccl(diag,4);d8=ccl(diag,8)
# U shape partial scan snapshots before join
partial=hp.copy();partial[4:,]=0
# label chain example three separate vertical starts connected in two bridge rows
chain=np.array([[1,0,1,0,1],[1,1,1,0,1],[0,0,1,1,1]],bool);cl,cs,cm,cp=ccl(chain,4,True);assert cm['merges']==2 and len(cs)==1
res={'hand':{'mask':HAND.astype(int).tolist(),'provisional':hp.tolist(),'final':hl.tolist(),'metadata':hm,'stats':hs},'synthetic':{'shape':list(mask.shape),'stats4':ms,'stats8':ms8,'meta4':mm,'meta8':mm8},'threshold':[{ 'threshold':t,'count':len(z[2]),'areas':[s['area'] for s in z[2].values()],'foreground':int(z[0].sum())} for t,z in zip(thresholds,th)],'checker':{'shape':[7,9],'checker4':check4[2]['provisional_count'],'checker8':check8[2]['provisional_count'],'checker8_final':len(check8[1]),'spaced8':sp8[2]['provisional_count']},'oracle':{'exhaustive_cases':ex,'exhaustive_pixel_checks':px,'random_cases':random_cases,'random_pixel_checks':random_px,'component_statistics_checks':stat_count,'invalid_rejections':4,'4x4_components_histogram':test_hist}}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
FONT=os.getenv('CCL_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':15,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
META=[];blue='#3478a8';orange='#ca603d';green='#42836f';gray='#78889b'
PAL=['#172333','#397daf','#d1673d','#42a182','#ba78c9','#d9b84d','#558f95','#945762']
def fig(r=1,c=1,h=4.7):return plt.subplots(r,c,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
 f.tight_layout(pad=.7);p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
 with Image.open(p) as im:META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创二值图、标签与实际统计图','width':im.width,'height':im.height,'minimum_font_px':33})
def label_img(a,z,title,grid=False,num=False):
 z=np.asarray(z);mapped=np.where(z==0,0,1+(z-1)%(len(PAL)-1))
 a.imshow(mapped,cmap=ListedColormap(PAL),vmin=0,vmax=len(PAL)-1,interpolation='nearest');a.set_title(title);a.set_xticks([]);a.set_yticks([])
 if grid:
    h,w=z.shape;a.set_xticks(np.arange(-.5,w,1),minor=True);a.set_yticks(np.arange(-.5,h,1),minor=True);a.grid(which='minor',c='#a6b1bd',lw=1);a.tick_params(which='minor',length=0)
 if num:
    for y,x in np.ndindex(z.shape):a.text(x,y,str(z[y,x]),ha='center',va='center',fontsize=16,color='white')
def mask_img(a,z,title):a.imshow(z,cmap='gray',vmin=0,vmax=1,interpolation='nearest');a.set_title(title);a.axis('off')
def annotate_large(a):
 for k,s in ms.items():
    x,y=s['centroid']
    if k==1:tx,ty=78,16
    elif k==2:tx,ty=21,18
    elif k==4:tx,ty=111,56
    elif k==3:tx,ty=65,35
    elif k==6:tx,ty=57,79
    elif k==7:tx,ty=83,92
    elif k==5:tx,ty=30,62
    else:tx,ty=x,y
    if k in (3,6,7):
        a.annotate(str(k),(x,y),xytext=(tx,ty),textcoords='data',color='white',fontsize=13,ha='center',va='center',arrowprops={'arrowstyle':'->','color':'#ffec87','lw':1.1},bbox={'facecolor':PAL[0],'edgecolor':'none','pad':1})
    else:a.text(tx,ty,str(k),color='white',ha='center',va='center',fontsize=16,bbox={'facecolor':PAL[0],'alpha':.8,'edgecolor':'none','pad':1})
f,ax=fig(2,1,6.6);mask_img(ax[0,0],mask,'原创二值图案');label_img(ax[1,0],ml,'4连通组件：不同编号着色');annotate_large(ax[1,0]);save(f,1,'原创形状实际标记出的连通区域')
f,ax=fig(1,2,4.0)
label_img(ax[0,0],d4[0],'4连通：4块',True,True);label_img(ax[0,1],d8[0],'8连通：1块',True,True);save(f,2,'对角线图案在两种邻接规则下实际标签')
f,ax=fig(h=4.9);a=ax[0,0];label_img(a,HAND.astype(int),'6行8列输入：1为前景',True,True);a.set_xticks(range(8));a.set_yticks(range(6));a.set_xlabel('列 x');a.set_ylabel('行 y');save(f,3,'贯穿桥形手算输入及坐标')
f,ax=fig(1,2,4.0)
for a,conn in zip(ax.flat,[4,8]):
 z=np.zeros((3,3),int);z[1,1]=2
 for dy,dx in PREV[conn]:z[1+dy,1+dx]=1
 label_img(a,z,f'{conn}连通扫描前邻居',True)
 a.text(1,1,'P',ha='center',va='center',color='white',fontsize=18)
 for dy,dx in PREV[conn]:a.text(1+dx,1+dy,'查询',ha='center',va='center',color='white',fontsize=14)
f.text(.5,.015,'深色：本轮不查询（不等于未访问）',ha='center',fontsize=15)
save(f,4,'逐行扫描需检查的已访问邻居集合')
f,ax=fig(h=4.8);a=ax[0,0];label_img(a,partial,'扫描到第3行结束：三组临时编号',True,True);a.add_patch(Rectangle((-.5,3.5),8,2,facecolor='#a6afb7',edgecolor='none',zorder=4));a.text(3.5,4.5,'第4、5行尚未扫描',ha='center',va='center',fontsize=16,zorder=5);a.axhline(3.5,c=orange,lw=3,zorder=6);save(f,5,'尚未扫描桥形底部时临时标签彼此分离')
f,ax=fig(h=4.8);a=ax[0,0];label_img(a,hp,'完整第一遍：1与2已有等价关系',True,True);a.add_patch(Rectangle((3.5,3.5),1,1,fill=False,edgecolor='#ffec87',lw=3));save(f,6,'桥点(x4,y4)遇到来自上方和左方的两标签')
f,ax=fig(h=4.6);a=ax[0,0];a.axis('off');a.set(xlim=(0,10),ylim=(0,5))
for x,t in [(1.5,'1'),(4,'2'),(6.5,'3'),(9,'4')]:a.scatter(x,3.7,s=1100,c=blue);a.text(x,3.7,t,ha='center',va='center',color='white')
a.annotate('',xy=(1.8,3.45),xytext=(3.7,3.45),arrowprops={'arrowstyle':'->','color':orange,'lw':3})
a.text(2.75,2.7,'2等价于1',ha='center');a.text(7.65,2.7,'3、4各自独立',ha='center');a.text(5,1.4,'四个临时集合 − 一次有效合并 = 三个组件',ha='center',fontsize=16);save(f,7,'临时标签并查集只记录等价关系')
f,ax=fig(2,1,7.9);label_img(ax[0,0],hp,'第一遍临时标签',True,True);label_img(ax[1,0],hl,'第二遍最终编号',True,True);save(f,8,'同一图中全部临时标签统一替换根的连续编号')
f,ax=fig(2,1,5.8);label_img(ax[0,0],cp,'临时标签1、2、3',True,True);label_img(ax[1,0],cl,'间接等价全部合并为1',True,True);save(f,9,'两次桥接产生1等价2等价3的传递关系')
f,ax=fig(h=4.9);a=ax[0,0];label_img(a,hl,'组件1的最小轴对齐包围盒',True,True);a.add_patch(Rectangle((.5,-.5),4,5,fill=False,edgecolor='#ffec87',lw=3));a.scatter([2.5],[28/12],c='#ffec87',marker='+',s=150,lw=2);a.set_xticks(range(8));a.set_yticks(range(6));a.set_xlabel('x');a.set_ylabel('y');save(f,10,'U形组件包围盒和面积质心实际位置')
f,ax=fig(h=4.9);a=ax[0,0];label_img(a,hl,'质心不一定在前景内部',True,True)
for k,s in hs.items():x,y=s['centroid'];a.scatter(x,y,c='#ffec87',marker='+',s=135,lw=2);a.text(x+.23 if k!=3 else x-.62,y+.30 if k!=3 else y-.33,f'C{k}',fontsize=13,color='#ffec87',bbox={'facecolor':PAL[0],'alpha':.75,'pad':.6,'edgecolor':'none'})
save(f,11,'各组件真实质心及U形质心落在空白处')
f,ax=fig(2,1,6.9);label_img(ax[0,0],ml,'所有4连通组件');annotate_large(ax[0,0]);a=ax[1,0];label_img(a,ml,'实际外接矩形和质心')
for k,s in ms.items():
 x0,y0,x1,y1=s['bbox'];a.add_patch(Rectangle((x0-.5,y0-.5),x1-x0,y1-y0,fill=False,edgecolor='#ffec87',lw=1.5));a.scatter(*s['centroid'],marker='+',c='#ffec87',s=80,lw=1.5)
annotate_large(a)
save(f,12,'大图各组件面积统计的几何定位')
f,ax=fig(h=4.6);a=ax[0,0];a.bar(list(ms),[s['area'] for s in ms.values()],color=blue);a.set(title='原创图4连通组件实际面积',xlabel='最终组件编号',ylabel='面积（像素数）');a.set_xticks(list(ms));a.set_ylim(0,930);a.grid(axis='y',alpha=.2);
for k,s in ms.items():a.text(k,s['area']+16,str(s['area']),ha='center',fontsize=15)
save(f,13,'同一图按实际面积统计各个组件')
f,ax=fig(1,2,4.3);label_img(ax[0,0],ml[81:87,69:75],'4连通：局部编号6、7',True,True);label_img(ax[0,1],ml8[81:87,69:75],'8连通：局部同编号6',True,True);save(f,14,'大图右下斜接触局部实际标签因连通定义而合并')
f,ax=fig(2,1,6.7);label_img(ax[0,0],check4[0],'7×9棋盘：4连通32个组件',True,True);label_img(ax[1,0],sp8[0],'隔行隔列：8连通20个组件',True,True);save(f,15,'两种连通下临时标签最坏格子排列')
f,ax=fig(h=4.8);a0=ax[0,0];a0.imshow(gray_image,cmap='gray',vmin=0,vmax=1);a0.set_title('人造灰度：两个相邻亮斑');a0.axis('off');save(f,16,'同一人工灰度源图，低亮度间隔影响阈值')
f,ax=fig(3,1,9.0)
for aa,t,zz in zip(ax.flat,thresholds,th):label_img(aa,zz[1],f'阈值{t:g}：{len(zz[2])}个组件')
save(f,17,'改变阈值导致连接或分离的真实标签对照')
f,ax=fig();a0=ax[0,0];cnt=[]
for t in np.linspace(.2,.78,30):cnt.append(len(ccl(gray_image>=t,8)[1]))
a0.step(np.linspace(.2,.78,30),cnt,where='mid',c=blue);a0.scatter(thresholds,[len(z[2]) for z in th],c=orange);a0.set(title='同一灰度图的阈值与组件数量',xlabel='阈值（0至1灰度）',ylabel='组件个数',yticks=[0,1,2,3],ylim=(0,3));a0.grid(alpha=.2);save(f,18,'阈值扫描实际组件数变化')
f,ax=fig(h=4.8);a0=ax[0,0];a0.axis('off');a0.set(xlim=(0,10),ylim=(0,5))
for y,t,c in [(4,'扫描：先给临时编号',blue),(2.55,'并查集：合并等价编号',green),(1.1,'再次扫描：统一编号并统计',orange)]:
 a0.add_patch(Rectangle((1,y),8,.75,facecolor='white',edgecolor=c,lw=2));a0.text(5,y+.375,t,ha='center',va='center')
 if y>2:a0.annotate('',xy=(5,y-.65),xytext=(5,y),arrowprops={'arrowstyle':'->','color':gray})
save(f,19,'双趟扫描与等价表的整体数据流程')
f,ax=fig(h=4.8);a0=ax[0,0];ks=np.arange(9)
for c,off,col in [(4,-.18,blue),(8,.18,orange)]:
 a0.bar(ks+off,[test_hist[c].get(int(k),0) for k in ks],.36,color=col,label=f'{c}连通')
a0.set(xticks=ks,xlabel='组件数（不含背景）',ylabel='4×4输入掩膜数',title='全部65536种4×4输入的组件数分布');a0.legend();a0.grid(axis='y',alpha=.2)
save(f,20,'全部4×4二值掩膜实际连通组件数量分布')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
