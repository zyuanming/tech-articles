"""Actual JPEG encoding and scan-prefix decode experiments, not browser transport."""
from pathlib import Path
from io import BytesIO
import hashlib,json,math,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFile,features,__version__ as PIL_VERSION
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
EX=HERE/'examples';EX.mkdir(exist_ok=True)
FONT=next(p for p in [os.getenv('JPEG_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if p and Path(p).is_file())
INDEX=int(os.getenv('JPEG_FONT_INDEX','2'))
CMAP=TTFont(FONT,fontNumber=INDEX).getBestCmap()
def require(cond,msg):
    if not cond:raise ValueError(msg)
def entropy_end(b,i):
    """Find the marker terminating the entropy segment; skip stuffed FF and RST."""
    stuffed=[];rst=[]
    while i<len(b):
        if b[i]!=0xff:i+=1;continue
        start=i;i+=1
        while i<len(b) and b[i]==0xff:i+=1
        require(i<len(b),'unterminated FF in entropy')
        c=b[i];i+=1
        if c==0:
            require(i-start==2,'bad FF stuffing')
            stuffed.append(start);continue
        if 0xd0<=c<=0xd7:
            rst.append((start,c));continue
        return start,stuffed,rst
    raise ValueError('no terminating marker')
def parse_jpeg(b):
    """Strict marker walk for generated single-frame Huffman DCT files (SOF0/SOF2)."""
    require(b[:2]==b'\xff\xd8','no SOI')
    i=2;segments=[];scans=[];frame=None;qt={}
    while i<len(b):
        start=i;require(b[i]==0xff,'expected marker')
        while i<len(b) and b[i]==0xff:i+=1
        require(i<len(b),'incomplete marker')
        c=b[i];i+=1
        if c==0xd9:
            require(i==len(b) and frame is not None and scans,'unexpected EOI/trailing')
            return dict(frame=frame,scans=scans,segments=segments,qt=qt,eoi=start)
        require(c not in [0,1,0xd8] and not 0xd0<=c<=0xd7,'unexpected standalone marker')
        require(i+2<=len(b),'missing length');length=int.from_bytes(b[i:i+2],'big')
        require(length>=2 and i+length<=len(b),'bad segment length')
        p=b[i+2:i+length];end=i+length
        segments.append(dict(marker=f'FF{c:02X}',start=start,end=end))
        if c in (0xc0,0xc2):
            require(frame is None and len(p)>=6,'bad frame')
            n=p[5];require(len(p)==6+3*n,'bad frame component length')
            frame=dict(marker=f'FF{c:02X}',start=start,precision=p[0],height=int.from_bytes(p[1:3],'big'),width=int.from_bytes(p[3:5],'big'),components=[dict(id=p[j],h=p[j+1]>>4,v=p[j+1]&15,qt=p[j+2]) for j in range(6,len(p),3)])
        if c==0xdb:
            j=0
            while j<len(p):
                prec=p[j]>>4;qid=p[j]&15;j+=1
                require(prec in (0,1) and qid<=3,'bad DQT')
                count=64*(prec+1);require(j+count<=len(p),'short DQT')
                qt[qid]=list(p[j:j+count]) if prec==0 else [int.from_bytes(p[k:k+2],'big') for k in range(j,j+count,2)]
                j+=count
        if c==0xda:
            require(frame is not None and len(p)>=4,'bad SOS')
            n=p[0];require(n>0 and len(p)==1+2*n+3,'bad SOS size')
            comp=[dict(id=p[j],dc_table=p[j+1]>>4,ac_table=p[j+1]&15) for j in range(1,1+2*n,2)]
            require(len({x['id'] for x in comp})==n and {x['id'] for x in comp}<={x['id'] for x in frame['components']},'bad SOS component')
            k,stuff,rst=entropy_end(b,end)
            scans.append(dict(number=len(scans)+1,sos=start,entropy_start=end,end=k,components=comp,Ss=p[-3],Se=p[-2],Ah=p[-1]>>4,Al=p[-1]&15,stuffed=len(stuff),restarts=len(rst),rst_codes=[c-0xd0 for _,c in rst],header_hex=b[start:end].hex(' ')))
            i=k
        else:i=end
    raise ValueError('missing EOI')
# Independent marker-boundary fixture: DA after stuffed FF is ordinary entropy data.
fixture=bytes.fromhex('23 ff 00 da 41 ff d0 25 ff ff d9')
assert entropy_end(fixture,0)==(8,[1],[(5,0xd0)])
for broken in [b'\xff',b'\x23',b'\xff\xff\x00\xff\xd9']:
    try:entropy_end(broken,0)
    except ValueError:pass
    else:raise AssertionError('accepted invalid entropy fixture')
source=HERE/'originals/photos/french-consulate-pondicherry.jpg'
assert hashlib.sha1(source.read_bytes()).hexdigest()=='036ad69ca817fb575f1e2fe1dc81ef4ce7303d65'
with Image.open(source) as im:
    assert im.size==(4288,2848) and im.getexif().get(274,1)==1
    src=im.convert('RGB').resize((768,510),Image.Resampling.LANCZOS)
def encode(im,progressive,quality=82,subsampling=2,**kwargs):
    o=BytesIO();im.save(o,format='JPEG',quality=quality,subsampling=subsampling,optimize=True,progressive=progressive,**kwargs);return o.getvalue()
def decode(b,truncated=False):
    old=ImageFile.LOAD_TRUNCATED_IMAGES
    try:
        ImageFile.LOAD_TRUNCATED_IMAGES=truncated
        with Image.open(BytesIO(b)) as im:return im.convert('RGB').copy()
    finally:ImageFile.LOAD_TRUNCATED_IMAGES=old
base=encode(src,False);prog=encode(src,True)
(EX/'sequential.jpg').write_bytes(base);(EX/'progressive.jpg').write_bytes(prog)
pb=parse_jpeg(base);pp=parse_jpeg(prog)
assert pb['frame']['marker']=='FFC0' and pp['frame']['marker']=='FFC2' and len(pb['scans'])==1 and len(pp['scans'])>1
assert pb['qt']==pp['qt'] and pb['frame']['components']==pp['frame']['components']
ba=decode(base);pa=decode(prog)
aa=np.array(ba,dtype=np.int16);ab=np.array(pa,dtype=np.int16);orig=np.array(src,dtype=np.int16)
assert np.array_equal(aa,ab)
# Exact completed-scan prefixes, artificial EOI; no permissive LOAD_TRUNCATED_IMAGES.
prefix=[];prefix_imgs=[]
for sc in pp['scans']:
    end=sc['end'];q=prog[:end]+b'\xff\xd9'
    assert len(parse_jpeg(q)['scans'])==sc['number']
    im=decode(q,False);prefix_imgs.append(im)
    diff=np.abs(np.array(im,dtype=np.int16)-ab)
    prefix.append(dict(scan=sc['number'],bytes=end,fraction=end/len(prog),mae_final=float(diff.mean()),max_abs_final=int(diff.max())))
assert prefix[-1]['mae_final']==0 and prefix[-1]['bytes']==len(prog)-2
# Equal byte budgets: actual permissive truncated sequential decode, no appended EOI.
budgets=[prefix[0]['bytes'],prefix[3]['bytes']]
baseline_prefixes=[]
for n in budgets:
    assert n<len(base)
    baseline_prefixes.append(decode(base[:n],True))
# Actual restart-encoded baseline fixture + marker tests.
rst_jpeg=encode(src,False,restart_marker_blocks=8)
rp=parse_jpeg(rst_jpeg)
assert rp['scans'][0]['restarts']>0
rst_codes=rp['scans'][0]['rst_codes']
assert rst_codes==[i%8 for i in range(len(rst_codes))]
for broken in [b'',base[:-1],base[:2]+b'\xff\xe0\x00\x01',base+b'X']:
    try:parse_jpeg(broken)
    except ValueError:pass
    else:raise AssertionError('accepted broken marker file')
# Separate content fixtures show both possible size orders.
flat=Image.new('RGB',(256,256),(124,150,173))
rng=np.random.default_rng(20270102);noise=Image.fromarray(rng.integers(0,256,(256,256,3),dtype=np.uint8))
fixtures=[]
for name,im in [('photo',src),('flat',flat),('noise',noise)]:
    s,p=(encode(im,v) for v in (False,True))
    assert np.array_equal(np.array(decode(s)),np.array(decode(p)))
    fixtures.append(dict(name=name,width=im.width,height=im.height,base_bytes=len(s),prog_bytes=len(p),pixel_diff_max=0))
# 8x8 DCT toy: actual orthonormal inverse transform, quantized coefficient integers and fixed Q=8.
zigzag=[]
for d in range(15):
    coords=[(v,d-v) for v in range(8) if 0<=d-v<8]
    zigzag.extend(coords[::-1] if d%2==0 else coords)
assert zigzag[:6]==[(0,0),(0,1),(1,0),(2,0),(1,1),(0,2)] and len(set(zigzag))==64
qcoeff=np.zeros((8,8),dtype=np.int64)
for k,v in {0:12,1:10,2:-8,3:4,5:-6,14:3,27:-2}.items():qcoeff[zigzag[k]]=v
M=np.array([[math.sqrt(1/8) if k==0 else math.sqrt(2/8)*math.cos((2*n+1)*k*math.pi/16) for n in range(8)] for k in range(8)])
assert np.max(abs(M@M.T-np.eye(8)))<1e-14
def recon(u):
    c=np.zeros((8,8))
    for p in zigzag[:u+1]:c[p]=qcoeff[p]*8
    return np.rint(np.clip(M.T@c@M+128,0,255)).astype(np.uint8)
toy_recon=[recon(n) for n in [0,5,63]]
assert np.all(toy_recon[0]==140)
# AC magnitude example: truncate magnitude downward for initial Al, then refine to next bit.
ac_example=[]
for val in [13,-13,2,-2]:
    ac_example.append(dict(value=val,Al2=int(math.copysign((abs(val)>>2)<<2,val)),Al1=int(math.copysign((abs(val)>>1)<<1,val)),Al0=val))
res=dict(pillow=PIL_VERSION,libjpeg=features.version('jpg'),libjpeg_turbo=features.version('libjpeg_turbo'),numpy=np.__version__,source_sha1=hashlib.sha1(source.read_bytes()).hexdigest(),input_size=src.size,quality=82,subsampling=2,optimize=True,base_bytes=len(base),prog_bytes=len(prog),base=pb,prog=pp,prefix=prefix,baseline_prefix_budgets=budgets,final_pixel_max_diff=int(np.max(abs(aa-ab))),final_pixel_diff_samples=int(np.count_nonzero(aa!=ab)),source_final_mae=float(abs(orig-ab).mean()),restart_fixture=dict(bytes=len(rst_jpeg),rst_count=len(rst_codes),stuffed=rp['scans'][0]['stuffed']),fixtures=fixtures,toy_coefficients=qcoeff.tolist(),toy_quantizer=8,toy_recon=[x.tolist() for x in toy_recon],ac_example=ac_example)
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:res[k] for k in ['pillow','libjpeg_turbo','input_size','base_bytes','prog_bytes','prefix','baseline_prefix_budgets','final_pixel_max_diff','source_final_mae','restart_fixture','fixtures','ac_example']},indent=2))
print([(x['number'],[a['id'] for a in x['components']],x['Ss'],x['Se'],x['Ah'],x['Al'],x['sos'],x['end'],x['stuffed']) for x in pp['scans']])
W=960
BG='#f8fafc'; INK='#172b42'; GRAY='#405771'; BLUE='#104a95'; ORANGE='#b54a08'; GREEN='#08684e'; PALE='#e7edf5'; GRID='#afbfce'
def rgb(c):
    return tuple(int(c[i:i+2],16) for i in (1,3,5)) if isinstance(c,str) else c
