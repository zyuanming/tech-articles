"""Teaching-only CPU temporal sampling and history reprojection; not GPU instrumentation."""
from pathlib import Path
from fractions import Fraction as F
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
from PIL import Image
P=Path(__file__).resolve().parent;O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';assert Path(font).exists()
font_manager.fontManager.addfont(font);plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
BLUE='#176b91';ORANGE='#b35e28';GREEN='#24795b';RED='#a13d46';GRAY='#657580';PURPLE='#80569a'
W,H=24,16;c=F(1337,100);slope=F(3,5);Y,X=np.mgrid[0:H,0:W]
offsets=[(F(1,4),F(1,4)),(F(3,4),F(3,4)),(F(3,4),F(1,4)),(F(1,4),F(3,4))]
def render(ox,oy):return ((X+float(ox)+float(slope)*(Y+float(oy)))<float(c)).astype(float)
center=render(F(1,2),F(1,2));samples=np.array([render(*o) for o in offsets]);averages=np.cumsum(samples,axis=0)/np.arange(1,5)[:,None,None];mean=averages[-1]
# Independent exact rectangle integrals and exact polygon clipping.
def pos(z):return max(F(0),z)
def ref_integral(x,y):
 a=c-x-slope*y;b=slope
 return (pos(a)**2-pos(a-b)**2-pos(a-1)**2+pos(a-b-1)**2)/(2*b)
def poly_area(x,y):
 p=[(F(x),F(y)),(F(x+1),F(y)),(F(x+1),F(y+1)),(F(x),F(y+1))];q=[]
 for a,b in zip(p,p[1:]+p[:1]):
  da=c-a[0]-slope*a[1];db=c-b[0]-slope*b[1]
  if da>=0:q.append(a)
  if (da>=0)!=(db>=0):
   u=da/(da-db);q.append(tuple(a[k]+u*(b[k]-a[k]) for k in range(2)))
 return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(q,q[1:]+q[:1])))/2 if q else F(0)
ref=np.array([[float(ref_integral(x,y)) for x in range(W)] for y in range(H)])
for y in range(H):
 for x in range(W):
  assert ref_integral(x,y)==poly_area(x,y)
  for k,(ox,oy) in enumerate(offsets):assert samples[k,y,x]==int(x+ox+slope*(y+oy)<c)
