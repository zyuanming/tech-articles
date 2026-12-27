"""EAN-13 logical module and check digit experiments; hypothetical numeric strings, not assigned product identifiers."""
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
Acode=['0001101','0011001','0010011','0111101','0100011','0110001','0101111','0111011','0110111','0001011']
Ccode=[''.join('1' if b=='0' else '0' for b in a) for a in Acode]
Bcode=[c[::-1] for c in Ccode]
parity=['AAAAAA','AABABB','AABBAB','AABBBA','ABAABB','ABBAAB','ABBBAA','ABABAB','ABABBA','ABBABA']
codebook={'A':Acode,'B':Bcode,'C':Ccode}
def weighted(s):return sum(int(d)*(1 if i%2==0 else 3) for i,d in enumerate(s))
def check(s12):assert len(s12)==12;return (10-weighted(s12)%10)%10
def valid(s):return len(s)==13 and s.isdigit() and weighted(s)%10==0
def encode(s):
 assert valid(s)
 pre=parity[int(s[0])]
 return '101'+''.join(codebook[k][int(v)] for k,v in zip(pre,s[1:7]))+'01010'+''.join(Ccode[int(v)] for v in s[7:])+'101'
def dec_one(bits):
 if len(bits)!=95 or bits[:3]!='101' or bits[45:50]!='01010' or bits[-3:]!='101':return None
 left=[];p=''
 for k in range(6):
  v=bits[3+7*k:10+7*k]
  if v in Acode:left.append(str(Acode.index(v)));p+='A'
  elif v in Bcode:left.append(str(Bcode.index(v)));p+='B'
  else:return None
 if p not in parity:return None
 right=[]
 for k in range(6):
  v=bits[50+7*k:57+7*k]
  if v not in Ccode:return None
  right.append(str(Ccode.index(v)))
 s=str(parity.index(p))+''.join(left)+''.join(right)
 return s if valid(s) else None
def decode(bits):return dec_one(bits) or dec_one(bits[::-1])
s0='160123456789';s=s0+str(check(s0));bits=encode(s)
assert s=='1601234567896' and decode(bits)==s and decode(bits[::-1])==s
rng=np.random.default_rng(20261227);roundtrips=0
for _ in range(1000):
 r=''.join(map(str,rng.integers(0,10,12)));r+=str(check(r));q=encode(r)
 assert len(q)==95 and decode(q)==r and decode(q[::-1])==r
 roundtrips+=1
mut=[]
for j,v in enumerate(s):
 for d in '0123456789':
  if d!=v:mut.append(valid(s[:j]+d+s[j+1:]))
swaps=[]
for j in range(12):
 if s[j]==s[j+1]:continue
 q=s[:j]+s[j+1]+s[j]+s[j+2:];swaps.append((j+1,q,valid(q)))
assert len(mut)==117 and not any(mut)
def bitrow(d,b,x,y,step=50,h=85,color=INK,labels=False,edge=True):
 for j,v in enumerate(b):
  x0=x+j*step;d.rectangle((x0,y,x0+step-1,y+h),fill=color if v=='1' else WHITE,outline=GRID if edge else None,width=1)
  if labels:t(d,(x0+step/2,y+h/2),v,40,WHITE if v=='1' else INK,'mm')
def bracket(d,x1,x2,y,label,col=G):
 l(d,[(x1,y),(x2,y)],col,4);l(d,[(x1,y-10),(x1,y+10)],col,4);l(d,[(x2,y-10),(x2,y+10)],col,4);t(d,((x1+x2)/2,y+16),label,36,col,'mt')
i,d=c(590,'13个数字，条纹里只有12组字符')
x=95;step=7.5
bitrow(d,bits,x,150,step,160,INK,edge=False)
t(d,(55,335),s[0],40,O,'mt')
for k,v in enumerate(s[1:7]):t(d,(x+(3+7*k+3.5)*step,335),v,38,INK,'mt')
for k,v in enumerate(s[7:]):t(d,(x+(50+7*k+3.5)*step,335),v,38,INK,'mt')
bracket(d,x+3*step,x+45*step,400,'左侧6组',G);bracket(d,x+50*step,x+92*step,400,'右侧6组',B)
t(d,(425,535),'首位1由左侧6组的编码类型表示',36,O,'ms')
save(i,'01-structure.png','95模块实际逻辑编码，首位不单列条纹，有6+6组')
i,d=c(590,'宽条与窄条，都用同一种基本宽度')
b=Acode[6]
bitrow(d,b,75,130,100,122,INK,labels=True)
for x1,x2,lab in [(75,175,'1'),(175,275,'1'),(275,375,'1'),(375,775,'4')]:
 bracket(d,x1,x2,290,lab,O)
