"""Reproduce byte-oriented teaching LZW, fixed-12-bit stream and GIF cross-check."""
from pathlib import Path
from itertools import product
from PIL import Image,ImageDraw,ImageFont
import numpy as np
import hashlib, json, os, io, struct
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('LZW_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None)
if FONT is None:raise RuntimeError('Chinese font required')
W=960;BG='#f7f5ef';INK='#193243';BLUE='#247ca2';ORANGE='#c95538';GREEN='#168a75';PALE='#e1eded';meta=[]
def encode(data,cap=4096,trace=False):
    assert 256<=cap<=4096
    D={bytes([k]):k for k in range(256)};w=b'';out=[];hist=[];trace_rows=[]
    for i,k in enumerate(data):
        b=bytes([k]);s=w+b
        if s in D:
            if trace:trace_rows.append({'pos':i,'w':w.decode('ascii'),'byte':b.decode('ascii'),'test':s.decode('ascii'),'hit':True})
            w=s;continue
        out.append(D[w]);entry=None
        if len(D)<cap:
            entry=(len(D),s);D[s]=len(D)
        hist.append((i+1,len(D)))
        if trace:trace_rows.append({'pos':i,'w':w.decode('ascii'),'byte':b.decode('ascii'),'test':s.decode('ascii'),'hit':False,'emit':out[-1],'add':[entry[0],entry[1].decode('ascii')] if entry else None,'next':len(D)})
        w=b
    if w:
        out.append(D[w]);hist.append((len(data),len(D)))
        if trace:trace_rows.append({'pos':len(data),'w':w.decode('ascii'),'flush':True,'emit':out[-1],'next':len(D)})
    return out,hist,trace_rows
def reference(data,cap):
    # Independent parsing by longest prefix of remaining input in a set/list dictionary.
    words=[bytes([i]) for i in range(256)]; lookup=set(words);i=0;out=[]
    while i<len(data):
        j=i+1
        while j<len(data) and data[i:j+1] in lookup:j+=1
        w=data[i:j];out.append(words.index(w))
        if j<len(data) and len(words)<cap:
            new=data[i:j+1];assert new not in lookup;words.append(new);lookup.add(new)
        i=j
    return out
def decode(codes,cap=4096,expected=None,trace=False):
    assert 256<=cap<=4096
    if not codes:
        if expected not in (None,0):raise ValueError('length mismatch')
        return b'',[]
    if not 0<=codes[0]<256:raise ValueError('first code must be literal')
    D=[bytes([k]) for k in range(256)];w=D[codes[0]];out=bytearray(w);logs=[]
    if trace:logs.append({'code':codes[0],'entry':w.decode('ascii'),'special':False,'add':None,'next':len(D)})
    if expected is not None and len(out)>expected:raise ValueError('length mismatch')
    for code in codes[1:]:
        special=False
        if 0<=code<len(D):entry=D[code]
        elif code==len(D) and len(D)<cap:
            entry=w+w[:1];special=True
        else:raise ValueError('invalid code')
        if expected is not None and len(out)+len(entry)>expected:raise ValueError('length mismatch')
        out.extend(entry);add=None
        if len(D)<cap:
            new=w+entry[:1];add=(len(D),new);D.append(new)
        if trace:logs.append({'code':code,'entry':entry.decode('ascii'),'special':special,'add':[add[0],add[1].decode('ascii')] if add else None,'next':len(D)})
        w=entry
    if expected is not None and len(out)!=expected:raise ValueError('length mismatch')
    return bytes(out),logs
def pack(codes):
    a=0;n=0;buf=bytearray()
    for k in codes:
        assert 0<=k<4096
        a=(a<<12)|k;n+=12
        while n>=8:
            n-=8;buf.append((a>>n)&255);a&=(1<<n)-1
    if n:buf.append(a<<(8-n))
    return bytes(buf)
def unpack(bs):
    a=0;n=0;out=[]
    for b in bs:
        a=(a<<8)|b;n+=8
        while n>=12:
            n-=12;out.append((a>>n)&4095);a&=(1<<n)-1
    if n not in (0,4) or a:raise ValueError('invalid padding')
    return out
def container(data,cap=4096):
    # Teaching wrapper: eight-byte big-endian original length, then fixed-width payload.
    return len(data).to_bytes(8,'big')+pack(encode(data,cap)[0])
def reopen(bs,cap=4096):
    if len(bs)<8:raise ValueError('truncated header')
    size=int.from_bytes(bs[:8],'big')
    return decode(unpack(bs[8:]),cap,expected=size)[0]
def lsb_pack(codes,widths):
    a=0;n=0;buf=bytearray()
    for c,w in zip(codes,widths):
        assert c<(1<<w);a|=c<<n;n+=w
        while n>=8:buf.append(a&255);a>>=8;n-=8
    if n:buf.append(a)
    return bytes(buf)
class Sheet:
    def __init__(self):self.im=Image.new('RGB',(W,5000),BG);self.d=ImageDraw.Draw(self.im);self.y=28;self.boxes=[];self.sizes=[]
    def txt(self,s,x,y,size=40,fill=INK):
        f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),s,font=f,anchor='lt')
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=5000,(s,b)
        assert all(b[2]<=c[0] or c[2]<=b[0] or b[3]<=c[1] or c[3]<=b[1] for c in self.boxes),(s,b)
        self.boxes.append(b);self.sizes.append(size);self.d.text((x,y),s,font=f,fill=fill,anchor='lt')
    def line(self,s,size=40,fill=INK):self.txt(s,35,self.y,size,fill);self.y+=size+28
    def title(self,s):self.line(s,48)
    def table(self,rows,colors=None):
        n=len(rows[0]);cell=890//n
        for j,row in enumerate(rows):
            for k,v in enumerate(row):
                s=str(v);x=35+k*cell;co=colors[j] if colors else PALE
                self.d.rectangle((x,self.y,x+cell-3,self.y+68),fill=co)
                f=ImageFont.truetype(FONT,35);assert self.d.textlength(s,font=f)<cell-20,(s,cell)
                self.txt(s,x+10,self.y+14,35)
            self.y+=72
        self.y+=26
    def words(self,phrases,codes=None):
        total=sum(len(x) for x in phrases);size=min(122,880//total);start=(W-size*total)//2;x=start
        for i,p in enumerate(phrases):
            fill=['#a7dccc','#f6d7ae','#accde2','#d8e1a6'][i%4]
            for b in p:
                self.d.rectangle((x,self.y,x+size-4,self.y+size-4),fill=fill)
                f=ImageFont.truetype(FONT,42);tw=self.d.textlength(b,font=f);self.txt(b,round(x+(size-tw)/2),self.y+(size-45)//2,42);x+=size
            if codes:
                s=str(codes[i]);f=ImageFont.truetype(FONT,36);tw=self.d.textlength(s,font=f)
                self.txt(s,round(x-len(p)*size/2-tw/2),self.y+size+14,36)
        self.y+=size+(75 if codes else 28)
    def pic(self,s,a,maxw=880):
        self.line(s,39);z=Image.fromarray(a).convert('RGB');h=round(z.height*maxw/z.width);z=z.resize((maxw,h),Image.Resampling.NEAREST)
        self.im.paste(z,((W-maxw)//2,self.y));self.y+=h+32
    def bars(self,items,mx):
        for name,val,col in items:
            self.line(f'{name}：{val:.1f}%',39)
            w=round(880*val/mx);assert 0<=w<=880
            self.d.rectangle((40,self.y,920,self.y+34),fill='#dce6e8');self.d.rectangle((40,self.y,40+w,self.y+34),fill=col);self.y+=60
    def chart(self,curves,labels,xmax,ymax,colors):
        l,r,t,b=135,915,self.y+30,self.y+400
        for s in [0,1024,2048,3072,4096]:
            yy=round(b-(b-t)*s/ymax);self.d.line((l,yy,r,yy),fill='#cddadd',width=2)
            self.txt(str(s),15,yy-14,33)
        self.d.line((l,t,l,b,r,b),fill=INK,width=3)
        for curve,col in zip(curves,colors):
            xy=[(round(l+(r-l)*x/xmax),round(b-(b-t)*y/ymax)) for x,y in curve]
            self.d.line(xy,fill=col,width=7)
        self.y=b+22;self.line(f'输入已处理字节数：0 至 {xmax}',37)
        for lab,col in zip(labels,colors):
            self.d.line((35,self.y+16,90,self.y+16),fill=col,width=7);self.txt(lab,110,self.y,37);self.y+=60
    def end(self,n,role):
        im=self.im.crop((0,0,W,self.y+4));p=OUT/f'{n:02d}.png';im.save(p,optimize=True)
        for b in self.boxes:
            assert b[3]<=im.height
            a=np.asarray(im.crop(b));assert len(np.unique(a.reshape(-1,3),axis=0))>2,b
        with Image.open(p) as z:assert z.size==im.size
        meta.append(dict(path=f'assets/{n:02d}.png',type='原创教学图或实际程序结果',role=role,width=im.width,height=im.height,minimum_font_px=min(self.sizes)))
toy=b'ABABABA';tc,th,et=encode(toy,trace=True);decoded,dt=decode(tc,trace=True);assert decoded==toy and tc==[65,66,256,258]
tb=pack(tc);assert tb.hex()=='041042100102'
R={'versions':{'numpy':np.__version__,'pillow':Image.__version__},'toy':{'input':toy.decode(),'codes':tc,'packed_hex':tb.hex(),'payload_bytes':len(tb),'encoder':et,'decoder':dt}}
# Real inputs: raw procedural grayscale with repeated tiles; actual public-domain photo raw and JPEG datastream.
Y,X=np.indices((128,128));tile=np.asarray([30,100,185,240],np.uint8)[((X//8)+(Y//8)*2)%4]
rng=np.random.default_rng(20270102);random=rng.integers(0,256,65536,dtype=np.uint8)
repeat=(b'ABABABA\x00\xff'*7282)[:65536];assert len(repeat)==65536
structured=b''.join(f'frame={i:05d} x={i%11:02d} y={i%17:02d}\n'.encode() for i in range(3000))
src=HERE.parent/'2027-03-09-sobel-scharr/originals/photos/jones-point.jpg'
assert hashlib.sha1(src.read_bytes()).hexdigest()=='c7392271a3d198a7fbf5f428ac310adb322b1a93'
photo=Image.open(src).convert('L');raw=photo.tobytes();jpeg=src.read_bytes()
sets={'tile':tile.tobytes(),'repeat':repeat,'structured':structured,'random':random.tobytes(),'photo_raw':raw,'photo_jpeg':jpeg}
stats={};hist={}
for name,v in sets.items():
    co,h,_=encode(v);b=container(v);assert reopen(b)==v
    stats[name]={'input_bytes':len(v),'codes':len(co),'payload_bytes':len(b)-8,'total_bytes':len(b),'payload_ratio_percent':100*(len(b)-8)/len(v),'total_ratio_percent':100*len(b)/len(v),'sha256':hashlib.sha256(v).hexdigest(),'final_dict':h[-1][1],'full_at':next((i for i,k in h if k==4096),None)}
    hist[name]=h
R['datasets']=stats;R['photo_shape']=[photo.height,photo.width]
s=Sheet();s.title('同样的像素，压缩后要写多少？');s.pic('人工灰度格纹：128 × 128',tile,maxw=640);s.line(f'原始像素：{stats["tile"]["input_bytes"]} 字节',40);s.line(f'12 位 LZW 负载：{stats["tile"]["payload_bytes"]} 字节',40);s.line('解压逐字节相同；尚未计算 8 字节头部',37);s.end(1,'实际无损灰度栅格输入及压缩负载')
s=Sheet();s.title('两端预先约好 256 个单字节');s.table([['编号','内容'],[0,'00 (十六进制)'],[65,'41 (A)'],[66,'42 (B)'],[255,'FF']],['#c8dde6',PALE,PALE,PALE,PALE]);s.line('一位十六进制数对应四个二进制位',37);s.line('其余单字节同理；第一个新编号 256',37);s.end(2,'实际初始字节字典示例，未发送它')
s=Sheet();s.title('不是逐字节输出，而是按词');s.words(['A','B','AB','ABA'],tc);s.line('原文 7 字节，输出 4 个编号',39);s.line('同色只是划分词边界，并非真实编码',35);s.end(3,'完整ABABABA的贪心解析边界与码序列')
s=Sheet();s.title('遇到未见过的 AB 与 BA');s.table([['已有词','试探','输出'],['A','AB',65],['B','BA',66]],['#c8dde6',PALE,PALE]);s.table([['新增编号','内容'],[256,'AB'],[257,'BA']],['#c8dde6','#a7dccc','#f6d7ae']);s.line('当前字节不丢：成为下一轮已有词',37);s.end(4,'首次两次失配的输出、建词和待续字节')
s=Sheet();s.title('第三个词从一个字节长成两个');s.table([['已有词','读字节','试探'],['A','B','AB'],['AB','A','ABA']],['#c8dde6','#a7dccc','#f6d7ae']);s.line('AB 已存在：继续读，不输出',39);s.line('ABA 不存在：输出 256，新增 258',39);s.end(5,'命中已有词与首次未知更长词的区别')
s=Sheet();s.title('输入结束：把剩余词写出去');s.words(['ABA']);s.line('先命中 AB，再命中 ABA',39);s.line('没有下一个字节：直接输出 258',39);s.line('此时编码端不新增字典项',39);s.end(6,'最后一个缓存词的EOF刷新行为')
s=Sheet();s.title('四个数字怎样写成六字节？');s.table([['编号','12 位二进制'],*[ [v,f'{v:012b}'] for v in tc]],['#c8dde6',PALE,PALE,PALE,PALE]);s.line('从高位依次接成字节（十六进制）',38);s.table([['04','10','42'],['10','01','02']],['#a7dccc','#f6d7ae']);s.line('每行两码共 24 位，刚好三个字节',37);s.end(7,'真实固定12位大端位流与8位字节边界')
s=Sheet();s.title('解压端读到 65、66');s.table([['读编号','解出词','新词'],[65,'A','无'],[66,'B','256: AB']],['#c8dde6',PALE,'#a7dccc']);s.line('上一词 A ＋ 当前词首字节 B',40);s.line('输出目前是 AB',39);s.end(8,'解码端第一码例外与第二码补建AB')
s=Sheet();s.title('解压端第三次查表');s.table([['读编号','查到','新词'],[256,'AB','257: BA']],['#c8dde6','#a7dccc']);s.line('上一词 B ＋ 当前词首字节 A',40);s.words(['A','B','AB']);s.line('当前累计输出正好 ABAB',39);s.end(9,'解码后建BA以及已恢复的四字节')
s=Sheet();s.title('258 尚不存在，怎么解出来？');s.line('解压端下一可用编号恰好 258',39);s.words(['AB','A']);s.line('上一词 AB ＋ 上一词首字节 A',39);s.table([['新编号','字符串'],[258,'ABA']],['#c8dde6','#a7dccc']);s.line('原文现在是 ABABABA',40);s.end(10,'未知码等于next时的KwKwK推导')
s=Sheet();s.title('字典编号同步，但时机差一个词');s.table([['已写码','编码端新增','解码端新增'],[65,'256 AB','无'],[66,'257 BA','256 AB'],[256,'258 ABA','257 BA'],[258,'无','258 ABA']],['#c8dde6',PALE,PALE,PALE,PALE]);s.line('最后正确重建相同三条新词',38);s.end(11,'两端每个码之后建词的时间偏移')
aaa=b'A'*15;ac,_,_=encode(aaa);ar,ad=decode(ac,trace=True);assert ar==aaa and ac==[65,256,257,258,259]
R['repeated_A']={'codes':ac,'decoder':ad}
s=Sheet();s.title('连续 15 个 A，不断触发特殊码');s.table([['编号','解出的词','长度'],*[ [z['code'],z['entry'],len(z['entry'])] for z in ad]],['#c8dde6',PALE,PALE,PALE,PALE,PALE]);s.line('1 + 2 + 3 + 4 + 5 = 15 字节',40);s.line('后四个编号均等于当时的 next',37);s.end(12,'实际单字节重复串的连续KwKwK案例')
s=Sheet();s.title('字典不一定要反复存整段字节');s.table([['编号','父词编号','尾字节'],[256,65,'B'],[257,66,'A'],[258,256,'A']],['#c8dde6',PALE,PALE,PALE]);s.line('258 先追到 256，再追到基础码 65',37);s.words(['A','B','A']);s.line('递归拼接父词与尾字节，即得到 ABA',37);s.end(13,'前缀编号及尾字节字典结构')
s=Sheet();s.title('数据不同，重复规律差很多');s.pic('重复九字节块的字节灰度视图',np.frombuffer(repeat,dtype=np.uint8).reshape(256,256),maxw=650);s.pic('均匀随机字节的灰度视图',random.reshape(256,256),maxw=650);s.line('这两幅均为 65536 个字节，不是照片',36);s.end(14,'同长度重复和随机输入的实际字节分布')
s=Sheet();s.title('相同压缩器，实际总字节比例');s.bars([(lab,stats[k]['total_ratio_percent'],col) for k,lab,col in [('tile','格纹像素',GREEN),('repeat','重复块',GREEN),('structured','自造日志',BLUE),('random','随机字节',ORANGE),('photo_raw','照片灰度',BLUE),('photo_jpeg','JPEG 原文件',ORANGE)]],160);s.line('满格 160%，100% 表示不增不减',37);s.end(15,'带八字节头部的六类输入真实压缩比例')
s=Sheet();s.title('同一原照，两种不同输入表示');s.pic('公有领域灯塔照片的灰度显示',np.asarray(photo),maxw=760);s.table([['输入','原字节','负载字节'],['灰度像素',len(raw),stats['photo_raw']['payload_bytes']],['JPEG 字节',len(jpeg),stats['photo_jpeg']['payload_bytes']]],['#c8dde6',PALE,PALE]);s.line('JPEG 是已编码文件；不重新压缩像素',36);s.end(16,'真实图像原件与其灰度像素的不同压缩口径')
s=Sheet();s.title('字典最多 4096 项，满后冻结');s.chart([[(0,256)]+hist['repeat'],[(0,256)]+hist['random']],['重复块的词表大小','随机字节的词表大小'],65536,4096,[GREEN,ORANGE]);s.end(17,'同长度两类输入实际字典增长和满表冻结')
rng2=np.random.default_rng(777);phase1=rng2.integers(0,128,8192,dtype=np.uint8).tobytes();phase2=b'\xff\xfe\xfd\xfc'*4096
one=container(phase1+phase2);two=container(phase1)+container(phase2)
assert reopen(one)==phase1+phase2 and reopen(container(phase1))+reopen(container(phase2))==phase1+phase2
R['reset_experiment']={'seed':777,'phase1_bytes':len(phase1),'phase2_bytes':len(phase2),'one_block_bytes':len(one),'two_block_bytes':len(two),'first_table_size':encode(phase1)[1][-1][1]}
s=Sheet();s.title('数据换规律后，重开字典有时更好');s.line('前 8192 字节：0 至 127 的随机数',37);s.line('后 16384 字节：重复四个高位字节',37);s.table([['方案','总字节'],['整段冻结',len(one)],['分成两个块',len(two)]],['#c8dde6',PALE,'#a7dccc']);s.line('包含各块 8 字节原长度；块边界已知',36);s.end(18,'满字典遇分布转移时独立重置块的实际对照')
odd=container(b'A');assert odd[8:].hex()=='0410'
s=Sheet();s.title('短流的头部与最后补位');s.line('一个 A 的编号是 65，固定 12 位',37);s.table([['类别','实际数据'],['8 字节头部','7 个 00，最后 01'],['12 位有效码','0000 0100 0001'],['4 位补零','0000'],['负载字节','04 10']],['#c8dde6',PALE,'#a7dccc','#f6d7ae',PALE]);s.line('包内 10 字节，解压只得原来 1 字节',36);s.end(19,'单码实际位流、长度头部与填充的意义')
# Small 7x1 GIF89a, noninterlaced raster, independent Pillow decoding.
gc=[4,0,1,6,8,5];gw=[3,3,3,3,4,4];gb=lsb_pack(gc,gw)
g=b'GIF89a'+struct.pack('<HHBBB',7,1,0x91,0,0)+bytes([0,0,0,255,255,255,255,0,0,0,0,255])+b','+struct.pack('<HHHHB',0,0,7,1,0)+bytes([2,len(gb)])+gb+b'\x00;'
with Image.open(io.BytesIO(g)) as im:
    assert im.size==(7,1) and list(np.asarray(im).ravel())==[0,1,0,1,0,1,0];gp=np.asarray(im.convert('RGB'))
R['gif']={'min_code_size':2,'codes':gc,'widths':gw,'payload_hex':gb.hex(),'gif_bytes':len(g),'pixels':[0,1,0,1,0,1,0]}
s=Sheet();s.title('微型 7×1 GIF：真实规则有区别');s.pic('Pillow 实际解码得到的 7 个索引像素',gp,maxw=840);s.table([['码','位数','用途'],[4,3,'清表'],[0,3,'索引0'],[1,3,'索引1'],[6,3,'新词'],[8,4,'新词'],[5,4,'结束']],['#c8dde6',PALE,PALE,PALE,PALE,PALE,PALE]);s.line('GIF 低位先打包；负载 '+gb.hex().upper(),36);s.end(20,'手工GIF89a位流经Pillow解码的格式对照')
# independent reference exhaustive, random cases, saturation and malformed states.
ex=0;rr=0
for n in range(9):
    for t in product(range(3),repeat=n):
        v=bytes(t);c=encode(v)[0];assert c==reference(v,4096);assert decode(unpack(pack(c)),expected=len(v))[0]==v;ex+=1
rng3=np.random.default_rng(4464)
for i in range(500):
    cap=[256,257,260,512,4096][i%5];alphabet=[2,16,256][i%3];v=rng3.integers(0,alphabet,int(rng3.integers(0,2049)),dtype=np.uint8).tobytes()
    c=encode(v,cap)[0];assert c==reference(v,cap) and reopen(container(v,cap),cap)==v;rr+=1
bad=0
for fn,arg in [(decode,[256]),(decode,[65,257]),(unpack,b'\x00'),(unpack,b'\x04\x11'),(reopen,b'\x00'*8+b'\x04\x10')]:
    try:fn(arg)
    except ValueError:bad+=1
assert bad==5
R['tests']={'exhaustive_ternary_length_0_8':ex,'random_cases':rr,'malformed_rejected':bad}
(HERE/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n');(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(R,ensure_ascii=False,indent=2))

