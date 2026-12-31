from pathlib import Path
from fractions import Fraction as F
import hashlib,json,random
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
base=Path(__file__).resolve().parent;assets=base/'assets';assets.mkdir(exist_ok=True)
photo=base/'originals/photos/canyon-trail.jpg';assert hashlib.sha1(photo.read_bytes()).hexdigest()=='715af180dffeca5a9bff1b53e7acf0364c3c8468'
def eq(a,L=256):
 a=np.asarray(a,dtype=np.int64);assert a.size>0 and a.min()>=0 and a.max()<L
 h=np.bincount(a.ravel(),minlength=L);c=np.cumsum(h);basecount=c[np.flatnonzero(h)[0]];total=a.size
 if total==basecount:lut=np.arange(L,dtype=np.int64)
 else:
  # half-up nonnegative round, negative below first occupied bin clipped to zero
  d=total-basecount;n=np.maximum(c-basecount,0)*(L-1);lut=(2*n+d)//(2*d)
 return lut[a],h,c,lut
def oracle(a,L):
 a=np.asarray(a);flat=[int(v) for v in a.ravel()];mn=min(flat);mcount=flat.count(mn);n=len(flat)
 if n==mcount:return a.copy()
 from collections import Counter
 freq=Counter(flat);counts={v:sum(n for t,n in freq.items() if t<=v) for v in freq}
 def val(v):
  q=F((L-1)*(counts[v]-mcount),n-mcount);return (q+F(1,2)).numerator//(q+F(1,2)).denominator
 return np.array([val(v) for v in flat]).reshape(a.shape)