t(d,(425,425),'七个模块：0 1 0 1 1 1 1',38,G,'ms')
t(d,(425,520),'两条黑条、两条白条，总宽7',36,INK,'ms')
save(i,'02-modules.png','数字6的A型逻辑七模块与四段连续宽度')
i,d=c(705,'同一个数字6有三种条纹形式')
for j,(name,b) in enumerate((('A',Acode[6]),('B',Bcode[6]),('C',Ccode[6]))):
 y=133+j*153;t(d,(40,y+43),name,42,G,'lm');bitrow(d,b,145,y,90,89,INK,labels=True)
 t(d,(810,y+44),str(b.count('1')),36,O,'rm')
t(d,(425,672),'右侧：黑模块数；A奇，B/C偶',36,INK,'ms')
save(i,'03-three-codes.png','数字6的A/B/C实际模块位形与奇偶性')
i,d=c(710,'首位不同，左半边的类型组合不同')
for j,(lead,types) in enumerate(((0,parity[0]),(1,parity[1]))):
 y=125+j*260;t(d,(45,y),f'首位{lead}，后面同样是6 0 1 2 3 4',36,G)
 for k,(nm,di) in enumerate(zip(types,s[1:7])):
  x0=45+k*126;bitrow(d,codebook[nm][int(di)],x0,y+60,16,105,INK,edge=False)
  t(d,(x0+56,y+184),nm,40,G if nm=='A' else O,'mt')
t(d,(425,675),'左侧六个数字不变，只有编码类型改变',36,INK,'ms')
save(i,'04-parity-example.png','首位0与1编码类型差异，六数字一样但位形变化；只比较左半边')
i,d=c(1180,'左半边的6个类型，正好区分10个首位')
for j,p0 in enumerate(parity):
 y=110+j*96;t(d,(75,y+36),str(j),42,INK,'mm')
 for k,nm in enumerate(p0):
  x0=140+k*107;d.rounded_rectangle((x0,y,x0+92,y+72),radius=8,fill=G if nm=='A' else O);t(d,(x0+46,y+36),nm,40,WHITE,'mm')
t(d,(425,1150),'A = 奇数黑模块，B = 偶数黑模块',36,INK,'ms')
save(i,'05-parity-table.png','按GS1规则生成10个首位可用类型组合')
i,d=c(700,'一共95模块：如何分成数据与护栏')
# show zone lengths exact proportion and guards
x=45;step=8
for label0,width0,col in [('起始',3,O),('左半边',42,G),('中间',5,O),('右半边',42,B),('结束',3,O)]:
 d.rectangle((x,185,x+width0*step,265),fill=col);x+=width0*step
for j,(a0,b0,n0) in enumerate(((0,3,'3'),(3,45,'42'),(45,50,'5'),(50,92,'42'),(92,95,'3'))):
 mid=45+step*(a0+b0)/2;t(d,(mid,300),n0,36,INK,'mt')
t(d,(425,390),'护栏：101 / 01010 / 101',39,O,'ms')
t(d,(425,465),'3 + 6×7 + 5 + 6×7 + 3 = 95',38,G,'ms')
t(d,(425,640),'这里未包含两端静区（留白）',36,INK,'ms')
save(i,'06-guards.png','95逻辑模块划分和保护模式，不计静区')
i,d=c(790,'倒着读时，左右编码规则会变')
for j,(label0,b) in enumerate((('数字6的C型',Ccode[6]),('将C型反向读',Ccode[6][::-1]),('数字6的B型',Bcode[6]))):
 y=130+j*196;t(d,(40,y-48),label0,36,G);bitrow(d,b,45,y,100,88,INK,labels=True)
t(d,(425,750),'用类型组合及校验位验证正反方向',36,INK,'ms')
save(i,'07-reverse.png','反向读到C会呈B位形，需选择合法方向')
# weighted digits 12 columns in two rows for mobile
i,d=c(830,'最后一位，是前12位算出来的')
for j in (0,1):
 for k in range(6):
  n=j*6+k;x=145+k*105;y=145+j*350
  wt=1 if n%2==0 else 3
  t(d,(x,y),s0[n],40,INK,'mt');t(d,(x,y+85),wt,40,B,'mt');t(d,(x,y+170),int(s0[n])*wt,40,G,'mt')
 y=145+j*350
 for label0,ofs in [('数字',0),('权重',85),('乘积',170)]:t(d,(35,y+ofs),label0,36,INK)
