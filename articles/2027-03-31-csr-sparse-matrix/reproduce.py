from pathlib import Path
import json,random
import numpy as np
import scipy
from scipy.sparse import csr_array,coo_array
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
base=Path(__file__).resolve().parent;assets=base/'assets';assets.mkdir(exist_ok=True)
A=np.array([[0,3,0,0,-2,0],[0,0,0,0,0,0],[5,0,0,7,0,-1],[0,0,4,0,0,0],[0,0,0,0,6,0]],dtype=np.float64)
x=np.array([2,-1,3,4,5,6],dtype=np.float64)
def compress(a):
 m,n=a.shape;data=[];ids=[];ptr=[0]
 for i in range(m):
  for j in range(n):
   if a[i,j]!=0:data.append(a[i,j]);ids.append(j)
  ptr.append(len(data))
 return np.array(data,dtype=np.float64),np.array(ids,dtype=np.int32),np.array(ptr,dtype=np.int32)
def mv(data,ids,ptr,x):
 y=np.zeros(len(ptr)-1,dtype=np.float64);steps=0;trace=[]
 for r in range(len(y)):
  row=[]
  for p in range(ptr[r],ptr[r+1]):
   z=data[p]*x[ids[p]];y[r]+=z;steps+=1;row.append([int(p),int(ids[p]),float(data[p]),float(x[ids[p]]),float(z),float(y[r])])
  trace.append(row)
 return y,steps,trace
d,j,p=compress(A);B=csr_array((d,j,p),shape=A.shape);y,ops,trace=mv(d,j,p,x)
assert np.array_equal(B.toarray(),A) and np.array_equal(y,A@x) and np.array_equal(y,B@x)
assert [int(v) for v in p]==[0,2,2,5,6,7] and ops==7
# Valid raw CSR can be unsorted, have duplicates and explicit zeros.
raw=csr_array((np.array([2.,5.,-2.,0.]),np.array([3,1,3,0],np.int32),np.array([0,4],np.int32)),shape=(1,5))
def snap(s):return dict(data=s.data.tolist(),indices=s.indices.tolist(),indptr=s.indptr.tolist(),nnz=int(s.nnz),canonical=bool(s.has_canonical_format),dense=s.toarray().tolist())
raw_s=snap(raw);raw.sort_indices();sort_s=snap(raw);raw.sum_duplicates();merge_s=snap(raw);raw.eliminate_zeros();zero_s=snap(raw);assert raw_s['dense']==zero_s['dense']
new=A.copy();new[1,2]=9;nd,nj,np_=compress(new)
rng=random.Random(20270331);rnd=[]
for i in range(180):
 m=rng.randrange(0,21);n=rng.randrange(0,21);prob=rng.choice([0,.08,.35,.8,1.]);a=np.zeros((m,n),dtype=np.float64)
 for r in range(m):
  for c in range(n):
   if rng.random()<prob:a[r,c]=rng.choice([-9,-5,-2,1,3,8])
 xx=np.array([rng.randrange(-8,9) for _ in range(n)],dtype=np.float64)
 dd,jj,pp=compress(a);ss=csr_array((dd,jj,pp),shape=a.shape)
 yy,count,tt=mv(dd,jj,pp,xx)
 # independent literal dot-products with Python integer arithmetic
 ref=[sum(int(a[r,c])*int(xx[c]) for c in range(n)) for r in range(m)]
 assert np.array_equal(ss.toarray(),a) and np.array_equal(yy,ref) and np.array_equal(yy,ss@xx)
 rnd.append(dict(rows=m,cols=n,prob=prob,nnz=len(dd),empty_rows=int(sum(pp[1:]==pp[:-1])),output_checks=m,multiply_count=count))
# raw buffer bytes: fixed 1000x1000 with known exact stored counts, explicit arrays.
sweep=[]
for k in [0,1000,10000,50000,100000,250000,500000,650000,666000,750000,1000000]:
 m=n=1000
 # fill first k row-major positions merely for byte accounting
 pp=np.minimum(np.arange(m+1,dtype=np.int32)*n,k)
 jj=np.arange(k,dtype=np.int32)%n;dd=np.ones(k,dtype=np.float64);s=csr_array((dd,jj,pp),shape=(m,n))
 assert s.indices.dtype==np.int32 and s.indptr.dtype==np.int32
 sweep.append(dict(nnz=k,density=k/(m*n),csr=int(s.data.nbytes+s.indices.nbytes+s.indptr.nbytes),dense=m*n*8,coo=k*16,multiplications=k,dense_mult=m*n))
