"""Fixed-width bit arithmetic, exhaustive independent oracle. No native signed-overflow operation."""
from pathlib import Path
import sys,json,itertools,collections,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle, FancyBboxPatch
from PIL import Image
P=Path(__file__).resolve().parent;O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';font_manager.fontManager.addfont(font);plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False})
BLUE='#176b91';ORANGE='#ad5b29';GREEN='#237b5b';RED='#a53c46';GRAY='#657481';DARK='#34454e';PURPLE='#8253ac'
def bits(x,w=8):return [(x>>k)&1 for k in range(w-1,-1,-1)]
def signed(u,w=8):return -((u>>(w-1))&1)*(1<<(w-1))+(u&((1<<(w-1))-1))
def ripple(a,b,w=8,cin=0):
 c=cin;s=0;steps=[]
 for i in range(w):
  x=(a>>i)&1;y=(b>>i)&1;t=x^y;z=t^c;co=(x&y)|(t&c);s|=z<<i;steps.append(dict(bit=i,a=x,b=y,carry_in=c,sum=z,carry_out=co));c=co
 return s,c,steps[-1]['carry_in']^c,steps
# Independent oracle: byte decoder and exact unbounded Python sums.
counts=collections.Counter();cm=np.zeros((256,256),np.uint8)
for a,b in itertools.product(range(256),repeat=2):
 r,c,v,_=ripple(a,b);sa=int.from_bytes(bytes([a]),'big',signed=True);sb=int.from_bytes(bytes([b]),'big',signed=True);exact=sa+sb
 assert r==(a+b)%256 and c==(a+b>=256) and v==(not -128<=exact<=127)
 assert signed(r)==int.from_bytes(bytes([r]),'big',signed=True)
 assert r==exact%256
 if not v:assert signed(r)==exact
 counts[f'C{c}V{v}']+=1;cm[sa+128,sb+128]=v
# Exhaustively validate subtraction formed as A + ~B + 1, negate, extension.
for a,b in itertools.product(range(256),repeat=2):
 r,c,v,_=ripple(a,b^255,cin=1);sa=int.from_bytes(bytes([a]),'big',signed=True);sb=int.from_bytes(bytes([b]),'big',signed=True)
 assert r==(sa-sb)%256 and v==(not -128<=sa-sb<=127)
for a in range(256):
 sa=int.from_bytes(bytes([a]),'big',signed=True);neg,c,v,_=ripple(a^255,0,cin=1);assert neg==(-sa)%256
 ext=a|((255<<8) if a&128 else 0);assert int.from_bytes(ext.to_bytes(2,'big'),'big',signed=True)==sa
examples={}
for name,a,b in [('mixed',5,253),('positive_overflow',127,1),('unsigned_carry',255,1),('both',128,255),('none',5,3),('negative_overflow',128,128)]:
 r,c,v,t=ripple(a,b);examples[name]={'a':a,'b':b,'signed_a':signed(a),'signed_b':signed(b),'raw_result':r,'signed_result':signed(r),'exact_signed_sum':signed(a)+signed(b),'exact_unsigned_sum':a+b,'C':c,'V':v,'steps':t}
R={'width':8,'examples':examples,'addition_pairs':65536,'subtraction_pairs':65536,'negation_cases':256,'sign_extension_cases':256,'flag_counts':dict(sorted(counts.items())),'sign_extension_examples':{'-3':253|65280,'+5':5,'zero_extend_253':253},'negation_minimum':{'input':128,'inverted':127,'wrapped':128},'python':sys.version.split()[0]}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(R['flag_counts'])
meta=[]
def fig(title,w=6.4,h=3.5):
 f,a=plt.subplots(figsize=(w,h));a.set_title(title,pad=12);return f,a
def blank(title,w=6.4,h=3.5):
 f,a=fig(title,w,h);a.set(xlim=(0,1),ylim=(0,1));a.axis('off');return f,a