t(d,(425,790),'把12个乘积相加，得到114',40,G,'ms')
save(i,'08-check-weights.png','实际12位加权乘积，交替1、3')
i,d=c(510,'114差6就到下一个10的倍数')
t(d,(425,125),'114 + 6 = 120',58,G,'mt')
t(d,(425,238),'因此最后一位取6',44,O,'mt')
t(d,(425,410),'教学串：1601234567896',42,INK,'ms')
save(i,'09-check-digit.png','实际教学串校验位6，完整加权和120')
bad=s[:3]+'2'+s[4:]
i,d=c(605,'读错一位，重新加权就会露馅')
t(d,(425,125),s,44,G,'mt');t(d,(425,210),'把第4位1误读为2',38,O,'mt');t(d,(425,290),bad,44,O,'mt')
t(d,(425,390),f'原加权和120 → {weighted(bad)}',42,INK,'mt')
t(d,(425,555),'新和不是10的倍数，拒绝该结果',36,O,'ms')
save(i,'10-single-error.png','教学串单字错误，校验检测')
swap=swaps[0][1]
i,d=c(635,'但有些双位错误能通过校验')
t(d,(425,120),s,42,G,'mt');t(d,(425,205),'交换开头的1和6',38,O,'mt');t(d,(425,290),swap,42,O,'mt')
t(d,(425,390),f'原加权和120 → {weighted(swap)}',42,INK,'mt')
t(d,(425,480),'两者仍是10的倍数',38,O,'mt')
t(d,(425,595),'本例117种单字错误均检出；该交换漏检',36,INK,'ms')
save(i,'11-double-error.png','穷举117种单字错误；交换1/6导致模10校验仍有效')
i,d=c(735,'扫到一个编号，还要去商品数据库查找')
for j,(label0,text0,col) in enumerate([('光学扫描','条纹反射变化 → 数字编码',G),('数字检查','位形、方向、校验位',B),('商品数据查询','编号关联名称、规格及价格',O)]):
 y=120+j*185;d.rounded_rectangle((45,y,805,y+140),radius=11,outline=col,width=4,fill=WHITE);t(d,(425,y+20),label0,43,col,'mt');t(d,(425,y+77),text0,36,INK,'mt')
 if j<2:a(d,(425,y+140),(425,y+183),INK)
t(d,(425,700),'条纹本身不存商店正在卖的价格',36,INK,'ms')
save(i,'12-lookup.png','编码解码和数据库查询是不同过程')
photos={'label.jpg':('Barcode-EAN13-Bulgaria.jpg','Vassia Atanassova - Spiritia','CC BY-SA 3.0','商品EAN-13实际标签照片'),
'scanner.jpg':('Microvision_Flic_Wireless_Barcode_Scanner.jpg','Eugenious monk（现版由Elmepi裁剪旋转）','CC BY-SA 4.0','手持无线扫码器实物照片，Commons已裁剪发布版'),
}
for name,(src,author,license,role0) in photos.items():
 p=P/'originals/photos'/name;im=Image.open(p);meta.append(dict(path=str(p.relative_to(P)),width=im.width,height=im.height,role=role0,source='https://commons.wikimedia.org/wiki/File:'+src,author=author,license=license,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
p=P/'originals/photos/checkout.png'
orig=Image.open(p)
crop=orig.crop((1100,1550,2200,2160))
canvas=Image.new('RGB',crop.size,'white');canvas.paste(crop,mask=crop.getchannel('A'))
canvas.save(A/'13-checkout-crop.png',optimize=True)
meta.append(dict(path='assets/13-checkout-crop.png',width=canvas.width,height=canvas.height,author='Preston bl',license='CC0 1.0',source='https://commons.wikimedia.org/wiki/File:Self_checkout_kiosk.png',role='原照片透明背景裁剪机器主体(1100,1550,2200,2160)并以白底合成，未改变主体内容',source_file='originals/photos/checkout.png',source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),sha256=hashlib.sha256((A/'13-checkout-crop.png').read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(P/'experiment.json').write_text(json.dumps(dict(teaching_number=s,weighted_sum_12=weighted(s0),checksum=check(s0),parity=parity[int(s[0])],logical_bits=bits,module_count=len(bits),valid_forward=decode(bits),valid_reverse=decode(bits[::-1]),roundtrip_random_examples=roundtrips,seed=20261227,single_substitutions=len(mut),single_undetected=sum(mut),adjacent_swaps=swaps,single_example=bad,single_weighted=weighted(bad),swap_example=swap,swap_weighted=weighted(swap)),ensure_ascii=False,indent=2)+'\n')
