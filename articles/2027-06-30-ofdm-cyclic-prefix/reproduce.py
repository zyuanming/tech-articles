"""Offline OFDM cyclic-prefix experiment with artificial numerical arrays only."""
from pathlib import Path
from collections import Counter
import json, math, platform, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageColor
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets'; OUT.mkdir(exist_ok=True)
SEED=20270102
rng=np.random.default_rng(SEED)
def prefix(x,p):
    x=np.asarray(x)
    assert 0<=p<=len(x)
    return np.concatenate((x[-p:] if p else x[:0],x))
def stream_receive(blocks,h,p,i,offset=0):
    n=len(blocks[i])
    assert all(len(x)==n for x in blocks) and len(h)<=n
    seq=np.concatenate([prefix(x,p) for x in blocks])
    out=np.convolve(seq,h)
    start=i*(n+p)+p+offset
    return out[start:start+n]
def circular(x,h):
    n=len(x)
    return np.array([sum(w*x[(t-m)%n] for m,w in enumerate(h)) for t in range(n)])
def direct_absolute(blocks,h,p,i,offset=0):
    # Independent sample-address oracle: find block and within-block position
    # from absolute clock; no concatenated convolution, no cyclic formula.
    n=len(blocks[0]); period=n+p
    def value(t):
        if t<0 or t>=period*len(blocks):return 0
        b,q=divmod(t,period)
        return blocks[b][n-p+q] if q<p else blocks[b][q-p]
    start=i*period+p+offset
    return np.array([sum(w*value(start+t-m) for m,w in enumerate(h)) for t in range(n)])
def complex_list(a):
    return [[float(z.real),float(z.imag)] for z in np.asarray(a,dtype=complex)]
def ma(a):return float(np.max(np.abs(a))) if np.size(a) else 0.0

# Four-point exact real example; exactly representable binary fractions.
q=np.array([9.,8.,7.,6.]);x=np.array([1.,2.,3.,4.]);r=np.array([4.,5.,-2.,7.]);h=np.array([1.,.5,.25])
n=len(x);blocks=[q,x,r]
ys=[stream_receive(blocks,h,p,1) for p in range(3)]
yc=circular(x,h)
assert np.array_equal(yc,[3.75,3.5,4.25,6.])
assert np.array_equal(ys[0],[5.75,4.,4.25,6.])
assert np.array_equal(ys[1],[4.5,3.5,4.25,6.])
assert np.array_equal(ys[2],yc)
# Two zero guard samples, not copies.
zgseq=np.concatenate([np.zeros(2),q,np.zeros(2),x,np.zeros(2),r])
zero_y=np.convolve(zgseq,h)[8:12]
assert np.array_equal(zero_y,[1.,2.5,4.25,6.])
X=np.fft.fft(x); H=np.fft.fft(h,n);Y=np.fft.fft(yc);assert np.allclose(Y,H*X)
A=np.array([[sum(h[m] for m in range(len(h)) if (t-m)%n==j) for j in range(n)] for t in range(n)])
assert np.array_equal(A@x,yc)
# Complex DFT-domain input; exact chosen artificial symbols.
Z=np.array([1+1j,-1+1j,2-1j,1-2j])
zx=np.fft.ifft(Z);zy=stream_receive([q,zx,r],h,2,1);zY=np.fft.fft(zy)
assert np.allclose(zy,circular(zx,h)) and np.allclose(zY/H,Z)
# Frequency coupling matrix from current input alone; previous block separately accounted for.
def coupling(p):
    mats=[]
    for k in range(n):
        z=np.eye(n,dtype=complex)[k]
        v=np.fft.ifft(z)
        mats.append(np.fft.fft(stream_receive([np.zeros(n),v,np.zeros(n)],h,p,1)))
    return np.array(mats).T
