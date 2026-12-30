from pathlib import Path
import numpy as np, json,csv,matplotlib,statistics
from collections import OrderedDict
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image
font_manager.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc').get_name(),'font.size':19,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
P=Path(__file__).parent;out=P/'assets';out.mkdir(exist_ok=True);meta=[]
def end(f,n,role):
 f.tight_layout(pad=1.1);p=out/f'{n:02d}.png';f.savefig(p,dpi=140,facecolor='white');plt.close(f)
 with Image.open(p) as im:meta.append({'path':f'assets/{p.name}','width':im.width,'height':im.height,'role':role,'type':'原创实验图','minimum_font_px':25})
def coords(n,mode,tile=8):
 if mode=='row':return [(r,c) for r in range(n) for c in range(n)]
 if mode=='col':return [(r,c) for c in range(n) for r in range(n)]
 return [(r,c) for R in range(0,n,tile) for C in range(0,n,tile) for c in range(C,min(n,C+tile)) for r in range(R,min(n,R+tile))]
def sim(n,mode,lines=64,ways=1,tile=8):
 sets=[OrderedDict() for _ in range(lines//ways)]; hits=[];blocks=[]
 for r,c in coords(n,mode,tile):
  b=(r*n+c)//16; bucket=sets[b%len(sets)];hit=b in bucket;hits.append(hit);blocks.append(b)
  if hit:bucket.move_to_end(b)
  else:
   if len(bucket)==ways:bucket.popitem(last=False)
   bucket[b]=None
 return np.array(hits),np.array(blocks)
row,brow=sim(64,'row');col,bcol=sim(64,'col')
fig,axs=plt.subplots(1,2,figsize=(7,4.8)); 
for ax,h,t in zip(axs,[row,col],['逐行','逐列']):
 ax.imshow(h.reshape(64,64),cmap='RdYlGn',vmin=0,vmax=1,interpolation='nearest');ax.set_title(f'{t}\n未命中{int((~h).sum())}次');ax.axis('off')
fig.suptitle('红：未命中；绿：命中');end(fig,1,'同一64×64数组冷缓存访问序列')
fig,ax=plt.subplots(figsize=(6,5));a=np.arange(16).reshape(4,4);ax.imshow(a,cmap='Blues',vmin=0,vmax=20)
for (i,j),v in np.ndenumerate(a):ax.text(j,i,str(v),ha='center',va='center',color='white' if v>9 else 'black',fontsize=23)
ax.set_title('行优先：格子编号即数组下标');ax.set(xticks=range(4),yticks=range(4),xlabel='列',ylabel='行');end(fig,2,'4×4线性地址布局')
fig,ax=plt.subplots(figsize=(7,3.6));ax.bar(np.arange(16),[1]*16,color='#245f89');ax.set(xticks=[0,3,7,11,15],xlabel='64字节缓存行内的4字节整数编号',yticks=[],title='一次装入一整行：16个整数');end(fig,3,'缓存行组成')
fig,axs=plt.subplots(2,1,figsize=(7,5.2));
for ax,seq,t in zip(axs,[brow,bcol],['逐行','逐列']):ax.step(range(32),seq[:32],where='post',lw=2.5);ax.set(xlabel='访问序号',ylabel='缓存行编号',title=t)
end(fig,4,'前32次访问所需块编号')
fig,ax=plt.subplots(figsize=(6,5));a=np.zeros((8,8));a[0,:]=1;a[1,0]=2;ax.imshow(a,cmap='viridis',vmin=0,vmax=3);ax.set_title('逐行：先走完第一行\n蓝=已访问，绿=下一格，紫=未访问');ax.set(xticks=range(8),yticks=range(8),xlabel='列',ylabel='行');end(fig,5,'行优先顺序网格')
fig,ax=plt.subplots(figsize=(6,5));a=np.zeros((8,8));a[:,0]=1;a[0,1]=2;ax.imshow(a,cmap='viridis',vmin=0,vmax=3);ax.set_title('逐列：先走完第一列\n蓝=已访问，绿=下一格，紫=未访问');ax.set(xticks=range(8),yticks=range(8),xlabel='列',ylabel='行');end(fig,6,'列优先顺序网格')
fig,ax=plt.subplots(figsize=(7,4.5));lines=np.arange(0,256,4);ax.scatter(lines,lines%64,c=np.arange(64)//16,cmap='tab10',s=55);ax.set(xlabel='内存缓存行编号',ylabel='映射到的缓存槽编号',title='第一列的64个不同块只占用16个槽');end(fig,7,'直接映射冲突位置')
fig,ax=plt.subplots(figsize=(7,4.5));ax.plot(np.arange(1,17),np.cumsum(~row[:16]),label='逐行',lw=3);ax.plot(np.arange(1,17),np.cumsum(~col[:16]),label='逐列',lw=3);ax.set(xlabel='访问次数',ylabel='累计未命中',title='刚开始的16次：1次对16次');ax.legend();end(fig,8,'未命中随访问累积')
fig,ax=plt.subplots(figsize=(7,4.5));sizes=[16,32,64,128,256];a=[int((~sim(64,'col',z,1)[0]).sum()) for z in sizes];b=[int((~sim(64,'col',z,z)[0]).sum()) for z in sizes];ax.plot(sizes,a,'o-',label='直接映射');ax.plot(sizes,b,'s-',label='全相联LRU');ax.set(xlabel='缓存槽总数',ylabel='逐列未命中',title='容量相同，映射方式也会改变结果');ax.legend();end(fig,9,'容量与相联度反例')
fig,ax=plt.subplots(figsize=(7,4.5));ways=[1,2,4,8,16,32,64];vals=[int((~sim(64,'col',64,w)[0]).sum()) for w in ways];ax.bar(list(map(str,ways)),vals,color='#245f89');ax.set(xlabel='每组路数（总64槽）',ylabel='逐列未命中',title='固定容量，增加每组可以容纳的块');end(fig,10,'固定容量相联度实算')
fig,ax=plt.subplots(figsize=(6,5));n=16;a=np.fromfunction(lambda y,x:(y//4)*4+x//4,(n,n));ax.imshow(a,cmap='tab20',interpolation='nearest');
for r in range(4):
 for c in range(4):ax.text(c*4+1.5,r*4+1.5,str(r*4+c),ha='center',va='center',color='black',bbox={'facecolor':'white','alpha':.8,'edgecolor':'none'},fontsize=20)
ax.set(xticks=[0,4,8,12,15],yticks=[0,4,8,12,15],xlabel='列',ylabel='行',title='依块编号顺序走，块内逐列');end(fig,11,'分块布局')
tiles=[2,4,8,16,32,64];tv=[int((~sim(64,'tile',64,1,tile=t)[0]).sum()) for t in tiles];fig,ax=plt.subplots(figsize=(7,4.6));ax.bar(list(map(str,tiles)),tv,color='#208775');ax.set(xlabel='方形块边长',ylabel='未命中次数',title='同一路映射缓存，块大小影响复用');end(fig,12,'分块尺寸模型结果')
fig,ax=plt.subplots(figsize=(7,4.6));ax.bar(['逐行','逐列'],[int((~row).sum())*64/1024,int((~col).sum())*64/1024],color=['#208775','#bb3d45']);ax.set(ylabel='模型装入量（KiB）',title='只读模型中，装入量=未命中×64字节');end(fig,13,'装入量，不是实测DRAM流量')
tim=list(csv.DictReader((P/'timings.csv').open()));rs=[int(t['ns'])/1e6 for t in tim if t['order']=='row'];cs=[int(t['ns'])/1e6 for t in tim if t['order']=='col'];fig,ax=plt.subplots(figsize=(7,4.5));ax.plot(range(7),rs,'o-',label='逐行');ax.plot(range(7),cs,'s-',label='逐列');ax.set(xlabel='交替测试轮次',ylabel='耗时（ms）',title='本云机真实C程序：7轮耗时');ax.legend();end(fig,14,'真实计时结果')
fig,ax=plt.subplots(figsize=(7,4));ax.bar(['逐行相邻','逐列相邻'],[4,4096*4],color=['#208775','#bb3d45']);ax.set(yscale='log',ylabel='相邻访问的字节距离（对数轴）',title='4096列的C整数数组：内层访问跨度');ax.text(0,4.5,'4 B',ha='center');ax.text(1,18000,'16384 B',ha='center');ax.set_ylim(.8,40000);end(fig,15,'实际程序步长差异')
data={'row_misses':int((~row).sum()),'col_misses':int((~col).sum()),'capacity':sizes,'direct':a if False else [int((~sim(64,'col',z,1)[0]).sum()) for z in sizes],'fully_assoc':b,'ways':ways,'way_misses':vals,'tiles':tiles,'tile_misses':tv,'row_ms':rs,'col_ms':cs,'median_row':statistics.median(rs),'median_col':statistics.median(cs),'checksum':list(set(t['checksum'] for t in tim))}
(P/'results.json').write_text(json.dumps(data,indent=2));(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2));print(data)
