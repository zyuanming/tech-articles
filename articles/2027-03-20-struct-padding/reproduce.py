from pathlib import Path
from itertools import permutations
import tempfile,subprocess,platform,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
from PIL import Image
base=Path(__file__).resolve().parent
dest=base/'assets';dest.mkdir(exist_ok=True)
names={'T':'tag','I':'id','F':'flags','C':'count'}
types={'T':'uint8_t','I':'uint64_t','F':'uint16_t','C':'uint32_t'}
perms=[''.join(p) for p in permutations(names)]
src=['#include <stdio.h>','#include <stdint.h>','#include <stddef.h>','#include <limits.h>','#include <assert.h>']
for p in perms:src.append('struct '+p+' { '+' '.join(types[k]+' '+names[k]+';' for k in p)+' };')
src += ['struct Inner { uint64_t id; uint8_t tag; };','struct Outer { uint8_t first; struct Inner inner; uint16_t last; };','struct Outer2 { struct Inner inner; uint16_t last; uint8_t first; };','struct __attribute__((packed)) Packed { uint8_t tag; uint64_t id; uint16_t flags; uint32_t count; };','static void write_be(uint8_t *p, uint64_t x, size_t n) { for(size_t i=0;i<n;i++) p[n-1-i]=(uint8_t)(x>>(8*i)); }','int main(void) {','printf("CHAR_BIT %d\\n", CHAR_BIT);']
for k,t in types.items():src.append(f'printf("TYPE {k} %zu %zu\\n", sizeof({t}), _Alignof({t}));')
src.append('printf("ARRAY_TYPE %zu %zu\\n",sizeof(uint8_t[3]),_Alignof(uint8_t[3]));')
for p in perms:src.append('printf("REC '+p+' %zu %zu %zu %zu %zu %zu\\n",sizeof(struct '+p+'),_Alignof(struct '+p+'),'+','.join('offsetof(struct '+p+','+names[k]+')' for k in names)+');')
src += ['struct TIFC a[8]; struct ICFT b[8];','printf("ARRAY %zu %zu %td %td\\n",sizeof a,sizeof b,(unsigned char*)&a[1]-(unsigned char*)&a[0],(unsigned char*)&b[1]-(unsigned char*)&b[0]);',
'printf("INNER %zu %zu %zu %zu\\n",sizeof(struct Inner),_Alignof(struct Inner),offsetof(struct Inner,id),offsetof(struct Inner,tag));',
'printf("OUTER %zu %zu %zu %zu %zu\\n",sizeof(struct Outer),_Alignof(struct Outer),offsetof(struct Outer,first),offsetof(struct Outer,inner),offsetof(struct Outer,last));',
'printf("OUTER2 %zu %zu %zu %zu %zu\\n",sizeof(struct Outer2),_Alignof(struct Outer2),offsetof(struct Outer2,first),offsetof(struct Outer2,inner),offsetof(struct Outer2,last));',
'printf("PACK %zu %zu %zu %zu %zu %zu\\n",sizeof(struct Packed),_Alignof(struct Packed),offsetof(struct Packed,tag),offsetof(struct Packed,id),offsetof(struct Packed,flags),offsetof(struct Packed,count));',
'struct TIFC aa={.tag=0x12,.id=UINT64_C(0x0102030405060708),.flags=0x9abc,.count=UINT32_C(0xdeadbeef)};',
'struct ICFT bb={.tag=aa.tag,.id=aa.id,.flags=aa.flags,.count=aa.count};',
'uint8_t s1[15],s2[15]; s1[0]=aa.tag; write_be(s1+1,aa.id,8);write_be(s1+9,aa.flags,2);write_be(s1+11,aa.count,4);',
's2[0]=bb.tag; write_be(s2+1,bb.id,8);write_be(s2+9,bb.flags,2);write_be(s2+11,bb.count,4);',
'for(size_t j=0;j<15;j++) { assert(s1[j]==s2[j]); } printf("WIRE");for(size_t j=0;j<15;j++) { printf(" %02x",(unsigned)s1[j]); } puts("");return 0;}']
# Pointer subtraction via arrays of original struct type is defined; compute byte stride using element distance * sizeof instead of unrelated subobject byte pointers.
src=[x.replace('(unsigned char*)&a[1]-(unsigned char*)&a[0],(unsigned char*)&b[1]-(unsigned char*)&b[0]','(&a[1]-&a[0])*(ptrdiff_t)sizeof(a[0]),(&b[1]-&b[0])*(ptrdiff_t)sizeof(b[0])') for x in src]
(base/'layout.c').write_text('\n'.join(src)+'\n')
with tempfile.TemporaryDirectory() as tmp:
 exe=Path(tmp)/'layout'
 subprocess.run(['gcc','-std=c17','-O2','-Wall','-Wextra',str(base/'layout.c'),'-o',str(exe)],check=True)
 raw=subprocess.check_output([str(exe)],text=True)