def drawbits(a,v,y,w=8,x=.23,length=.72,sign=False,color=BLUE,lab=None,h=.14):
 ss=length/w
 for j,b in enumerate(bits(v,w)):
  col=ORANGE if sign and j==0 else color;a.add_patch(Rectangle((x+j*ss,y-h/2),ss-.006,h,facecolor='#eaf2f6' if col!=ORANGE else '#f3e0c8',edgecolor=col,lw=1.4));a.text(x+(j+.5)*ss-.003,y,str(b),ha='center',va='center',color=col,fontsize=23 if w<=8 else 20)
 if lab is not None:a.text(x-.025,y,lab,ha='right',va='center',fontsize=17,color=DARK)
def save(f,n,role):
 f.tight_layout(pad=.7);p=O/f'{n:02}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
 with Image.open(p) as im:im.load();meta.append({'path':'assets/'+p.name,'width':im.width,'height':im.height,'role':role,'type':'原创固定宽度算术实算示意','minimum_font_px':31})
# 01 same low bits, two interpretations.
f,a=blank('同一组比特，同一组加法结果',h=4.5);e=examples['mixed'];drawbits(a,e['a'],.84,lab='5');drawbits(a,e['b'],.63,lab='＋');drawbits(a,e['raw_result'],.42,lab='结果');a.text(.59,.27,'最高位出进位 C＝1',color=GREEN,ha='center',fontsize=18);a.text(.59,.13,'有符号：5＋(−3)＝2',color=BLUE,ha='center',fontsize=20);a.text(.59,.01,'无符号：5＋253＝258，低8位为2',color=ORANGE,ha='center',fontsize=19);save(f,1,'5+253与5+(-3)实际共享同一8位输入输出及最高位出进位C1')
# 02 place weights
f,a=blank('8位无符号数，各位有自己的权重',h=3.0);drawbits(a,253,.49,x=.04,length=.92);weights=[128,64,32,16,8,4,2,1]
for j,v in enumerate(weights):a.text(.04+(j+.5)*.92/8,.69,str(v),ha='center',fontsize=17,color=GRAY)
a.text(.5,.2,'128＋64＋32＋16＋8＋4＋1＝253',ha='center',fontsize=19,color=BLUE);save(f,2,'实际253各位无符号权重与求和')
# 03 sign-magnitude conceptual counterexample
f,a=blank('符号－数值编码不能直接使用同一整数加法',h=4.1);drawbits(a,5,.78,w=4,x=.4,length=.46,lab='+5',sign=True);drawbits(a,11,.52,w=4,x=.4,length=.46,lab='−3',sign=True);drawbits(a,0,.26,w=4,x=.4,length=.46,lab='低4位',sign=True);a.text(.6,.06,'完整无符号和为16，截成0',ha='center',fontsize=18,color=RED);save(f,3,'4位符号数值编码5与-3直接相加失败的真实算术反例')
# 04 4 bit circular residues
f,a=fig('只保留4位：16之后又回到0',6.4,5.5);a.set(aspect='equal',xlim=(-1.5,1.5),ylim=(-1.45,1.45));a.axis('off');theta=np.pi/2-np.arange(16)*2*np.pi/16
for i,t in enumerate(theta):
 x,y=np.cos(t),np.sin(t);a.scatter(x,y,c=GREEN if i<8 else ORANGE,s=65);a.text(1.24*x,1.24*y,str(i),ha='center',va='center',fontsize=18)
 if i in [0,4,8,12,15]:
  r=.74 if i!=15 else .62;a.text(r*x,r*y,f'{i:04b}',ha='center',va='center',fontsize=16,color=GRAY)