def lum(c):
    v=[x/255 for x in rgb(c)];return sum(w*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x,w in zip(v,[.2126,.7152,.0722]))
def contrast(a,b):
    l=sorted([lum(a),lum(b)]);return (l[1]+.05)/(l[0]+.05)
meta=[]
class Sheet:
    def __init__(self,title,sub=None):
        self.im=Image.new('RGB',(W,4000),BG);self.d=ImageDraw.Draw(self.im);self.boxes=[];self.y=34
        self.txt(40,self.y,title,43,INK);self.y+=68
        if sub:self.note(sub,GRAY)
    def txt(self,x,y,t,size=36,color=INK,anchor=None,back=BG,frame=None):
        t=str(t);assert size>=34 and all(ord(c) in CMAP or c.isspace() for c in t),(t,[c for c in t if ord(c) not in CMAP])
        font=ImageFont.truetype(FONT,size,index=INDEX)
        b=self.d.textbbox((x,y),t,font=font,anchor=anchor)
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=4000,(t,b)
        if frame:assert frame[0]+5<=b[0] and b[2]<=frame[2]-5 and frame[1]+5<=b[1] and b[3]<=frame[3]-5,(t,b,frame)
        for q in self.boxes:assert min(b[2],q[2])<=max(b[0],q[0]) or min(b[3],q[3])<=max(b[1],q[1]),(t,b,q)
        assert contrast(color,back)>=4.5,(color,back)
        before=self.im.crop(b).tobytes()
        self.d.text((x,y),t,fill=color,font=font,anchor=anchor)
        assert self.im.crop(b).tobytes()!=before,t
        self.boxes.append(b)
    def note(self,t,color=INK):
        self.txt(40,self.y,t,36,color);self.y+=58
    def line(self,xy,fill=GRID,width=4):
        self.d.line(xy,fill=fill,width=width)
    def box(self,b,fill=PALE,outline=GRID):
        self.d.rounded_rectangle(b,radius=15,fill=fill,outline=outline,width=3)
    def table(self,heads,rows,widths):
        for i,row in enumerate([heads]+rows):
            x=40; back=PALE if i%2 else BG
            if i%2:self.d.rectangle((40,self.y-3,920,self.y+52),fill=back)
            for t,w in zip(row,widths):
                self.txt(x+10,self.y,t,35,BLUE if i==0 else INK,back=back,frame=(x,self.y-5,x+w,self.y+55));x+=w
            self.y+=65
    def block(self,t,sub=None):
        h=115 if sub else 76;b=(70,self.y,890,self.y+h);self.box(b)
        self.txt(480,self.y+12,t,38,BLUE,'mt',PALE,b)
        if sub:self.txt(480,self.y+62,sub,35,INK,'mt',PALE,b)
        self.y+=h
    def down(self):
        self.line([(480,self.y+5),(480,self.y+44)],GRAY,7)
        self.d.polygon([(468,self.y+36),(492,self.y+36),(480,self.y+51)],fill=GRAY)
        self.y+=58
    def save(self,n,role):
        h=self.y+20;assert h<=4000 and max(b[3] for b in self.boxes)<h
        p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,h));im.save(HERE/p)
        meta.append({'path':p,'type':'原创JPEG机制示意和真实编码/解码计算','role':role,'width':im.width,'height':h,'minimum_font_px':34})