K0,K1,K2=[coupling(p) for p in range(3)]
assert np.allclose(K2,np.diag(H))
q_other=np.array([1.,2.,3.,4.]); qdiff=[stream_receive([q_other,x,r],h,p,1) for p in range(3)]
assert np.array_equal(qdiff[2],yc)
# Timing example, P=3, L-1=2, early one sample within margin.
time_ok=stream_receive(blocks,h,3,1)
time_early=stream_receive(blocks,h,3,1,-1)
time_late=stream_receive(blocks,h,3,1,1)
assert np.array_equal(time_early,np.roll(yc,1))
assert not np.array_equal(time_late,np.roll(yc,-1))
# Null and near null.
hnull=np.array([1.,-1.]);hdeep=np.array([1.,-.99])
Hnull=np.fft.fft(hnull,n);Hd=np.fft.fft(hdeep,n)
assert Hnull[0]==0
null_y0=circular(x,hnull);null_y1=circular(x+3,hnull);assert np.array_equal(null_y0,null_y1)
e=np.ones(n)*.02  # deterministic additive FFT-bin perturbation, not noise power
amp=np.abs(e/Hd)
# Time-varying multiplication during one block breaks frequency diagonalization even with prefix.
vary=np.array([1.,1.,2.,2.]); pure=np.fft.ifft([0,1,0,0]);vary_y=np.fft.fft(vary*pure)
assert ma(vary_y[[0,2,3]])>0
orth=np.exp(2j*np.pi*np.arange(n)[:,None]*np.arange(n)[None,:]/n)
gram=orth.conj().T@orth/n;assert np.allclose(gram,np.eye(n))
# Exact Gaussian integer direct circular/linear comparisons with prefix.
stats=[];max_exact=0.;max_fft=0.;max_equal=0.; max_oracle=0.;insufficient_diff=0;insufficient_total=0;gain_floor=.3
for N in [1,2,4,8,16,32]:
    t=Counter()
    for trial in range(60):
        L=int(rng.integers(1,N+1))
        h1=rng.integers(-3,4,L)+1j*rng.integers(-3,4,L)
        if h1[-1]==0:h1[-1]=1+0j
        b=[rng.integers(-4,5,N)+1j*rng.integers(-4,5,N) for _ in range(3)]
        for P in sorted(set([0,L-1,N,min(N,L),max(0,L-2)])):
            got=stream_receive(b,h1,P,1);ref=direct_absolute(b,h1,P,1)
            err=ma(got-ref);max_oracle=max(max_oracle,err);assert err==0
            t['all']+=1
            c=circular(b[1],h1)
            if P>=L-1:
                err=ma(got-c);max_exact=max(max_exact,err);assert err==0
                t['sufficient']+=1
                HH=np.fft.fft(h1,N);XX=np.fft.fft(b[1]);YY=np.fft.fft(got)
                e1=ma(YY-HH*XX);max_fft=max(max_fft,e1);assert e1<1e-9
                good=np.abs(HH)>=gain_floor
                e2=ma(YY[good]/HH[good]-XX[good]);max_equal=max(max_equal,e2);assert e2<1e-9
                t['equalized_bins']+=int(good.sum());t['excluded_bins']+=int((~good).sum())
            else:
                insufficient_total+=1;t['short']+=1
                if ma(got-c)>0:insufficient_diff+=1;t['short_diff']+=1
    stats.append(dict(N=N,**t))
