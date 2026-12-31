from pathlib import Path
import hashlib,json,math
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle,Circle
base=Path(__file__).resolve().parent;assets=base/'assets';assets.mkdir(exist_ok=True)
photo=base/'originals/photos/vectrex.jpg';assert hashlib.sha1(photo.read_bytes()).hexdigest()=='905f99b85c17cd4aafb8dd5720440cfed8f5fd0c'
# A pedagogical display model: abstract length and time units, not any historical hardware timing.
W,H=13,9;draw_speed=1;move_speed=2;overhead=1
house=[(2,6),(2,3),(6,0),(10,3),(10,6),(2,6)]
def timeline(strokes):
 out=[];now=0.;cur=strokes[0][0]
 def emit(kind,target):
  nonlocal now,cur
  d=math.dist(cur,target);speed=draw_speed if kind=='draw' else move_speed
  out.append(dict(kind=kind,start=list(cur),end=list(target),dist=d,t0=now,begin=now+overhead,t1=now+overhead+d/speed))
  now=out[-1]['t1'];cur=target
 for path in strokes:
  if cur!=path[0]:emit('move',path[0])
  for p in path[1:]:emit('draw',p)
 if cur!=strokes[0][0]:emit('move',strokes[0][0])
 return out,now
ev,T=timeline([house]);assert T==29 and sum(x['dist'] for x in ev)==24
separated=[[(1,2),(4,2)],[(8,5),(11,5)]]
ev2,T2=timeline(separated);assert abs(T2-(6+4+(5+math.sqrt(109))/2))<1e-12
def scan_path(w,h):return [(x,y) for y in range(h) for x in range(w)]
scan=scan_path(W,H);assert len(scan)==117
# sampled raster centers: each point within 0.5 of any visible segment
def dist_point_seg(X,Y,p,q):
 p=np.array(p);q=np.array(q);v=q-p
 u=np.clip(((X-p[0])*v[0]+(Y-p[1])*v[1])/np.dot(v,v),0,1)
 return np.hypot(X-p[0]-u*v[0],Y-p[1]-u*v[1])
def raster(strokes):
 Y,X=np.indices((H,W));d=np.full((H,W),np.inf)
 for path in strokes:
  for p,q in zip(path,path[1:]):d=np.minimum(d,dist_point_seg(X,Y,p,q))
 return d<=.5
bitmap=raster([house]);assert bitmap.sum()>0
def rows(n):return [[(1,1+i*6/max(1,n-1)),(11,1+i*6/max(1,n-1))][::(-1 if i%2 else 1)] for i in range(n)]
dense=[]
for n in [1,2,4,8,16,32]:
 e,t=timeline(rows(n));dense.append(dict(lines=n,duration=t,draw=sum(x['dist'] for x in e if x['kind']=='draw'),move=sum(x['dist'] for x in e if x['kind']=='move'),commands=len(e)))