a.annotate('',xy=(np.cos(theta[0]),np.sin(theta[0])),xytext=(np.cos(theta[-1]),np.sin(theta[-1])),arrowprops=dict(arrowstyle='-|>',color=RED,lw=2.5,connectionstyle='arc3,rad=-.24'));a.text(0,0.10,'模16',ha='center',fontsize=22);a.text(0,-.13,'15＋1→0',ha='center',color=RED);save(f,4,'4位余数周期圈与15+1折回0')
# 05 signed weight
f,a=blank('有符号补码：最高位权重改为 −128',h=3.0);drawbits(a,253,.49,x=.04,length=.92,sign=True)
for j,v in enumerate([-128,64,32,16,8,4,2,1]):a.text(.04+(j+.5)*.92/8,.69,str(v),ha='center',fontsize=17,color=ORANGE if j==0 else GRAY)
a.text(.5,.2,'−128＋64＋32＋16＋8＋4＋1＝−3',ha='center',fontsize=19,color=BLUE);save(f,5,'同样253码字按最高位负权重得-3')
# 06 paired representations around sign boundary
f,a=blank('相同码字，按两种规则解释',h=4.6)
for y,u in zip([.85,.68,.51,.34,.17],[0,1,127,128,255]):
 drawbits(a,u,y,x=.22,length=.56,sign=True,h=.12);a.text(.18,y,str(u),ha='right',va='center',color=BLUE);a.text(.82,y,str(signed(u)),ha='left',va='center',color=ORANGE)
a.text(.1,.98,'无符号',ha='center',color=BLUE,fontsize=17);a.text(.88,.98,'有符号',ha='center',color=ORANGE,fontsize=17);save(f,6,'五个边界码字的两种解释')
# 07 inverse
f,a=blank('求 −3 的编码：逐位取反，再加1',h=4.1);drawbits(a,3,.8,lab='3');drawbits(a,252,.54,lab='取反');drawbits(a,253,.28,lab='＋1');a.text(.59,.05,'253＋3＝256，低8位恰好为0',ha='center',fontsize=18,color=GREEN);save(f,7,'3取反252加1得253并与3相加消去')
# 08 full adder truth table
f,a=blank('全加器只认识三个输入位',h=5.2);cols=np.linspace(.13,.87,5)
for x,l in zip(cols,['a','b','入进位','和','出进位']):a.text(x,.94,l,va='center',ha='center',fontsize=17,color=DARK)
for i,(x,y,c) in enumerate(itertools.product([0,1],repeat=3)):
 yy=.83-.10*i;z=(x^y)^c;co=(x&y)|((x^y)&c)
 for tx,v in zip(cols,[x,y,c,z,co]):a.text(tx,yy,str(v),ha='center',va='center',fontsize=19,color=BLUE if tx<.6 else GREEN)
 a.axhline(yy-.048,xmin=.06,xmax=.94,c='#dee5e6',lw=.8)
save(f,8,'实际全加器8种输入真值表')
# 09 carry sequence real
f,a=blank('5＋253：逐位从右往左传进位',h=4.7);e=examples['mixed'];drawbits(a,e['a'],.78,lab='a');drawbits(a,e['b'],.58,lab='b');drawbits(a,e['raw_result'],.38,lab='和');ss=.72/8
for j,z in enumerate(reversed(e['steps'])):a.text(.23+(j+.5)*ss,.20,str(z['carry_in']),ha='center',color=GREEN,fontsize=21)
a.text(.205,.20,'入进位',ha='right',va='center',fontsize=17);a.text(.58,.04,'最高位出进位 C＝1，低8位 00000010',ha='center',fontsize=18,color=ORANGE);save(f,9,'真实逐位进位链，最高位进出均1')
# 10 positive overflow
f,a=blank('127＋1：最高位从0变成1',h=4.0);drawbits(a,127,.8,lab='127',sign=True);drawbits(a,1,.53,lab='＋1',sign=True);drawbits(a,128,.26,lab='结果',sign=True);a.text(.59,.03,'无符号 128；有符号 −128',ha='center',color=RED,fontsize=20);save(f,10,'127+1产生有符号溢出但无最高位进位')
# 11 carry without overflow
f,a=blank('255＋1：进位与溢出不是一回事',h=4.0);drawbits(a,255,.79,lab='−1',sign=True);drawbits(a,1,.52,lab='＋1',sign=True);drawbits(a,0,.25,lab='结果',sign=True);a.text(.58,.03,'C＝1；V＝0（−1＋1＝0）',ha='center',color=GREEN,fontsize=20);save(f,11,'同一255+1的无符号进位及有符号正常求和')
# 12 all four C V combinations measured
f,a=blank('四种 C / V 组合都实际出现',h=4.4);rows=[('5＋3','0','0'),('127＋1','0','1'),('(−1)＋1','1','0'),('(−128)＋(−1)','1','1')]
for x,l in zip([.34,.72,.88],['有符号输入','C','V']):a.text(x,.92,l,ha='center',fontsize=18,color=GRAY)
for i,row in enumerate(rows):
 yy=.75-.20*i
 for x,l in zip([.34,.72,.88],row):a.text(x,yy,l,ha='center',va='center',fontsize=20,color=RED if l=='1' and x==.88 else BLUE)
 a.axhline(yy-.09,xmin=.05,xmax=.95,c='#dde5e6')