mae=lambda a,b:float(np.mean(np.abs(a-b)))
edge=(ref>0)&(ref<1);edge_count=int(edge.sum())
edge_mae=lambda a:float(np.mean(np.abs(a[edge]-ref[edge])))
choices=np.argwhere((mean==.5)&edge);py,px=map(int,choices[len(choices)//2]);vals=samples[:,py,px].astype(int)
alpha=.25
ema=samples[0].copy()
for cur in samples[1:]:ema=(1-alpha)*ema+alpha*cur
weights=[(1-alpha)**3,alpha*(1-alpha)**2,alpha*(1-alpha),alpha]
assert np.allclose(ema,np.tensordot(weights,samples,axes=1))
# Motion experiment: no jitter, integer shift, opaque IDs and stationary patterned background.
MW,MH=48,24;yy,xx=np.mgrid[0:MH,0:MW];bg=.12+.12*((xx//4)%2)
vx=3;start=5;rw=10;top=7;rh=10;frames=9
ids=[];images=[]
for k in range(frames):
 mask=(xx>=start+vx*k)&(xx<start+vx*k+rw)&(yy>=top)&(yy<top+rh)
 ids.append(mask);images.append(np.where(mask,1.,bg))
ids=np.array(ids);images=np.array(images)
blind=[images[0].copy()];reproj=[images[0].copy()];validated=[images[0].copy()];invalid=[np.zeros((MH,MW),bool)]
for k in range(1,frames):
 target=images[k];prev_x=xx-vx*ids[k];inside=(prev_x>=0)&(prev_x<MW);clipped=np.clip(prev_x,0,MW-1)
 same=inside&(ids[k-1,yy,clipped]==ids[k]);invalid.append(~same)
 blind.append((1-alpha)*blind[-1]+alpha*target)
 reproj.append(np.where(inside,(1-alpha)*reproj[-1][yy,clipped]+alpha*target,target))
 validated.append(np.where(same,(1-alpha)*validated[-1][yy,clipped]+alpha*target,target))
blind=np.array(blind);reproj=np.array(reproj);validated=np.array(validated);invalid=np.array(invalid)
# Independent scalar rational motion reference, no vectorized lookup.
B=[[F(12,100)+F(12,100)*((x//4)%2) for x in range(MW)] for y in range(MH)]
def ident(k,x,y):return start+vx*k<=x<start+vx*k+rw and top<=y<top+rh
def color(k,x,y):return F(1) if ident(k,x,y) else B[y][x]
def scalar(mode):
 prior=[[color(0,x,y) for x in range(MW)] for y in range(MH)];allf=[np.array(prior,dtype=float)]
 for k in range(1,frames):
  nxt=[]
  for y in range(MH):
   row=[]
   for x in range(MW):
    q=x-vx*int(ident(k,x,y)) if mode!='blind' else x
    valid=0<=q<MW and (mode!='validated' or ident(k,x,y)==ident(k-1,q,y))
    row.append(F(3,4)*prior[y][q]+F(1,4)*color(k,x,y) if valid else color(k,x,y))
   nxt.append(row)
  prior=nxt;allf.append(np.array(prior,dtype=float))
 return np.array(allf)
errors={m:float(np.max(np.abs(a-scalar(m)))) for m,a in [('blind',blind),('reproj',reproj),('validated',validated)]}
assert max(errors.values())<1e-14 and np.array_equal(validated,images)
assert all(int(v.sum())==30 for v in invalid[1:])
last=frames-1
R={'static':{'size':[W,H],'line':[str(c),str(slope)],'offsets':[[float(x),float(y)] for x,y in offsets],'partial_pixels':edge_count,'center_mae':mae(center,ref),'mean_mae':mae(mean,ref),'center_edge_mae':edge_mae(center),'running_mae':[mae(a,ref) for a in averages],'running_edge_mae':[edge_mae(a) for a in averages],'pixel_xy':[px,py],'pixel_samples':vals.tolist(),'pixel_mean':float(mean[py,px]),'pixel_exact_area':str(ref_integral(px,py)),'ema_weights':weights,'ema_mae':mae(ema,ref),'reference_checks':W*H,'sample_checks':4*W*H},'motion':{'size':[MW,MH],'frames':frames,'dx':vx,'rect':[start,top,rw,rh],'current_weight':alpha,'bg_values':[.12,.24],'invalid_counts':[int(v.sum()) for v in invalid],'mae':{'blind':[mae(a,b) for a,b in zip(blind,images)],'reproj':[mae(a,b) for a,b in zip(reproj,images)],'validated':[mae(a,b) for a,b in zip(validated,images)]},'scalar_max_errors':errors,'scalar_values_checked':3*frames*MW*MH,'disoccluded_witness':{'xy':[26,12],'previous_reprojected':float(reproj[-2,12,26]),'current':float(images[-1,12,26]),'no_validation':float(reproj[-1,12,26]),'validated':float(validated[-1,12,26])}},'numpy':np.__version__,'matplotlib':matplotlib.__version__}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(json.dumps(R,ensure_ascii=False,indent=2))
meta=[]
def fig(title,x='',y='',size=(6,4.1)):
 f,a=plt.subplots(figsize=size);a.set(xlabel=x,ylabel=y);a.set_title(title,pad=13);a.grid(alpha=.13);return f,a
def end(f,i,role):
 f.tight_layout(pad=.8);p=O/f'{i:02}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
 with Image.open(p) as im:im.load();meta.append({'path':'assets/'+p.name,'width':im.width,'height':im.height,'role':role,'type':'原创CPU数值渲染模型图','minimum_font_px':33})
def show(a,v,title='',cmap='gray',vmax=1):
 a.imshow(v,cmap=cmap,vmin=0,vmax=vmax,interpolation='nearest',origin='upper');a.set_title(title,pad=8);a.set_xticks([]);a.set_yticks([]);a.grid(False)
def geom(a,x,y):
 yv=np.array([y,y+1]);line=float(c)-float(slope)*yv
 a.fill_betweenx(yv,x,np.minimum(x+1,np.maximum(x,line)),color=BLUE,alpha=.24);a.plot(line,yv,c=BLUE,lw=2);a.set(xlim=(x,x+1),ylim=(y+1,y),aspect='equal')
# 01 static visible comparison
f,axs=plt.subplots(1,2,figsize=(6,3.5));show(axs[0],center,'单帧中心采样');show(axs[1],mean,'四帧抖动平均');end(f,1,'真实静止斜边软件输出单帧与四帧平均')
# 02 spatial grid + continuous edge
f,a=fig('连续斜线划过像素方格','屏幕 x','屏幕 y');x0=px-2;y0=py-2
a.set(xlim=(x0,x0+5),ylim=(y0+5,y0),xticks=range(x0,x0+6),yticks=range(y0,y0+6),aspect='equal');q=np.linspace(y0,y0+5,80);a.fill_betweenx(q,x0,np.clip(float(c)-float(slope)*q,x0,x0+5),color=BLUE,alpha=.24);a.plot(float(c)-float(slope)*q,q,c=BLUE,lw=2)
a.add_patch(Rectangle((px,py),1,1,fill=False,edgecolor=ORANGE,lw=3));a.scatter([px+.5],[py+.5],c=ORANGE,s=70);end(f,2,'连续几何与离散屏幕网格，选中像素')
# 03 exact pixel area and sample
f,a=fig(f'像素 ({px},{py})：点与面积不同','屏幕 x','屏幕 y',size=(6,4.8));geom(a,px,py);a.scatter([px+.5],[py+.5],c=ORANGE,s=85,zorder=5);a.set_xticks([px,px+.5,px+1]);a.set_yticks([py,py+.5,py+1]);a.text(px+.06,py+.15,'覆盖 47%',fontsize=17,color=BLUE);a.scatter([px+.77,px+.17],[py,py+1],s=42,c=BLUE,zorder=5,clip_on=False);a.annotate('9.77',(px+.77,py),xytext=(px+.96,py+.23),ha='right',fontsize=17,color=BLUE,arrowprops={'arrowstyle':'->','color':BLUE});a.annotate('9.17',(px+.17,py+1),xytext=(px+.50,py+.88),ha='right',fontsize=17,color=BLUE,arrowprops={'arrowstyle':'->','color':BLUE});a.annotate('中心=0',(px+.5,py+.5),xytext=(px+.96,py+.62),ha='right',fontsize=17,color=ORANGE,arrowprops={'arrowstyle':'->','color':ORANGE});end(f,3,'单像素连续覆盖参考与中心点')
# 04 pattern on one pixel
f,a=fig('四帧在同一个像素内取四个点','像素内 x','像素内 y');a.set(xlim=(0,1),ylim=(1,0),aspect='equal',xticks=[0,.25,.5,.75,1],yticks=[0,.25,.5,.75,1]);a.scatter([.5],[.5],c=GRAY,s=55,marker='+')
for i,(ox,oy) in enumerate(offsets,1):
 a.scatter([float(ox)],[float(oy)],c=GREEN,s=100);a.text(float(ox)+.07,float(oy),str(i),color=GREEN,va='center')
end(f,4,'四个固定亚像素偏移次序（非Halton）')
# 05 individual frame outputs
f,axs=plt.subplots(2,2,figsize=(6,5.3))
for i,a in enumerate(axs.flat):show(a,samples[i],f'帧 {i+1}')
end(f,5,'四次真实单点采样渲染结果')
# 06 selected pixel sample values and full area
f,a=fig('同一个像素，四次结果未必相同','帧号','采样值');a.bar(np.arange(1,5),vals,color=BLUE);a.axhline(mean[py,px],c=GREEN,lw=2.5,label=f'平均 {mean[py,px]:.2f}');a.axhline(ref[py,px],ls='--',c=ORANGE,lw=2,label=f'准确覆盖 {ref[py,px]:.3f}');a.set(xticks=[1,2,3,4],ylim=(0,1.2));a.legend(loc='upper center',bbox_to_anchor=(.5,-.30),ncol=2,fontsize=16,frameon=False);end(f,6,'选定边缘像素四个二值样本、平均与连续参考')
# 07 exact reference and finite sample residual
f,axs=plt.subplots(1,2,figsize=(6,3.5));show(axs[0],ref,'准确覆盖参考');show(axs[1],np.abs(mean-ref),'四样本绝对误差',cmap='magma',vmax=.3);f.colorbar(axs[1].images[0],ax=axs[1],orientation='horizontal',ticks=[0,.15,.3],fraction=.07,pad=.12);end(f,7,'精确面积参考与有限采样的剩余误差热图')
# 08 running errors
f,a=fig('首帧可能更差，多帧积累后改善','累计帧数','边缘像素平均绝对误差');a.plot([1,2,3,4],[edge_mae(a) for a in averages],'o-',c=GREEN,lw=3);a.axhline(edge_mae(center),c=ORANGE,ls='--',label='中心采样');a.set(xticks=[1,2,3,4],ylim=(0,max(edge_mae(center),max(edge_mae(a) for a in averages))*1.16));a.legend(fontsize=17,frameon=False);end(f,8,'局部边缘误差随累计四帧的实际变化')
# 09 exponential weights
f,a=fig('历史权重：不是每帧都等价','帧号','最终样本权重');a.bar(np.arange(1,5)-.16,[.25]*4,width=.32,color=BLUE,label='四帧等权');a.bar(np.arange(1,5)+.16,weights,width=.32,color=GREEN,label='历史 75%');a.set(xticks=[1,2,3,4],ylim=(0,.57));a.legend(fontsize=17,frameon=False);end(f,9,'静态等权和指数历史融合的实际权重')
# 10 motion same exact scene previous and current
f,axs=plt.subplots(2,1,figsize=(6,4.7))
show(axs[0],images[-2],'前一帧（帧 7）');show(axs[1],images[-1],'当前帧（帧 8）');end(f,10,'运动模型连续两帧，矩形右移3像素')
# 11 blind history actual ghost and true
f,axs=plt.subplots(2,1,figsize=(6,4.7));show(axs[0],images[-1],'当前准确画面');show(axs[1],blind[-1],'直接混合历史：拖尾');end(f,11,'不重投影的实际残影与清晰参考')
# 12 coordinate mapping arrows schematic exact sample
f,a=fig('运动矢量让当前像素查回旧位置','x 坐标','',size=(6,3.5));a.set(xlim=(20,41),ylim=(-.5,1.55),yticks=[0,1],yticklabels=['当前','上一帧'],xticks=[20,25,30,35,40]);a.add_patch(Rectangle((start+vx*7,.85),rw,.30,fc=BLUE,alpha=.28,ec=BLUE));a.add_patch(Rectangle((start+vx*8,-.15),rw,.30,fc=GREEN,alpha=.28,ec=GREEN));x=34.5
a.scatter([x-vx,x],[1,0],c=[BLUE,GREEN],s=65,zorder=4);a.annotate('',xy=(x-vx,1),xytext=(x,0),arrowprops={'arrowstyle':'->','color':PURPLE,'lw':2});a.text(35.2,.55,'回查 −3 像素',fontsize=17,color=PURPLE);end(f,12,'当前x=34.5回查上一帧31.5的物体同位置')
# 13 reprojection with vs without
f,axs=plt.subplots(2,1,figsize=(6,4.7));show(axs[0],blind[-1],'未重投影');show(axs[1],reproj[-1],'重投影，尚未验历史');end(f,13,'正确运动回查修前缘，显露区仍留历史')
# 14 disocclusion mask
f,axs=plt.subplots(2,1,figsize=(6,4.7));show(axs[0],images[-1],'当前画面');show(axs[1],invalid[-1].astype(float),'白色：30 个无效历史像素');end(f,14,'对象ID不匹配的显露区精确掩膜')
# 15 valid output vs reset pixel area error
f,axs=plt.subplots(2,1,figsize=(6,4.7));show(axs[0],validated[-1],'无效处重置后的结果');show(axs[1],np.abs(validated[-1]-images[-1]),'绝对误差：全部为 0');end(f,15,'理想ID验证/重置后模型逐像素一致')
# 16 cross-section error in actual output
f,a=fig('横切一行：残影留在哪里？','屏幕像素列','亮度（线性模型）');r=top+rh//2
for v,col,lab in [(images[-1],GRAY,'当前'),(blind[-1],ORANGE,'直接历史'),(reproj[-1],BLUE,'仅重投影')]:
 a.step(np.arange(MW),v[r],where='mid',c=col,lw=2,label=lab)
a.set(xlim=(10,43),ylim=(0,1.13));a.legend(loc='upper left',fontsize=16,frameon=False);end(f,16,'运动模型中行实际亮度剖面')
# 17 measured MAE curve all three
f,a=fig('同一运动，三种历史处理的误差','帧号（0 起）','全图平均绝对误差')
for v,col,lab in [(blind,ORANGE,'直接历史'),(reproj,BLUE,'仅重投影'),(validated,GREEN,'重投影+验证')]:
 a.plot(np.arange(frames),[mae(i,j) for i,j in zip(v,images)],'o-',c=col,lw=2,label=lab)
a.set(xticks=range(frames));a.legend(loc='upper center',bbox_to_anchor=(.5,-.30),ncol=2,fontsize=16,frameon=False);end(f,17,'九帧误差比较与验证零误差的理想边界')
# 18 illustrated decay of history on recently exposed bg pixel
f,a=fig('显露后，错误历史不会立即消失','显露后的帧数','旧值的残余权重');n=np.arange(1,9);a.plot(n,(1-alpha)**n,'o-',c=ORANGE,lw=2.5);a.set(xticks=n,ylim=(0,1));a.text(4.2,.68,'0.75 的 n 次方',fontsize=17,color=ORANGE);end(f,18,'恒定新颜色时历史残余权重衰减')
meta=[meta[i-1] for i in [1,11,*range(2,11),*range(12,19)]]
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
