from pathlib import Path
from fractions import Fraction as F
from math import gcd,lcm,floor,ceil
import random,json,platform,os
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=os.environ.get('TIMEBASE_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BG='#f9f8f3';INK='#26384a';BLUE='#c5e2ee';ORANGE='#f7d8aa';GRAY='#e1e2e2';GREEN='#cee8d3'
meta=[]
def rdiv(n,d,mode):
    assert d>0
    q,r=divmod(n,d)
    if mode=='floor':return q
    if mode=='ceil':return q+(r!=0)
    if mode=='zero':return q+(n<0 and r!=0)
    if mode=='nearest':
        if 2*r<d:return q
        if 2*r>d:return q+1
        return q+1 if n>=0 else q
    raise ValueError(mode)
def oracle(x,mode):
    a=floor(x);b=ceil(x)
    if mode=='floor':return a
    if mode=='ceil':return b
    if mode=='zero':return a if x>=0 else b
    da=x-a;db=b-x
    if da<db:return a
    if db<da:return b
    return b if x>=0 else a
def convert(v,src,dst,mode='nearest'):
    assert src>0 and dst>0
    return rdiv(v*dst,src,mode)
def qconvert(v,snum,sden,dnum,dden,mode='nearest'):
    assert min(snum,sden,dnum,dden)>0
    return rdiv(v*snum*dden,sden*dnum,mode)
def fs(x):return str(x)
def dec(x,n=6):return f'{float(x):.{n}f}'

rate=F(30000,1001);dt=1/rate;hour=F(3600)
N=floor(hour*rate);starts=ceil(hour*rate)
true=N*dt;fixed=F(N*20,600);decimal=F(N,1)/F('29.97')
assert N==107892 and starts==107893
float_sum=0.
for _ in range(N):float_sum+=float(dt)
float_product=N*float(dt)
float_errors=[float(F.from_float(x)-true) for x in [float_sum,float_product]]
samples=list(range(N+1))
pos=[convert(n*1001,30000,600) for n in samples]
errors=[F(v,600)-n*dt for n,v in zip(samples,pos)]
assert all(v==oracle(n*dt*600,'nearest') for n,v in zip(samples,pos))
diff=[b-a for a,b in zip(pos,pos[1:])]
assert set(diff)=={20,21}
assert max(abs(e) for e in errors)==F(1,1200)
# Independent integer-vs-Fraction conversions, including exact ties, negative values and boundaries.
rng=random.Random(927);checks=0;general=0
modes=('floor','ceil','zero','nearest')
for _ in range(2000):
    v=rng.randint(-10**12,10**12);src=rng.randint(1,100000);dst=rng.randint(1,100000)
    for mode in modes:
        assert convert(v,src,dst,mode)==oracle(F(v*dst,src),mode);checks+=1
for _ in range(1000):
    v=rng.randint(-10**9,10**9);a,b,c,d=(rng.randint(1,10000) for _ in range(4))
    for mode in modes:
        assert qconvert(v,a,b,c,d,mode)==oracle(F(v)*F(a,b)/F(c,d),mode);general+=1
ties=[]
for x in [F(-3,2),F(-6,5),F(6,5),F(3,2)]:
    vals=[rdiv(x.numerator,x.denominator,m) for m in modes]
    assert vals==[oracle(x,m) for m in modes]
    ties.append([fs(x)]+vals)
# NTSC drop-frame numbering: independent forward enumeration of legal nominal labels.
def df_index(h,m,s,f):
    assert 0<=m<60 and 0<=s<60 and 0<=f<30
    minutes=60*h+m
    if m%10 and s==0 and f<2:raise ValueError('skipped label')
    return ((h*3600+m*60+s)*30+f)-2*(minutes-minutes//10)
df_count=0
for nominal in range(108001):
    sec,f=divmod(nominal,30);hours,ss=divmod(sec,3600);mins,s=divmod(ss,60)
    if mins%10 and s==0 and f<2:continue
    assert df_index(hours,mins,s,f)==df_count
    df_count+=1
assert df_index(0,1,0,2)==1800 and df_index(0,10,0,0)==17982 and df_index(1,0,0,0)==N
# Explicit tests of dropped labels, not dropped frames
for m in range(1,60):
    if m%10:
        for f in [0,1]:
            try:df_index(0,m,0,f)
            except ValueError:pass
            else:raise AssertionError('invalid label accepted')
# Independent trim oracle, direct geometric interval tests.
rng3=random.Random(928);trim_cases=0
for _ in range(1000):
    # Positive ranges in first 100 ideal intervals, selected on a finer half-frame grid.
    a,b=sorted(rng3.sample(range(201),2))
    start=F(a,2)*dt;end=F(b,2)*dt
    complete=list(range(ceil(start/dt),floor(end/dt)))
    overlap=list(range(floor(start/dt),ceil(end/dt)))
    assert complete==[i for i in range(100) if i*dt>=start and (i+1)*dt<=end]
    assert overlap==[i for i in range(100) if i*dt<end and (i+1)*dt>start]
    trim_cases+=1
# Explicit trim example and reference complete/overlap sets.
start=F(2,5)*dt;end=F(31,10)*dt
assert list(range(ceil(start/dt),floor(end/dt)))==[1,2]
assert list(range(floor(start/dt),ceil(end/dt)))==[0,1,2,3]
assert lcm(240000,10007)==2401680000>2**31-1
# timeline intervals, composition boundaries
seg=25*dt;seg_tick=convert(25*1001,30000,600);combined_tick=convert(50*1001,30000,600)
assert seg_tick==501 and combined_tick==1001
# overflow counterexample with representable final result but unrepresentable product
v=4_000_000_000_000_000_000
assert v*60000>2**63-1 and convert(v,30000,60000)==8_000_000_000_000_000_000<2**63
scales=[600,24000,30000,90000,240000,lcm(30000,24000,48000,44100)]
results=dict(python=platform.python_version(),rate=fs(rate),frame_duration=fs(dt),hour_ideal_frame_intervals=fs(hour*rate),complete_frames=N,starts_before_hour=starts,
             first_boundary_after_hour=fs((N+1)*dt),last_complete_boundary=fs(true),fixed600_end=fs(fixed),rounded_29_97_end=fs(decimal),fixed_error=fs(fixed-true),decimal_error=fs(decimal-true),binary64_error_seconds={"repeated_add":float_errors[0],"direct_product":float_errors[1]},
             fixed20_count=diff.count(20),variable21_count=diff.count(21),absolute_end_ticks=pos[-1],absolute_end_error=fs(errors[-1]),max_abs_error=fs(max(abs(e) for e in errors)),boundary_checks=len(pos),
             signed_rounding=ties,integer_oracle=checks,rational_oracle=general,df_labels_checked=df_count,trim_cases=trim_cases,df_one_minute=df_index(0,1,0,2),df_ten_minute=df_index(0,10,0,0),df_one_hour=df_index(1,0,0,0),
             concat={'segment_exact':fs(seg),'segment_tick':seg_tick,'separate_total':2*seg_tick,'absolute_total':combined_tick},
             scales={str(s):{'video_2997':fs(dt*s),'video_23976':fs(F(1001,24000)*s),'audio_48k':fs(F(s,48000)),'audio_44k1':fs(F(s,44100))} for s in scales},
             overflow={'input':v,'intermediate':v*60000,'result':convert(v,30000,60000)})
(HERE/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
def font(z):return ImageFont.truetype(FONT,z)
def txt(d,x,y,s,size=34,color=INK):
    b=d.textbbox((x,y),s,font=font(size));assert b[2]<=955 and b[3]<=d._image.height,(s,b)
    d.text((x,y),s,font=font(size),fill=color)
def begin(title,h=420):
    im=Image.new('RGB',(960,h+20),BG);d=ImageDraw.Draw(im);txt(d,40,22,title,38);return im,d
def box(d,x,y,w,h,s,color=BLUE,size=36):
    d.rounded_rectangle((x,y,x+w,y+h),radius=10,fill=color,outline='#8295a1',width=2)
    f=font(size);b=d.textbbox((0,0),str(s),font=f);assert b[2]-b[0]<=w-6,(s,w)
    d.text((x+(w-b[2]+b[0])/2,y+(h-b[3]+b[1])/2-b[1]),str(s),font=f,fill=INK)
def finish(im,n,role):
    p=OUT/f'{n:02}.png';im.save(p,optimize=True)
    meta.append(dict(path=f'assets/{n:02}.png',role=role,type='原创教学示意或精确数值计算',width=im.width,height=im.height,minimum_font_px=34))
def arrow(d,x1,y1,x2,y2,color='#546a78'):
    import math
    d.line((x1,y1,x2,y2),fill=color,width=4);a=math.atan2(y2-y1,x2-x1)
    d.polygon([(x2,y2),(x2-15*math.cos(a-.45),y2-15*math.sin(a-.45)),(x2-15*math.cos(a+.45),y2-15*math.sin(a+.45))],fill=color)
im,d=begin('同样107892帧，时间轴末尾不同',440)
for i,(lab,val,col) in enumerate([('精确 30000/1001',true,GREEN),('直接按 30 帧/秒',fixed,ORANGE),('十进制 29.97',decimal,BLUE)]):
    y=100+i*100;txt(d,40,y+10,lab);box(d,490,y,410,70,dec(val,4)+' s',col)
txt(d,40,400,'按30计算少了3.5964秒')
finish(im,1,'同帧数下精确速率、整数30及小数近似的终点')
im,d=begin('帧率与帧间隔互为倒数',420)
for i,(lab,rate1) in enumerate([('30',F(30)),('30000/1001',rate),('24000/1001',F(24000,1001))]):
    y=105+i*99;box(d,40,y,350,76,lab,BLUE);arrow(d,400,y+38,475,y+38);box(d,480,y,440,76,fs(1/rate1)+' 秒',GREEN)
finish(im,2,'整数帧率与两个有理帧率的准确周期')
im,d=begin('三帧占据三个时间区间',390)
for i in range(3):box(d,50+i*286,125,280,90,f'帧 {i}',BLUE if i%2==0 else GREEN)
for i,v in enumerate([0,1001,2002,3003]):
    x=50+i*286-2 if i<3 else 902
    d.line((x,223,x,260),fill=INK,width=3)
    txt(d,max(20,x-36),265,str(v))
txt(d,40,340,'单位：1/30000 秒，末端为3003')
finish(im,3,'首帧索引0、三个呈现区间与末端时刻')
im,d=begin('时间刻度600：每格是1/600秒',560)
for i in range(5):
    x=80+i*200;d.line((x,125,x,210),fill=INK,width=4);txt(d,x-23,85,str(19+i))
d.line((80,170,880,170),fill='#8295a1',width=2)
x=280+4;d.line((x,170,x,235),fill='#db7039',width=5)
txt(d,40,248,'局部放大：20.00～20.05格')
for i in range(6):
    x=80+i*160;d.line((x,325,x,383),fill=INK,width=3);txt(d,x-45,385,f'{20+i*.01:.2f}')
d.line((80,350,880,350),fill='#8295a1',width=2)
d.line((400,305,400,383),fill='#db7039',width=6)
txt(d,40,475,'一帧20.02格；固定20会少0.02格')
finish(im,4,'600刻度下NTSC帧周期位于整数tick间')
im,d=begin('同一600刻度，几种帧率并不整齐',440)
for i,(lab,num) in enumerate([('24',F(600,24)),('25',F(600,25)),('30',F(600,30)),('24000/1001',F(600*1001,24000)),('30000/1001',F(600*1001,30000))]):
    y=94+i*66;txt(d,40,y,lab);box(d,490,y-5,390,57,dec(num,3)+' 格',GREEN if num.denominator==1 else ORANGE)
finish(im,5,'600刻度对常见整帧率和分数帧率的适配')
im,d=begin('每个边界单独按原始时间舍入',420)
txt(d,40,92,'n');
for j,n in enumerate([24,25,26]):txt(d,375+j*200,92,str(n))
txt(d,40,158,'精确格数')
for j,n in enumerate([24,25,26]):box(d,315+j*200,147,185,70,dec(F(n*1001,50),2),BLUE)
txt(d,40,250,'舍入后')
for j,n in enumerate([24,25,26]):box(d,315+j*200,240,185,70,pos[n],GREEN)
txt(d,40,350,'相邻边界相差21、20格，而非固定20')
finish(im,6,'绝对时间量化保持边界与改变相邻tick间距')
im,d=begin('固定20格：误差随帧数线性累加',485)
# Actual values; shared x/y scale for line chart
x0=100;x1=880;y0=115;y1=385
for z in [0,1,2,3]:
    yy=y0+(y1-y0)*z/3.7;d.line((x0,yy,x1,yy),fill='#d4dcdf',width=2);txt(d,40,yy-19,str(-z))
pts=[]
for n in (0,N//4,N//2,N*3//4,N):
    val=float(F(20*n,600)-n*dt);px=x0+(x1-x0)*n/N;py=y0+(y1-y0)*(-val)/3.7;pts.append((px,py))
d.line(pts,fill='#d57039',width=7)
for px,py in pts:d.ellipse((px-6,py-6,px+6,py+6),fill='#d57039')
txt(d,630,365,dec(fixed-true,4)+' s',34,'#b45c30')
txt(d,95,412,'0');txt(d,700,412,str(N)+' 帧');txt(d,650,70,'误差（秒）')
finish(im,7,'固定tick累积误差实算趋势')
im,d=begin('按绝对位置舍入：误差在半格内',485)
# First 100 frame boundaries, nearest ties away. Show ticks.
x0=100;x1=880;y0=115;y1=385
for lab,z in [('+0.5',.5),('0',0),('-0.5',-.5)]:
    y=y0+(0.5-z)*(y1-y0);d.line((x0,y,x1,y),fill='#c1cbd1',width=2);txt(d,20,y-22,lab)
pts=[]
for n in range(101):
    z=float(errors[n]*600);px=x0+(x1-x0)*n/100;py=y0+(0.5-z)*(y1-y0);pts.append((px,py))
d.line(pts,fill='#317cad',width=5)
txt(d,100,415,'0');txt(d,710,415,'100 边界');txt(d,650,70,'误差（tick）')
finish(im,8,'绝对时间舍入误差的有界锯齿形')
im,d=begin('舍入方向：负值也要明确规则',460)
heads=['原值','向下','向上','向零','最近']
for j,t in enumerate(heads):txt(d,40+j*185,95,t)
for i,r in enumerate(ties):
    y=155+i*72
    for j,v in enumerate(r):box(d,40+j*185,y,175,62,v,BLUE if j==0 else GREEN,34)
finish(im,9,'正负及半格数的四种精确舍入')
im,d=begin('同一准确时间换不同刻度',440)
box(d,240,100,470,76,'1001 / 30000 秒',BLUE)
arrow(d,420,180,250,268);arrow(d,530,180,710,268)
box(d,40,275,410,85,'20 / 600 秒',ORANGE)
box(d,510,275,410,85,'3003 / 90000 秒',GREEN)
txt(d,40,390,'左边有舍入；右边完全精确')
finish(im,10,'转换到粗尺度和整除尺度的区别')
im,d=begin('剪辑边界：选取哪些完整帧？',480)
for i in range(4):box(d,40+i*220,145,210,82,f'帧 {i}' if i else '',BLUE if i in [1,2] else GRAY)
txt(d,155,155,'帧 0')
d.line((128,110,128,260),fill='#d97039',width=5);d.line((722,110,722,260),fill='#d97039',width=5)
txt(d,75,80,'0.4');txt(d,680,80,'3.1')
for i in range(5):txt(d,max(20,40+i*220-15),270,str(i))
txt(d,40,330,'横轴以帧间隔为单位；范围 [0.4,3.1)')
txt(d,40,395,'蓝：完整帧1、2；灰：仅部分重叠')
finish(im,11,'半开剪辑范围与完整帧/部分帧的区别')
im,d=begin('拼接：每段舍入与总时间舍入',465)
txt(d,40,90,'两个25帧片段，各精确500.5格')
box(d,40,155,400,78,'501 格',ORANGE);box(d,450,155,400,78,'501 格',ORANGE)
txt(d,40,255,'各自舍入后相加：1002格')
box(d,40,325,810,76,'整体50帧准确1001格',GREEN)
finish(im,12,'两段量化误差相加导致一格长期偏差')
im,d=begin('同一刻度兼容视频帧与音频采样',420)
txt(d,40,100,'240000 格/秒：共同的整除刻度')
for i,(lab,val) in enumerate([('30000/1001帧/秒',8008),('24000/1001帧/秒',10010),('48000采样/秒',5)]):
    y=160+i*78;txt(d,40,y+6,lab);box(d,645,y,250,63,str(val)+' 格',GREEN)
finish(im,13,'共同时间尺度下三种精确单位间隔')
im,d=begin('结果可存64位，乘法中间值仍溢出',440)
txt(d,40,95,'原值：4 × 10^18')
txt(d,40,170,'直接乘60000：2.4 × 10^23')
txt(d,40,250,'先约分60000/30000=2')
box(d,40,325,870,76,'结果 8 × 10^18',GREEN)
finish(im,14,'有理数转换的中间整数溢出反例')
im,d=begin('一小时边界：完整帧与开始帧不同',440)
txt(d,40,90,'107892帧的结束边界')
box(d,40,150,850,72,dec(true,7)+' s',GREEN)
txt(d,40,245,'第107892号帧的结束边界')
box(d,40,305,850,72,dec((N+1)*dt,7)+' s',ORANGE)
txt(d,40,395,'3600秒位于两边界之间')
finish(im,15,'整小时落在相邻帧边界之间')
im,d=begin('Drop-frame：跳过编号，不跳过画面',440)
for i,(n,label) in enumerate([(1799,'00:00:59;29'),(1800,'00:01:00;02'),(1801,'00:01:00;03')]):
    y=93+i*93;txt(d,40,y+15,f'索引 {n}');box(d,350,y,540,76,label,GREEN)
txt(d,40,390,'第1分钟省去编号 ;00 与 ;01')
finish(im,16,'丢帧时码分钟边界只跳过标签')
im,d=begin('同一个时码小时，编号方式不同',440)
txt(d,40,95,'NDF 01:00:00:00')
box(d,40,150,850,73,'108000 帧 → '+dec(F(108000)*dt,4)+' s',ORANGE)
txt(d,40,245,'DF 01:00:00;00')
box(d,40,300,850,73,str(N)+' 帧 → '+dec(true,4)+' s',GREEN)
txt(d,40,395,'两者都仍是30000/1001帧/秒')
finish(im,17,'非丢帧编号与丢帧编号的时码小时对照')
im,d=begin('可变帧率：每个样本有实际PTS',410)
# proportional box widths to duration 40/35/50/25ms
xs=[40+int(t*5.7) for t in (0,40,75,125,150)]
for i,(a,b) in enumerate(zip(xs,xs[1:])):box(d,a,145,b-a-4,80,f'帧{i}',BLUE if i%2==0 else GREEN,34)
for i,(x,t) in enumerate(zip(xs,[0,40,75,125,150])):
    d.line((x,225,x,265),fill=INK,width=3);txt(d,max(20,x-22),270,str(t))
txt(d,40,345,'单位毫秒；区间为40、35、50、25')
finish(im,18,'不等帧持续时间的VFR时间轴')
im,d=begin('解码顺序与呈现顺序可能不同',430)
txt(d,40,90,'呈现顺序（PTS）')
for i,(lab,c) in enumerate([('I 0',BLUE),('B 1',ORANGE),('P 2',GREEN)]):box(d,40+i*285,148,270,76,lab,c)
txt(d,40,257,'解码顺序（DTS）')
for i,(lab,c) in enumerate([('I -1',BLUE),('P 0',GREEN),('B 1',ORANGE)]):box(d,40+i*285,315,270,76,lab,c)
finish(im,19,'重排列的示意时戳与两种顺序')
im,d=begin('独立精确分数对照的覆盖量',595)
for i,(lab,count) in enumerate([('一小时边界',len(pos)),('整数尺度换算',checks),('一般有理timebase',general),('DF合法时码编号',df_count),('剪辑区间对照',trim_cases)]):
    y=105+i*95;txt(d,40,y+10,lab);box(d,610,y,270,75,count,GREEN)
finish(im,20,'实际独立复算与合法时码校验数量')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(results,ensure_ascii=False))
