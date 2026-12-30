from pathlib import Path
from itertools import product
from fractions import Fraction
import json,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).parent;meta=[];bg='#f4f3ed';ink='#243a4e';blue='#357f96';orange='#d17949';green='#31966e';light='#c4d5d8'
def begin(title,h=680):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),bg);d=ImageDraw.Draw(im);tx(450,35,title,43,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def box(x,y,w,h,c):d.rectangle((x,y,x+w,y+h),fill=c)
def ln(a,b,c=ink,w=5):d.line([a,b],fill=c,width=w)
def arrow(a,b,c=orange,w=6):
 ln(a,b,c,w);v=math.atan2(b[1]-a[1],b[0]-a[0]);d.polygon([b,(b[0]-18*math.cos(v-.5),b[1]-18*math.sin(v-.5)),(b[0]-18*math.cos(v+.5),b[1]-18*math.sin(v+.5))],fill=c)
def save(n,role):
 p=f'assets/{n:02}.png';im.save(r/p);meta.append(dict(path=p,width=900,height=H,min_font_px=34,role=role))
def photo(path,role):
 i=Image.open(r/path);i.load();meta.append(dict(path=path,width=i.width,height=i.height,role=role))
def transitions(s):return [i for i,c in enumerate(s) if c=='1']
def gaps(s):return [j-i-1 for i,j in zip(transitions(s),transitions(s)[1:])]
def valid(s):return all(2<=k<=10 for k in gaps(s)) and '0'*11 not in s
# count with explicit broader pedagogical constraints: no internal bad runs, no substring of 11 zeros.
counts={n:sum(valid(''.join(x)) for x in product('01',repeat=n)) for n in range(8,15)}
# actual three code words, ECMA130 2nd edition Annex D table D.1.
codes={0:'01001000100000',1:'10000100000000',5:'00000100010000'}
merge=['000','001','010','100'];cw1=codes[1];cw5=codes[5]
candidate={s:gaps(cw1+s+cw5) for s in merge}
good=[s for s in merge if valid(cw1+s+cw5)];bad=gaps(cw1+cw5)
assert 13 in bad and all(valid(cw1+s+cw5) for s in good)
def nrzi(s,initial):
 y=initial;out=[]
 for x in s:
  if x=='1':y=1-y
  out.append(y)
 return out
def decode(y,init):return ''.join(str(int(a!=b)) for a,b in zip([init]+y[:-1],y))
for g in good:
 s=cw1+g+cw5
 for initial in(0,1):
  assert decode(nrzi(s,initial),initial)==s
lam=780.;n=1.55;h=lam/(4*n)
um=1.2/4.3218 # micrometre per bit, MHz
photo('originals/photos/sem.jpg','真实压制CD-ROM凹坑扫描电镜图')
photo('originals/photos/drive.jpg','真实光驱透镜与机械部件')
photo('originals/photos/pits.jpg','真实CD光学显微镜照片')
begin('高低差使反射光的相位不同')
# optical stylus below, pit away from beam
d.polygon([(90,200),(335,200),(335,125),(565,125),(565,200),(810,200),(810,545),(90,545)],fill=light)
d.line([(90,200),(335,200),(335,125),(565,125),(565,200),(810,200)],fill=ink,width=10)
for x,y in [(280,200),(425,125)]:arrow((x-25,490),(x-25,y+5),orange);arrow((x+25,y+5),(x+25,490),blue)
ln((645,125),(645,200),green,4);tx(700,163,'h',36,green);tx(450,360,'透明介质',38);tx(450,595,'示意截面；两条往返路径差2h',34);tx(450,645,'橙入射，蓝返回（为辨识分开画出）',34);save(4,'同一反射层两高度的光学路径差概念')
begin('两束同频光，叠加可以变弱')
xs=np.linspace(0,2*math.pi,201)
for k,(phi,lab) in enumerate([(0,'同相'),(math.pi,'反相')]):
 x0=55+k*440;tx(x0+175,145,lab,36)
 for arr,c,y0 in [(np.sin(xs),orange,235),(np.sin(xs+phi),blue,360),(np.sin(xs)+np.sin(xs+phi),green,510)]:
  d.line([(x0+x/(2*math.pi)*350,y0-y*40) for x,y in zip(xs,arr)],fill=c,width=5)
tx(450,645,'橙和蓝表示光场；绿是两者相加',34);save(5,'两等幅光场同相与反相真实波形')
begin('理想模型：高差约四分之一介质波长')
ln((115,540),(805,540),ink,3);ln((115,140),(115,540),ink,3)
for i,x in enumerate([0,.5,1,1.5,2]):tx(115+x/2*690,590,f'{x:g}',34)
for v in [0,.5,1]:tx(58,540-400*v,f'{v:g}',34)
X=np.linspace(0,2,201);out=np.cos(np.pi*X/2)**2;d.line([(115+x/2*690,540-v*400) for x,v in zip(X,out)],fill=blue,width=7)
tx(450,115,'相对干涉强度（等振幅）',34);tx(450,640,'高差÷四分之一介质波长',34);save(6,'理想两相干光束强度随反射高度差真实函数')
def draw_bits(s,y,x0=60,step=48,c=ink):
 for i,b in enumerate(s):tx(x0+(i+.5)*step,y,b,34,c if b=='0' else orange)
def draw_levels(s,init,y0,y1,x0=60,step=48):
 l=nrzi(s,init);old=init
 for i,k in enumerate(l):
  x=x0+i*step
  if k!=old:ln((x,y1 if old else y0),(x,y1 if k else y0),orange,5)
  ln((x,y1 if k else y0),(x+step,y1 if k else y0),blue,7);old=k
 return l
s='100100010001000'
begin('1代表发生变化，而不是某一种高度')
draw_bits(s,145,60,52)
draw_levels(s,0,405,240,60,52);tx(450,510,'先有平地；遇到1就切换状态',38)
tx(450,615,'0保持状态；上为凹坑，下为平地',34);save(7,'真实合成信道位串NRZI高度序列')
begin('起始状态相反，解码仍然一样')
for i,init in enumerate((0,1)):
 draw_levels(s,init,245+i*230,165+i*230,60,52)
draw_bits(s,610,60,52);tx(450,110,'上组初始平地；下组初始凹坑',34);tx(450,650,'各组高线：凹坑；低线：平地',34)
save(8,'同一信道序列两种相反初态的真实恢复')
srun='100100000000001'
begin('两个1的间距才是物理长度')
draw_bits(srun,155,60,52);draw_levels(srun,0,390,260,60,52)
a0=60;a1=60+3*52;a2=60+14*52
for a,b,label in [(a0,a1,'3T'),(a1,a2,'11T')]:
 ln((a,450),(b,450),green,5);ln((a,435),(a,465),green,4);ln((b,435),(b,465),green,4);tx((a+b)/2,510,label,40,green)
tx(450,630,'T为1个信道比特时长，间距3T或11T',34);save(9,'示例标准最短与最长游程的实际比特位置')
begin('数据若直接变成翻转，会遇到难题')
for i,(s0,label) in enumerate([('11111111','连续1：每个T都变化'),('00000000','连续0：八个T无变化')]):
 y=135+i*225;tx(450,y,label,34);draw_bits(s0,y+55,160,72);draw_levels(s0,0,y+170,y+100,160,72)
tx(450,640,'八个零本身可行；持续过久则难以锁定节拍',34);save(10,'直接编码相邻1与无变化区段示例')
begin('多给几位，才能筛掉不合适的码')
m=max(counts.values())
for i,(k,v) in enumerate(counts.items()):
 x=95+i*110;box(x,465-310*v/m,70,310*v/m,blue if v<256 else green);tx(x+35,465-310*v/m-27,v,34);tx(x+35,510,k,34)
tx(450,99,'满足本示例游程规则的字串数',34);tx(450,610,'长度（位）；不等于标准完整码表',34);save(11,'独立枚举8–14位受限候选字串')
begin('实际标准的三个字节转换示例')
for i,(k,v) in enumerate(codes.items()):
 y=150+i*140;tx(140,y,f'0x{k:02X}',36);draw_bits(v,y,260,40);tx(450,y+55,f'原字节 {k:08b}',34)
tx(450,640,'右侧14位取自ECMA-130附录D',34);save(12,'ECMA130数据码表三个字节示例')
begin('为什么两个码字之间还要插三位')
tx(450,120,'0x01｜0x05，直接接起来',36)
# compressed annotations group, 14 leading trailing and gap clear; omit individual bits except string text.
tx(450,190,cw1+'｜'+cw5,34)
tx(450,250,f'中间连续0：{max(bad)} 个（不允许）',36,orange)
tx(450,340,'加入010这三个合并位',36)
tx(450,410,cw1+'｜010｜'+cw5,34)
tx(450,475,'跨界两段0分别为9和6',36,green)
tx(450,575,'四种候选：000、001、010、100',34)
tx(450,630,'实际还要兼顾低频分量；这里只验证游程',34);save(13,'实际两个EFM码字直拼与三位合并的检验')
begin('一个信道比特有多长？')
for i,n0 in enumerate([1,3,6,11]):
 y=155+i*115;tx(135,y,f'{n0}T',34);box(250,y-25,455*n0/11,50,blue);tx(810,y,f'{n0*um:.3f}µm',34)
tx(450,645,'以1.2米/秒、4.3218Mbit/s计算',34);save(14,'标准扫描速度下T/3T/6T/11T实际距离换算')
begin('588个信道位并不等于588位用户数据')
# 588: 24 sync +3 connector+14 control +3 connector + 32*(14+3)
for i,(name,num,c) in enumerate([('同步头',24,orange),('合并位',3+3,green),('编码后控制字节',14,blue),('32组码字和合并位',544,'#71969e')]):
 y=140+i*115;tx(205,y,name,34);box(390,y-25,350*num/544,50,c);tx(815,y,str(num),34)
tx(450,635,'24＋6＋14＋544＝588（每信道帧）',34);save(15,'标准信道帧长度构成，非用户数据率')
(r/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(r/'calculation.json').write_text(json.dumps({'code_words':codes,'toy_candidate_counts':counts,'direct_gap_zero_counts':bad,'merge_candidates_zero_counts':candidate,'merge_valid':good,'merged_example':cw1+'010'+cw5,'merged_example_levels_initial_0':nrzi(cw1+'010'+cw5,0),'merged_example_levels_initial_1':nrzi(cw1+'010'+cw5,1),'wavelength_vacuum_nm':lam,'assumed_index':n,'ideal_quarter_wave_nm':h,'length_um_at_1_2_m_s':{str(k):um*k for k in [1,3,6,11]},'channel_frame_bit_counts':[24,3,14,3,544]},indent=2))
print(counts,bad,candidate,good,um,h)
