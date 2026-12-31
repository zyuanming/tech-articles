import math,sys,json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
title=font.copy();title.set_size(22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':18,'axes.unicode_minus':False})
B='#176a9b';O='#dd7737';P='#8055a2';D='#243749'
# CSS Color 4 sRGB linear D65 matrix, independently transcribed numerical coefficients
M=np.array([[506752/1228815,87881/245763,12673/70218],
[87098/409605,175762/245763,12673/175545],
[7918/409605,87881/737289,1001167/1053270]])
WHITE=np.array([.3127/.329,1,(1-.3127-.329)/.329])
delta=6/29
def lin(rgb):
 x=np.asarray(rgb,float)/255
 return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def xyz(rgb):return lin(rgb)@M.T
def lab(rgb):
 v=xyz(rgb)/WHITE;f=np.where(v>delta**3,np.cbrt(v),v/(3*delta**2)+4/29)
 x,y,z=np.moveaxis(f,-1,0)
 return np.stack([116*y-16,500*(x-y),200*(y-z)],axis=-1)
def de76(a,b):return float(np.linalg.norm(np.asarray(a)-np.asarray(b)))
def de00(a,b,details=False):
 L1,A1,B1=map(float,a);L2,A2,B2=map(float,b)
 C1=math.hypot(A1,B1);C2=math.hypot(A2,B2);C=(C1+C2)/2
 g=.5*(1-math.sqrt(C**7/(C**7+25**7)))
 a1=(1+g)*A1;a2=(1+g)*A2
 c1=math.hypot(a1,B1);c2=math.hypot(a2,B2)
 h1=math.degrees(math.atan2(B1,a1))%360 if c1 else 0
 h2=math.degrees(math.atan2(B2,a2))%360 if c2 else 0
 dl=L2-L1;dc=c2-c1
 dh=h2-h1
 if c1*c2==0:dh=0
 elif dh>180:dh-=360
 elif dh<-180:dh+=360
 dH=2*math.sqrt(c1*c2)*math.sin(math.radians(dh/2))
 l=(L1+L2)/2;c=(c1+c2)/2
 if c1*c2==0:h=h1+h2
 elif abs(h1-h2)<=180:h=(h1+h2)/2
 elif h1+h2<360:h=(h1+h2+360)/2
 else:h=(h1+h2-360)/2
 co=lambda x:math.cos(math.radians(x))
 t=1-.17*co(h-30)+.24*co(2*h)+.32*co(3*h+6)-.20*co(4*h-63)
 sl=1+.015*(l-50)**2/math.sqrt(20+(l-50)**2)
 sc=1+.045*c;sh=1+.015*c*t
 rc=2*math.sqrt(c**7/(c**7+25**7))
 rt=-rc*math.sin(math.radians(60*math.exp(-((h-275)/25)**2)))
 terms=[dl/sl,dc/sc,dH/sh]
 d=math.sqrt(sum(x*x for x in terms)+rt*terms[1]*terms[2])
 return dict(de=d,dl=dl,dc=dc,dH=dH,sl=sl,sc=sc,sh=sh,rt=rt,terms=terms,c_mean=c,h_mean=h) if details else d
def pair(a,b):
 A=lab(a);B=lab(b)
 return dict(a=list(a),b=list(b),lab_a=A.tolist(),lab_b=B.tolist(),rgb=de76(a,b),de76=de76(A,B),de00=de00(A,B),details=de00(A,B,True))
pairs=[pair((20,20,20),(40,40,40)),pair((200,200,200),(220,220,220)),pair((128,64,64),(148,64,64)),pair((64,128,64),(64,148,64)),pair((64,64,128),(64,64,148))]
# fixed same target with rank reversal, look for deterministic candidate set
target=(125,155,190)
candidates=[pair(target,c) for c in [(r,g,b) for r in range(95,156,10) for g in range(125,186,10) for b in range(160,221,10)] if c!=target]
rev=None
for p in sorted(candidates,key=lambda z:z['de76']):
 for q in sorted(candidates,key=lambda z:z['de00']):
  if p['de76']+1<q['de76'] and p['de00']>q['de00']+1 and p['de00']<8:
   rev=[p,q];break
 if rev:break
assert rev
# exactly equal RGB 20 red channel vs same green channel compare different bases
graybase=np.arange(0,236)
grayL=lab(np.repeat(graybase[:,None],3,axis=1))[:,0]
graydiff=[pair((int(c),)*3,(int(c+20),)*3)['de00'] for c in graybase]
rng=np.random.default_rng(237);random_pairs=[]
for _ in range(1000):
 a=tuple(int(x) for x in rng.integers(0,256,3));b=tuple(int(x) for x in rng.integers(0,256,3));p=pair(a,b)
 assert abs(p['de00']-de00(lab(b),lab(a)))<1e-10
 random_pairs.append([p['rgb'],p['de76'],p['de00']])
# independently sourced numeric conformance data: provide local path, not bundled third-party data
refpath=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/ciede2000-reference-34.txt')
ref=np.loadtxt(refpath);calc=np.array([de00(row[:3],row[3:6]) for row in ref])
err=np.abs(calc-ref[:,6]);assert np.max(err)<.000051
assert len(ref)==34
# compare white D65 vs wrong D50 direct (not adapted)
D50=np.array([.3457/.3585,1,(1-.3457-.3585)/.3585])
def lab_with_white(xyz_value,white):
 v=xyz_value/white;f=np.where(v>delta**3,np.cbrt(v),v/(3*delta**2)+4/29)
 return np.array([116*f[1]-16,500*(f[0]-f[1]),200*(f[1]-f[2])])
correctwhite=lab((255,255,255));wrongwhite=lab_with_white(xyz((255,255,255)),D50)
# metric components compare near-neutral vs saturated sample
sample1=pair((128,128,128),(138,128,128));sample2=pair((180,20,180),(190,20,180))
result=dict(matrix=M.tolist(),white=WHITE.tolist(),pairs=pairs,target=target,rank_reversal=rev,gray_sample=[[int(c),float(graydiff[c])] for c in [0,20,64,128,200,235]],sample1=sample1,sample2=sample2,reference_rows=len(ref),reference_max_error=float(max(err)),reference_calculated=calc.tolist(),reference_abs_errors=err.tolist(),random_pairs=len(random_pairs),seed=237,white_correct=correctwhite.tolist(),white_wrong=wrongwhite.tolist(),sample_conversion=dict(rgb=[128,64,64],linear=lin((128,64,64)).tolist(),xyz=xyz((128,64,64)).tolist(),lab=lab((128,64,64)).tolist()))
(ROOT/'results.json').write_text(json.dumps(result,indent=2))
meta=[]
def fig(t,s=(7.2,4.7)):
 f,a=plt.subplots(figsize=s,dpi=110,layout='constrained');a.set_title(t,fontproperties=title);return f,a
def save(f,n,role):
 p=ROOT/'assets'/f'{n:02}.png';f.savefig(p);plt.close(f)
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path=f'assets/{n:02}.png',type='原创sRGB色块或色彩数学实算图',role=role,width=w,height=h,minimum_font_px=23))
def swatches(a,rows,labels=None):
 for j,row in enumerate(rows):
  for k,c in enumerate(row):
   a.add_patch(Rectangle((k*1.5,j*1.28),1.4,.8,fc=np.array(c)/255,ec='#aaa'));a.text(k*1.5+.7,j*1.28-.24,','.join(map(str,c)),ha='center',va='top',fontsize=16)
  if labels:a.text(len(row)*1.5+.05,j*1.28+.4,labels[j],va='center',fontsize=17)
 a.set(xlim=(-.1,len(rows[0])*1.5+(2.7 if labels else .1)),ylim=(-.35,len(rows)*1.28-.1));a.invert_yaxis();a.axis('off')
