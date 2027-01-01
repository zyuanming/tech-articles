"""Standalone teaching format QT01, not an existing image codec."""
from pathlib import Path
from itertools import product
import hashlib,struct,json,math,os
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
HEADER=struct.Struct('>4sHHBI'); MAX=4096
def side_for(h,w):return 1<<(max(h,w)-1).bit_length()
def children(x,y,s):
    k=s//2;return [(x,y,k),(x+k,y,k),(x,y+k,k),(x+k,y+k,k)]
def encode(a,b=8,T=0):
    a=np.asarray(a)
    if a.ndim!=2 or not a.size or max(a.shape)>MAX or b not in (1,8) or not isinstance(T,int) or not 0<=T<2**b or not np.issubdtype(a.dtype,np.integer) or np.min(a)<0 or np.max(a)>=2**b:raise ValueError('invalid input')
    h,w=a.shape;s=side_for(h,w);p=np.pad(a,((0,s-h),(0,s-w)),mode='edge').astype(np.int64)
    tokens=[];leaves=[];internal=0
    def visit(x,y,k):
        nonlocal internal
        q=p[y:y+k,x:x+k]
        lo,hi=int(q.min()),int(q.max())
        if hi-lo<=T:
            n=k*k;v=(2*int(q.sum())+n)//(2*n) # rounded half up
            tokens.append('0'+format(v,f'0{b}b'));leaves.append((x,y,k,v,lo,hi));return
        assert k>1
        internal+=1;tokens.append('1')
        for child in children(x,y,k):visit(*child)
    visit(0,0,s);bits=''.join(tokens)
    assert len(leaves)==3*internal+1 and len(bits)==internal+(1+b)*len(leaves)
    extra=(-len(bits))%8; data=HEADER.pack(b'QT01',w,h,b,len(bits))+int(bits+'0'*extra,2).to_bytes((len(bits)+7)//8,'big')
    return data,{'I':internal,'L':len(leaves),'bits':len(bits),'file_bytes':len(data),'side':s,'tokens':tokens,'leaves':leaves,'padding_bits':extra}
def unpack(data):
    if len(data)<HEADER.size:raise ValueError('short header')
    magic,w,h,b,n=HEADER.unpack_from(data)
    if magic!=b'QT01' or not 1<=h<=MAX or not 1<=w<=MAX or b not in (1,8):raise ValueError('invalid header')
    s=side_for(h,w); maxbits=(s*s-1)//3+(b+1)*s*s
    if not 1+b<=n<=maxbits or len(data)!=HEADER.size+(n+7)//8:raise ValueError('invalid payload length')
    bits=''.join(f'{v:08b}' for v in data[HEADER.size:])
    if '1' in bits[n:]:raise ValueError('nonzero padding')
    return w,h,b,bits[:n]
def decode(data):
    w,h,b,bits=unpack(data);s=side_for(h,w);out=np.empty((s,s),np.uint8);p=0
    def visit(x,y,k):
        nonlocal p
        if p>=len(bits):raise ValueError('truncated')
        flag=bits[p];p+=1
        if flag=='0':
            if p+b>len(bits):raise ValueError('truncated value')
            out[y:y+k,x:x+k]=int(bits[p:p+b],2);p+=b
        else:
            if k==1:raise ValueError('invalid split')
            for child in children(x,y,k):visit(*child)
    visit(0,0,s)
    if p!=len(bits):raise ValueError('unconsumed bits')
    return out[:h,:w]
# Independent oracle: top-down dyadic block search per pixel, no serializer/decoder/shared recursion.
def oracle(a,T):
    h,w=a.shape;s=side_for(h,w);out=np.empty_like(a)
    for y in range(h):
        for x in range(w):
            k=s
            while True:
                x0=(x//k)*k;y0=(y//k)*k
                values=[int(a[min(yy,h-1),min(xx,w-1)]) for yy in range(y0,y0+k) for xx in range(x0,x0+k)]
                if max(values)-min(values)<=T:
                    out[y,x]=(2*sum(values)+len(values))//(2*len(values));break
                k//=2
    return out
def mse(a,c):
    d=a.astype(float)-c.astype(float);return float(np.mean(d*d))
def metrics(a,c,b):
    m=mse(a,c);return {'mse':m,'psnr_db':None if not m else 10*math.log10(((1<<b)-1)**2/m),'max_error':int(np.max(np.abs(a.astype(int)-c.astype(int))))}
hand=np.array([[0,0,1,1],[0,0,1,1],[1,0,0,0],[0,1,0,0]],np.uint8)
hd,H=encode(hand,1,0);assert np.array_equal(decode(hd),hand)
uniform=np.zeros((8,8),np.uint8);half=uniform.copy();half[:,4:]=1;checker=(np.indices((8,8)).sum(axis=0)%2).astype(np.uint8)
cases={}
for n,a in [('uniform',uniform),('half',half),('checker',checker)]:
    d,r=encode(a,1);assert np.array_equal(decode(d),a);cases[n]={k:r[k] for k in ['I','L','bits','file_bytes']}
grayblock=np.array([[100,104],[108,112]],np.uint8);gd,G=encode(grayblock,8,12);grec=decode(gd)
assert np.all(grec==106)
nonpow=np.array([[20,20,60,60,90],[20,20,60,60,90],[20,20,60,60,90]],np.uint8);pd,P=encode(nonpow);assert np.array_equal(decode(pd),nonpow)
source=HERE.parent/'2027-03-09-sobel-scharr/originals/photos/jones-point.jpg'
assert hashlib.sha1(source.read_bytes()).hexdigest()=='c7392271a3d198a7fbf5f428ac310adb322b1a93'
orig=Image.open(source).convert('L');crop=(184,0,696,512)
photo=np.array(orig.crop(crop).resize((128,128),Image.Resampling.LANCZOS))
thresholds=[0,8,16,32,48,64,96,128,255];images=[];pr=[];trees=[]
for t in thresholds:
    d,r=encode(photo,8,t);v=decode(d);assert np.max(np.abs(photo.astype(int)-v.astype(int)))<=t
    images.append(v);trees.append(r)
    pr.append({'T':t,**{k:r[k] for k in ['I','L','bits','file_bytes','padding_bits']},**metrics(photo,v,8)})
# Independent decoder + oracle check: exhaustive 2x2 binary and random non-square arrays.
stats={'exhaustive_cases':0,'exhaustive_pixels':0,'random_cases':0,'random_pixels':0,'max_error_bound_ok':0}
def check(a,b,t,category):
    d,r=encode(a,b,t);v=decode(d);o=oracle(a,t)
    assert np.array_equal(o,v);assert np.max(np.abs(a.astype(int)-v.astype(int)))<=t
    if t==0:assert np.array_equal(v,a)
    stats[category+'_cases']+=1;stats[category+'_pixels']+=a.size;stats['max_error_bound_ok']+=1
for seq in product((0,1),repeat=4):
    for t in (0,1):check(np.array(seq,np.uint8).reshape(2,2),1,t,'exhaustive')
rng=np.random.default_rng(1504)
for _ in range(96):
    shape=tuple(rng.integers(1,10,size=2));b=int(rng.choice([1,8]));a=rng.integers(0,2**b,size=shape,dtype=np.uint8)
    if rng.random()<.3:a[:,:max(1,shape[1]//2)]=int(a[0,0])
    for t in (0,int(rng.integers(0,2**b))):check(a,b,t,'random')
# independent bitstream parse small hand and malformed count/branch/padding.
def wrap(w,h,b,bits):
    extra=(-len(bits))%8
    return HEADER.pack(b'QT01',w,h,b,len(bits))+int(bits+'0'*extra,2).to_bytes((len(bits)+7)//8,'big')
rejected=0
for bad in (hd[:-1],hd+b'\0',wrap(2,2,1,'110000000'),wrap(2,2,8,'100000000'),wrap(2,2,1,'000'),wrap(1,1,1,'00')[:-1]+b'\x01',b'',b'BAD!'+hd[4:],wrap(0,1,1,'00'),wrap(4097,1,1,'00'),wrap(1,1,1,'000'),wrap(1,1,2,'000'),HEADER.pack(b'QT01',1,1,1,0),wrap(2,2,1,'0')):
    try:decode(bad)
    except ValueError:rejected+=1
assert rejected==14
res={'format':'QT01','header_bytes':HEADER.size,'hand':{k:H[k] for k in ['I','L','bits','file_bytes','tokens','leaves']},'hand_hex':hd.hex(),'synthetic':cases,'gray':{**{k:G[k] for k in ['I','L','bits','file_bytes','tokens']},**metrics(grayblock,grec,8)},'nonpower':{k:P[k] for k in ['I','L','bits','file_bytes','side']},'photo_crop':crop,'photo_size':[128,128],'photo_sha1':hashlib.sha1(source.read_bytes()).hexdigest(),'photo':pr,'test_seed':1504,'tests':stats,'malformed_rejected':rejected}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
# figures
FONT=os.getenv('QT_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
META=[]
def fig(rows=1,cols=1,h=4.5):return plt.subplots(rows,cols,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
    f.tight_layout(pad=.7) if i!=19 else None;p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
    im=Image.open(p);META.append({'path':f'assets/{i:02}.png','role':role,'type':'原照派生实际编码结果或原创计算示意','width':im.width,'height':im.height,'minimum_font_px':33})
blue='#3075a6';orange='#d87531';green='#348267';gray='#8994a2'
def im(a,v,title,depth=8):
    a.imshow(v,cmap='gray',vmin=0,vmax=(1<<depth)-1,interpolation='nearest');a.set_title(title);a.axis('off')
def blocks(a,v,r,title,depth=8,linewidth=.55):
    im(a,v,title,depth)
    for x,y,k,val,lo,hi in r['leaves']:a.add_patch(Rectangle((x-.5,y-.5),k,k,fill=False,edgecolor=orange,lw=linewidth))
def grid(a,v,title,depth=1):
    a.imshow(v,cmap='gray',vmin=0,vmax=(1<<depth)-1,interpolation='nearest');h,w=v.shape
    for y in range(h):
        for x in range(w):a.text(x,y,str(v[y,x]),ha='center',va='center',fontsize=22,color=('white' if v[y,x]<(1<<depth)/2 else 'black'))
    a.set(xticks=range(w),yticks=range(h),xlabel='x',ylabel='y',title=title)
    a.set_xticks(np.arange(-.5,w),minor=True);a.set_yticks(np.arange(-.5,h),minor=True);a.grid(which='minor',color='#bdc4cc',lw=.8);a.tick_params(which='minor',length=0)
#1 real image with leaf boundaries vs reconstruction
f,ax=fig(2,2,7.0)
im(ax[0,0],photo,'参考图 128×128');im(ax[0,1],images[3],'T=32 重建')
blocks(ax[1,0],images[3],trees[3],'T=32 实际叶块');blocks(ax[1,1],images[6],trees[6],'T=96 实际叶块')
save(f,1,'真实照片重建与两种阈值的真实不同大小叶块')
f,ax=fig(h=4.8);a=ax[0,0];grid(a,hand,'4×4 二值输入：每个格子是一像素')
save(f,2,'手算4×4像素值与零基坐标')
f,ax=fig(h=4.8);a=ax[0,0];im(a,hand,'第一次四等分：固定子块顺序',1)
for x,y,k in children(0,0,4):
 a.add_patch(Rectangle((x-.5,y-.5),k,k,fill=False,edgecolor=orange,lw=3))
 for j,(xx,yy,kk) in enumerate(children(0,0,4)):
    if (xx,yy,kk)==(x,y,k):a.text(x+.5,y+.5,['① 西北','② 东北','③ 西南','④ 东南'][j],ha='center',va='center',color='black',fontsize=18,bbox=dict(facecolor='white',alpha=.85,pad=2))
save(f,3,'根节点的四等分顺序及空间位置')
f,ax=fig(h=4.6);a=ax[0,0];blocks(a,hand,H,'仅西南块继续拆成四个像素',1,3)
for i,(x,y,k,v,_,_) in enumerate(H['leaves']):a.text(x+(k-1)/2,y+(k-1)/2,str(v),ha='center',va='center',fontsize=26,color='white' if not v else 'black')
save(f,4,'实际无损叶块边界与该块常值')
f,ax=fig(h=5.4);a=ax[0,0];a.axis('off');a.set(xlim=(0,10),ylim=(0,6.5))
nodes=[(5,5.85,'根',True),(1.25,3.9,'0',False),(3.75,3.9,'1',False),(6.25,3.9,'西南',True),(8.75,3.9,'0',False),(4.4,1.3,'1',False),(5.65,1.3,'0',False),(6.9,1.3,'0',False),(8.15,1.3,'1',False)]
for j in range(1,5):a.plot([5,nodes[j][0]],[5.85,nodes[j][1]],c=gray,lw=2)
for j in range(5,9):a.plot([6.25,nodes[j][0]],[3.9,nodes[j][1]],c=gray,lw=2)
for x,y,label,internal in nodes:a.text(x,y,label,ha='center',va='center',fontsize=20,bbox=dict(boxstyle='round,pad=.35',facecolor='#cce2ef' if internal else '#f5dcb2',edgecolor=blue if internal else orange))
a.text(5,.1,'蓝：内部节点　橙：叶节点',ha='center')
save(f,5,'树形结构与四个固定次序分支')
f,ax=fig(h=4.5);a=ax[0,0];a.axis('off');a.set(xlim=(0,10),ylim=(0,5))
for y,(label,toks) in zip([4,2.7,1.4],[('根与上半',H['tokens'][:3]),('西南及四子',H['tokens'][3:8]),('最后东南',H['tokens'][8:])]):
 a.text(.1,y,label,ha='left',va='center',fontsize=17)
 for i,t in enumerate(toks):
    a.text(3.7+i*1.35,y,t,ha='center',va='center',fontsize=22,bbox=dict(facecolor='#cce2ef' if t=='1' else '#f5dcb2',edgecolor=gray,boxstyle='round,pad=.25'))
a.text(5,.35,'顺序拼接：16个有效位',ha='center',fontsize=18)
save(f,6,'先序序列化标签与叶值位组')
f,ax=fig(h=4.6);a=ax[0,0];a.axis('off');a.set(xlim=(0,10),ylim=(0,5.5))
for i,(txt,wid,c) in enumerate([('魔数 4B',4,blue),('宽 2B',2,gray),('高 2B',2,gray),('位深 1B',1,green),('位数 4B',4,orange)]):
    y=4.9-i*.82;a.add_patch(Rectangle((.4,y-.27),wid*1.25,.54,color=c,alpha=.9));a.text(5.7,y,txt,ha='left',va='center')
a.text(5,.6,'13字节头 + 位流（末尾补0）',ha='center')
save(f,7,'自定义文件头字段及字节长度')
f,ax=fig(1,3,3.5)
# show decode states as gray unset, then filled, then complete
v=np.full((4,4),.5);v[:2,:2]=0
for a,z,n in zip(ax.flat,[v,np.array([[0,0,1,1],[0,0,1,1],[.5,.5,.5,.5],[.5,.5,.5,.5]]),hand],['读完西北','读完东北','全部读完']):im(a,z,n,1)
save(f,8,'解码按流顺序填充区域，灰色为尚未填充')
f,ax=fig(1,3,3.3)
for a,v,n in zip(ax.flat,[uniform,half,checker],['全黑','半黑半白','棋盘']):
 im(a,v,n,1);a.add_patch(Rectangle((-.5,-.5),8,8,fill=False,edgecolor=gray,lw=2,clip_on=False))
save(f,9,'相同尺寸而局部规律不同的人工二值图')
f,ax=fig(h=4.8);a=ax[0,0];vals=[cases[k]['bits'] for k in ['uniform','half','checker']];br=a.bar(['全黑','半黑半白','棋盘'],vals,color=[green,blue,orange]);a.axhline(64,ls='--',color=gray,label='原始64 bit');a.set(ylabel='有效载荷（bit）',title='同为8×8二值图，实际位流大小');a.bar_label(br,padding=4,fontsize=16);a.set_ylim(0,180);a.legend()
save(f,10,'实际载荷位数与逐像素存储的对照')
f,ax=fig(1,2,3.9);grid(ax[0,0],grayblock,'输入',8);grid(ax[0,1],grec,'T=12：整块106',8)
# label contrast fix: low gray dark values
save(f,11,'2×2灰度块阈值与舍入均值重建')
f,ax=fig(h=4.5);a=ax[0,0];v=np.arange(97,116);loss=[sum((int(i)-k)**2 for i in grayblock.flat) for k in v];a.plot(v,loss,'o-',color=blue);a.scatter([106],[80],c=orange,s=90,zorder=3);a.set(xlabel='整数代表灰度',ylabel='SSE（灰度码值²）',title='同一块像素：均值使平方误差最小');a.grid(alpha=.2)
save(f,12,'代表值选择与平方误差最小的实际计算')
f,ax=fig(1,2,4.0);im(ax[0,0],nonpow,'原尺寸 5×3');padded=np.pad(nonpow,((0,5),(0,3)),mode='edge');blocks(ax[0,1],padded,P,'补边至 8×8')
ax[0,1].add_patch(Rectangle((-.5,-.5),5,3,fill=False,edgecolor=green,lw=3))
save(f,13,'非二次幂矩形补边与原有效区域框')
f,ax=fig(1,2,4.6);a=ax[0,0];a.imshow(orig,cmap='gray',vmin=0,vmax=255);a.add_patch(Rectangle((184,0),512,512,fill=False,edgecolor=orange,lw=3));a.axis('off');a.set_title('USCG原照与裁剪');im(ax[0,1],photo,'128×128 参考')
save(f,14,'真实公版原照片、裁剪定位和缩小后的实验输入')
f,ax=fig(2,2,6.9)
for a,j in zip(ax.flat,[0,3,5,6]):im(a,images[j],f'T={thresholds[j]}：{pr[j]["L"]}叶')
save(f,15,'同一真实图阈值改变的实际重建')
f,ax=fig(2,2,6.9)
for a,j in zip(ax.flat,[1,3,5,6]):blocks(a,images[j],trees[j],f'T={thresholds[j]}')
save(f,16,'真实图不同阈值的完整空间分块实际边界')
f,ax=fig(h=4.6);a=ax[0,0];a.plot(thresholds,[z['bits']/16384 for z in pr],'o-',c=blue,lw=2);a.axhline(8,c=gray,ls='--',label='原始8 bit/像素');a.set(xlabel='灰度极差阈值 T',ylabel='有效载荷（bit/像素）',title='实际位预算随阈值变化');a.grid(alpha=.2);a.legend()
save(f,17,'灰度照片的实际有效载荷bit/像素')
f,ax=fig(2,1,7.0)
for a,zs,tt in [(ax[0,0],pr[:-1],'T=0～128 局部放大'),(ax[1,0],pr,'包括T=255的完整曲线')]:
 a.plot([z['T'] for z in zs],[z['mse'] for z in zs],'o-',c=orange,lw=2);a.set(xlabel='灰度极差阈值 T',ylabel='MSE（码值²）',title=tt);a.grid(alpha=.2)
save(f,18,'原图重建误差的实际阈值曲线')
f,ax=fig(1,2,4.9)
for a,j in zip(ax.flat,[3,6]):
 err=np.abs(photo.astype(int)-images[j].astype(int));m=a.imshow(err,cmap='magma',vmin=0,vmax=96,interpolation='nearest');a.set_title(f'T={thresholds[j]}');a.axis('off')
f.suptitle('绝对灰度误差（同尺度0～96）',fontsize=18)
f.subplots_adjust(left=.04,right=.96,top=.83,bottom=.28,wspace=.12)
f.colorbar(m,cax=f.add_axes([.18,.17,.64,.035]),orientation='horizontal',ticks=[0,48,96],label='绝对灰度误差')
save(f,19,'同一色阶实际误差空间分布')
f,ax=fig(h=3.9);a=ax[0,0];a.axis('off')
for y,txt in [(0.87,'独立逐像素候选块验证'),(.64,f'{stats["exhaustive_cases"]}组穷举，{stats["exhaustive_pixels"]}像素'),(.41,f'{stats["random_cases"]}组随机，{stats["random_pixels"]}像素'),(.18,'解码结果与独立模型完全一致'),(-.02,f'{rejected}种畸形输入正确拒绝')]:a.text(.5,y,txt,ha='center',fontsize=18)
save(f,20,'独立oracle和非法位流验证实际覆盖量')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
