"""Exact rational binary rounding oracle and actual NumPy float32/float64 observations."""
from pathlib import Path
import os,math,json,struct,sys,platform
from fractions import Fraction as F
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('SUBNORMAL_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
def integer(x,lo,hi):
    if isinstance(x,(bool,np.bool_)) or not isinstance(x,(int,np.integer)):raise ValueError('integer required')
    x=int(x)
    if not lo<=x<=hi:raise ValueError('integer range')
    return x
def format_fields(eb,fb):
    eb=integer(eb,2,11);fb=integer(fb,1,52)
    if (eb,fb) not in [(3,2),(8,23),(11,52)]:raise ValueError('three defined formats')
    return eb,fb,(1<<(eb-1))-1
def pow2(e):return F(2**e) if e>=0 else F(1,2**(-e))
def decode(bits,eb,fb):
    eb,fb,bias=format_fields(eb,fb);bits=integer(bits,0,(1<<(1+eb+fb))-1)
    s=bits>>(eb+fb);E=(bits>>fb)&((1<<eb)-1);f=bits&((1<<fb)-1)
    if E==(1<<eb)-1:raise ValueError('only finite values')
    if E==0:v=f*pow2(1-bias-fb)
    else:v=((1<<fb)+f)*pow2(E-bias-fb)
    return -v if s else v
def nearest_even(q):
    i,r=divmod(q.numerator,q.denominator)
    return i+int(2*r>q.denominator or (2*r==q.denominator and i%2==1))
def logfloor(x):
    n=x.numerator.bit_length()-x.denominator.bit_length()
    return n if x>=pow2(n) else n-1
def encode(x,eb,fb,negative_zero=False):
    eb,fb,bias=format_fields(eb,fb)
    if not isinstance(negative_zero,bool):raise ValueError('zero sign bool')
    if isinstance(x,(bool,np.bool_)) or not isinstance(x,(F,int,np.integer)):raise ValueError('exact Fraction or integer input')
    if isinstance(x,np.integer):x=int(x)
    x=F(x)
    if x and negative_zero:raise ValueError('negative_zero only for zero input')
    sign=int(x<0 or (not x and negative_zero))<<(eb+fb);x=abs(x)
    if not x:return sign
    maxE=(1<<eb)-2;emin=1-bias
    if x<pow2(emin):
        m=nearest_even(x/pow2(emin-fb));return sign|m
    e=logfloor(x);m=nearest_even(x/pow2(e-fb))
    if m==1<<(fb+1):e+=1;m>>=1
    E=e+bias
    if E>maxE:raise ValueError('overflow outside finite teaching range')
    return sign|(E<<fb)|(m-(1<<fb))
def show(x):return f'{x.numerator}/{x.denominator}' if x.denominator!=1 else str(x.numerator)
# Toy all finite bit patterns are exact fractions; negative zero separately.
toy=[decode(i,3,2) for i in range(28)]
assert toy[:9]==[F(i,16) for i in range(8)]+[F(1,2)]
for i in range(64):
    if ((i>>2)&7)==7:continue
    assert encode(decode(i,3,2),3,2,negative_zero=(i==32))==i
# independent enumeration nearest magnitude with parity of stored low bit at ties
checks=0
for i in range(-1792,1793):
    x=F(i,128);mag=abs(x);m=min(range(28),key=lambda j:(abs(toy[j]-mag),j%2));expected=m+(32 if x<0 else 0)
    assert encode(x,3,2)==expected;checks+=1
# all consecutive midpoints incl near normal transition, exact neighbors and sides
midchecks=0
for i in range(len(toy)-1):
    midpoint=(toy[i]+toy[i+1])/2;d=(toy[i+1]-toy[i])/64
    for x,expected in [(midpoint-d,i),(midpoint,i if i%2==0 else i+1),(midpoint+d,i+1)]:
        assert encode(x,3,2)==expected;midchecks+=1
def bits_of(x,dtype):
    return int(np.asarray(x,dtype=dtype).view(np.uint32 if dtype is np.float32 else np.uint64))
def actual_bits(b,dtype):
    return np.asarray(b,dtype=np.uint32 if dtype is np.float32 else np.uint64).view(dtype)[()]
rng=np.random.default_rng(20270102);observations={}
for label,dtype,eb,fb in [('float32',np.float32,8,23),('float64',np.float64,11,52)]:
    bias=(1<<(eb-1))-1;normal=1<<fb;step=pow2(1-bias-fb)
    fmt=lambda n:f'0x{n:0{(1+eb+fb)//4}X}'
    obs={name:{'bits':fmt(b),'value':float(actual_bits(b,dtype)),'exact':show(decode(b,eb,fb))} for name,b in [('zero',0),('min_sub',1),('max_sub',normal-1),('min_normal',normal),('next_normal',normal+1),('neg_zero',1<<(eb+fb))]}
    nextn=np.nextafter(dtype(np.finfo(dtype).tiny),dtype(np.inf),dtype=dtype)
    # observed arithmetic under existing environment modes; no flag writes.
    with np.errstate(under='ignore'):
      diff=np.subtract(nextn,dtype(np.finfo(dtype).tiny),dtype=dtype)
      half=np.multiply(dtype(np.finfo(dtype).tiny),dtype(.5),dtype=dtype)
      lost=np.multiply(actual_bits(1,dtype),dtype(.5),dtype=dtype)
    assert bits_of(diff,dtype)==1 and bits_of(half,dtype)==normal//2 and bits_of(lost,dtype)==0
    diagnostics={}
    with np.errstate(under='raise'):
        try:
            diag_half=np.multiply(dtype(np.finfo(dtype).tiny),dtype(.5),dtype=dtype)
        except FloatingPointError as ex:raise AssertionError('exact subnormal flagged in this tested environment') from ex
        assert bits_of(diag_half,dtype)==normal//2;diagnostics['exact_half_normal_no_numpy_exception']=True
        try:np.multiply(actual_bits(1,dtype),dtype(.5),dtype=dtype)
        except FloatingPointError:diagnostics['inexact_half_min_sub_numpy_exception']=True
        else:raise AssertionError('expected NumPy underflow diagnostic in this tested environment')
    count=0;exactdec=0
    # random near-boundary positive raw patterns; round exact subtraction and product by 0.5
    for _ in range(800):
        b1=int(rng.integers(1,2*normal));b2=int(rng.integers(0,b1+1))
        a=actual_bits(b1,dtype);b=actual_bits(b2,dtype)
        assert F(float(a))==decode(b1,eb,fb) and F(float(b))==decode(b2,eb,fb);exactdec+=2
        with np.errstate(under='ignore'):
            o1=np.subtract(a,b,dtype=dtype);o2=np.multiply(a,dtype(.5),dtype=dtype)
        assert bits_of(o1,dtype)==encode(decode(b1,eb,fb)-decode(b2,eb,fb),eb,fb)
        assert bits_of(o2,dtype)==encode(decode(b1,eb,fb)/2,eb,fb);count+=2
    # actual exact adjacent midpoint around zero, largest subnormal, min normal,
    # in binary32 use double exact numbers -> float32; binary64 Python Fraction -> float direct.
    mid=0
    for i in [0,1,2,normal-2,normal-1,normal,normal+1,normal+2]:
      lo=decode(i,eb,fb);hi=decode(i+1,eb,fb);m=(lo+hi)/2
      if dtype is np.float64:act=dtype(float(m))
      else:act=dtype(float(m))
      assert bits_of(act,dtype)==encode(m,eb,fb);mid+=1
    # full finite-pattern exact decoder/encoder roundtrip, independent built-in conversion and struct
    rt=0
    for _ in range(500):
      e=int(rng.integers(0,(1<<eb)-1));f=int(rng.integers(0,1<<fb));sgn=int(rng.integers(0,2));b=(sgn<<(eb+fb))|(e<<fb)|f
      a=actual_bits(b,dtype);q=decode(b,eb,fb)
      assert F(float(a))==q and encode(q,eb,fb,negative_zero=(b==1<<(eb+fb)))==b
      # struct uses explicit endian, independent bit packing
      v=struct.unpack('>f' if fb==23 else '>d',b.to_bytes((1+eb+fb)//8,'big'))[0]
      assert F(v)==q;rt+=1
    observations[label]={'bias':bias,'min_normal_exp':1-bias,'min_sub_exp':1-bias-fb,'values':obs,'difference_bits':fmt(bits_of(diff,dtype)),'half_normal_bits':fmt(bits_of(half,dtype)),'half_min_sub_bits':fmt(bits_of(lost,dtype)),'operation_checks':count,'decode_checks':exactdec,'midpoint_checks':mid,'full_finite_patterns':rt,'numpy_underflow_diagnostic':diagnostics}
invalid=[lambda:decode(True,3,2),lambda:decode(1.,3,2),lambda:decode(-1,3,2),lambda:decode(64,3,2),lambda:decode(28,3,2),lambda:decode(1,True,2),lambda:decode(1,4,2),lambda:encode(0.5,3,2),lambda:encode(True,3,2),lambda:encode(F(100),3,2),lambda:encode(F(1),3,2,True),lambda:encode(F(0),3,2,1),lambda:decode(np.uint64(2**64-1),3,2)]
rejected=0
for fn in invalid:
 try:fn()
 except ValueError:rejected+=1
 else:raise AssertionError('invalid accepted')
assert encode(np.uint64(1),np.uint64(3),np.int32(2))==encode(1,3,2)
# FTZ/DAZ simple post-round/output or pre-op/input transformations, not actual flags.
def ftz(v):return F(0) if 0<abs(v)<F(1,4) else v
def toy_op(a,b,op,flushout=False,flushin=False):
    if flushin:a,b=ftz(a),ftz(b)
    x=a-b if op=='sub' else a*b
    out=decode(encode(x,3,2),3,2)
    return ftz(out) if flushout else out
ex=[('5/16 − 4/16',F(5,16),F(4,16),'sub'),('1/16 × 4',F(1,16),F(4),'mul')]
modes={name:[show(toy_op(a,b,op,fo,fi)) for fo,fi in [(False,False),(True,False),(False,True),(True,True)]] for name,a,b,op in ex}
r={'environment':{'python':platform.python_version(),'numpy':np.__version__,'machine':platform.machine()},'toy':{'positive_values':[show(x) for x in toy],'exact_grid_checks':checks,'midpoint_and_sides':midchecks,'finite_bit_patterns':56},'actual':observations,'flush_model':modes,'invalid_rejected':rejected,'unsigned_boundary_passed':True}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,2400),BG);self.d=ImageDraw.Draw(self.im);self.box=[];self.sizes=[];self.text(title,44,26,46);self.y=100
    if sub:self.text(sub,44,self.y,34,GRAY);self.y+=72
 def text(self,s,x,y,size=36,c=INK):
    f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),str(s),font=f,anchor='lt');assert b[0]>=0 and b[2]<=W and b[1]>=0 and b[3]<2400,(s,b)
    assert all(b[2]<=a[0] or a[2]<=b[0] or b[3]<=a[1] or a[3]<=b[1] for a in self.box),(s,b)
    self.box.append(b);self.sizes.append(size);self.d.text((x,y),str(s),font=f,fill=c,anchor='lt')
 def line(self,p,c=INK,width=4):self.d.line(p,fill=c,width=width,joint='curve')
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
 def chart(self,series,ylim,yticks,ticks,xname,yname):
    self.text(yname,44,self.y,34);top=self.y+62;bot=top+430;left=145;right=900;lo,hi=ylim;n=len(series[0][0])
    P=lambda x,y:(int(left+(right-left)*x/(n-1)),int(bot-(bot-top)*(y-lo)/(hi-lo)))
    for a in yticks:
      _,b0=P(0,a);self.line([(left,b0),(right,b0)],PALE,2);self.text(f'{a:g}',30,b0-15,34,GRAY)
    for a in ticks:
      b0,_=P(a,lo);self.text(str(a),b0-15,bot+14,34,GRAY)
    self.line([(left,top),(left,bot),(right,bot)],INK,3)
    for yy,c,l in series:self.line([P(i,v) for i,v in enumerate(yy)],c,5)
    self.y=bot+70;self.text(xname,580,self.y,34);self.y+=56
    for yy,c,l in series:self.line([(44,self.y+17),(110,self.y+17)],c,6);self.text(l,130,self.y,34);self.y+=54
 def save(self,n,role):
    hh=int(self.y+32);assert max(b[3] for b in self.box)<hh
    for b in self.box:assert max(hi-lo for lo,hi in self.im.crop(b).getextrema())>15,(role,b)
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'原创浮点数数学及实算图','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
def field(s,sign,e,f):
    for x,l,txt,col in [(44,'符号',sign,PALE),(280,'指数字段',e,'#f2dbca'),(620,'小数字段',f,'#dbe8d8')]:
     s.text(l,x,s.y,36,BLUE);s.d.rounded_rectangle((x,s.y+60,x+210 if x==44 else x+280,s.y+150),radius=12,fill=col);s.text(txt,x+20,s.y+80,52)
    s.y+=185