def totals(k):return sum(s.get(k,0) for s in stats)
assert totals('all')==totals('sufficient')+totals('short')
assert stream_receive([q,x,r],[2],0,1).tolist()==[2,4,6,8]
results=dict(python=platform.python_version(),numpy=np.__version__,seed=SEED,scope='Offline artificial complex discrete arrays, causal FIR, exact block timing unless explicitly varied, no real radio/RF, music, packets or performance measurement.',previous=q.tolist(),x=x.tolist(),next=r.tolist(),h=h.tolist(),y_by_prefix=[v.tolist() for v in ys],circular=yc.tolist(),zero_guard=zero_y.tolist(),matrix=A.tolist(),X=complex_list(X),H=complex_list(H),Y=complex_list(Y),input_symbols=complex_list(Z),ifft_samples=complex_list(zx),complex_received=complex_list(zy),received_bins=complex_list(zY),recovered=complex_list(zY/H),coupling_abs=[np.abs(K).tolist() for K in (K0,K1,K2)],changed_previous=q_other.tolist(),changed_previous_outputs=[v.tolist() for v in qdiff],timing=dict(P=3,late=time_late.tolist(),early=time_early.tolist(),ideal=time_ok.tolist(),ideal_shift_late=np.roll(yc,-1).tolist()),null=dict(h=hnull.tolist(),H=complex_list(Hnull),input0=x.tolist(),input1=(x+3).tolist(),y=null_y0.tolist()),deep=dict(h=hdeep.tolist(),H=complex_list(Hd),bin_perturbation=.02,restored_bin_error=amp.tolist()),time_varying=dict(gain=vary.tolist(),input_bins=complex_list(np.fft.fft(pure)),output_bins=complex_list(vary_y)),stats=stats,max_exact=max_exact,max_absolute_oracle=max_oracle,max_fft=max_fft,max_equalization=max_equal,gain_floor=gain_floor,insufficient_total=insufficient_total,insufficient_different=insufficient_diff,unit_impulse=[2,4,6,8])
(HERE/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:results[k] for k in ['X','H','Y','time_varying','timing','input_symbols','ifft_samples','complex_received','received_bins','recovered','stats','max_fft','max_equalization','insufficient_total','insufficient_different']},ensure_ascii=False,indent=2))