# Pure illustrative exponential point-brightness: reset to 1 whenever visited and decay e^(-age/tau).
tau=30.
def age(t,last,T):return (t-last)%T
def point_level(t,last,T):return np.exp(-age(t,last,T)/tau)
levels=[dict(lines=d['lines'],T=d['duration'],before=math.exp(-d['duration']/tau)) for d in dense]
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);tf=FontProperties(fname=font.get_file(),size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#367b9f';green='#259887';orange='#ce6a31';gray='#dce3e6';purple='#8764a1';dark='#142b32';light='#73e6ad'
meta=[]
def fg(title,sz=(7.2,4.7)):
 f,a=plt.subplots(figsize=sz,layout='constrained');a.set_title(title,fontproperties=tf,pad=12);return f,a
def save(f,num,role):
 path=assets/f'{num:02}.png';f.savefig(path,dpi=110);plt.close(f)
 with Image.open(path) as im:im.verify()
 with Image.open(path) as im:w,h=im.size
 meta.append(dict(path='assets/'+path.name,type='原创几何/时间模型图',role=role,width=w,height=h,minimum_font_px=23))
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def screen(ax,grid=False):
 ax.set_xlim(-.5,W-.5);ax.set_ylim(H-.5,-.5);ax.set_aspect('equal')
 if grid:
  ax.set_xticks(range(W));ax.set_yticks(range(H));ax.set_xticks(np.arange(-.5,W,1),minor=True);ax.set_yticks(np.arange(-.5,H,1),minor=True);ax.grid(which='minor',color='#466266',alpha=.4);ax.tick_params(which='minor',length=0)
 else:ax.axis('off');ax.add_patch(Rectangle((-.45,-.45),W-.1,H-.1,fc=dark))
def pathdraw(ax,paths,c=light,lw=3):
 for pp in paths:
  x,y=np.array(pp).T;ax.plot(x,y,color=c,lw=lw,solid_capstyle='round')
def ras(ax,bitmap):
 ax.imshow(bitmap,cmap=matplotlib.colors.ListedColormap([dark,light]),vmin=0,vmax=1,interpolation='nearest');ax.axis('off')
f,a=plt.subplots(1,2,figsize=(7.2,4.4),layout='constrained')
screen(a[0]);pathdraw(a[0],[house]);a[0].set_title('直接描线',fontproperties=font);ras(a[1],bitmap);a[1].set_title('逐格点亮（放大）',fontproperties=font);save(f,1,'同一屋形的连续目标轨迹与13×9教学格点采样结果，不是假实拍')
with Image.open(photo) as im:w,h=im.size
meta.append(dict(path='originals/photos/vectrex.jpg',width=w,height=h,role='真实Vectrex控制台及手柄，屏幕未显示画面',type='CC授权Commons当前版本（未作本地改动）',minimum_font_px=None))
f,a=fg('光栅扫描：每行从左到右',(7.2,5.5));screen(a,True)
for y in range(H):
 a.annotate('',(W-1,y),(0,y),arrowprops=dict(arrowstyle='->',color=blue,lw=2))
 if y<H-1:a.plot([W-1,0],[y,y+1],'--',c=orange,lw=1)
save(f,3,'教学逐行扫描方向以及行回扫虚线（不计入时间）')
f,a=fg('逐格采样：亮点与黑背景都经过',(7.2,5.5));screen(a,True)
for x,y in scan:
 a.scatter(x,y,s=42,c=green if bitmap[y,x] else gray,edgecolor='none')
save(f,4,'实际117访问中绿点亮、灰背景，亮点数由距离判定')
f,a=fg('电子束只沿指定端点运动',(7.2,5.4));screen(a)
for i,e in enumerate(ev):
 p=np.array(e['start']);q=np.array(e['end']);mid=(p+q)/2
 a.annotate('',q,p,arrowprops=dict(arrowstyle='->',lw=3,color=light));text(a,*mid,f'{i+1}',color='white',ha='center',va='bottom')
save(f,5,'五条发光轨迹的几何顺序')
f,a=fg('X与Y协调变化，走出斜线',(7.2,4.8))
t=np.linspace(0,5,101);a.plot(t,2+4*t/5,label='X：2→6',c=blue,lw=3);a.plot(t,3-3*t/5,label='Y：3→0',c=orange,lw=3);a.set_xlabel('描线时间（单位）');a.set_ylabel('目标坐标');a.legend(prop=font);save(f,6,'屋顶第一段4-3-5斜线，坐标随时间线性变化')
f,a=fg('每一段：准备后再描线',(7.2,4.7))
for i,e in enumerate(ev):
 a.barh(i,e['begin']-e['t0'],left=e['t0'],color=gray);a.barh(i,e['t1']-e['begin'],left=e['begin'],color=green)
 text(a,e['t1']+.15,i,f'{e["t1"]:.0f}',va='center')
a.set_yticks(range(5),[f'线{i+1}' for i in range(5)],fontproperties=font);a.invert_yaxis();a.set_xlim(0,32);a.set_xlabel('教学时间单位');save(f,7,'五条描线的实际模型时间，灰=固定开销，绿=移动发光')
f,a=fg('一次画完：29 对 117',(7.2,4.4));a.barh([0,1],[T,len(scan)],color=[green,blue]);a.set_yticks([0,1],['矢量周期','光栅遍历'],fontproperties=font);a.set_xlim(0,132);a.set_xlabel('教学时间单位');text(a,T+2,0,str(int(T)),va='center');text(a,len(scan)+2,1,str(len(scan)),va='center');save(f,8,'相同抽象时间单位下模型矢量周期与117格光栅访问')
f,a=fg('不相连的线之间需要关掉束流',(7.2,5.5));screen(a)
for e in ev2:
 p=e['start'];q=e['end'];a.annotate('',q,p,arrowprops=dict(arrowstyle='->',lw=3,color=light if e['kind']=='draw' else '#e6a351',linestyle='-' if e['kind']=='draw' else '--'))
save(f,9,'两条线之间与返回初始点，橙虚线为不发光移动')
f,a=fg('空走也需要时间',(7.2,4.5))
for i,e in enumerate(ev2):
 a.barh(i,1,left=e['t0'],color=gray);a.barh(i,e['t1']-e['begin'],left=e['begin'],color=green if e['kind']=='draw' else orange)
a.set_yticks(range(4),['画1','空走','画2','返回'],fontproperties=font);a.invert_yaxis();a.set_xlabel('教学时间单位');save(f,10,'四项操作含返回起点的实际模型用时')
f,a=fg('字符也可以是一系列线段',(7.2,4.5));screen(a)
glyph=[[(1,6),(3,1),(5,6)],[(2,4),(4,4)],[(7,1),(7,6),(11,6)]]
pathdraw(a,glyph)
save(f,11,'原创几何字形A与L线段示意，不是历史设备字体')
f,a=fg('线条增加，循环时间也增长',(7.2,5.2));ns=[d['lines'] for d in dense];tt=[d['duration'] for d in dense];a.plot(ns,tt,'-o',c=green,lw=3,label='矢量：蛇形横线');a.axhline(len(scan),color=blue,ls='--',label='光栅：117格');a.set_xscale('log',base=2);a.set_xticks(ns,[str(n) for n in ns]);a.set_xlabel('横线条数（对数轴）');a.set_ylabel('教学时间单位');a.legend(prop=font,loc='upper left');save(f,12,'实际生成1至32条横线后模型循环时长，与固定扫描比较')
f,a=fg('发光后，假定亮度指数衰减')
t=np.linspace(0,120,601);a.plot(t,np.exp(-t/tau),c=green,lw=3);a.scatter(tau,math.exp(-1),c=orange,s=80);a.annotate('30单位：约0.368',(tau,math.exp(-1)),xytext=(45,.65),arrowprops=dict(arrowstyle='->',color=orange),fontproperties=font);a.set_xlabel('距上次激发的时间');a.set_ylabel('相对亮度');save(f,13,'任意设定tau=30的指数亮度模型，非历史荧光粉测量')
f,a=fg('点重访越慢，亮度起伏越大');time=np.linspace(0,300,3001);t4=dense[2]['duration'];t16=dense[4]['duration'];a.plot(time,point_level(time,0,t4),label=f'4条线，周期{t4:.1f}',c=blue);a.plot(time,point_level(time,0,t16),label=f'16条线，周期{t16:.1f}',c=orange);a.set_xlabel('教学时间单位');a.set_ylabel('相对亮度');a.legend(prop=FontProperties(fname=font.get_file(),size=15),loc='upper center',bbox_to_anchor=(.5,-.20),ncol=2);save(f,14,'固定点在4/16线周期重访下，理想化重置衰减曲线')
f,a=fg('下一次重访前，亮度还剩多少？');a.bar(range(len(levels)),[d['before'] for d in levels],color=green);a.set_xticks(range(len(levels)),ns);a.set_xlabel('横线条数');a.set_ylabel('重访前相对亮度');a.set_ylim(0,1)
for i,d in enumerate(levels):text(a,i,d['before']+.035,f'{d["before"]:.2g}',ha='center')
save(f,15,'实际周期代入指数模型得到的重访前亮度')
f,a=plt.subplots(1,2,figsize=(7.2,4.1),layout='constrained')
screen(a[0]);pathdraw(a[0],[house]);a[0].set_title('写入后留下线',fontproperties=font);screen(a[1]);a[1].set_title('整屏擦除后',fontproperties=font);save(f,16,'存储管普通模式写入与整屏擦除的教学示意')
f,a=fg('满屏纹理需要大量路径',(7.2,5.8));screen(a,True)
Y,X=np.indices((H,W));pattern=((X+Y)%2==0)
a.imshow(pattern,cmap=matplotlib.colors.ListedColormap([dark,light]),vmin=0,vmax=1,interpolation='nearest');save(f,17,'13×9棋盘，59亮格的密集离散图像作为光栅优势的教学反例')
result={'grid':[W,H],'pixel_visits':len(scan),'lit_pixels':int(bitmap.sum()),'house':house,'house_events':ev,'house_cycle':T,'separated_events':ev2,'separated_cycle':T2,'speed':{'draw':draw_speed,'move':move_speed,'overhead':overhead},'dense':dense,'tau':tau,'brightness':levels,'raster_bitmap':bitmap.astype(int).tolist(),'checker_lit':int(pattern.sum())}
(base/'results.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print(result['lit_pixels'],T,T2,dense,levels)