def numberline(s,vals,lo,hi,labels,colors):
    left=100;right=900;y=s.y+110;s.line([(left,y),(right,y)],INK,4)
    for i,v in enumerate(vals):
        x=round(left+(right-left)*(float(v)-lo)/(hi-lo));s.d.ellipse((x-10,y-10,x+10,y+10),fill=colors[i]);s.line([(x,y-22),(x,y+25)],colors[i],4)
        if labels[i]:s.text(labels[i],x-25,y+42+(i%2)*52,34)
    s.y=y+160
s=Sheet('接近最小正规值的两数，差还能更小','六位教学格式；先看最小正规数附近')
s.table(['量','实际精确值'],[['较小正规数','4/16'],['相邻正规数','5/16'],['精确差值','1/16']],[430,410]);s.note('允许次正规数：差值1/16仍可表示。');s.note('若只允许正规数，微小差可能变成0。');s.save(1,'相邻正规数精确差需要次正规区的开头悬念')
s=Sheet('六位浮点教学格式如何分字段','1符号位 + 3指数字段 + 2小数字段');field(s,'0','001','01');s.note('E存001即1；F存01即1；bias=3。');s.note('正规值=(1+1/4)×2的−2次方=5/16。');s.save(2,'小格式位字段与一次正规数解码')
s=Sheet('正规值的有效数字有隐藏的1','E=001，实际指数e=1−3=−2');s.table(['小数字段','二进制有效数字','数值'],[[f'{i:02b}',f'1.{i:02b}',show(toy[4+i])] for i in range(4)],[250,340,250]);s.note('这一指数区间的相邻步长为1/16。');s.save(3,'正规四尾数的具体解码')
s=Sheet('如果没有次正规数，0附近留出大空档','正半轴局部；假设只允许零和正规数');vs=[F(0),F(1,4),F(5,16),F(3,8),F(7,16),F(1,2)];numberline(s,vs,0,.5,['0','4/16','5/16','6/16','7/16','1/2'],[GRAY]+[BLUE]*5);s.note('从0直接跳到最小正规值4/16。');s.save(4,'无subnormal的正数网格假设')
s=Sheet('用E全零补上三个真正的非零值','实际指数固定−2；隐藏位由1改为0');s.table(['位字段','有效数字','数值'],[[f'0 000 {i:02b}',f'0.{i:02b}',show(toy[i])] for i in range(4)],[290,300,250]);s.note('F=00为+0；F非零时为次正规值。');s.save(5,'实际次正规位字段与隐藏位')
s=Sheet('补齐以后，跨门槛的步长连续','同一六位格式；橙色次正规、蓝色正规');numberline(s,toy[:9],0,.5,['0','1/16','2/16','3/16','4/16','5/16','6/16','7/16','1/2'],[GRAY]+[ORANGE]*3+[BLUE]*5);s.note('直到指数变为−1，步长才变大。');s.save(6,'含次正规值的实际连续网格')
s=Sheet('数值越接近0，相同步长的相对比例越大','每格向右步长为1/16；除以当前正值');s.table(['当前值','下一步长','相对比例'],[[f'{i}/16','1/16',f'{1/i*100:.1f}%'] for i in [1,2,3,4,5,6,7]],[260,290,290]);s.save(7,'实际0附近相邻间隔相对当前值比例')
s=Sheet('取最近，中点判偶数','六位格式；步长1/16，输入用分母32')
s.table(['输入','两侧合法值','舍入结果'],[['1/32','0 / 1/16','0'],['3/32','1/16 / 2/16','2/16'],['5/32','2/16 / 3/16','2/16'],['7/32','3/16 / 4/16','4/16']],[220,360,260]);s.note('看被保留的最低位是否为0，而不是十进制奇偶。');s.save(8,'四个中点含0及最小正规数边界的实际舍入')
s=Sheet('同样的绝对误差，相对误差却不同','例：精确值3/64、15/64，都取最近');s.table(['精确值','舍入值','绝对误差','相对误差'],[['3/64','4/64','1/64','33.3%'],['15/64','16/64','1/64','6.7%']],[220,220,220,180]);s.note('0附近每个台阶间距固定为1/16。');s.save(9,'同等绝对误差而相对误差不同的实算')
s=Sheet('两正规数相减，结果落到次正规区','5/16 − 4/16 = 1/16');field(s,'0','001','01');field(s,'0','001','00');s.note('精确差1/16 编码为0 000 01。');s.note('次正规区的步长刚好容纳这个差值。');s.save(10,'两个正规数的位字段和精确次正规差')
s=Sheet('float32 真实字段与两个关键指数','32位：1符号、8指数、23显式小数');s.table(['量','实际值指数','十六进制位模式'],[['最小正规','2^−126',observations['float32']['values']['min_normal']['bits']],['最小次正规','2^−149',observations['float32']['values']['min_sub']['bits']],['最大次正规','略低于2^−126',observations['float32']['values']['max_sub']['bits']]],[240,310,310]);s.note('最大次正规与最小正规差2^−149。');s.save(11,'实读float32三种关键位模式及指数')
s=Sheet('float64 可以表示更小的非零数','64位：1符号、11指数、52显式小数')
s.table(['量','指数或精确说明'],[['最小正规','2^−1022'],['最小次正规','2^−1074'],['最大次正规','2^−1022 − 2^−1074']],[300,550]);s.note('最小正规位：'+observations['float64']['values']['min_normal']['bits']);s.note('最小次正规位：'+observations['float64']['values']['min_sub']['bits']);s.note('最大次正规位：'+observations['float64']['values']['max_sub']['bits']);s.save(12,'实读float64关键值、真实字段和指数')
s=Sheet('真的相减，而不是默认0','当前NumPy实际运算；float32明确类型');s.table(['步骤','实际位模式'],[['a = 下一正规数',observations['float32']['values']['next_normal']['bits']],['b = 最小正规',observations['float32']['values']['min_normal']['bits']],['a − b',observations['float32']['difference_bits']]], [440,410]);s.note('非零结果位模式00000001即2^−149。');s.save(13,'实际float32相邻正规数相减得次正规位模式')
s=Sheet('连续除2仍会最终归零','float32实际结果；输入与输出均float32')
s.table(['运算','实际位模式'],[['最小正规 × 0.5',observations['float32']['half_normal_bits']],['最小次正规 × 0.5',observations['float32']['half_min_sub_bits']]], [460,390]);s.note('第二项精确值2^−150，是0与最小值的中点。');s.note('就近舍入取偶数，成为+0。');s.save(14,'实际float32下溢和最终归零的反例')
s=Sheet('FTZ 与 DAZ 处理的时刻不同','教学模拟，不修改或读取设备模式寄存器')
s.text('输入a、b',44,s.y,36);s.y+=64
for title,sub,color in [('DAZ：先处理输入','已有次正规输入视为0',ORANGE),('算术运算、舍入','得到指定格式的结果',BLUE),('FTZ：再处理输出','若结果为次正规则清零',ORANGE)]:
 s.d.rounded_rectangle((44,s.y,916,s.y+130),radius=15,fill=PALE);s.text(title,68,s.y+16,40,color);s.text(sub,68,s.y+79,34);s.y+=160