# work row distributions same shape and nnz; illustrative gather location distances.
D1=np.zeros((8,32));D2=D1.copy()
for r in range(8):
 D1[r,r:r+4]=1
 D2[r,[0,10,20,31]]=1
dist=[]
for a in [D1,D2]:
 dd,jj,pp=compress(a)
 dist.append({'nnz':len(dd),'within_row_adjacent_index_gap':int(sum(abs(int(jj[k+1])-int(jj[k])) for r in range(8) for k in range(pp[r],pp[r+1]-1)))})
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
 meta.append(dict(path='assets/'+path.name,type='原创稀疏矩阵实验/教学图',role=role,width=w,height=h,minimum_font_px=23))
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def box(a,x,y,w,h,s,c=gray,tc='black'):
 a.add_patch(Rectangle((x,y),w,h,fc=c,ec='white'));text(a,x+w/2,y+h/2,s,ha='center',va='center',color=tc)
def matrix(ax,a,sel=None,labels=True):
 m,n=a.shape;ax.set_xlim(-.65,n+.15);ax.set_ylim(m+.05,-.65);ax.set_aspect('equal');ax.axis('off')
 for r in range(m):
  for c in range(n):
   v=a[r,c];fc=blue if v else gray
   if sel is not None and r==sel:fc=orange if v else '#f4e7d8'
   box(ax,c,r,.94,.94,str(int(v)) if labels else '',fc,'white' if v else '#697b80')
  if labels:text(ax,-.23,r+.45,str(r),ha='center',va='center')
 if labels:
  for c in range(n):text(ax,c+.45,-.25,str(c),ha='center')
def strip(ax,arr,y,colors=None,label=None,w=.93):
 for i,v in enumerate(arr):box(ax,i,y,w,.64,str(int(v)),colors[i] if colors else blue,'white' if not colors or colors[i]!=gray else 'black')
 if label:text(ax,-.23,y+.32,label,ha='right',va='center')
f,a=fg('同一矩阵的数组缓冲区：240B对108B');a.barh([0,1],[108,240],color=[green,blue]);a.set_xlim(0,275);a.set_yticks([0,1],['CSR三数组','稠密值数组'],fontproperties=font);a.set_xlabel('字节')
for i,v in enumerate([108,240]):text(a,v+4,i,str(v),va='center')
save(f,1,'实际float64/32位索引5×6示例字节数，排除对象开销')
f,a=fg('五行六列：只有7个非零元素',(7.2,5.5));matrix(a,A);save(f,2,'5×6原始矩阵及行列从0编号')
f,a=fg('先保留数值：按行依次抄出',(7.2,3.2));a.axis('off');a.set_xlim(-.1,7.1);a.set_ylim(0,1.8);strip(a,d,.65,[blue,blue,green,green,green,orange,purple]);save(f,3,'按行压缩出的七个data数值，颜色表示来源行')
f,a=fg('数值之外，还需要对应的列号',(7.2,4.1));a.axis('off');a.set_xlim(-1.8,7.1);a.set_ylim(0,2.2);strip(a,d,1.35,label='data');strip(a,j,.38,[green]*7,label='indices');save(f,4,'两个平行数组同一下标分别对应值及列号')
f,a=fg('行与行之间的分界位置',(7.2,4.3));a.axis('off');a.set_xlim(-.55,7.5);a.set_ylim(0,2.9);strip(a,d,1.4,[blue,blue,green,green,green,orange,purple])
for z,l in [(0,'0'),(2,'2'),(5,'5'),(6,'6'),(7,'7')]:
 a.axvline(z,ymin=.26,ymax=.73,color=dark,ls='--',lw=1);text(a,z,2.23,l,ha='center')