def photo(f,label,img,crop=None,width=864,nearest=False):
    f.note(label)
    if crop:img=img.crop(crop)
    h=round(width*img.height/img.width)
    r=img.resize((width,h),Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS)
    f.im.paste(r,((W-width)//2,f.y));f.y+=h+22
def credit(f):
    f.note('照片：Sandip Dey；CC BY 3.0。',GRAY)
def blockgrid(f,labels,highlight=None):
    left=56;top=f.y;cell=106
    for r in range(8):
        for c in range(8):
            v=labels[r][c];a=(left+c*cell,top+r*cell,left+(c+1)*cell-7,top+(r+1)*cell-7)
            fill=('#d9f0e6' if highlight is not None and highlight(v) else PALE)
            f.box(a,fill);f.txt((a[0]+a[2])/2,a[1]+26,v,38,GREEN if fill!='#e7edf5' else INK,'mt',fill,a)
    f.y=top+8*cell+10
def blocks_side(f,labels,images,width=258):
    left=48;gap=45
    for i,(lab,img) in enumerate(zip(labels,images)):
        x=left+i*(width+gap);f.txt(x+width/2,f.y,lab,35,INK,'mt')
        r=Image.fromarray(img).resize((width,width),Image.Resampling.NEAREST);f.im.paste(r,(x,f.y+60))
    f.y+=width+83
f=Sheet('同一文件：先看到全图，再看到细节','实际渐进 JPEG；每次只取已结束的扫描。')
photo(f,f'第1扫描结束：{prefix[0]["bytes"]} 字节',prefix_imgs[0])
photo(f,f'第10扫描结束：{prefix[-1]["bytes"]} 字节',prefix_imgs[-1])
f.note('各前缀另补 EOI 供离线解码，不是网页抓屏。')
credit(f);f.save(1,'真实渐进JPEG的首次完整粗图和最终图')
f=Sheet('原来的照片与实验输入','原始照片4288×2848，等比缩到768×510。')
photo(f,'重新编码之前的真实输入像素',src)
f.note('颜色、云纹、立柱和铺地都有可辨细节。')
credit(f);f.save(2,'真实来源与共同的缩放编码输入')
f=Sheet('不同的是系数送出的顺序','画4个8×8块，仅说明数据顺序，不画MCU布局。')
f.note('顺序扫描：每块的全部频率信息再往前走')
for row in range(2):
    for c in range(2):
        x=60+c*435;y=f.y+row*111;b=(x,y,x+405,y+88)
        f.box(b);f.txt(x+202,y+19,f'块{row*2+c+1}：DC+AC',36,BLUE,'mt',PALE,b)
f.y+=244
f.note('渐进示例：各块先送 DC，再回到全图送 AC')
for lab in ['第一遍：块1、2、3、4 的 DC','第二遍：块1、2、3、4 的一组 AC']:
    f.block(lab);f.y+=18
f.note('一个简化图；真实扫描按分量和MCU组织。')
f.save(3,'顺序编码与渐进扫描在块系数方面的顺序差别')
f=Sheet('一个常量基函数，许多起伏基函数','实际正交8×8 DCT基函数，共用灰度比例。')
basis=[np.outer(M[v],M[u]) for v,u in [(0,0),(0,1),(2,0)]]
peak=max(float(np.max(abs(b))) for b in basis)
imgbasis=[np.rint(128+127*b/peak).astype(np.uint8) for b in basis]
blocks_side(f,['DC (0,0)','AC (0,1)','AC (2,0)'],imgbasis)
f.note('亮为正、暗为负；常量基函数改变平均值。')
f.note('横向、纵向频率由 u、v 决定。')
f.save(4,'实际DCT基函数的DC与两个AC频率方向')
f=Sheet('8×8频率系数排成64个位置','行是纵向频率 v，列是横向频率 u。')
zi=np.zeros((8,8),dtype=int)
for i,(v,u) in enumerate(zigzag):zi[v,u]=i
blockgrid(f,zi,lambda x:x<=5)
f.note('绿格：索引0至5；按之字形编号，不是像素。')
f.save(5,'完整之字扫描编号及低频谱选择范围')
f=Sheet('同一块：只用 DC，或继续加入 AC','真实逆DCT教学计算，统一量化除数8。')
blocks_side(f,['只用k=0','k=0至5','k=0至63'],toy_recon)
f.note('仅 DC 数值12，反量化96，整块灰度140。')
f.note('加 AC 才看见块内的细节；不是实际文件块。')
f.save(6,'教学习题的三种8×8实际逆变换结果')
f=Sheet('逐次逼近：同一个AC系数再补低位','正负符号与幅度教学值；Al 是省略的低位数。')
f.table(['最终值','Al=2','Al=1','Al=0'],[[z['value'],z['Al2'],z['Al1'],z['Al0']] for z in ac_example],[230,220,220,210])
f.note('13 = 二进制1101；先12，最后补1。')
f.note('幅度2在第一遍是零，后续变成非零。')
f.note('只演示AC幅度，不套用到有符号DC差分。')
f.save(7,'AC系数初始低精度与两次位平面细化')
f=Sheet('文件不是一张缩略图加一张原图','扫描边界来自真实渐进文件的字节偏移。')
# Cumulative prefixes share exactly one scale.
scale=860/len(prog);yy=f.y+30
palette=['#6994bb','#8ab8a1']
bpos=0
for i,z in enumerate(prefix):
    x0=50+bpos*scale;x1=50+z['bytes']*scale
    f.d.rectangle((x0,yy,x1,yy+92),fill=palette[i%2],outline=BG,width=2);bpos=z['bytes']
f.y=yy+130
f.note(f'扫描1结束：{prefix[0]["bytes"]} B（{prefix[0]["fraction"]*100:.2f}%）')
f.note(f'扫描4结束：{prefix[3]["bytes"]} B（{prefix[3]["fraction"]*100:.2f}%）')
f.note(f'文件整体：{len(prog)} B（含最后2 B EOI）')
f.note('每块含自上一边界以来的标记头及扫描数据。')
f.save(8,'真实文件的扫描边界累计偏移与首屏字节预算')
f=Sheet('SOF 先声明图像尺寸和分量','同一输入同质量，两个起始帧标记不同。')
f.table(['字段','顺序编码','渐进编码'],[['标记',pb['frame']['marker'],pp['frame']['marker']],['精度(位)',8,8],['宽×高','768×510','768×510'],['Y采样','2×2','2×2'],['Cb / Cr','1×1','1×1']],[370,255,255])
f.note('采样因子相同，量化表也经逐项比较一致。')
f.save(9,'实际SOF0/SOF2精度、尺寸和采样字段')
f=Sheet('一组4:2:0 MCU示意','真实文件Y的采样因子2×2，色度各1×1。')
yy=f.y+25
for r in range(2):
 for c in range(2):
    x=80+c*220;y=yy+r*168;b=(x,y,x+205,y+155);f.box(b,'#d9f0e6');f.txt(x+102,y+30,f'Y {r*2+c+1}',40,GREEN,'mt','#d9f0e6',b);f.txt(x+102,y+88,'8×8',35,INK,'mt','#d9f0e6',b)
for i,lab in enumerate(['Cb','Cr']):
 x=610;y=yy+i*168;b=(x,y,x+240,y+155);f.box(b);f.txt(x+120,y+30,lab,40,BLUE,'mt',PALE,b);f.txt(x+120,y+88,'8×8',35,INK,'mt',PALE,b)
f.y=yy+355;f.note('Y覆盖16×16位置，色度块各自采样更稀疏。')
f.note('交错DC扫描用这一组结构；单分量扫描不同。')
f.save(10,'4:2:0交错MCU的亮度、色度块关系')
f=Sheet('SOS：这次扫描要填哪些系数？','首个扫描头真实字节，偏移233起。')
sc=pp['scans'][0];hexstr=sc['header_hex'].upper().split()
f.note(' '.join(hexstr[:9]),BLUE);f.note(' '.join(hexstr[9:]),BLUE)
f.table(['解析字段','本次值'],[['分量数量',len(sc['components'])],['分量ID','1、2、3'],['Ss / Se','0 / 0'],['Ah / Al','0 / 1']],[440,440])
f.note('Ss/Se 选择频率范围；Ah/Al 选择精度层。')
f.save(11,'真实首个SOS字节头及字段解释')
f=Sheet('别把数据里的 FF 误认成扫描标记','原创测试串；编号从0开始。')
f.note('23 FF 00 DA 41 FF D0 25 FF FF D9',BLUE)
f.table(['偏移','值','解释'],[['1','FF 00','数据字节FF'],['3','DA','仍是熵数据'],['5','FF D0','RST0，继续'],['8','FF FF D9','填充+EOI']],[170,270,440])
f.note(f'实际重启样本：{len(rst_codes)} 个RST，已核对循环编号。')
f.note(f'另检出 {rp["scans"][0]["stuffed"]} 处 FF 00。')
f.save(12,'字节填充、重启标记和真实扫描边界解析')
f=Sheet('这个渐进文件真实有10次扫描','ID 1=Y，2=Cb，3=Cr；不是所有JPEG都一样。')
f.table(['次','分量','Ss–Se','Ah→Al'],[[z['number'],','.join(str(a['id']) for a in z['components']),f"{z['Ss']}–{z['Se']}",f"{z['Ah']}→{z['Al']}"] for z in pp['scans']],[125,250,270,235])
f.note('先DC粗值，再AC频带，再继续精化。')
f.save(13,'完整十次真实渐进扫描SOS参数表')
f=Sheet('局部放大：先把轮廓拼出来','同一窗格区域，最近邻放大查看像素。')
crop=(245,160,385,250)
for j in [0,1,4,9]:
    photo(f,f'第{j+1}扫描结束',prefix_imgs[j],crop,width=560,nearest=True)
credit(f);f.save(14,'实际窗格细节随亮度AC扫描的变化')
f=Sheet('初步色度AC也会改变细节','第三、第四扫描只发送Cr、Cb的初始AC。')
cropc=(245,155,385,260)
photo(f,'第2扫描后，色度尚只有粗DC',prefix_imgs[1],cropc,width=560,nearest=True)
photo(f,'第4扫描后，两色度分量有粗AC',prefix_imgs[3],cropc,width=560,nearest=True)
diff=np.abs(np.array(prefix_imgs[3],dtype=np.int16)-np.array(prefix_imgs[1],dtype=np.int16))
imgdiff=Image.fromarray(np.clip(diff.max(axis=2)*4,0,255).astype(np.uint8))
photo(f,'绝对像素差的最大通道×4（灰度）',imgdiff,cropc,width=560,nearest=True)
f.note('亮处变化更大，差值经放大并裁到0–255。')
credit(f);f.save(15,'实际两个色度AC扫描带来的局部变化')
f=Sheet('相同的字节预算，像素出现方式不同','离线人工截断，不是浏览器下载实验。')
photo(f,f'渐进：已完扫描1，共{budgets[0]} B，再补EOI',prefix_imgs[0],width=770)
photo(f,f'顺序：同样{budgets[0]} B，宽容截断解码',baseline_prefixes[0],width=770)
credit(f);f.save(16,'同字节预算的真实渐进与顺序不完整解码对比')
f=Sheet('逐次扫描后，离最终解码还差多少','实际RGB通道平均绝对误差（不是主观评分）。')
f.table(['扫描','累计前缀B','平均绝对误差'],[[z['scan'],z['bytes'],f"{z['mae_final']:.2f}"] for z in prefix],[160,350,370])
f.note('误差参考是最终解码，不是无损原片。')
f.save(17,'十次真实前缀解码相对最终RGB的误差')
f=Sheet('完整解码后的 RGB 数组完全相同','本次编码条件：quality=82，4:2:0，优化熵表。')
f.table(['项目','顺序','渐进'],[['文件大小B',len(base),len(prog)],['扫描数',len(pb['scans']),len(pp['scans'])],['尺寸','768×510','768×510']],[320,280,280])
f.note('两输出所有RGB通道的最大绝对差：0。',GREEN)
f.note(f'与重编码输入的 RGB 平均绝对差：{res["source_final_mae"]:.2f}。')
f.note('同样有损，不是恢复未量化之前的信息。')
f.save(18,'实际文件大小与完整RGB相等及有损输入误差')
f=Sheet('渐进模式不保证文件更小','三种真实输入，参数完全相同。')
f.table(['内容','顺序B','渐进B'],[[{'photo':'建筑照片','flat':'单色','noise':'随机噪声'}[z['name']],z['base_bytes'],z['prog_bytes']] for z in fixtures],[320,280,280])
f.note('单色图中，额外扫描结构反而使文件更大。')
f.note('三组配对完整解码均逐通道完全相同。')
f.save(19,'实际不同内容的文件大小反例')
f=Sheet('会不会看到多次刷新，还要经过其他环节','文件扫描组织提供可能性，不规定应用刷新时刻。')
f.block('网络数据逐块送达','分块边界未必与SOS或扫描结尾重合')
f.down();f.block('解码器处理已有数据','可能支持增量、也可能等到完整文件')
f.down();f.block('应用决定何时显示','缓存、任务调度、尺寸和策略都可能影响')
f.note('本次只测离线文件切片解码，没有模拟网络。')
f.save(20,'文件层、传输层和应用显示层分离')
for m in meta:
    if m['path'] in {f'assets/{i:02}.png' for i in [1,2,14,15,16]}:
        m['type']='Sandip Dey CC BY 3.0原照的缩放、重编码、部分解码或裁切/差值处理衍生图'
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
for m in meta:
    with Image.open(HERE/m['path']) as im:assert im.size==(m['width'],m['height'])
