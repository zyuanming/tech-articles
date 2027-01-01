"""Data-driven, educational default UAX #29 extended grapheme boundaries, Unicode 17.0.0."""
from pathlib import Path
import argparse,hashlib,json,os
from numbers import Integral
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
PARSER=argparse.ArgumentParser();PARSER.add_argument('--data-dir',type=Path,required=True,help='directory containing four official 17.0.0 UCD files')
DATA=PARSER.parse_args().data_dir
HASH={
 'DerivedCoreProperties.txt':'24c7fed1195c482faaefd5c1e7eb821c5ee1fb6de07ecdbaa64b56a99da22c08',
 'GraphemeBreakProperty.txt':'d6b51d1d2ae5c33b451b7ed994b48f1f4dc62b2272a5831e7fd418514a6bae89',
 'GraphemeBreakTest.txt':'e2d134d2c52919bace503ebb6a551c1855fe1a1faec18478c78fff254a1793ec',
 'emoji-data.txt':'2cb2bb9455cda83e8481541ecf5b6dfda66a3bb89efa3fa7c5297eccf607b72b'}
for filename,sha in HASH.items():
 if hashlib.sha256((DATA/filename).read_bytes()).hexdigest()!=sha:raise ValueError('wrong Unicode data: '+filename)
def fields(filename):
 for raw in (DATA/filename).read_text(encoding='utf-8').splitlines():
    row=raw.split('#',1)[0].strip()
    if row:yield [x.strip() for x in row.split(';')]
def points(s):
 a,*b=s.split('..');return range(int(a,16),int(b[0],16)+1 if b else int(a,16)+1)
gcb={};incb={};ep=set()
for rg,val in fields('GraphemeBreakProperty.txt'):
 for cp in points(rg):gcb[cp]=val
for row in fields('DerivedCoreProperties.txt'):
 if len(row)==3 and row[1]=='InCB':
    for cp in points(row[0]):incb[cp]=row[2]
for rg,val in fields('emoji-data.txt'):
 if val=='Extended_Pictographic':ep.update(points(rg))
def prop(cp):return gcb.get(cp,'Other')
def scalar(cp):return isinstance(cp,Integral) and not isinstance(cp,(bool,np.bool_)) and 0<=cp<=0x10ffff and not 0xd800<=cp<=0xdfff
def boundary_rule(cps,g,ic,i):
    # i is gap before cps[i]. First matching rule wins.
    if i==0:return True,'GB1'
    if i==len(cps):return True,'GB2'
    l,r=g[i-1],g[i]
    if l=='CR' and r=='LF':return False,'GB3'
    if l in ('Control','CR','LF'):return True,'GB4'
    if r in ('Control','CR','LF'):return True,'GB5'
    if l=='L' and r in ('L','V','LV','LVT'):return False,'GB6'
    if l in ('LV','V') and r in ('V','T'):return False,'GB7'
    if l in ('LVT','T') and r=='T':return False,'GB8'
    if r in ('Extend','ZWJ'):return False,'GB9'
    if r=='SpacingMark':return False,'GB9a'
    if l=='Prepend':return False,'GB9b'
    if ic[i]=='Consonant':
        j=i-1;link=False
        while j>=0 and ic[j] in ('Extend','Linker'):
            link|=ic[j]=='Linker';j-=1
        if link and j>=0 and ic[j]=='Consonant':return False,'GB9c'
    if cps[i] in ep and l=='ZWJ':
        j=i-2
        while j>=0 and g[j]=='Extend':j-=1
        if j>=0 and cps[j] in ep:return False,'GB11'
    if r=='Regional_Indicator' and l=='Regional_Indicator':
        j=i-1
        while j>=0 and g[j]=='Regional_Indicator':j-=1
        if (i-1-j)%2:return False,'GB12' if j<0 else 'GB13'
    return True,'GB999'
def segment(cps):
    cps=list(cps)
    if not all(scalar(cp) for cp in cps):raise ValueError('Unicode scalars required')
    if not cps:return [0],['empty']
    g=[prop(c) for c in cps];ic=[incb.get(c,'None') for c in cps]
    decisions=[boundary_rule(cps,g,ic,i) for i in range(len(cps)+1)]
    return [i for i,(yes,_) in enumerate(decisions) if yes],[r for _,r in decisions]
def codes(s):return [ord(c) for c in s]
def slices(cps):
    b,_=segment(cps);return [cps[i:j] for i,j in zip(b,b[1:])]