s.save(15,'输入置零与输出置零的不同操作层')
s=Sheet('输入与输出清零可能改变答案','六位教学模拟；并非实际硬件模式测试');s.table(['例子','渐进','FTZ','DAZ','都开'],[[name]+modes[name] for name in modes],[335,130,130,130,130]);s.note('第一行输入正规；第二行输入含次正规值。');s.save(16,'实际模型FTZ/DAZ四种模式运算对照')
s=Sheet('正零与负零编码不相同','IEEE二进制格式；整数位字段的观察');s.table(['格式','+0','−0'],[['float32','0x00000000','0x80000000']],[180,335,335]);s.note('float64 +0：0x0000000000000000');s.note('float64 −0：0x8000000000000000');s.note('这两个零数值比较相等，但符号位不同。');s.save(17,'实际正负零位模式与比较语义')
s=Sheet('次正规区可用有效位逐级减少','按数量级看：向下每缩小一倍，少一位');s.table(['格式','门槛有效位','最小值有效位'],[['教学格式','3','1'],['float32','24','1'],['float64','53','1']],[270,290,290]);s.note('有效位含隐藏位；次正规区不再有隐藏1。');s.note('这不表示所有次正规值都只有1位。');s.save(18,'真实格式渐进精度与最小非零有效位')
s=Sheet('计算不靠小数打印值来核对','Fraction精确有理数参考对实际NumPy位模式');s.table(['验证','实际例数'],[['六位有理数网格',checks],['六位中点及两侧',midchecks],['float32 边界算术',observations['float32']['operation_checks']],['float64 边界算术',observations['float64']['operation_checks']],['两格式随机有限位',sum(o['full_finite_patterns'] for o in observations.values())]],[580,270]);s.note('另核对两格式各8个舍入中点。');s.save(19,'独立精确参考与实际浮点观察的验证覆盖')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n');print(json.dumps(r,ensure_ascii=False))