text(a,1,.9,'行0',ha='center');text(a,3.5,.9,'行2',ha='center');text(a,5.5,.9,'行3',ha='center');text(a,6.6,.9,'行4',ha='center');text(a,2,.35,'行1为空，边界2重复',ha='center',color=orange);save(f,5,'行在压缩data中的开始/结束边界，行1空段')
f,a=fg('indptr：5行需要6个边界',(7.2,3.7));a.axis('off');a.set_xlim(-.1,6.15);a.set_ylim(0,2.25);strip(a,p,.7,[blue,orange,orange,blue,blue,blue])
for i in range(6):text(a,i+.46,1.65,str(i),ha='center')
text(a,2.0,.22,'两个相同的2 = 空行',ha='center',color=orange);save(f,6,'实际行指针[0,2,2,5,6,7]及重复边界解释')
f,a=fg('找第2行：切片[2,5)',(7.2,3.8));a.axis('off');a.set_xlim(-1.65,7.1);a.set_ylim(0,2.3);cl=[gray,gray,green,green,green,gray,gray];strip(a,d,1.32,cl,'data');strip(a,j,.37,cl,'列号');save(f,7,'从indptr得出第2行对应三项及列索引')
f,a=fg('矩阵向量乘法：只访问需要的列',(7.2,4.2));a.axis('off');a.set_xlim(-.3,6.3);a.set_ylim(0,3)
for i,v in enumerate(x):
 box(a,i+.05,2.05,.9,.7,str(int(v)),orange if i in j[2:5] else gray,'white' if i in j[2:5] else 'black');text(a,i+.5,2.85,str(i),ha='center')
for i,(c,val) in enumerate(zip(j[2:5],d[2:5])):
 text(a,c+.5,.65,f'×{int(val)}',ha='center',color=blue);a.annotate('',(c+.5,1.93),(c+.5,.98),arrowprops=dict(arrowstyle='->',color=blue,lw=2))
save(f,8,'第2行三项依据实际indices聚集向量x[0],x[3],x[5]')
f,a=fg('第2行的三次累加');z=[v[5] for v in trace[2]];a.plot(range(4),[0]+z,'-o',c=green,lw=3);a.set_xticks(range(4),['初值','+10','+28','-6'],fontproperties=font);a.set_ylabel('累加值');a.set_ylim(-2,45)
for i,v in enumerate([0]+z):text(a,i,v+2,str(int(v)),ha='center')
save(f,9,'第2行实际乘积10、28、-6及累加值32')
f,a=fg('5个输出：空行自然返回0',(7.2,3.5));a.axis('off');a.set_xlim(0,5.15);a.set_ylim(0,2.4);strip(a,y,1,[blue,orange,green,blue,blue])
for i in range(5):text(a,i+.46,1.95,f'行{i}',ha='center')
save(f,10,'实际矩阵向量乘积[-13,0,32,12,30]')
f,a=fg('模型乘法次数：30项对7项');a.bar([0,1],[A.size,ops],color=[blue,green]);a.set_xticks([0,1],['逐格密集计算','CSR存储项'],fontproperties=font);a.set_ylabel('乘法次数');a.set_ylim(0,36);text(a,0,31,'30',ha='center');text(a,1,8,'7',ha='center');save(f,11,'直接密集逐格算法与实际CSR例程的乘法次数，不是耗时')
f,a=fg('合法CSR可能还没整理：排序、合并、去零',(7.2,4.8));a.axis('off');a.set_xlim(-2.15,4.2);a.set_ylim(0,4.4)
for i,(s,label) in enumerate([(raw_s,'原始'),(sort_s,'排序'),(merge_s,'合并重复'),(zero_s,'去显式零')]):
 yy=3.35-i*.94
 for k,(col,v) in enumerate(zip(s['indices'],s['data'])):box(a,k,yy,.95,.7,f'{col}:{int(v)}',orange if v==0 else blue,'white')
 text(a,-.16,yy+.35,label,ha='right',va='center')