(base/'compiler-output.txt').write_text(raw)
recs={};sz={};al={};special={}
for line in raw.splitlines():
 tok=line.split()
 if tok[0]=='TYPE':sz[tok[1]],al[tok[1]]=map(int,tok[2:])
 elif tok[0]=='REC':
  v=list(map(int,tok[2:]));recs[tok[1]]={'size':v[0],'align':v[1],'offsets':dict(zip(names,v[2:]))}
 elif tok[0]=='WIRE':special['WIRE']=tok[1:]
 else:special[tok[0]]=list(map(int,tok[1:]))
def predict(p):
 end=0;offset={}
 for k in p:
  pos=(end+al[k]-1)//al[k]*al[k];offset[k]=pos;end=pos+sz[k]
 a=max(al.values());return {'size':(end+a-1)//a*a,'align':a,'offsets':offset}
assert all(predict(p)==recs[p] for p in perms)
assert special['CHAR_BIT']==[8]
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
titlefont=FontProperties(fname=font.get_file(),size=21)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'axes.unicode_minus':False,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
color=dict(T='#ce6a31',I='#367b9f',F='#259887',C='#a075b0',P='#e2e4e5')
meta=[]
def fig(title,x='',y='',height=4.8):
 f,a=plt.subplots(figsize=(7.2,height),layout='constrained');a.set_title(title,fontproperties=titlefont,pad=12);a.set_xlabel(x,fontproperties=font);a.set_ylabel(y,fontproperties=font);return f,a
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def save(f,num,role):
 p=dest/(f'{num:02}.png');f.savefig(p,dpi=100);plt.close(f)
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path='assets/'+p.name,width=w,height=h,role=role,type='原创编译实测数据示意或明确教学模型',minimum_font_px=23))
def layout(a,p,y=0,show=True):
 r=recs[p];a.add_patch(Rectangle((0,y),r['size'],.72,facecolor=color['P'],edgecolor='gray'))
 for k,off in r['offsets'].items():
  a.add_patch(Rectangle((off,y),sz[k],.72,facecolor=color[k],edgecolor='white'))
  if show:text(a,off+sz[k]/2,y+.36,k,ha='center',va='center',color='white')
def strip(a,x,y,w,c,label=None):
 a.add_patch(Rectangle((x,y),w,.72,facecolor=c,edgecolor='white'))
 if label:text(a,x+w/2,y+.36,label,ha='center',va='center',color='white' if c!=color['P'] else 'black')
def bounds(a,maxx,ymax):
 a.set_xlim(0,maxx);a.set_ylim(-.2,ymax);a.set_xticks(np.arange(0,maxx+1,8));a.set_yticks([])
f,a=fig('字段完全相同，实际大小不同','字节偏移',height=4)
layout(a,'TIFC',1);layout(a,'ICFT',0)
text(a,24,1.36,'24B',ha='left',va='center');text(a,16,.36,'16B',ha='left',va='center')
bounds(a,28,2.1);save(f,1,'实际C结构体两种字段顺序与字节布局')
f,a=fig('字段大小和对齐单位','字段字母','字节')
ks=list(names)+['数组'];sv=list(sz[k] for k in names)+[special['ARRAY_TYPE'][0]];av=list(al[k] for k in names)+[special['ARRAY_TYPE'][1]]
r=np.arange(len(ks));a.bar(r-.18,sv,.36,color='#367b9f',label='大小');a.bar(r+.18,av,.36,color='#ce6a31',label='对齐');a.set_xticks(r,ks,fontproperties=font);a.legend(prop=font);save(f,2,'实际sizeof与_Alignof，3字节数组反例')
f,a=fig('8字节对齐：只选8的倍数','相对起点的偏移',height=3.7)
for j in range(17):
 a.scatter(j,0,s=90,color=color['I'] if j%8==0 else '#b0b7bb')
