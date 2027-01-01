"""Integer 5/3 lifting at zero origin, row-first teaching transform (not JP2 codec)."""
from pathlib import Path
import os,math,json,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
SRC=HERE.parent/'2027-03-09-sobel-scharr/originals/photos/jones-point.jpg'
assert hashlib.sha1(SRC.read_bytes()).hexdigest()=='c7392271a3d198a7fbf5f428ac310adb322b1a93'
FONT=next((f for f in [os.getenv('WAVELET_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PALE='#dce8eb';W=960;meta=[]
def fwd(x):
    x=np.asarray(x,dtype=np.int64);n=x.shape[-1]
    assert n>=1
    e=x[...,::2].copy();o=x[...,1::2]
    if n==1:return e
    a=np.arange(o.shape[-1]);d=o-(e[...,a]+e[...,np.minimum(a+1,e.shape[-1]-1)])//2
    b=np.arange(e.shape[-1]);s=e+(d[...,np.maximum(b-1,0)]+d[...,np.minimum(b,d.shape[-1]-1)]+2)//4
    return np.concatenate([s,d],axis=-1)
def inv(y):
    y=np.asarray(y,dtype=np.int64);n=y.shape[-1];assert n>=1
    if n==1:return y.copy()
    k=(n+1)//2;s=y[...,:k];d=y[...,k:];b=np.arange(k)
    e=s-(d[...,np.maximum(b-1,0)]+d[...,np.minimum(b,d.shape[-1]-1)]+2)//4
    a=np.arange(d.shape[-1]);o=d+(e[...,a]+e[...,np.minimum(a+1,k-1)])//2
    out=np.empty_like(y);out[...,::2]=e;out[...,1::2]=o;return out
def oracle(x):
    x=list(map(int,x));n=len(x)
    if n==1:return x
    def mirror(i):
      p=i%(2*(n-1));return p if p<n else 2*(n-1)-p
    hi={i:x[i]-math.floor((x[mirror(i-1)]+x[mirror(i+1)])/2) for i in range(1,n,2)}
    low=[x[i]+math.floor((hi[mirror(i-1)]+hi[mirror(i+1)]+2)/4) for i in range(0,n,2)]
    return low+list(hi.values())
def fwd2(x):return fwd(fwd(x).T).T
def inv2(x):return inv(inv(x.T).T)
def ref2(x):return np.array([oracle(row) for row in np.array([oracle(row) for row in x]).T]).T
def multi(x,levels):
    y=x.copy();h,w=y.shape;sh=[]
    for _ in range(levels):
      sh.append((h,w));y[:h,:w]=fwd2(y[:h,:w]);h,w=(h+1)//2,(w+1)//2
    return y,sh
def unmulti(x,sh):
    y=x.copy()
    for h,w in reversed(sh):y[:h,:w]=inv2(y[:h,:w])
    return y
def ent(x):
    _,c=np.unique(x,return_counts=True);p=c/c.sum();return float(-np.sum(p*np.log2(p)))
def stats(x):
    return {'shape':list(x.shape),'min':int(x.min()),'max':int(x.max()),'zero_fraction':float(np.mean(x==0)),'abs_le_2':float(np.mean(abs(x)<=2)),'entropy':ent(x)}
x=np.array([10,13,14,10,12,15,20,17]);e=x[::2];o=x[1::2];p=(e+np.r_[e[1:],e[-1]])//2;d=o-p;u=(np.r_[d[0],d[:-1]]+d+2)//4;s=e+u;pack=fwd(x);assert np.array_equal(pack,np.r_[s,d])
odd=np.r_[x,16];oddpack=fwd(odd);one=fwd([27])
orig=Image.open(SRC).convert('L');arr=np.array(orig,dtype=np.int64);h,w=arr.shape;h1,w1=(h+1)//2,(w+1)//2;y=fwd2(arr);back=inv2(y);assert np.array_equal(arr,back)
bands={'LL':y[:h1,:w1],'HxLy':y[:h1,w1:],'LxHy':y[h1:,:w1],'HH':y[h1:,w1:]}
M,sh=multi(arr,3);recon=unmulti(M,sh);assert np.array_equal(recon,arr)
threshold=y.copy()
for name,a in bands.items():
 if name!='LL':
    z=threshold[:h1,w1:] if name=='HxLy' else threshold[h1:,:w1] if name=='LxHy' else threshold[h1:,w1:]
    z[abs(z)<=6]=0
loss=inv2(threshold);err=loss-arr
nchange=int(np.count_nonzero(threshold!=y));nerr=int(np.count_nonzero(err));mse=float(np.mean(err**2))
# small separable table demonstrates actual rows and columns
toy=np.array([[10,13,14,10],[12,15,16,12],[16,17,18,17],[20,19,19,18]],dtype=np.int64)
row=fwd(toy);toy2=fwd2(toy)
rng=np.random.default_rng(20270102);c1=c2=c3=0
for n in range(1,34):
 for _ in range(50):
    q=rng.integers(-4096,4096,n,dtype=np.int64); z=fwd(q);assert z.tolist()==oracle(q);assert np.array_equal(inv(z),q);c1+=1
for H in range(1,18):
 for Ww in range(1,18):
    q=rng.integers(-1024,1024,(H,Ww),dtype=np.int64);z=fwd2(q);assert np.array_equal(z,ref2(q));assert np.array_equal(inv2(z),q);c2+=1
    a,ss=multi(q,3);assert np.array_equal(unmulti(a,ss),q);c3+=1
r={'toy':{'x':x.tolist(),'e':e.tolist(),'o':o.tolist(),'p':p.tolist(),'d':d.tolist(),'u':u.tolist(),'s':s.tolist(),'packed':pack.tolist(),'odd_x':odd.tolist(),'odd_packed':oddpack.tolist(),'single':one.tolist()},'toy2d':{'source':toy.tolist(),'rows':row.tolist(),'coeff':toy2.tolist()},'photo':{'width':w,'height':h,'count':int(arr.size),'raw_sha256':hashlib.sha256(arr.astype(np.uint8).tobytes()).hexdigest(),'reconstructed_sha256':hashlib.sha256(recon.astype(np.uint8).tobytes()).hexdigest(),'max_abs_error':int(abs(arr-recon).max()),'raw_stats':stats(arr),'all_bands':stats(y),'bands':{name:stats(a) for name,a in bands.items()},'weighted_band_entropy':sum(a.size*ent(a) for a in bands.values())/arr.size,'levels':sh,'threshold':{'value':6,'changed_coefficients':nchange,'changed_pixels':nerr,'mse':mse,'max_abs_error':int(abs(err).max())}},'tests':{'random_1d':c1,'random_2d':c2,'multilevel_2d':c3}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,2400),BG);self.d=ImageDraw.Draw(self.im);self.box=[];self.sizes=[];self.text(title,44,26,46);self.y=100
    if sub:self.text(sub,44,self.y,34,GRAY);self.y+=72
 def text(self,s,x,y,size=36,c=INK):
    f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),str(s),font=f,anchor='lt');assert b[0]>=0 and b[2]<=W and b[1]>=0 and b[3]<2400,(s,b)
    assert all(b[2]<=a[0] or a[2]<=b[0] or b[3]<=a[1] or a[3]<=b[1] for a in self.box),(s,b)
    self.box.append(b);self.sizes.append(size);self.d.text((x,y),str(s),font=f,fill=c,anchor='lt')
 def note(self,s,c=INK):self.text(s,44,self.y,34,c);self.y+=55
 def table(self,heads,rows,widths):
    xs=[40]
    for ww in widths:xs.append(xs[-1]+ww)
    yy=self.y
    for i,a in enumerate(heads):self.text(a,xs[i]+8,yy,34,BLUE)
    yy+=56
    for j,row in enumerate(rows):
      if j%2==0:self.d.rectangle((40,yy-8,920,yy+46),fill='#e8efee')
      for i,a in enumerate(row):self.text(str(a),xs[i]+8,yy,34)
      yy+=61
    self.y=yy+12
 def seq(self,label,vals,color=BLUE):
    self.text(label,44,self.y,34,color);self.y+=60
    n=len(vals);size=min(100,860//n);left=(W-size*n)//2
    for j,v in enumerate(vals):
      l=left+j*size;self.d.rounded_rectangle((l,self.y,l+size-6,self.y+65),radius=6,fill=PALE,outline=color,width=3)
      st=str(v);self.text(st,int(l+(size-6-ImageFont.truetype(FONT,35).getlength(st))/2),self.y+14,35,color)
    self.y+=95
 def pic(self,a,width=800,mode='raw',factor=3):
    if mode=='high':a=np.clip(128+factor*a,0,255)
    else:a=np.clip(a,0,255)
    im=Image.fromarray(a.astype(np.uint8)).convert('RGB');im=im.resize((width,round(width*im.height/im.width)),Image.Resampling.NEAREST);self.im.paste(im,((W-width)//2,self.y));self.y+=im.height+24
 def two(self,a,b,la,lb,mode='raw',factor=3):
    for i,(x,l) in enumerate([(a,la),(b,lb)]):
      left=45+445*i;self.text(l,left,self.y,34)
      if mode=='high':x=np.clip(128+factor*x,0,255)
      else:x=np.clip(x,0,255)
      im=Image.fromarray(x.astype(np.uint8)).convert('RGB');im=im.resize((420,round(420*im.height/im.width)),Image.Resampling.NEAREST);self.im.paste(im,(left,self.y+60))
    self.y+=60+max(round(420*a.shape[0]/a.shape[1]),round(420*b.shape[0]/b.shape[1]))+28
 def matrix(self,a,quad=False,plain=False):
    hh,ww=a.shape;side=100;left=(W-ww*side)//2
    for i in range(hh):
      for j in range(ww):
       x=left+j*side;y=self.y+i*side
       self.d.rectangle((x,y,x+side-5,y+side-5),fill=('#e6e9e7' if plain else '#e3edf0' if j<ww//2 else '#f3e3d9'),outline=GRAY,width=2)
       st=str(a[i,j]);self.text(st,int(x+(side-5-ImageFont.truetype(FONT,37).getlength(st))/2),y+29,37)
    if quad:
      self.d.line((left,self.y+hh//2*side-2,left+ww*side-5,self.y+hh//2*side-2),fill=INK,width=7)
      self.d.line((left+ww//2*side-2,self.y,left+ww//2*side-2,self.y+hh*side-5),fill=INK,width=7)
    self.y+=hh*side+20
 def save(self,n,role):
    hh=int(self.y+32);assert max(b[3] for b in self.box)<hh
    for b in self.box:
      assert max(hi-lo for lo,hi in self.im.crop(b).getextrema())>15,(role,b)
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'公有领域照片衍生/原创数值图' if n in [1,2,14,15,16,18,19] else '原创计算图','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
sheet=Sheet('一张照片，能否拆开再拼回去？','美国海岸警卫队1961年原照，转为8位灰度');sheet.pic(arr);sheet.note(f'{w}×{h} 像素，所有灰度样本为整数。');sheet.save(1,'真实公有领域照片和实际输入')
sht=Sheet('低频轮廓与高频细节分开','原图第一级实际5/3变换');sht.two(bands['LL'],bands['HxLy'],'低 x、低 y','高 x、低 y',mode='raw');# redraw right with signed visualization, exact dimensions
# replace high image in right slot, center 128 gain3
right=np.clip(128+3*bands['HxLy'],0,255);im=Image.fromarray(right.astype(np.uint8)).convert('RGB');im=im.resize((420,round(420*im.height/im.width)),Image.Resampling.NEAREST);sht.im.paste(im,(490,232))
sht.note('右图：灰度128表示系数0，增益3。');sht.note('两图显示截断，不修改原系数。');sht.save(2,'真实低频和一种高频系数视觉区别')
sht=Sheet('八个整数，先按位置分组','索引从0开始；偶数索引不是偶数值');sht.seq('原序列',x);sht.seq('偶位置 e',e);sht.seq('奇位置 o',o,ORANGE);sht.save(3,'实际贯穿八元素奇偶拆分')
sht=Sheet('先预测奇位置','两侧偶位置均值，向负无穷取整');sht.table(['奇位置','左偶','右偶','预测'],[[str(2*i+1),str(e[i]),str(e[min(i+1,3)]),str(p[i])] for i in range(4)],[180,210,210,225]);sht.note('最右侧借镜像偶点，仍为20。');sht.save(4,'预测均值、端点镜像的每个实际计算')
sht=Sheet('高频细节就是预测误差','d = 原奇位置 − 预测');sht.table(['原奇值','预测','细节 d'],[[str(a),str(b),str(c)] for a,b,c in zip(o,p,d)],[280,280,280]);sht.note('误差有正有负，不能用无符号8位存。');sht.save(5,'实际四个带符号预测残差')
sht=Sheet('再更新偶位置','修正量 = floor((左d+右d+2)/4)');sht.table(['偶位置','左d','右d','修正量'],[[str(i*2),str(d[max(0,i-1)]),str(d[i]),str(u[i])] for i in range(4)],[180,210,210,225]);sht.note('左边界借第一个细节，值为1。');sht.save(6,'实际更新量和左端点镜像')
sht=Sheet('八个输入，仍然八个系数','低频 s = e+修正量；高频为 d');sht.seq('更新前偶位置',e);sht.seq('低频 s',s,GREEN);sht.seq('最终打包 [s | d]',pack);sht.save(7,'实际系数存储总数不变')
sht=Sheet('逆变换：先撤销更新','e = s−原来同样的修正量');sht.table(['低频 s','修正','偶 e'],[[str(a),str(b),str(c)] for a,b,c in zip(s,u,e)],[280,280,280]);sht.save(8,'逆更新还原偶样本')
sht=Sheet('逆变换：再撤销预测','恢复奇位置后按原次序交织');sht.table(['细节 d','预测','原奇值'],[[str(a),str(b),str(c)] for a,b,c in zip(d,p,o)],[280,280,280]);sht.seq('复原的八个样本',inv(pack),GREEN);sht.save(9,'逆预测及原样本无损恢复')
sht=Sheet('负数必须向下取整','向零截断与 floor 不是一回事');sht.table(['表达式','floor','向零截断'],[['−2/4','−1','0'],['−5/2','−3','−2'],['3/2','1','1']],[300,240,300]);sht.note('预测和更新必须与逆变换使用同一规则。');sht.save(10,'负数整除错误的示范')
sht=Sheet('奇数长度：低频多保留一项','9点端部最后是偶位置，1点原样保留');sht.seq('九点输入',odd);sht.seq('九个系数',oddpack);sht.note('前5个低频，后4个高频。');sht.note('单点 [27] → [27]（无高频）');sht.save(11,'奇数和单元素边界真实处理')
sht=Sheet('从一维扩展到二维','4×4整数小图；先逐行');sht.note('原样本');sht.matrix(toy,plain=True);sht.note('行变换：左低频，右高频');sht.matrix(row);sht.save(12,'同一4×4格实际行变换')
sht=Sheet('每列再做相同变换','上低 y，下高 y；左低 x，右高 x');sht.matrix(toy2,quad=True);sht.table(['左上','右上','左下','右下'],[['LL','HxLy','LxHy','HH']],[210,210,210,210]);sht.note('四块仍共16个系数。');sht.save(13,'4×4实际列变换后的四块')
sht=Sheet('真实照片的四个子带','高频均使用128+3d显示，超范围截断');sht.two(bands['LL'],bands['HxLy'],'LL 401×309','HxLy 400×309');# replace high right
im=Image.fromarray(np.clip(128+3*bands['HxLy'],0,255).astype(np.uint8)).convert('RGB');im=im.resize((420,round(420*im.height/im.width)),Image.Resampling.NEAREST);sht.im.paste(im,(490,232))
sht.two(bands['LxHy'],bands['HH'],'LxHy 401×308','HH 400×308',mode='high');sht.note('左上低频近似原照，三块保留变化细节。');sht.save(14,'真实四子带及奇数宽高')
sht=Sheet('只继续分解左上低频块','三层分解：所有系数仍有原样本总数');viz=np.clip(128+3*M,0,255).astype(np.uint8);lh,lw=(sh[-1][0]+1)//2,(sh[-1][1]+1)//2;viz[:lh,:lw]=np.clip(M[:lh,:lw],0,255);sht.pic(viz);sht.note(f'最内层 LL：{lw}×{lh}；其它位置为细节。');sht.note('显示：高频128+3d，低频直接截断。');sht.save(15,'真实三级小波打包结构')
sht=Sheet('全系数保留：逐像素恢复','灰度解码样本的差值每一项都是0');sht.two(arr,recon,'原始灰度样本','三级逆变换');sht.note(f'最大绝对差 = {int(abs(arr-recon).max())}；{arr.size:,} 个样本。');sht.save(16,'真实图像三级逆变换逐点相等')
sht=Sheet('细节系数多数靠近零','实际样本分布，不代表压缩文件大小');sht.table(['子带','绝对值≤2','最小/最大'],[[n,f'{100*stats(a)["abs_le_2"]:.1f}%',f'{a.min()}/{a.max()}'] for n,a in bands.items()],[230,325,300]);sht.note(f'原始样本熵 {ent(arr):.3f} bit/样本');sht.note(f'分带加权熵 {r["photo"]["weighted_band_entropy"]:.3f} bit/系数');sht.save(17,'实际系数分布和经验熵')
sht=Sheet('若把微小细节清零','高频绝对值≤6设为零；原像素并未清零');sht.two(arr,loss,'原灰度','逆变换后');sht.note(f'{nerr:,} 个像素不再相同。');sht.save(18,'丢失细节后真实重建照片')
sht=Sheet('肉眼不明显，也已不是无损','误差图：灰色128为0，增益10');sht.pic(np.clip(128+10*err,0,255));sht.note(f'最大绝对误差 {abs(err).max()}；MSE {mse:.3f} 灰度级²');sht.save(19,'实际逐点误差分布反例')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False,indent=2))