def counts(cps):
 s=''.join(chr(c) for c in cps)
 return [len(slices(cps)),len(cps),len(s.encode('utf-8')),len(s.encode('utf-16-le'))//2]
# Official conformance lines parsed, expected offsets read independently from literal markers
tests=0;gaps=0;inners=0;rule_hist={};test_cp=0
for line in (DATA/'GraphemeBreakTest.txt').read_text(encoding='utf-8').splitlines():
 bits=line.split('#',1)[0].split()
 if not bits:continue
 cps=[];want=[]
 for t in bits:
    if t=='÷':want.append(len(cps))
    elif t=='×':pass
    else:cps.append(int(t,16))
 got,rr=segment(cps);assert got==want,(tests,cps,got,want)
 for r in rr:rule_hist[r]=rule_hist.get(r,0)+1
 tests+=1;gaps+=len(cps)+1;inners+=max(0,len(cps)-1);test_cp+=len(cps)
examples={
 'ascii':('A B',[0,1,2,3]),
 'accent':('e\u0301',[0,2]),
 'precomposed':('\u00e9',[0,1]),
 'accent_context':('Ae\u0301B',[0,1,3,4]),
 'backspace_input':('Ae\u0301',[0,1,3]),
 'emoji_zwj':('\U0001f469\U0001f3fd\u200d\U0001f4bb',[0,4]),
 'emoji_plain':('\U0001f469\U0001f4bb',[0,1,2]),
 'emoji_no_pictographic':('A\u200dB',[0,2,3]),
 'ri2':('\U0001f1fa\U0001f1f8',[0,2]),
 'ri3':('\U0001f1e6\U0001f1e7\U0001f1e8',[0,2,3]),
 'ri4':('\U0001f1e6\U0001f1e7\U0001f1e8\U0001f1e9',[0,2,4]),
 'ri4_without_first':('\U0001f1e7\U0001f1e8\U0001f1e9',[0,2,3]),
 'ri_interrupted':('\U0001f1e6\u0301\U0001f1e7',[0,2,3]),
 'hangul':('\u1100\u1161\u11a8',[0,3]),
 'hangul_composed':('\uac01',[0,1]),
 'crlf':('A\r\nB',[0,1,3,4]),
 'control_extend':('\r\u0301',[0,1,2]),
 'leading_extend':('\u0301A',[0,1,2]),
 'spacingmark':('\u0915\u093e',[0,2]),
 'prepend':('\u0600\u0661',[0,2]),
 'indic':('\u0915\u094d\u0937',[0,3]),
 'ligature':('fi',[0,1,2]),
 'empty':('',[0]),
}
# Hand-computed four length units, independent of segment/count code.
expected_counts={
 'ascii':[3,3,3,3], 'accent':[1,2,3,2], 'precomposed':[1,1,2,1],
 'accent_context':[3,4,5,4], 'backspace_input':[2,3,4,3],
 'emoji_zwj':[1,4,15,7], 'emoji_plain':[2,2,8,4], 'emoji_no_pictographic':[2,3,5,3],
 'ri2':[1,2,8,4], 'ri3':[2,3,12,6], 'ri4':[2,4,16,8],
 'ri4_without_first':[2,3,12,6], 'ri_interrupted':[2,3,10,5],
 'hangul':[1,3,9,3], 'hangul_composed':[1,1,3,1], 'crlf':[3,4,4,4],
 'control_extend':[2,2,3,2], 'leading_extend':[2,2,3,2], 'spacingmark':[1,2,6,2],
 'prepend':[1,2,4,2], 'indic':[1,3,9,3], 'ligature':[2,2,2,2], 'empty':[0,0,0,0]}
assert set(expected_counts)==set(examples)
out={}
for name,(s,want) in examples.items():
 cps=codes(s);b,r=segment(cps);assert b==want,(name,b,want);assert counts(cps)==expected_counts[name],name;out[name]={'codepoints':[f'U+{c:04X}' for c in cps],'gcb':[prop(c) for c in cps],'incb':[incb.get(c,'None') for c in cps],'ep':[c in ep for c in cps],'boundaries':b,'rules':r,'counts_egc_scalars_utf8_utf16':counts(cps)}
# editing case and coordinate translation at a mixed string's grapheme boundaries
mix=codes('Ae\u0301\U0001f469\U0001f3fd\u200d\U0001f4bbZ')
bounds,rules=segment(mix);assert bounds==[0,1,3,7,8]
offsets=[]
for k in bounds:
 s=''.join(map(chr,mix[:k]));offsets.append([k,len(s.encode('utf-8')),len(s.encode('utf-16-le'))//2])
assert offsets==[[0,0,0],[1,1,1],[3,4,3],[7,19,10],[8,20,11]]
backspace=codes('Ae\u0301');b,_=segment(backspace);assert backspace[:-1]==codes('Ae') and backspace[:b[-2]]==codes('A')
# Distinct editing assertions with explicitly supplied expected prefixes.
for s,want in [
 (examples['emoji_zwj'][0],''),
 (examples['ri3'][0],examples['ri3'][0][0:2]),
 (examples['hangul'][0],''),
 ('A\r\n','A'),
 (examples['indic'][0],''),
 ('',''),
]:
 cps=codes(s);b,_=segment(cps)
 got=cps[:b[-2]] if len(b)>1 else cps
 assert got==codes(want),(s,want)
assert segment([np.int64(65),np.int32(0x301)])[0]==[0,2]
# malformed code points and invalid scalar types rejected
for bad in [[-1],[0xd800],[0xdfff],[0x110000],[65.5],[True],[np.bool_(True)],[float('nan')],['65']]:
 try:segment(bad)
 except ValueError:pass
 else:raise AssertionError('invalid scalar')
res={'version':'17.0.0','uax_revision':47,'data_sha256':HASH,'official':{'rows':tests,'codepoints':test_cp,'all_gaps_including_ends':gaps,'internal_gaps':inners,'rule_hits':rule_hist},'examples':out,'mixed_offsets_scalar_utf8_utf16':offsets,'manual_count_assertions':len(expected_counts)*4,'backspace_checks':7,'numpy_integer_check':True,'invalid_rejections':9}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
FONT=os.getenv('GRAPHEME_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':18,'axes.titlesize':18,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':15,'axes.unicode_minus':False,'figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
META=[];blue='#3478a8';orange='#ca603d';green='#42836f';gray='#78889b'
def fig(r=1,c=1,h=4.7):return plt.subplots(r,c,figsize=(6.4,h),squeeze=False)
def save(f,i,role):
 f.tight_layout(pad=.7);p=OUT/f'{i:02}.png';f.savefig(p,dpi=150,facecolor=f.get_facecolor());plt.close(f)
 with Image.open(p) as im:META.append({'path':f'assets/{i:02}.png','role':role,'type':'原创Unicode码点、属性、边界与实际验证图','width':im.width,'height':im.height,'minimum_font_px':33})
def canvas(a,w=10,h=5):a.set(xlim=(0,w),ylim=(0,h));a.axis('off')
def box(a,x,y,w,h,t,c=blue,fs=16):
 a.add_patch(Rectangle((x,y),w,h,facecolor='#e4edf3' if c==blue else '#f6e6dc' if c==orange else '#e0efe7',edgecolor=c,lw=2));a.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=fs)
def sequence(a,key,labels,title,show_rules=True,show_offsets=False):
 cps=out[key];n=len(labels);b=cps['boundaries'];w=9.2/n;left=.4
 canvas(a,10,3.4);a.text(5,3.12,title,ha='center',fontsize=17)
 for j,l in enumerate(labels):
    x=left+j*w;box(a,x+.03,1.42,w-.06,.94,l,blue,15 if n>=4 else 17)
 for k in b:
    x=left+k*w;a.plot([x,x],[1.24,2.5],c=orange,lw=2)
 for k,l in zip(b,b[1:]):
    a.plot([left+k*w+.1,left+l*w-.1],[1.1,1.1],c=green,lw=3)
 if show_offsets:
    for j in range(n+1):a.text(left+j*w,2.65,str(j),ha='center',fontsize=15)
 if show_rules and n>1:
    for j in range(1,n):
        a.text(left+j*w,.64,cps['rules'][j],ha='center',fontsize=14,color=orange if j in b else green)
 a.text(5,.18,f'{len(b)-1}个字素簇 · 橙线为边界',ha='center',fontsize=15)
f,ax=fig(2,1,6.3)
sequence(ax[0,0],'backspace_input',['A','e','U+0301\n重音'],'同一退格输入：A + e + 重音')
# separate illustrative backspace states, use ASCII labels not actual rendering dependence
a=ax[1,0];canvas(a,10,3.5);box(a,.55,2.0,4.1,.7,'A + e + 重音',blue,17);box(a,5.35,2.0,4.1,.7,'A + e',orange,17);a.text(7.4,1.66,'只删码点，重音消失',ha='center',fontsize=15);box(a,5.35,.5,4.1,.7,'A',green,17);a.text(7.4,.17,'按字素簇退格',ha='center',fontsize=15)
a.annotate('',xy=(5.35,2.35),xytext=(4.7,2.35),arrowprops={'arrowstyle':'->','color':orange});a.annotate('',xy=(5.35,.85),xytext=(4.7,2.18),arrowprops={'arrowstyle':'->','color':green});save(f,1,'组合重音字素和两种退格实际逻辑')
f,ax=fig();a=ax[0,0];names=['字素簇','码点','UTF-8\n字节','UTF-16\n单元'];v=out['emoji_zwj']['counts_egc_scalars_utf8_utf16'];a.bar(names,v,color=[blue,orange,green,gray]);a.set(title='同一个女性技术员+肤色组合的四种计数',ylabel='数量',ylim=(0,17))
for i,n in enumerate(v):a.text(i,n+.4,str(n),ha='center')
a.grid(axis='y',alpha=.2);save(f,2,'一个复杂组合的四种长度单位实际计数')
f,ax=fig(2,1,6.1)
sequence(ax[0,0],'precomposed',['U+00E9\né'],'预组字符')
sequence(ax[1,0],'accent',['U+0065\ne','U+0301\n重音'],'分解形式：e + 重音')
save(f,3,'两种规范等价表示及真实不同码点数')
f,ax=fig(h=4.5);sequence(ax[0,0],'accent_context',['U+0041','U+0065','U+0301','U+0042'],'候选偏移0至4：检查每条缝隙',show_offsets=True);save(f,4,'边界位置示例及GB999/GB9优先结果')
f,ax=fig(2,1,6.4)
sequence(ax[0,0],'crlf',['A','CR','LF','B'],'CR与LF组成一个簇')
sequence(ax[1,0],'control_extend',['CR','U+0301\nExtend'],'控制边界优先于Extend')
save(f,5,'CRLF特例和控制符规则顺序')
f,ax=fig(2,1,6.4)
sequence(ax[0,0],'hangul',['U+1100\nL','U+1161\nV','U+11A8\nT'],'分解韩文音节')
sequence(ax[1,0],'hangul_composed',['U+AC01\nLVT'],'预组同一韩文音节')
save(f,6,'Hangul L/V/T组合与预组音节')
f,ax=fig(2,1,6.4)
sequence(ax[0,0],'spacingmark',['U+0915\n辅音','U+093E\nSpacingMark'],'GB9a搭配附标')
sequence(ax[1,0],'prepend',['U+0600\nPrepend','U+0661\n数字'],'GB9b连接后面的码点')
save(f,7,'SpacingMark和Prepend的扩展字素规则')
f,ax=fig(h=4.5);sequence(ax[0,0],'indic',['U+0915\n辅音','U+094D\nLinker','U+0937\n辅音'],'InCB连接规则');save(f,8,'GB9c需要更长范围的Indic上下文')
f,ax=fig(h=4.6);sequence(ax[0,0],'emoji_zwj',['U+1F469\n人物','U+1F3FD\n肤色','U+200D\nZWJ','U+1F4BB\n电脑'],'四码点组成一个扩展字素簇');save(f,9,'emoji修饰符、ZWJ和EP的实际连接')
f,ax=fig(2,1,6.5)
sequence(ax[0,0],'emoji_plain',['U+1F469\n人物','U+1F4BB\n电脑'],'没有ZWJ：两簇')
sequence(ax[1,0],'emoji_no_pictographic',['A','ZWJ','B'],'有ZWJ但不满足GB11：仍两簇')
save(f,10,'ZWJ并不能无条件连接任意两字符')
f,ax=fig(h=4.6);sequence(ax[0,0],'ri2',['U+1F1FA\nRI U','U+1F1F8\nRI S'],'两个区域指示符组成一簇');save(f,11,'旗帜区域指示符配对依据')
f,ax=fig(2,1,6.4)
sequence(ax[0,0],'ri3',['RI A','RI B','RI C'],'连续3个RI：2+1')
sequence(ax[1,0],'ri4',['RI A','RI B','RI C','RI D'],'连续4个RI：2+2')
save(f,12,'RI奇偶配对决定边界')
f,ax=fig(2,1,6.4)
sequence(ax[0,0],'ri4',['RI A','RI B','RI C','RI D'],'修改前')
sequence(ax[1,0],'ri4_without_first',['RI B','RI C','RI D'],'删去第一个码点后要重新配对')
save(f,13,'前方编辑改变后续区域指示符分组')
f,ax=fig(2,1,6.4)
sequence(ax[0,0],'ri_interrupted',['RI A','Extend','RI B'],'Extend打断连续RI计数')
sequence(ax[1,0],'leading_extend',['Extend','A'],'开头附标不自动吸收后续字母')
save(f,14,'RI连续性和独立附标的边界反例')
f,ax=fig();a=ax[0,0];canvas(a,10,5)
for i,(t,c) in enumerate([('起止、CRLF及控制符',orange),('Hangul与附标',blue),('Indic连接、emoji、RI上下文',green),('无其他规则：断开',orange)]):
 y=4.05-i*1.15;box(a,1,y,8,.7,t,c,17)
 if i<3:a.annotate('',xy=(5,y-.34),xytext=(5,y),arrowprops={'arrowstyle':'->','color':gray})
save(f,15,'首条决定边界的规则优先级')
f,ax=fig();a=ax[0,0];canvas(a,10,5)
for i,(label,idx) in enumerate([('字素边界序号',None),('码点偏移',0),('UTF-8字节偏移',1),('UTF-16单元偏移',2)]):
 y=4.1-i*1.0;a.text(3.2,y+.32,label,ha='right',fontsize=15)
 for j,o in enumerate(offsets):
    box(a,3.7+j*1.15,y,1.03,.65,str(j if idx is None else o[idx]),blue,16)
a.text(6.55,.33,'A | e+重音 | 人物组合 | Z',ha='center',fontsize=16);save(f,16,'混合文本同一边界在四种坐标系下的不同偏移')
f,ax=fig(h=5.4);a=ax[0,0];canvas(a,10,5.8)
for x,w,t,c in [(.4,1.45,'A',blue),(1.85,2.25,'e+重音',blue),(4.1,3.9,'人物组合',orange),(8,1.6,'Z',blue)]:box(a,x,4.5,w,.8,t,c,17)
for i,(label,offs) in enumerate([('标量',[3,7]),('UTF-8',[4,19]),('UTF-16',[3,10])]):
 y=3.55-i*.9;a.text(3,y+.28,label,ha='right',fontsize=17);box(a,3.45,y,3.9,.56,f'[{offs[0]}, {offs[1]})',orange,18)
a.annotate('',xy=(5,.85),xytext=(5,1.75),arrowprops={'arrowstyle':'->','color':gray})
box(a,2,.1,6,.7,'保留：A | e+重音 | Z',green,17)
save(f,17,'实际混合文本删除同簇时必须分别使用三个编码区间')
f,ax=fig(h=4.4);a=ax[0,0];canvas(a,10,4.5)
box(a,.7,2.8,3.6,.9,'f | i（2簇）',blue,17);box(a,5.7,2.8,3.6,.9,'fi连字（可1形）',green,16)
a.annotate('',xy=(5.7,3.25),xytext=(4.3,3.25),arrowprops={'arrowstyle':'->','color':gray})
a.text(5,1.25,'字素分割 ≠ 字体塑形',ha='center',fontsize=19);a.text(5,.65,'右侧只是排版关系示意，未实际调用字体引擎',ha='center',fontsize=15);save(f,18,'两个字素簇可能经字体塑形形成一个连字')
f,ax=fig(h=5.3);a=ax[0,0];labels=['ASCII','组合重音','人物组合','RI旗帜','Hangul'];keys=['ascii','accent','emoji_zwj','ri2','hangul'];x=np.arange(len(keys))
for j,(n,c) in enumerate(zip(['字素簇','码点','UTF-8','UTF-16'],[blue,orange,green,gray])):
 a.bar(x+(j-1.5)*.2,[out[k]['counts_egc_scalars_utf8_utf16'][j] for k in keys],.2,label=n,color=c)
a.set(xticks=x,xticklabels=labels,ylabel='数量',title='同一批文本的四种长度');a.legend(loc='upper center',bbox_to_anchor=(.5,-.2),ncol=2);a.grid(axis='y',alpha=.2);save(f,19,'多种文本跨计数单位的实际长度对照')
f,ax=fig(h=6.4);a=ax[0,0]
names=['GB3','GB4','GB5','GB6','GB7','GB8','GB9','GB9a','GB9b','GB9c','GB11','GB12','GB13','GB999']
freq=[rule_hist[n] for n in names];x=np.arange(len(names));a.barh(x,freq,color=blue);a.set(yticks=x,yticklabels=names,xlabel='内部候选位置首条规则命中次数',title='官方766行测试：1224个内部候选位置',xlim=(0,650));a.invert_yaxis();a.grid(axis='x',alpha=.2)
for j,n in enumerate(freq):a.text(n+6,j,str(n),va='center',fontsize=14)
save(f,20,'官方数据内部候选位置的实际第一命中规则分布')
(HERE/'figure-metadata.json').write_text(json.dumps(META,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