save(f,12,'四个真实样例分别覆盖所有C V组合')
# 13 sign overflow quadrants
f,a=fig('有符号溢出：两个同号区域的三角形',6.3,5.5);a.imshow(cm,origin='lower',extent=(-128.5,127.5,-128.5,127.5),cmap=matplotlib.colors.ListedColormap(['#edf2f4',RED]),interpolation='none');a.axhline(-.5,c=GRAY,lw=1);a.axvline(-.5,c=GRAY,lw=1);a.set(xlabel='操作数 b（有符号）',ylabel='操作数 a（有符号）',xticks=[-128,-64,0,64,127],yticks=[-128,-64,0,64,127]);a.text(-98,-100,'V=1',color='white',ha='center');a.text(99,100,'V=1',color='white',ha='center');save(f,13,'全部65536输入的真实有符号V矩阵')
# 14 exhaustive flag counts
f,a=fig('穷举65536对8位输入',6.4,3.8);keys=['C0V0','C0V1','C1V0','C1V1'];values=[counts[k] for k in keys];xx=np.arange(4);a.bar(xx,values,color=[BLUE,ORANGE,GREEN,RED]);a.set_xticks(xx,['C0 V0','C0 V1','C1 V0','C1 V1']);a.set_ylabel('输入对数');a.set_ylim(0,max(values)*1.2)
for x,v in zip(xx,values):a.text(x,v+400,str(v),ha='center',fontsize=17)
save(f,14,'全部四种进位/溢出组合真实计数')
# 15 minimum negative
f,a=blank('最小负数取反加1，为什么还回到原编码？',h=4.1);drawbits(a,128,.8,lab='−128',sign=True);drawbits(a,127,.53,lab='取反',sign=True);drawbits(a,128,.26,lab='＋1',sign=True);a.text(.59,.025,'数学结果＋128超出8位有符号范围',ha='center',color=RED,fontsize=18);save(f,15,'最小负数取反加1仍返回原码字的真实溢出例')
# 16 sign extend
f,a=blank('扩宽到16位，需要复制符号位',h=4.3);drawbits(a,253,.80,lab='8位',sign=True);drawbits(a,65533,.52,w=16,x=.10,length=.85,sign=True,lab=None,h=.12);drawbits(a,253,.23,w=16,x=.10,length=.85,sign=True,lab=None,h=.12);a.text(.52,.65,'正确符号扩展：−3',ha='center',color=GREEN,fontsize=18);a.text(.52,.37,'错误补0：253',ha='center',color=RED,fontsize=18);save(f,16,'8位−3扩到16位的符号扩展与零扩展差异')
# 17 subtraction
f,a=blank('减法也可变成一次加法',h=4.0);r,_,_,_=ripple(5,3^255,cin=1);drawbits(a,5,.8,lab='5');drawbits(a,252,.54,lab='~3');drawbits(a,r,.26,lab='结果');a.text(.59,.035,'5＋~3＋1 → 2（最低位进位输入1）',ha='center',color=GREEN,fontsize=18);save(f,17,'5−3用同一加法器及初始进位1的真实结果')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