for j in [0,8,16]:text(a,j,.25,str(j),ha='center')
a.set_xticks([0,4,8,12,16]);a.set_yticks([]);a.set_xlim(-.6,16.6);a.set_ylim(-.3,.75);save(f,3,'8对齐的候选位置')
f,a=fig('T占一格，I无法紧跟','字节偏移',height=3.7)
strip(a,0,0,1,color['T'],'T');strip(a,1,0,7,color['P'],'空7格');strip(a,8,0,8,color['I'],'I')
a.axvline(8,color='#367b9f',ls='--');bounds(a,16,1);save(f,4,'TIFC第一次实际内部填充')
f,a=fig('F后面为什么又空两格？','字节偏移',height=3.6)
strip(a,16,0,2,color['F'],'F');strip(a,18,0,2,color['P']);strip(a,20,0,4,color['C'],'C')
a.annotate('2格',xy=(19,.73),xytext=(18.5,1.2),fontproperties=font,arrowprops=dict(arrowstyle='->'))
a.set_xlim(15.5,24.5);a.set_xticks([16,18,20,22,24]);a.set_ylim(-.1,1.65);a.set_yticks([]);save(f,5,'F后C对齐的内部间隙')
f,a=fig('最后一个字段结束在15','字节偏移',height=3.6)
layout(a,'ICFT',0)
a.annotate('尾填充',xy=(15.5,.7),xytext=(11,1.24),fontproperties=font,arrowprops=dict(arrowstyle='->'))
bounds(a,16,1.65);save(f,6,'优化布局的尾填充保证整体8字节对齐')
f,a=fig('字段总长15字节，剩余是填充','字节数',height=4)
r=[recs['TIFC']['size'],recs['ICFT']['size']]
a.barh([0,1],[15,15],color='#367b9f',label='成员');a.barh([0,1],np.array(r)-15,left=15,color='#c2c5c7',label='填充')
a.set_yticks([0,1],['TIFC','ICFT']);a.legend(prop=font);a.set_xlim(0,26);save(f,7,'同一字段总长的填充开销')
f,a=fig('24种顺序都实际编译','排列','结构大小（字节）',height=5.3)
vals=np.array([recs[p]['size'] for p in perms]);a.scatter(np.arange(24),vals,c=np.where(vals==16,'#367b9f','#ce6a31'),s=65)
a.set_xticks([0,5,10,15,20,23]);a.set_yticks(sorted(set(vals)));a.set_ylim(13,27);save(f,8,'全部排列sizeof的离散结果')
f,a=fig('按8字节字段 I 的位置分类','I的位置（从左起）','排列个数')
m=np.array([[sum(p.index('I')==i and recs[p]['size']==s for p in perms) for s in [16,24]] for i in range(4)])
a.bar(np.arange(4)+1-.18,m[:,0],.36,color='#367b9f',label='16B');a.bar(np.arange(4)+1+.18,m[:,1],.36,color='#ce6a31',label='24B')
a.set_xticks([1,2,3,4]);a.legend(prop=font);a.set_yticks([0,2,4,6]);save(f,9,'大成员位置与实际大小关系')
opts=[p for p in perms if recs[p]['size']==16 and p!='ICFT'];alt=opts[0]
f,a=fig('最紧凑的顺序不只一种','字节偏移',height=4)
layout(a,'ICFT',1);layout(a,alt,0);text(a,16,1.36,'ICFT',ha='left',va='center');text(a,16,.36,alt,ha='left',va='center')
bounds(a,23,2);save(f,10,'另一种实际16字节布局，非降序唯一')
f,a=fig('数组中每个元素都有完整步长','字节偏移',height=4.2)
for j in range(3):
 for p,y in [('TIFC',1),('ICFT',0)]:
  n=recs[p]['size'];a.add_patch(Rectangle((n*j,y),n,.65,facecolor=color['I'] if j%2 else '#8bb1c5',edgecolor='white'));text(a,n*(j+.5),y+.32,str(j),ha='center',va='center',color='white')