save(f,12,'SciPy真实原始CSR经排序、合并重复、显式零删除，各格列号:值')
f,a=fg('插入一个新元素，后续行指针需要调整',(7.2,4.5));a.axis('off');a.set_xlim(-1.4,8.15);a.set_ylim(0,3.3);strip(a,d,2.3,label='原data');strip(a,nd,1.4,[blue,blue,orange,blue,blue,blue,blue,blue],label='新data');text(a,3.5,.68,'原ptr：0  2  2  5  6  7',ha='center');text(a,3.5,.21,'新ptr：0  2  3  6  7  8',ha='center',color=orange);save(f,13,'空行插入9后实际压缩数组及指针变化（橙新项、蓝已有项）')
f,a=fg('相同矩阵大小，稀疏度决定字节账');dens=[r['density']*100 for r in sweep];a.plot(dens,[r['csr']/1e6 for r in sweep],'-o',c=green,label='CSR三数组');a.plot(dens,[r['dense']/1e6 for r in sweep],color=blue,ls='--',label='稠密值数组');a.set_xlabel('非零占比（%）');a.set_ylabel('MB（十进制）');a.legend(prop=font,loc='upper left');save(f,14,'1000×1000实建不同k的CSR raw nbytes及稠密值数组模型')
f,a=fg('50%非零与100%非零的缓冲区账单',(7.2,4.8));rs=[sweep[6],sweep[-1]];xx=np.arange(2);w=.28
a.bar(xx-w,[r['dense']/1e6 for r in rs],w,label='稠密',color=blue);a.bar(xx,[r['csr']/1e6 for r in rs],w,label='CSR',color=green);a.bar(xx+w,[r['coo']/1e6 for r in rs],w,label='COO模型',color=orange);a.set_xticks(xx,['50%','100%']);a.set_ylabel('MB（十进制）');a.legend(prop=font);save(f,15,'固定float64、int32下密度50%/100%的实际CSR字节与dense/COO模型')
f,a=plt.subplots(1,2,figsize=(7.2,4.1),layout='constrained')
for ax,z,t in [(a[0],D1,'局部集中'),(a[1],D2,'列索引分散')]:
 ax.imshow(z,cmap=matplotlib.colors.ListedColormap([gray,blue]),vmin=0,vmax=1,interpolation='nearest',aspect='auto');ax.set_title(t,fontproperties=font);ax.set_xlabel('32列');ax.set_ylabel('8行')
save(f,16,'同shape和nnz的两组矩阵，但实际行内列索引间隔24 vs248')
f,a=fg('同一随机测试中的覆盖情况');vals=[sum(r['output_checks'] for r in rnd),sum(r['empty_rows'] for r in rnd)];a.bar([0,1],vals,color=[green,orange]);a.set_xticks([0,1],['输出元素核对数','空行数（子集）'],fontproperties=font);a.set_ylim(0,max(vals)*1.18)
for i,z in enumerate(vals):text(a,i,z+35,str(z),ha='center')
save(f,17,'180组随机含零维矩阵的实际输出核对及空行数量')
# An undirected tiny graph adjacency graph with edges (0,1),(0,2),(2,3) and isolated4.
E=np.zeros((5,5))
for u,v in [(0,1),(0,2),(2,3)]:E[u,v]=E[v,u]=1
ed,ei,ep=compress(E)
f,a=plt.subplots(1,2,figsize=(7.2,4.4),layout='constrained');a[0].axis('off');a[0].set_xlim(-.3,3.3);a[0].set_ylim(-.3,3)
loc=[(0,1.2),(1.4,2.4),(1.4,.3),(2.8,.3),(2.8,2.4)]
for u,v in [(0,1),(0,2),(2,3)]:a[0].plot([loc[u][0],loc[v][0]],[loc[u][1],loc[v][1]],c=blue,lw=3)
for i,(u,v) in enumerate(loc):a[0].scatter(u,v,s=330,c=green if i!=4 else orange,zorder=5);a[0].text(u,v,str(i),ha='center',va='center',color='white',zorder=6)
a[0].set_title('无向小图',fontproperties=font);matrix(a[1],E);a[1].set_title('邻接矩阵',fontproperties=font);save(f,18,'原创5点无向图、实际邻接矩阵，孤立点4空行')
res={'scipy':scipy.__version__,'A':A.tolist(),'x':x.tolist(),'data':d.tolist(),'indices':j.tolist(),'indptr':p.tolist(),'y':y.tolist(),'trace':trace,'ops':ops,'bytes':{'dense':A.nbytes,'data':d.nbytes,'indices':j.nbytes,'indptr':p.nbytes},'raw_stages':{'raw':raw_s,'sorted':sort_s,'merged':merge_s,'zero_removed':zero_s},'insert':{'data':nd.tolist(),'indices':nj.tolist(),'indptr':np_.tolist()},'sweep':sweep,'dist':dist,'random':rnd,'seed':20270331,'graph':{'matrix':E.tolist(),'data':ed.tolist(),'indices':ei.tolist(),'indptr':ep.tolist()}}
(base/'results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print({k:v for k,v in res.items() if k not in ('random','trace','sweep')},'random rows',sum(r['output_checks'] for r in rnd),'empty',sum(r['empty_rows'] for r in rnd),'nnz',sum(r['nnz'] for r in rnd))