# 1 equal input shifts gray
f,a=fig('两组RGB差一样，计算色差却不同')
swatches(a,[[pairs[0]['a'],pairs[0]['b']],[pairs[1]['a'],pairs[1]['b']]],[f"ΔE00={pairs[0]['de00']:.2f}",f"ΔE00={pairs[1]['de00']:.2f}"]);save(f,1,'首图等RGB差不同CIEDE2000的灰色对照')
f,a=fig('sRGB编码与相对线性通道值')
x=np.arange(256);a.plot(x,lin(np.repeat(x[:,None],3,axis=1))[:,0],color=B,lw=2.5);a.plot(x,x/255,ls='--',color=O,label='假设线性');a.scatter([128],[lin([128,128,128])[0]],color=B,s=65);a.annotate('128 → 0.216',(128,lin([128]*3)[0]),(145,.12),arrowprops=dict(arrowstyle='->'));a.set(xlabel='8位sRGB通道值',ylabel='相对线性值');a.legend(loc='upper left');save(f,2,'实际sRGB解码曲线')
f,a=fig('同样增加红通道20，变化并不相同')
swatches(a,[[p['a'],p['b']] for p in pairs[2:]],[f"ΔE00={p['de00']:.2f}" for p in pairs[2:]]);a.set_title('不同通道或底色：同为20级变化',fontproperties=title);save(f,3,'三种颜色原始编码同欧氏距离但色差不同')
f,a=fig('RGB距离相同的不同方向')
xx=np.arange(3)
a.bar(xx-.18,[p['de76'] for p in pairs[2:]],width=.36,label='ΔE76',color=B);a.bar(xx+.18,[p['de00'] for p in pairs[2:]],width=.36,label='ΔE00',color=O);a.set(xticks=xx,xticklabels=['红通道','绿通道','蓝通道'],ylabel='计算色差');a.legend();save(f,4,'真实解码后两种色差指标的通道比较')
f,a=fig('从线性RGB换成XYZ三个数')
v=xyz((128,64,64));a.bar(np.arange(3),v,color=[B,O,P]);a.set(xticks=[0,1,2],xticklabels=['X','Y','Z'],ylabel='相对白点Y=1',ylim=(0,max(v)*1.3))
for i,k in enumerate(v):a.text(i,k+.004,f'{k:.4f}',ha='center')
save(f,5,'固定RGB样本实际XYZ计算结果')
f,a=fig('D65白误用D50参考，Lab不再中性')
a.bar(np.arange(3)-.17,correctwhite,width=.34,color=B,label='正确D65');a.bar(np.arange(3)+.17,wrongwhite,width=.34,color=O,label='错误直接除D50');a.set(xticks=range(3),xticklabels=['L*','a*','b*'],ylabel='Lab坐标');a.legend(loc='upper right');save(f,6,'D65白误用D50作归一化的实际错误')
f,a=fig('L*不是直接取RGB平均')
gg=np.arange(256);ls=lab(np.repeat(gg[:,None],3,axis=1))[:,0];a.plot(gg,ls,color=B);a.plot(gg,gg/255*100,ls='--',color=O,label='线性缩放编码');a.set(xlabel='灰阶编码',ylabel='L*');a.legend();save(f,7,'实际灰阶编码到L*的非线性关系')
f,a=fig('a*、b*的两个色彩方向')
# axes schematic not displayable all Lab coordinates
a.axhline(0,color=D);a.axvline(0,color=D)
for x,y,t,c in [(1,0,'偏红','#b24047'),(-1,0,'偏绿','#408e66'),(0,1,'偏黄','#b69225'),(0,-1,'偏蓝','#486ab7')]:
 a.annotate(t,(x,y),xytext=(9,9),textcoords='offset points',ha='center',va='center',color=c)