W,H=192,256
G=np.asarray(Image.open(photo).convert('L').resize((W,H),Image.Resampling.LANCZOS),dtype=np.int64)
I=40+(47*G+127)//255 # synthetic compressed appearance, integer round-half-up
J,h,c,lut=eq(I);assert np.array_equal(J,oracle(I,256))
out_h=np.bincount(J.ravel(),minlength=256)
# compare against simple contrast stretching, no claim ground-truth photometric recovery
LUTlin=np.clip((2*(np.arange(256)-I.min())*255+(I.max()-I.min()))//(2*(I.max()-I.min())),0,255)
stretch=LUTlin[I]
# small 3-bit exact toy example with duplicates, missing bins
toy=np.array([1,1,3,3,3,6,6,7]);to,th,tc,tl=eq(toy,8);assert np.array_equal(to,oracle(toy,8))
constant=np.full((12,16),71);co,ch,cc,cl=eq(constant);assert np.array_equal(co,constant)
# synthetic actual uniform dark patch plus broad bright ramp; known artificial noise from fixed seed
rng=np.random.default_rng(20270403);HH,WW=144,256
S=np.full((HH,WW),48,dtype=np.int64);S[:,WW//2:]=np.round(np.linspace(128,220,WW//2)).astype(int)[None,:]
noise=rng.integers(-2,3,size=(HH,WW//2));SN=S.copy();SN[:,:WW//2]+=noise
SE,sh,sc,sl=eq(SN);SC=sl[S];patch=(slice(None),slice(0,WW//2))
# Compare noise effects under SAME noisy-image LUT applied to clean and noisy.
delta_in=SN[patch]-S[patch];delta_out=SE[patch]-SC[patch]
# controlled alternative: linear interpolation between fixed identity and equalization LUT
mix_lut=(np.arange(256)+sl)//2;SM=mix_lut[SN];SMclean=mix_lut[S]
std=lambda z:float(np.std(z));rmse=lambda z:float(np.sqrt(np.mean(np.asarray(z,dtype=float)**2)))
noise_metrics={'input_std':std(delta_in),'eq_std':std(delta_out),'mix_std':std(SM[patch]-SMclean[patch]),'input_rmse':rmse(delta_in),'eq_rmse':rmse(delta_out),'mix_rmse':rmse(SM[patch]-SMclean[patch]),'input_levels':sorted(set(SN[patch].ravel().tolist())),'mapped_levels':[int(sl[i]) for i in range(46,51)],'mapped_clean':int(sl[48])}
# A shuffled display of same pixel multiset has the same mapping; no claim it is a real photo.
shuffled=rng.permutation(I.ravel()).reshape(I.shape);Jsh,_,_,lutsh=eq(shuffled);assert np.array_equal(lutsh,lut)
# independent randomized exact reference comparisons on small arrays, constant and ties included.
rr=random.Random(20270403);stats=[]
for k in range(160):
 L=rr.choice([4,8,16,256]);n=rr.randrange(1,150);palette=[rr.randrange(L) for i in range(rr.randrange(1,9))]
 a=np.array([rr.choice(palette) for _ in range(n)]);o,hx,cx,lx=eq(a,L);o2=oracle(a,L)
 assert np.array_equal(o,o2) and np.all(lx[1:]>=lx[:-1]) and o.size==a.size
 stats.append(dict(L=L,input=a.tolist(),output=o.tolist(),constant=bool(np.ptp(a)==0)))
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18);tf=FontProperties(fname=font.get_file(),size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#367b9f';green='#259887';orange='#ce6a31';gray='#dce3e6';purple='#8764a1'
meta=[]
def fg(title,sz=(7.2,4.7)):
 f,a=plt.subplots(figsize=sz,layout='constrained');a.set_title(title,fontproperties=tf,pad=12);return f,a
def save(f,num,role):
 path=assets/f'{num:02}.png';f.savefig(path,dpi=110);plt.close(f)
 with Image.open(path) as im:im.verify()
 with Image.open(path) as im:w,h2=im.size
 meta.append(dict(path='assets/'+path.name,type='原创直方图计算/教学图',role=role,width=w,height=h2,minimum_font_px=23))
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def pic(a,z):a.imshow(z,cmap='gray',vmin=0,vmax=255,interpolation='nearest');a.axis('off')
def single(title,z,num,role):
 f,a=fg(title,(7.2,6));pic(a,z);save(f,num,role)
def paired(t1,z1,t2,z2,num,role,sz=(7.2,4.3)):
 f,a=plt.subplots(1,2,figsize=sz,layout='constrained')
 for ax,z,t in [(a[0],z1,t1),(a[1],z2,t2)]:pic(ax,z);ax.set_title(t,fontproperties=font)
 save(f,num,role)
paired('轻微暗部波动',SN,'全局均衡后',SE,1,'合成平坦暗区加±2整数波动，均衡后噪声变得明显')
with Image.open(photo) as im:w,h2=im.size
meta.append(dict(path='originals/photos/canyon-trail.jpg',width=w,height=h2,type='NPS公有领域Commons当前版本（未本地修改）',role='锡安国家公园Canyon Overlook Trail真实照片',minimum_font_px=None))
single('原照转灰后人为压低对比度',I,3,'真实NPS照片转灰缩放及40..87灰度域压缩')
f,a=fg('压低对比度后，大部分灰值挤成一团');a.bar(range(256),h,color=blue,width=1);a.set_xlim(0,255);a.set_xlabel('输入灰值');a.set_ylabel('像素数');save(f,4,'实际低对比灰图256级输入直方图')
f,a=fg('把每个箱子的次数累加起来');a.plot(c/I.size,c=blue,lw=3);a.axhline(c[np.flatnonzero(h)[0]]/I.size,color=orange,ls='--');a.annotate('CDF_min=44/49152≈0.0895%',(40,c[40]/I.size),xytext=(88,.16),fontproperties=FontProperties(fname=font.get_file(),size=16),arrowprops=dict(arrowstyle='->',color=orange));a.set_xlim(0,255);a.set_ylim(-.03,1.03);a.set_xlabel('输入灰值');a.set_ylabel('累计像素比例');save(f,5,'真实输入图像的CDF，橙线为第一非零箱累计比例')
f,a=fg('实际CDF映射：查找表并非直线');a.plot(lut,color=green,lw=3,label='全局CDF');a.plot(LUTlin,color=orange,ls='--',lw=2,label='线性拉伸');a.plot([0,255],[0,255],color=gray,ls=':',label='不改变');a.set_xlabel('输入灰值');a.set_ylabel('输出灰值');a.set_xlim(38,86);a.legend(prop=font,loc='lower right');save(f,6,'真实图像均衡LUT与线性拉伸及恒等（局部40至83附近）')
paired('线性拉伸',stretch,'直方图均衡',J,7,'真实压低对比图像的线性拉伸与全局均衡结果',sz=(7.2,6.2))
f,a=fg('均衡结果并没有每个灰值都一样多');a.bar(range(256),out_h,color=green,width=1);a.set_xlabel('输出灰值');a.set_ylabel('像素数');a.set_xlim(0,255);save(f,8,'实际均衡后仍有空箱及不等频数的直方图')
f,a=fg('八个像素的3位灰度小例子');a.bar(range(8),th,color=blue,label='频数');a.plot(range(8),tc,'-o',c=orange,label='累计数');a.set_xticks(range(8));a.set_xlabel('灰值');a.set_ylabel('像素计数');a.legend(prop=font);save(f,9,'精确3位小例频数和累计数')
f,a=fg('同样灰度总映到同样的值',(7.2,4.2));a.axis('off');a.set_xlim(0,8);a.set_ylim(0,2.7)
for i,(x,y) in enumerate(zip(toy,to)):
 for yy,v in [(1.62,x),(.42,y)]:
  a.add_patch(Rectangle((i+.03,yy),.91,.7,fc=str(float(v)/7),ec=gray));text(a,i+.48,yy+.35,str(v),ha='center',va='center',color='white' if v<4 else 'black')
 a.annotate('',(i+.48,1.17),(i+.48,1.56),arrowprops=dict(arrowstyle='->',color=orange))
save(f,10,'3位小例1→0、3→4、6→6、7→7的实际逐项变换')
f,a=fg('常量图：没有灰度范围可以展开',(7.2,3.5));a.axis('off');a.set_xlim(0,8);a.set_ylim(0,2)
for x,t in [(1,'全是71'),(5,'仍是71')]:
 a.add_patch(Rectangle((x,.6),2,.9,fc=str(71/255)));text(a,x+1,.24,t,ha='center')
a.annotate('',(4.7,1.05),(3.3,1.05),arrowprops=dict(arrowstyle='->',color=orange,lw=2));save(f,11,'常量分母为0时本实现保持原像素，不制造对比度')
f,a=fg('合成洁净基准：左暗区还没有噪声');pic(a,S);save(f,12,'合成洁净基准左半恒48、右半128至220渐变')
f,a=fg('全局映射在暗部变得很陡');a.plot(np.arange(40,58),sl[40:58],'-o',c=orange,label='均衡映射');a.plot(np.arange(40,58),np.arange(40,58),ls='--',c=gray,label='恒等');a.set_xticks([40,44,46,48,50,54,57]);a.set_xlabel('暗区输入灰值');a.set_ylabel('输出灰值');a.legend(prop=font,loc='lower right');save(f,13,'含噪合成图真实LUT暗区放大，五个相邻灰值被拉开')
f,a=fg('各自固定查表：噪声幅度被放大');vals=[noise_metrics['input_std'],noise_metrics['eq_std'],noise_metrics['mix_std']];a.bar(range(3),vals,color=[blue,orange,green]);a.set_xticks(range(3),['输入','均衡','半强度'],fontproperties=font);a.set_ylabel('暗区噪声标准差');a.set_ylim(0,max(vals)*1.25)
for i,z in enumerate(vals):text(a,i,z+max(vals)*.03,f'{z:.2f}',ha='center')
save(f,14,'固定噪图LUT分别作用洁净/带噪基准，暗区差值标准差')
paired('暗区原样',SN[24:120,16:112],'同一区域均衡后',SE[24:120,16:112],15,'同一暗部96×96像素局部，固定0..255灰度显示')
paired('均衡映射',SE,'恒等与均衡各一半',SM,16,'半强度LUT实际结果与完整均衡对比，非CLAHE')
f,a=plt.subplots(1,2,figsize=(7.2,4.8),layout='constrained')
for ax,z,t in [(a[0],I,'原次序'),(a[1],shuffled,'任意打乱像素')]:pic(ax,z);ax.set_title(t,fontproperties=font)
save(f,17,'相同灰度多重集而空间结构不同，产生完全同一个全局LUT')
f,a=fg('两个局部区块：查找表并不相同',(7.2,4.7))
# concept only: independently equalize two blocks, deliberately no interpolation (not CLAHE)
left=SN[:,:WW//2];right=SN[:,WW//2:];_,_,_,ll=eq(left);_,_,_,rl=eq(right)
a.plot(ll,c=orange,label='左块单独LUT');a.plot(rl,c=blue,label='右块单独LUT');a.plot(sl,c=green,ls='--',label='全局LUT');a.set_xlabel('输入灰值');a.set_ylabel('输出灰值');a.legend(prop=FontProperties(fname=font.get_file(),size=15),loc='upper center',bbox_to_anchor=(.5,-.21),ncol=3);save(f,18,'简单分块单独均衡的三条实际LUT，仅说明局部方法差别，不是CLAHE')
res={'numpy':np.__version__,'photo_sha1':hashlib.sha1(photo.read_bytes()).hexdigest(),'shape':[H,W],'photo_original_range':[int(G.min()),int(G.max())],'compressed_range':[int(I.min()),int(I.max())],'photo_hist':h.tolist(),'photo_cdf':c.tolist(),'photo_lut':lut.tolist(),'photo_output_hist':out_h.tolist(),'photo_distinct_before':int((h>0).sum()),'photo_distinct_after':int((out_h>0).sum()),'toy':{'input':toy.tolist(),'hist':th.tolist(),'cdf':tc.tolist(),'lut':tl.tolist(),'output':to.tolist()},'constant_unchanged':bool(np.array_equal(co,constant)),'noise':noise_metrics,'noise_hist':sh.tolist(),'noise_lut':sl.tolist(),'noise_count':int(noise.size),'permutation_lut_equal':bool(np.array_equal(lut,lutsh)),'local_luts':{'left':ll.tolist(),'right':rl.tolist(),'global':sl.tolist()},'random':stats,'random_pixels':sum(len(s['input']) for s in stats),'random_constants':sum(s['constant'] for s in stats),'seed':20270403}
(base/'results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print({k:v for k,v in res.items() if k not in ('photo_hist','photo_cdf','photo_lut','photo_output_hist','noise_hist','noise_lut','local_luts','random')})