a.set_xlim(0,72);a.set_xticks([0,16,32,48,72]);a.set_yticks([.32,1.32],['ICFT','TIFC']);a.set_ylim(-.25,2);save(f,11,'真实sizeof步长用于数组，含尾填充')
f,a=fig('假设64字节缓存行、零对齐起点','字节偏移',height=4.3)
for jj in range(3):a.axvspan(jj*64,(jj+1)*64,color='gray',alpha=.08 if jj%2 else .18);a.axvline(jj*64,color='gray',ls='--')
for p,y in [('TIFC',1),('ICFT',0)]:
 n=recs[p]['size']
 for j in range(8):a.add_patch(Rectangle((n*j,y),n,.65,facecolor=color['I'] if j%2 else '#8bb1c5',edgecolor='white'))
a.set_xlim(0,192);a.set_xticks([0,64,128,192]);a.set_yticks([.32,1.32],['ICFT','TIFC']);a.set_ylim(-.25,2);save(f,12,'64B行模型下8元素跨3行与2行')
f,a=fig('只读 id，也可能跨不同缓存行','数组元素编号','缓存行编号')
lines={}
for p,c in [('TIFC','#ce6a31'),('ICFT','#367b9f')]:
 offs=[j*recs[p]['size']+recs[p]['offsets']['I'] for j in range(8)]
 lines[p]=sorted(set(o//64 for o in offs));a.step(range(8),[o//64 for o in offs],where='mid',lw=3,color=c,label=p);a.scatter(range(8),[o//64 for o in offs],color=c,s=45)
a.set_yticks([0,1,2]);a.legend(prop=font);save(f,13,'仅访问每个id起点所在行的理论行数')
f,a=fig('结构体嵌套也要完整保留填充','字节偏移',height=4.5)
inner=special['INNER'];out=special['OUTER'];out2=special['OUTER2']
for values,y in [(out,1),(out2,0)]:
 size,align,first,ins,last=values
 strip(a,0,y,size,color['P']);strip(a,first,y,1,color['T']);strip(a,ins,y,8,color['I'],'I');strip(a,ins+8,y,1,color['T']);strip(a,last,y,2,color['F'],'F');a.add_patch(Rectangle((ins,y),inner[0],.72,fill=False,edgecolor='#32434c',lw=2,ls='--'))
 text(a,size+.1,y+.36,str(size)+'B',va='center')
a.set_xlim(0,37);a.set_xticks([0,8,16,24,32]);a.set_yticks([.36,1.36],['Outer2','Outer']);a.set_ylim(-.25,2);save(f,14,'实际内层布局和外层重排，内层尾填充仍在')
f,a=fig('packed是编译器扩展，不是默认布局','字节偏移',height=3.8)
pk=special['PACK'];a.add_patch(Rectangle((0,0),pk[0],.72,facecolor=color['P']))
for k,o in zip(names,pk[2:]):strip(a,o,0,sz[k],color[k],k)
a.annotate('I从1开始',xy=(1,.72),xytext=(2.9,1.25),fontproperties=font,arrowprops=dict(arrowstyle='->'))
a.set_xlim(0,16);a.set_xticks([0,1,8,12,15]);a.set_yticks([]);a.set_ylim(-.2,1.8);save(f,15,'GCC packed实际15字节但id起点不满足默认8对齐')
f,a=fig('文件格式可以规定固定字节顺序','',height=4.2)
wire=special['WIRE']
for j,b in enumerate(wire):
 row=j//5;col=j%5;field='T' if j==0 else ('I' if j<9 else 'F' if j<11 else 'C')
 a.add_patch(Rectangle((col,2-row),.95,.85,facecolor=color[field],edgecolor='white'));text(a,col+.475,2-row+.43,b.upper(),ha='center',va='center',color='white')
a.set_xlim(0,5);a.set_ylim(-.12,3);a.axis('off');save(f,16,'实际C程序逐字段大端序列化得到15字节，两顺序相同')
results={'compiler':subprocess.check_output(['gcc','--version'],text=True).splitlines()[0],'target':subprocess.check_output(['gcc','-dumpmachine'],text=True).strip(),'platform':platform.system()+' '+platform.machine(),'sizes':sz,'alignments':al,'records':recs,'special':special,'counts':{str(s):int(sum(vals==s)) for s in sorted(set(vals))},'group_counts':m.tolist(),'cache_line_model_id_lines':lines,'other_optimal':alt}
(base/'results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