W=960; BG='#f8fafc'; INK='#172b42'; GRAY='#405771'; BLUE='#104a95'; ORANGE='#a93d08'; GREEN='#08684e'; PALE='#e7edf5'; GRID='#9aafc4'; PURPLE='#72398c'; WHITE='#ffffff'; GOLD='#fff0d6'; MINT='#e2f3ec'
FONT=next(p for p in [os.getenv('OFDM_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if p and Path(p).is_file())
INDEX=int(os.getenv('OFDM_FONT_INDEX','2')); CMAP=TTFont(FONT,fontNumber=INDEX).getBestCmap()
def rgb(c):return ImageColor.getrgb(c)
def lum(c):
    v=[q/255 for q in rgb(c)]
    return sum(w*(q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4) for q,w in zip(v,[.2126,.7152,.0722]))
def contrast(a,b):
    l,h=sorted([lum(a),lum(b)]);return (h+.05)/(l+.05)
meta=[]
class Sheet:
    def __init__(self,title,sub=None):
        self.im=Image.new('RGB',(W,3800),BG);self.d=ImageDraw.Draw(self.im);self.boxes=[];self.y=30
        self.txt(36,self.y,title,42);self.y+=75
        if sub:self.note(sub,GRAY)
    def txt(self,x,y,t,size=36,color=INK,anchor=None,back=BG,frame=None):
        t=str(t);assert size>=34 and all(ord(q) in CMAP or q.isspace() for q in t),(t,[q for q in t if ord(q) not in CMAP])
        font=ImageFont.truetype(FONT,size,index=INDEX);b=self.d.textbbox((x,y),t,font=font,anchor=anchor)
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=3800,(t,b)
        if frame:assert frame[0]+4<=b[0] and b[2]<=frame[2]-4 and frame[1]+4<=b[1] and b[3]<=frame[3]-4,(t,b,frame)
        for q in self.boxes:assert min(b[2],q[2])<=max(b[0],q[0]) or min(b[3],q[3])<=max(b[1],q[1]),(t,b,q)
        assert contrast(color,back)>=4.5,(color,back)
        before=self.im.crop(b).tobytes();self.d.text((x,y),t,fill=color,font=font,anchor=anchor);assert self.im.crop(b).tobytes()!=before,t
        self.boxes.append(b)
    def note(self,t,c=INK):
        self.txt(36,self.y,t,35,c);self.y+=56
    def line(self,xy,c=GRID,w=4):self.d.line(xy,fill=c,width=w)
    def arrow(self,a,b,c=BLUE,w=6,head=20):
        self.line([a,b],c,w);dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
        if l:
            ux=dx/l;uy=dy/l;self.d.polygon([b,(b[0]-head*ux+.5*head*uy,b[1]-head*uy-.5*head*ux),(b[0]-head*ux-.5*head*uy,b[1]-head*uy+.5*head*ux)],fill=c)
    def table(self,heads,data,widths):
        for i,row in enumerate([heads]+data):
            x=36;back=PALE if i%2 else BG
            if i%2:self.d.rectangle((36,self.y-3,924,self.y+52),fill=back)
            for t,ww in zip(row,widths):
                self.txt(x+8,self.y,t,34,BLUE if i==0 else INK,back=back,frame=(x,self.y-6,x+ww,self.y+55));x+=ww
            self.y+=64
    def box(self,x,y,w,h,t,color=INK,back=WHITE):
        self.d.rounded_rectangle((x,y,x+w,y+h),radius=12,fill=back,outline=GRID,width=3)
        self.txt(x+w/2,y+h/2,t,36,color,'mm',back=back,frame=(x,y,x+w,y+h))
    def save(self,n,role):
        h=int(self.y+26);assert max(b[3] for b in self.boxes)<h<=3800
        p=f'assets/{n:02}.png';self.im.crop((0,0,W,h)).save(HERE/p)
        meta.append(dict(path=p,type='原创离散模型与实际数值计算',role=role,width=W,height=h,minimum_font_px=34))
def f(x,d=3):
    if abs(x)<1e-11:x=0
    return f'{x:.{d}f}'.rstrip('0').rstrip('.').replace('-','−') if x!=0 else '0'
def cf(z,d=3):
    z=complex(z)
    a=0 if abs(z.real)<1e-10 else z.real;b=0 if abs(z.imag)<1e-10 else z.imag
    if b==0:return f(a,d)
    return (f(a,d) if a else '')+('+' if b>0 and a else '−' if b<0 else '')+(f(abs(b),d) if abs(b)!=1 else '')+'j'
def cells(s,values,colors=None,labels=None):
    w=(888-(len(values)-1)*8)//len(values);x0=36
    if labels:
        for i,t in enumerate(labels):s.txt(x0+i*(w+8)+w/2,s.y+18,t,34,GRAY,'mm')
        s.y+=52
    for i,v in enumerate(values):s.box(x0+i*(w+8),s.y,w,86,cf(v),back=(colors[i] if colors else WHITE))
    s.y+=113
def vals_note(s,a):s.note('、'.join(cf(z) for z in a))
def matrix(s,arr,row_names,col_names,as_complex=True):
    arr=np.asarray(arr); widths=[135]+[(888-135)//len(col_names)]*len(col_names)
    s.table(['点']+list(col_names),[[row_names[i]]+[(cf(v) if as_complex else f(v)) for v in row] for i,row in enumerate(arr)],widths)
# 1 direct result
s=Sheet('开头多重复两点，有什么用？','同一块数据，同一个三抽头模型')
s.note('原始有效块');cells(s,x,[MINT]*4)
s.note('不加前缀，在正确时刻读取四点');cells(s,ys[0],[GOLD,GOLD,WHITE,WHITE])
s.note('加两点循环前缀，再丢弃前缀');cells(s,ys[2],[MINT]*4)
s.note('目标：本块的循环卷积');cells(s,yc,[MINT]*4)
s.note('加前缀后，四个结果与目标完全一致。',GREEN);s.save(1,'同一输入有无循环前缀和目标输出的实算对照')
# 2 tap delay
s=Sheet('一个输出需要三个时刻的样本','有效块 x = [1, 2, 3, 4]，h = [1, .5, .25]')
s.note('第 2 个下标输出（即第 3 点）')
s.table(['来源','抽头','贡献'],[['x[2] = 3','1','3'],['x[1] = 2','0.5','1'],['x[0] = 1','0.25','0.25']],[360,240,288])
s.note('总和：3 + 1 + 0.25 = 4.25',GREEN);s.note('三个抽头不是三条独立的数据频率。');s.save(2,'线性时不变有限冲激响应的三项逐项计算')
# 3 no prefix
s=Sheet('没有前缀：卷积越过了块边界')
s.note('上一块末两点 | 本块最初两点')
cells(s,[q[-2],q[-1],x[0],x[1]],[GOLD,GOLD,MINT,MINT],['−2','−1','0','1'])
s.note('计算 y[0] 时，前两个历史点都来自过去。')
s.note('1 + 0.5 × 6 + 0.25 × 7 = 5.75',ORANGE)
s.note('计算 y[1] 仍需要上一块的末点。')
s.note('2 + 0.5 × 1 + 0.25 × 6 = 4',ORANGE)
s.save(3,'无前缀时历史采样跨块取值的明确位置')
# 4 copy timeline
s=Sheet('循环前缀到底复制了什么？')
s.note('本块原始下标 0…3')
cells(s,x,[WHITE,WHITE,MINT,MINT],['0','1','2','3'])
s.note('复制末尾两点（不改变原块）')
cells(s,prefix(x,2),[GOLD,GOLD,MINT,MINT,MINT,MINT],['−2','−1','0','1','2','3'])
s.note('黄色为前缀；绿色为有效数据。')
s.note('接收时跳过前两点，再取四点。',GREEN);s.save(4,'尾部复制与接收窗口的时间索引')
# 5 cp contribution
s=Sheet('前缀让边界读取变成本块尾部')
s.note('以有效块第一点为计算中心')
s.table(['取到的点','权重','贡献'],[['x[0] = 1','1','1'],['x[3] = 4','0.5','2'],['x[2] = 3','0.25','0.75']],[360,240,288])
s.note('第 0 点：1 + 2 + 0.75 = 3.75',GREEN)
s.note('第 1 点：2 + 0.5 + 1 = 3.5',GREEN)
s.note('它们没有再引用上一数据块的数。');s.save(5,'有前缀时最早两个采样的计算')
# 6 comparison
s=Sheet('同样四点，四种边界条件')
s.table(['方法','0','1','2','3'],[['无前缀']+[cf(z) for z in ys[0]],['前缀长1']+[cf(z) for z in ys[1]],['前缀长2']+[cf(z) for z in ys[2]],['零填长2']+[cf(z) for z in zero_y]],[250,160,160,160,158])
s.note('目标循环卷积：3.75、3.5、4.25、6')
s.note('本例中，只有长度足够的尾部复制完全相同。');s.save(6,'前缀不足、足够和零保护区的数值比较')
# 7 zero guard visual
s=Sheet('为什么不直接填两个零？','相同保护长度：两个采样点')
s.note('零保护区');cells(s,[0,0,1,2],[PALE,PALE,MINT,MINT],['−2','−1','0','1'])
s.note('输出首点 = 1 + 0 + 0 = 1',ORANGE)
s.note('循环前缀');cells(s,[3,4,1,2],[GOLD,GOLD,MINT,MINT],['−2','−1','0','1'])
s.note('输出首点 = 1 + 2 + .75 = 3.75',GREEN);s.note('两种方式都挡住旧块，但边界关系不同。');s.save(7,'零填与循环前缀对首个时刻的差异')
# 8 ring visual (not a real ring)
s=Sheet('循环卷积：索引按四个位置取模','圆环只是下标示意，实际信号仍按时间排列')
y=s.y;cx=480;cy=y+240;r0=160
coords=[(cx,cy-r0),(cx+r0,cy),(cx,cy+r0),(cx-r0,cy)]
s.d.ellipse((cx-r0,cy-r0,cx+r0,cy+r0),outline=GRID,width=5)
for i,(a,b) in enumerate(coords):
    s.d.ellipse((a-62,b-62,a+62,b+62),fill=GOLD if i>=2 else MINT,outline=GRID,width=4)
    s.txt(a,b,f'{i}:{int(x[i])}',40,INK,'mm',back=GOLD if i>=2 else MINT)
s.txt(cx,cy,'n=0',42,BLUE,'mm')
s.y=y+470
s.note('(0 − 1) mod 4 = 3，对应值 4')
s.note('(0 − 2) mod 4 = 2，对应值 3')
s.note('取模后所有下标都回到 0…3。');s.save(8,'循环取模的几何索引示意')
# 9 matrix
s=Sheet('四点卷积可以写成一张矩阵')
s.note('每行都是前一行向右循环移动一格。')
s.table(['输出','x[0]','x[1]','x[2]','x[3]'],[[f'y[{i}]']+[f(z) for z in row] for i,row in enumerate(A)],[176,178,178,178,178])
s.note('矩阵乘 [1, 2, 3, 4] 得到：')
s.note('3.75、3.5、4.25、6',GREEN)
s.save(9,'循环矩阵四行及数据乘积')
# 10 orth basis
s=Sheet('四种离散复指数基底','第 k 列：exp(j2πkn/4)')
matrix(s,orth.astype(complex),[f'n={i}' for i in range(4)],[f'k={k}' for k in range(4)])
s.note('k=0 与 k=1 的内积：')
s.note('(1 + j − 1 − j) / 4 = 0',GREEN)
s.note('同一列与自身的归一化内积 = 1。')
s.save(10,'DFT网格的四种复指数及实际归一化内积')
# 11 DFT bins
s=Sheet('每个频率只乘自己的复数增益','由同一四点卷积计算出的 DFT')
s.table(['k','X[k]','H[k]','Y[k]'],[[str(i),cf(X[i]),cf(H[i]),cf(Y[i])] for i in range(n)],[100,245,273,270])
s.note('例：k=1，Y = (−2+2j)(.75−.5j)')
s.note('结果：−0.5+2.5j',GREEN)
s.note('只要增益非零，可以用 Y 除以 H。')
s.save(11,'同一四点数据的逐频系数与乘法')
# 12 artificial complex symbols
s=Sheet('真的从四个复数数据符号出发','单纯数值 OFDM，不发送任何信号')
s.table(['k','想传的 Z[k]','实际恢复'],[[str(i),cf(Z[i]),cf(zY[i]/H[i])] for i in range(n)],[120,384,384])
s.note('IFFT 得到四个复数时域样本：')
for i,v in enumerate(zx):s.note(f'x[{i}] = {cf(v)}')
s.note('经过复制、卷积、去前缀、FFT 和均衡。')
s.save(12,'完整人工复数符号端到端数值输出')
# 13 heatmap coupling
s=Sheet('前缀充足时，频率耦合矩阵变成对角','颜色越深，增益幅度越大，共用 0…1.75 标尺')
maxc=1.75
for K,lab in [(K0,'无前缀：当前块对频率输出的贡献'),(K2,'前缀长 2：当前块对频率输出的贡献')]:
    s.note(lab);y=s.y;d=118;x0=280
    for j in range(n):s.txt(x0+j*d+d/2,y+16,str(j),34,GRAY,'mm')
    for i in range(n):
        s.txt(x0-38,y+48+i*d+d/2,str(i),34,GRAY,'mm')
        for j in range(n):
            v=abs(K[i,j]);z=min(v/maxc,1)
            c=tuple(int(a+(b-a)*z) for a,b in zip((238,246,252),(25,63,112)))
            hx='#%02x%02x%02x'%c
            cell=(x0+j*d,y+48+i*d,x0+(j+1)*d-3,y+48+(i+1)*d-3)
            s.d.rectangle(cell,fill=hx);fg='#000000' if contrast('#000000',hx)>=4.5 else WHITE
            s.txt((cell[0]+cell[2])/2,(cell[1]+cell[3])/2,f(v,2),34,fg,'mm',back=hx,frame=cell)
    s.y=y+48+d*n+24
s.note('横向：输入频率 k；纵向：输出频率。')
s.note('小数显示到两位；以前块为零测当前块。')
s.save(13,'实际单频基测得的耦合矩阵热图')
# 14 previous dependence
s=Sheet('只换上一块，当前块保持不变')
s.note('上一块尾部原来为 7、6；改为 3、4。')
s.table(['P','原 y[0]','新 y[0]','差别'],[[str(i),cf(ys[i][0]),cf(qdiff[i][0]),cf(qdiff[i][0]-ys[i][0])] for i in range(3)],[150,246,246,246])
s.note('P=2 后，整块输出完全不受此替换影响。',GREEN)
s.note('P=1 仍有上一块末点参与第一项。');s.save(14,'前一数据块改变对首个输出的实际影响')
# 15 timing
s=Sheet('前缀够长，也要选对 FFT 窗口','P=3，最大延迟 2，有一个采样的提前余量')
s.table(['窗口','0','1','2','3'],[['正确']+[cf(z) for z in time_ok],['提前1']+[cf(z) for z in time_early],['推迟1']+[cf(z) for z in time_late]],[240,162,162,162,162])
s.note('提前 1：等于正确输出循环右移一格。',GREEN)
s.note('推迟 1：末点含下一块，并非循环左移。',ORANGE)
s.note('有余量的提前仍会产生相位变化。')
s.save(15,'实际非理想窗口位置与循环移位反例')
# 16 spectral null
s=Sheet('某个频率的增益为零，怎么除？','h = [1, −1] 会把所有常量分量消去')
s.note('不同输入块')
cells(s,x,[WHITE]*4);cells(s,x+3,[MINT]*4)
s.note('它们的循环卷积输出相同：')
cells(s,null_y0,[GOLD]*4)
s.note('k=0 处 H[0]=0；常量差异不可辨认。')
s.save(16,'频谱零点导致两种数据产生相同观测')
# 17 deep fade
s=Sheet('很小但不为零的增益也可能麻烦','h=[1,−.99]；每个 FFT 格加入 0.02 扰动')
s.table(['k','增益幅度','恢复误差幅度'],[[str(k),f(abs(Hd[k]),4),f(amp[k],4)] for k in range(n)],[120,330,438])
s.note('k=0 的等化误差：0.02 / 0.01 = 2',ORANGE)
s.note('因此无噪声可除，不等于抗扰动。')
s.save(17,'深衰落处的实际频域噪声放大')
# 18 overhead
s=Sheet('前缀有收益，也会占用采样时间','N=64，条形总长固定，表示一块的全部时间')
for P in [0,4,8,16,32]:
    s.note(f'P={P}：有效比例 {64/(64+P)*100:.1f}%')
    y=s.y;w=800;g=w*P/(64+P)
    if g:s.d.rectangle((36,y,36+g,y+55),fill=ORANGE)
    s.d.rectangle((36+g,y,36+w,y+55),fill=GREEN)
    s.y+=85
s.note('橙色：前缀；绿色：有效采样。')
s.note('这里仅算时间比例，不算编码或导频。')
s.save(18,'前缀长度带来的纯时间开销')
# 19 varying channel
s=Sheet('块内的通道变化仍可能造成混合','例：单个频率经过随时间变化的乘法')
s.note('每个时域点的增益：1、1、2、2')
s.table(['频率 k','输入幅度','输出幅度'],[[str(i),f(abs(np.fft.fft(pure)[i])),f(abs(vary_y[i]),4)] for i in range(n)],[180,354,354])
s.note('原本只有 k=1，结果其他格也出现分量。')
s.note('循环前缀的证明要求块内卷积系数固定。',ORANGE)
s.save(19,'时变通道导致频率混合的实算反例')
# 20 verification
s=Sheet('随机块和边界情况，实际验算结果')
s.table(['长度N','充足前缀例','全部边界例'],[[str(d['N']),str(d.get('sufficient',0)),str(d['all'])] for d in stats],[230,329,329])
s.note(f'绝对时钟参考共核验 {totals("all")} 次。')
s.note(f'足够前缀 {totals("sufficient")} 次，循环误差为 0。',GREEN)
s.note(f'前缀不足 {insufficient_total} 次中 {insufficient_diff} 次不同。')
s.note('L=1 时，P=0 已满足循环卷积条件。')
s.save(20,'随机精确比较、前缀不足和单位冲激边界')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
assert len(meta)==20
for entry in meta:
    im=Image.open(HERE/entry['path']);assert im.size==(entry['width'],entry['height'])