a.text(.1,.12,'中性',ha='left');a.set(xlim=(-1.4,1.4),ylim=(-1.4,1.4),xticks=[],yticks=[],xlabel='a*',ylabel='b*');save(f,8,'Lab色彩轴的方向示意，非固定L切片实际色域')
f,a=fig('ΔE76：Lab里的普通三维距离')
p=pairs[2];diff=np.array(p['lab_b'])-p['lab_a'];a.bar(range(3),diff,color=[B,O,P]);a.axhline(0,color=D);a.set(xticks=range(3),xticklabels=['ΔL*','Δa*','Δb*'],ylabel='坐标差',ylim=(0,9.5))
for i,k in enumerate(diff):a.text(i,k+.3*np.sign(k),f'{k:.2f}',ha='center',va='bottom' if k>=0 else 'top')
save(f,9,'首个彩色样本的三坐标差，供手算欧氏距离')
f,a=fig('编码灰阶始终加20，ΔE00却在变化')
a.plot(graybase,graydiff,color=B);a.scatter([20,200],[graydiff[20],graydiff[200]],color=O,s=60);a.set(xlabel='原灰阶编码 c（终点 c+20）',ylabel='ΔE00');a.grid(alpha=.2);save(f,10,'全部236个等RGB差灰阶样本的实际色差')
f,a=fig('同样的色差公式，还要考虑所在区域')
swatches(a,[[sample1['a'],sample1['b']],[sample2['a'],sample2['b']]],[f"ΔE00={sample1['de00']:.2f}",f"ΔE00={sample2['de00']:.2f}"]);save(f,11,'中性与高彩度样本的真实相同编码微调')
f,a=fig('CIEDE2000：三个归一化差分项')
z=sample2['details'];a.bar(range(3),z['terms'],color=[B,O,P]);a.axhline(0,color=D);a.set(xticks=range(3),xticklabels=['ΔL / SL','ΔC / SC','ΔH / SH'],ylabel='有符号归一化差',ylim=(0,2));
for i,t in enumerate(z['terms']):a.text(i,t+.06,f'{t:.5f}',ha='center')
save(f,12,'实际高彩度样本CIEDE2000差分项')
f,a=fig('谁更接近目标？指标可能改变选择')
swatches(a,[[target,rev[0]['b']],[target,rev[1]['b']]],[f"候选A\nΔE76: {rev[0]['de76']:.2f}\nΔE00: {rev[0]['de00']:.2f}",f"候选B\nΔE76: {rev[1]['de76']:.2f}\nΔE00: {rev[1]['de00']:.2f}"]);save(f,13,'同目标两候选的真实ΔE76与ΔE00排序反转')
f,a=fig('两个候选的排序实际反转')
a.bar(np.arange(2)-.18,[p['de76'] for p in rev],width=.36,color=B,label='ΔE76');a.bar(np.arange(2)+.18,[p['de00'] for p in rev],width=.36,color=O,label='ΔE00');a.set(xticks=[0,1],xticklabels=['候选A','候选B'],ylabel='色差');a.legend();save(f,14,'同目标排序反例的实际指标量化')
f,a=fig('1000组色块：RGB距离与ΔE00并非一一对应')
zp=np.array(random_pairs);a.scatter(zp[:,0],zp[:,2],s=9,alpha=.45,c=B);a.set(xlabel='8位RGB欧氏距离',ylabel='ΔE00');save(f,15,'随机色块对真实指标分散关系')
f,a=fig('ΔE76和ΔE00也不总相等')
a.scatter(zp[:,1],zp[:,2],s=9,alpha=.45,c=P);mx=max(zp[:,1]);a.plot([0,mx],[0,mx],ls='--',color=O,label='数值相等');a.set(xlabel='ΔE76',ylabel='ΔE00');a.legend();save(f,16,'随机色块对实际两种Lab色差的关系')
f,a=fig('与论文提供的34组数值逐一对照')
a.bar(range(1,35),err*1e5,color=B);a.axhline(5,ls='--',color=O,label='参考四位小数舍入范围');a.set(xlabel='参考测试编号',ylabel='绝对差 × 100000',ylim=(0,5.7));a.legend(loc='upper left');save(f,17,'原作者测试数据34项实际数值误差')
f,a=fig('参考白点一致，才适合比较')
# same white point vs incorrect difference; use actual lab values (not swatches wrong)
a.bar([0,1],[de00(correctwhite,correctwhite),de00(correctwhite,wrongwhite)],color=[B,O]);a.set(xticks=[0,1],xticklabels=['D65与D65','D65与错误D50'],ylabel='错误比较所得数值',ylim=(0,16))
for i,k in enumerate([0,de00(correctwhite,wrongwhite)]):a.text(i,k+.3,f'{k:.2f}',ha='center')
save(f,18,'同一白色因错混白点产生的虚假色差')
(ROOT/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in result.items() if k not in ['reference_calculated','reference_abs_errors']},indent=2))
