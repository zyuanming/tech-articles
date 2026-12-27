"""Original Huffman prefix code and byte packing experiment."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json,hashlib
import numpy as np
P=Path(__file__).parent;A=P/'assets';A.mkdir(exist_ok=True)
W=850;BG='#f5f2e8';INK='#26382f';G='#25795e';O='#bf6433';B='#326f98';GRID='#cedbd2';WHITE='#fffefa';LG='#daeadf';BL='#d3e7f3'
def f(s=36):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2)
def t(d,p,s,z=36,col=INK,anchor=None):d.text(p,str(s),font=f(z),fill=col,anchor=anchor)
def c(h,title):
 i=Image.new('RGB',(W,h),BG);d=ImageDraw.Draw(i);t(d,(35,25),title,44,G);return i,d
def l(d,pts,col=INK,w=5):d.line(pts,fill=col,width=w)
def a(d,p,q,col=G,w=5):
 l(d,[p,q],col,w);ang=math.atan2(q[1]-p[1],q[0]-p[0]);d.polygon([q,(q[0]-18*math.cos(ang-.45),q[1]-18*math.sin(ang-.45)),(q[0]-18*math.cos(ang+.45),q[1]-18*math.sin(ang+.45))],fill=col)
meta=[]
def save(i,n,role):
 i.save(A/n,optimize=True);meta.append(dict(path='assets/'+n,width=i.width,height=i.height,min_font_px=36,role=role))
from collections import Counter
import heapq,random,itertools
weights=dict(A=16,B=10,C=6,D=4,E=4)
def make(w):
 h=[(v,letter,letter) for letter,v in w.items()];heapq.heapify(h);steps=[]
 while len(h)>1:
  a,an,at=heapq.heappop(h);b,bn,bt=heapq.heappop(h)
  steps.append([an,a,bn,b,a+b]);heapq.heappush(h,(a+b,an+bn,(at,bt)))
 tree=h[0][2];out={}
 def walk(node,prefix):
  if isinstance(node,str):out[node]=prefix
  else:
   # Higher-weight subtree on right except root where A is left.
   walk(node[0],prefix+'0');walk(node[1],prefix+'1')
 walk(tree,'')
 return tree,out,steps
tree,raw,steps=make(weights)
# Choose equivalent branch labelling recursively; tree merge yields structure A (B (C (D E))).
assert tree==('A',('B',('C',('D','E'))))
codes=raw;assert codes==dict(A='0',B='10',C='110',D='1110',E='1111')
rng=random.Random(31);rest=list(''.join(k*(v-1) for k,v in weights.items()));rng.shuffle(rest);msg='ABCDE'+''.join(rest)
assert Counter(msg)==weights
bits=''.join(codes[x] for x in msg);demo='ABCDE';db=''.join(codes[x] for x in demo)
pad=(-len(bits))%8;packed=int(bits+'0'*pad,2).to_bytes((len(bits)+pad)//8,'big')
(P/'payload.bin').write_bytes(packed)
def decode(s,tree):
 node=tree;out=[]
 for b in s:
  node=node[int(b)]
  if isinstance(node,str):out.append(node);node=tree
 assert node==tree
 return ''.join(out)
assert decode(''.join(f'{x:08b}' for x in packed)[:len(bits)],tree)==msg
assert len(bits)==86 and len(packed)==11
# Independent exhaustive ordered depths satisfying Kraft inequality, 1...4 enough for 5 leaves
choices=[(sum(weights[k]*n for k,n in zip(weights,ls)),ls) for ls in itertools.product(range(1,5),repeat=5) if sum(2**(4-n) for n in ls)<=16];best=min(x[0] for x in choices)
assert best==86
eq={k:8 for k in weights};_,eqcode,_=make(eq);eq_cost=sum(eq[k]*len(v) for k,v in eqcode.items());assert eq_cost==96
cols=dict(A=G,B=B,C=O,D='#7157a1',E='#535d66')
def pill(d,x,y,txt,col=G,w=128,h=68):
 d.rounded_rectangle((x,y,x+w,y+h),radius=13,fill=col);t(d,(x+w/2,y+h/2),txt,36,WHITE,'mm')
def bitboxes(d,txt,x,y,size=48,col=G):
 for j,b in enumerate(txt):
  xx=x+j*size;d.rounded_rectangle((xx,y,xx+size-4,y+58),radius=5,fill=col);t(d,(xx+(size-4)/2,y+29),b,36,WHITE,'mm')
def node(d,x,y,label,col=G,w=116,h=64):pill(d,x-w/2,y-h/2,label,col,w,h)
def edge(d,p,q,bit=None,col=INK):
 l(d,[p,q],col,5)
 if bit is not None:
  x=(p[0]+q[0])/2+(15 if q[0]<p[0] else -15);y=(p[1]+q[1])/2;d.rectangle((x-19,y-24,x+19,y+24),fill=BG);t(d,(x,y),bit,36,col,'mm')
i,d=c(470,'一串比特，没有分隔符')
bitboxes(d,db,45,142,54,INK);a(d,(425,228),(425,300),G,7)
for j,ch in enumerate(demo):pill(d,55+j*150,325,ch,cols[ch],125)
t(d,(425,448),'14个比特 → 五个字母 ABCDE',36,INK,'ms');save(i,'01-demo.png','真实ABCDE的14位连续编码与正确解码')
i,d=c(570,'固定长度：每个字母占3位')
for j in range(8):
 x=45+j%4*195;y=140+j//4*170;v=f'{j:03b}';letter=chr(65+j) if j<5 else '空'
 pill(d,x,y,v,cols.get(letter,'#77807d'),155);t(d,(x+78,y+88),letter,36,INK,'mt')
t(d,(425,530),'五种字母需要3位；尚有3种码未用',36,INK,'ms');save(i,'02-fixed.png','5种符号固定3比特编码及三个闲置码')
i,d=c(570,'随意使用变长编码会产生歧义')
for j,(ch,v) in enumerate([('A','0'),('B','01'),('C','1')]):
 pill(d,70+j*260,130,ch+'='+v,cols[ch],200)
bitboxes(d,'01',373,245,55,INK)
a(d,(395,320),(210,400),O,7);a(d,(453,320),(635,400),O,7)
pill(d,105,420,'B',B,200);pill(d,535,420,'AC',O,200)
t(d,(425,550),'同一串01能解释成B，也能解释成AC',36,INK,'ms');save(i,'03-ambiguity.png','非前缀码的两种合法切分')
i,d=c(550,'把字母放在树的末端')
p=(425,150);q=(235,300);r=(615,300);s=(505,440);u=(725,440)
for point1,point2,z in [(p,q,'0'),(p,r,'1'),(r,s,'0'),(r,u,'1')]:edge(d,point1,point2,z)
for xy,v,col in [(p,'根',INK),(q,'A',G),(r,'分叉',INK),(s,'B',B),(u,'C',O)]:node(d,*xy,v,col)
t(d,(425,520),'A=0；B=10；C=11',36,INK,'ms');save(i,'04-prefix.png','前缀树仅叶节点放符号，走到叶便可读出')
i,d=c(610,'40个字母，出现次数并不相同')
for j,(ch,n) in enumerate(weights.items()):
 yy=130+j*84;t(d,(55,yy+30),ch,40,cols[ch],'mm');d.rectangle((100,yy,100+36*n,yy+59),fill=cols[ch]);t(d,(100+36*n+15,yy+29),n,36,INK,'lm')
t(d,(425,585),'实验文本人为构造，非真实语料',36,INK,'ms');save(i,'05-frequency.png','实际40字母的频数分布')
# 3 merge figures: first and second separate, last as complete tree
def pool(d,items,y):
 for j,(lab,n) in enumerate(items):
  x=45+j*157;node(d,x+65,y,f'{lab}:{n}',G if len(lab)==1 else INK,145)
def merge_fig(title,items,left,right,combined,remain,filename,role):
 i,d=c(590,title);pool(d,items,155)
 # two selected items focus in bottom
 for xy,label,n in [((245,315),left[0],left[1]),((605,315),right[0],right[1])]:node(d,*xy,f'{label}:{n}',O,180)
 edge(d,(245,350),(425,445));edge(d,(605,350),(425,445));node(d,425,475,f'{combined[0]}:{combined[1]}',G,220)
 t(d,(425,562),remain,36,INK,'ms');save(i,filename,role)
merge_fig('先合并次数最少的D与E',[('D',4),('E',4),('C',6),('B',10),('A',16)],('D',4),('E',4),('DE',8),'剩下6、8、10、16四个权重','06-merge1.png','Huffman第一步取两个4')
merge_fig('再合并C和新产生的DE',[('C',6),('DE',8),('B',10),('A',16)],('C',6),('DE',8),('CDE',14),'剩下10、14、16三个权重','07-merge2.png','第二步6+8=14')
merge_fig('B与CDE合并成权重24',[('B',10),('CDE',14),('A',16)],('B',10),('CDE',14),('BCDE',24),'最后合并16、24得到40','08-merge3.png','第三步10+14=24及最后16+24=40')
i,d=c(1030,'从根到叶，沿左0右1读出编码')
loc={'root':(220,145),'A':(115,305),'BCDE':(340,305),'B':(225,480),'CDE':(460,480),'C':(350,655),'DE':(600,655),'D':(500,835),'E':(740,835)}
for p,q,bv in [('root','A',0),('root','BCDE',1),('BCDE','B',0),('BCDE','CDE',1),('CDE','C',0),('CDE','DE',1),('DE','D',0),('DE','E',1)]:edge(d,loc[p],loc[q],str(bv))
for label,xy in loc.items():
 v={'root':40,'BCDE':24,'CDE':14,'DE':8}.get(label,weights.get(label));node(d,*xy,f'{label}:{v}' if len(label)==1 else str(v),cols.get(label,INK),122)
for ch in codes:
 x,y=loc[ch];t(d,(x,y+42),codes[ch],36,cols[ch],'mt')
t(d,(425,998),'字母只出现在叶节点；数字为频数',36,INK,'ms');save(i,'09-tree.png','完整五叶Huffman树与每个叶的码字')
i,d=c(650,'常见字母短，较少见的字母长')
for j,(ch,code) in enumerate(codes.items()):
 yy=135+j*88;node(d,95,yy+28,ch,cols[ch],82);bitboxes(d,code,175,yy,56,cols[ch]);t(d,(520,yy+28),f'{len(code)}位 × {weights[ch]}次',36,INK,'lm')
t(d,(425,620),'平均长度 = 86 / 40 = 2.15 位',36,INK,'ms');save(i,'10-codebook.png','实际符号码、频率与平均码长')
i,d=c(460,'把编码直接接起来')
x=45
for ch in demo:
 code=codes[ch];bitboxes(d,code,x,170,54,cols[ch]);t(d,(x+len(code)*27-2,122),ch,36,cols[ch],'mm');x+=len(code)*54
t(d,(425,330),'颜色只是教学辅助，不是额外比特',36,INK,'mm');t(d,(425,412),'0 10 110 1110 1111（显示边界）',36,INK,'mm')
save(i,'11-encode.png','实际编码ABCDE，色块标注码字边界，无附加分隔符')
i,d=c(630,'解码器只在遇到叶节点时输出')
for j,(txt,desc,col) in enumerate([('1','经过根的右分支',INK),('11','再向右，尚未到叶',INK),('110','向左抵达C，输出C',O)]):
 yy=140+j*140;bitboxes(d,txt,60,yy,58,col);t(d,(270,yy+29),desc,36,col,'lm')
t(d,(425,590),'输出C后回到根，继续读取下一个比特',36,INK,'ms');save(i,'12-decode.png','码字110逐位走树与叶节点输出')
i,d=c(650,'相加后，40个字母只用86位')
for j,(label,value,col) in enumerate([('固定3位',120,INK),('Huffman',86,G)]):
 yy=140+j*200;t(d,(45,yy),label,36,col);d.rectangle((45,yy+60,45+value*5.8,yy+112),fill=col);t(d,(45+value*5.8,yy+133),f'{value}位',36,col,'rt')
t(d,(425,590),'只算编码数据，不含码表或文件头',36,INK,'ms');save(i,'13-cost.png','固定120比特和Huffman86比特有效负载对照')
i,d=c(865,'真的写到文件里，还要凑满字节')
for j,byte in enumerate(packed):
 row=j//2;col=j%2;x=45+col*390;yy=145+row*92
 for n,bv in enumerate(f'{byte:08b}'):
  color=O if j==10 and n>=6 else B;d.rectangle((x+n*43,yy,x+n*43+40,yy+56),fill=color);t(d,(x+n*43+20,yy+28),bv,36,WHITE,'mm')
t(d,(425,735),'11字节 = 88位；最后2位为补零',36,INK,'mm');t(d,(425,828),'需另知码表与有效位数',36,INK,'ms');save(i,'14-packed.png','演示实际11字节存储位图及2补零，非文件格式')
i,d=c(630,'频率均匀时，省下的位数反而少')
for j,(lab,value,col) in enumerate([('40字母：固定3位',120,INK),('不均匀：16/10/6/4/4',86,G),('均匀：8/8/8/8/8',eq_cost,B)]):
 yy=125+j*150;t(d,(45,yy),lab,36,col);d.rectangle((45,yy+55,45+value*5.8,yy+98),fill=col);t(d,(60+value*5.8,yy+76),f'{value}',36,col,'lm')
t(d,(425,602),'有效位数，同样40个字母，不含开销',36,INK,'ms');save(i,'15-distribution.png','频率均匀与倾斜分布的实际最优码长成本对照')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(P/'experiment.json').write_text(json.dumps(dict(message=msg,frequencies=weights,codes=codes,merge_steps=steps,demo=demo,demo_bits=db,bitstream=bits,valid_bits=len(bits),padding=pad,packed_hex=packed.hex(),decoded_roundtrip=decode(bits,tree),fixed_bits=len(msg)*3,optimal_exhaustive=best,eq_codes=eqcode,eq_cost=eq_cost,seed=31),ensure_ascii=False,indent=2)+'\n')
