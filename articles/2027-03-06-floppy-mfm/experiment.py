"""MFM bit-cell timing model, no drive or analog hardware measurement."""
from pathlib import Path
from itertools import product
from collections import Counter
from fractions import Fraction as F
import hashlib,json, numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image
P=Path(__file__).resolve().parent;O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';assert Path(font).exists()
font_manager.fontManager.addfont(font);plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
BLUE='#176b91';ORANGE='#b56027';GREEN='#24795b';RED='#a23b45';GRAY='#697480';PURPLE='#80579a'
data=[int(c) for c in '11001011'];prev=0
def encode(bits,previous,mode):
 out=[]
 for v in bits:
  c=1 if mode=='FM' else int(not(previous or v)) if mode=='MFM' else 0
  out.extend([c,v]);previous=v
 return out
def positions(raw):return [i for i,v in enumerate(raw) if v]
def gaps(pos):return [b-a for a,b in zip(pos,pos[1:])]
def independent_decode(pos,n,previous):
 # Reconstruct by event membership; independently validate the physical rule for each clock slot.
 events=set(pos)
 if len(events)!=len(pos) or any(p<0 or p>=2*n for p in events):raise ValueError('bad event')
 data=[int((2*i+1) in events) for i in range(n)]
 for i,v in enumerate(data):
  p=data[i-1] if i else previous
  # A transition in a clock slot is legal AND required exactly between zeros.
  if (2*i in events)!=(p==0 and v==0):raise ValueError('bad clock')
 return data
fm=encode(data,prev,'FM');mfm=encode(data,prev,'MFM');naive=encode(data,prev,'naive')
assert independent_decode(positions(mfm),len(data),prev)==data
count=Counter();fmcount=Counter();checked=0;errors=0
for prefix in (0,1):
 for bits in product((0,1),repeat=12):
  e=encode(bits,prefix,'MFM');ps=positions(e);count.update(gaps(ps))
  fmcount.update(gaps(positions(encode(bits,prefix,'FM'))))
  errors+=independent_decode(ps,len(bits),prefix)!=list(bits);checked+=1
assert set(count)=={2,3,4} and set(fmcount)=={1,2} and errors==0
a1=[int(x) for x in '10100001'];ordinary=encode(a1,0,'MFM');special=ordinary.copy()
assert special[10]==1;special[10]=0
assert int(''.join(map(str,ordinary)),2)==0x44A9 and int(''.join(map(str,special)),2)==0x4489
sync_rejected=False
try: independent_decode(positions(special),8,0)
except ValueError:sync_rejected=True
assert sync_rejected
# Constant 3% half-slot period offset, exact rational timing. Known training zero run, no jitter.
zeros=[0]*20;zp=positions(encode(zeros,0,'MFM'));true_h=F(103,100);event_times=[k*true_h for k in zp]
nominal=[round(t) for t in event_times]
estimated=(event_times[5]-event_times[0])/(zp[5]-zp[0])
corrected=[round((t-event_times[0])/estimated)+zp[0] for t in event_times]
assert corrected==zp
# Additional preamble-followed data test; using first 6 known zero-region events, exact phase origin.
payload=[0]*6+data
pp=positions(encode(payload,0,'MFM'));pt=[p*true_h for p in pp]
est=(pt[5]-pt[0])/10
rec=[round((t-pt[0])/est) for t in pt]
assert independent_decode(rec,len(payload),0)==payload
R={'data':data,'previous':prev,'fm':fm,'mfm':mfm,'naive':naive,'positions':{'fm':positions(fm),'mfm':positions(mfm),'naive':positions(naive)},'gaps':{'fm':gaps(positions(fm)),'mfm':gaps(positions(mfm))},'exhaustive':{'n':12,'previous_states':2,'checked':checked,'decode_errors':errors,'mfm_gap_histogram':dict(count),'fm_gap_histogram':dict(fmcount)},'clock_model':{'actual_half_slot':float(true_h),'estimated_half_slot':float(estimated),'zero_events':zp,'nominal_grid':nominal,'corrected_grid':corrected,'nominal_mismatch':sum(a!=b for a,b in zip(zp,nominal)),'corrected_mismatch':sum(a!=b for a,b in zip(zp,corrected)),'payload':payload,'payload_recovered':independent_decode(rec,len(payload),0)},'a1':{'data':a1,'ordinary':ordinary,'special':special,'missing_slot':10,'normal_hex':'44A9','special_hex':'4489','ordinary_decoder_rejects_special':sync_rejected},'numpy':np.__version__,'matplotlib':matplotlib.__version__}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(json.dumps(R,ensure_ascii=False))
meta=[]
def fig(title,x='',y='',size=(6,3.8)):
 f,a=plt.subplots(figsize=size);a.set(title=title,xlabel=x,ylabel=y);a.grid(alpha=.14);return f,a
def end(f,i,role):
 f.tight_layout(pad=.8);p=O/f'{i:02}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
 with Image.open(p) as im:im.load();meta.append({'path':'assets/'+p.name,'width':im.width,'height':im.height,'role':role,'type':'原创数值模型图','minimum_font_px':33})
def photo(i,src,role,sha):
 p=P/'originals/photos'/src;assert hashlib.sha1(p.read_bytes()).hexdigest()==sha
 with Image.open(p) as im:im.load();meta.append({'path':'originals/photos/'+src,'width':im.width,'height':im.height,'role':role,'type':'真实原站JPEG字节未改','minimum_font_px':0})
def events(a,ps,y=0,c=BLUE,height=.7):
 a.hlines(y,0,a.get_xlim()[1],color=GRAY,lw=1);a.vlines(ps,y,y+height,color=c,lw=3);a.scatter(ps,[y+height]*len(ps),s=28,c=c,zorder=4)
def setup(a,n):
 a.set(xlim=(-.5,2*n-.5),ylim=(-.25,1.4),yticks=[],xticks=np.arange(0,2*n,2));a.grid(False)
 for i in range(n+1):a.axvline(2*i,c='#cbd3d8',lw=1)
def bits_top(a,b,y=1.12):
 for i,v in enumerate(b):a.text(2*i+.5,y,str(v),ha='center',color=BLUE,fontsize=18)
# 01 all zero contrasted with no events vs clock-inserted
f,axs=plt.subplots(2,1,figsize=(6,4.5),sharex=True)
for a,mode,title,col in [(axs[0],'naive','只在数据 1 时翻转',GRAY),(axs[1],'MFM','MFM：连续 0 仍有翻转',GREEN)]:
 setup(a,8);events(a,positions(encode([0]*8,0,mode)),c=col);bits_top(a,[0]*8);a.set_title(title)
axs[-1].set_xlabel('半格序号');end(f,1,'连续八个零的无转变与MFM有转变对比')
photo(2,'01-floppy.jpg','3.5英寸软盘正面实物扫描','9fc3e2a6d4bddb7ae733b7854e368cdf33a5d63e')
photo(3,'02-magnetic-disk.jpg','软盘内部柔性磁性盘片实拍','63388671c286b1d81c63c91f96a2aed33dd6a4ce')
photo(4,'03-head.jpg','TEAC软驱读写磁头实拍','9afef730fb8fab504a17ef57e5628391daab541f')
# 05 simple polarity/transition / signed pulse ideal derivative of tanh steps
f,axs=plt.subplots(2,1,figsize=(6,4.7),sharex=True)
tt=np.linspace(0,10,1000);steps=[2,5,8];M=1+sum((-2 if j%2==0 else 2)*(.5+.5*np.tanh((tt-s)/.18)) for j,s in enumerate(steps));pulse=np.gradient(M,tt);pulse=pulse/np.max(np.abs(pulse))
axs[0].plot(tt,M,c=BLUE,lw=2.5);axs[0].set(title='磁化方向模型',yticks=[-1,1],ylabel='方向')
axs[1].plot(tt,pulse,c=ORANGE,lw=2.5);axs[1].set(title='简化读回脉冲（非实测）',ylabel='相对值',xlabel='经过磁头的相对时间')
for a in axs:
 for s in steps:a.axvline(s,c=GRAY,ls='--',lw=1)
end(f,5,'理想磁化翻转与简化感应脉冲模型，极性无关数据值')
# 06 lack of transitions ambiguity: identical gaps if no timing
f,a=fig('无翻转区间里，没有新的时间标记','半格时间','',size=(6,3.4));a.set(xlim=(0,25),ylim=(-.5,1.1),yticks=[]);events(a,positions(encode([1]+[0]*10+[1],0,'naive')),0,BLUE,.7)
a.annotate('',(23,.88),(1,.88),arrowprops={'arrowstyle':'<->','color':RED,'lw':2});a.text(12,.48,'22 个半格（已知网格时）',ha='center',c=RED,fontsize=17);end(f,6,'不插时钟的数据长零串导致22半格无新转变')
# 07 clock slots
f,a=fig('每个数据格分成 C 与 D 两个位置','半格序号','',size=(6,3.3));setup(a,4)
for i,b in enumerate(data[:4]):
 a.text(2*i, .2,'C',ha='center',c=GREEN);a.text(2*i+1,.2,'D',ha='center',c=BLUE);a.text(2*i+.5,.95,str(b),ha='center',c=BLUE,fontsize=22)
 a.axvline(2*i+1,c='#d8dfe2',ls=':',lw=1)
a.set_xticks(range(8));end(f,7,'C边界和D中心位置的网格定义')
# 08 FM encoding pattern and actual 13 pulses
f,a=fig('FM：每个 C 位置都翻转','半格序号','',size=(6,3.7));setup(a,8);events(a,positions(fm),c=ORANGE);bits_top(a,data);a.set_title('FM：13 次翻转');end(f,8,'同数据FM的时钟与数据转变13次')
# 09 4 rule table in compact grid
f,a=plt.subplots(figsize=(6,3.7));a.axis('off');a.set_title('MFM：只有 00 的边界写 C',pad=14)
table=a.table(cellText=[[p,v,int(not(p or v)),v] for p,v in [(0,0),(0,1),(1,0),(1,1)]],colLabels=['前一位','当前位','C','D'],loc='center',cellLoc='center',colWidths=[.23,.23,.21,.21])
table.auto_set_font_size(False);table.set_fontsize(19);table.scale(1,2.3)
for (row,col),cell in table.get_celld().items():
 cell.set_edgecolor('white');cell.set_facecolor('#e7eff2' if row==0 else '#edf6ef' if row==1 else '#f3f5f6')
end(f,9,'MFM前位与当前位的完整真值表')
# 10 MFM same data exactly 6 pulses and color split C vs D
f,a=fig('MFM：相同数据，只写 6 次翻转','半格序号','',size=(6,3.7));setup(a,8);events(a,[k for k in positions(mfm) if k%2],c=BLUE);a.vlines([k for k in positions(mfm) if not k%2],0,.7,color=GREEN,lw=4);a.scatter([6],[.7],c=GREEN,s=40);bits_top(a,data);a.text(6,.86,'C',c=GREEN,ha='center');end(f,10,'同位格MFM，5个D及1个C转变')
# 11 actual gap intervals
f,a=fig('相邻翻转间隔只有 2、3、4 半格','半格序号','',size=(6,3.7));setup(a,8);ps=positions(mfm);events(a,ps,c=BLUE,height=.55)
for u,v in zip(ps,ps[1:]):
 a.annotate('',xy=(v,.85),xytext=(u,.85),arrowprops={'arrowstyle':'<->','lw':1.7,'color':GREEN});a.text((u+v)/2,.96,str(v-u),ha='center',color=GREEN)
end(f,11,'主例全部间隔2/3/3/4/2')
# 12 equal physical minimum gap example, timeline different lengths
f,a=fig('保持最短翻转间隔，数据格缩一半','示例时间 (μs)','',size=(6,4))
a.set(xlim=(-.5,32.5),ylim=(-.3,2.2),yticks=[.1,1.3],yticklabels=['MFM','FM'],xticks=[0,8,16,24,32]);events(a,[2*k for k in positions(fm)],1.3,ORANGE,.65);events(a,positions(mfm),.1,GREEN,.65)
a.axvline(16,ls='--',c=GREEN);a.axvline(32,ls='--',c=ORANGE);a.text(16.3,.45,'16 μs',c=GREEN);a.text(25,1.02,'32 μs',c=ORANGE,fontsize=17);end(f,12,'固定最短翻转2μs，FM/MFM同8位分别32/16μs')
# 13 decode aligned grid
f,a=fig('先恢复格子，再取 D 位置','半格序号','',size=(6,4));setup(a,8);events(a,positions(mfm),c=BLUE,height=.55)
for i,v in enumerate(data):
 a.scatter([2*i+1],[.87],s=44,c=GREEN if v else GRAY);a.text(2*i+1,1.1,str(v),ha='center',c=GREEN if v else GRAY)
a.set_xticks(range(0,16,2));end(f,13,'已知位格原点抽出数据中心，恢复11001011')
# 14 histogram exhaustive
f,a=fig('全部 8192 个普通 MFM 片段','相邻翻转间隔（半格）','出现次数');kk=[1,2,3,4];vv=[count[k] for k in kk];a.bar(kk,vv,color=GREEN);[a.text(k,v+max(vv)*.025,str(v),ha='center',fontsize=17) for k,v in zip(kk,vv)];a.set(xticks=kk,ylim=(0,max(vv)*1.17));end(f,14,'枚举12位×两种前置数据位的间隔分布')
# 15 phase ambiguity
f,axs=plt.subplots(2,1,figsize=(6,4.7),sharex=True)
for a,bit,offset,c in [(axs[0],0,0,GREEN),(axs[1],1,-1,BLUE)]:
 p=[k+offset for k in positions(encode([bit]*8,0,'MFM'))];a.set(xlim=(-.5,15.5),ylim=(-.25,1.4),yticks=[],xticks=range(0,16,2));a.grid(False)
 for i in range(9):a.axvline(2*i+offset,c='#cbd3d8',lw=1)
 events(a,p,c=c);a.set_title('全 0：C 位置' if bit==0 else '全 1：D 网格左移半格');a.set_xticks(range(0,16,2))
axs[-1].set_xlabel('共用观察时间（半格）');end(f,15,'相同间隔脉冲在未知网格相位下不能唯一确定0/1')
# 16 timing drift
f,a=fig('半格周期偏大 3%，误差逐渐积累','第几个翻转','格点序号误差');ix=np.arange(len(zp));a.step(ix,np.array(nominal)-np.array(zp),where='mid',c=ORANGE,lw=3,label='用固定标称网格');a.plot(ix,np.array(corrected)-np.array(zp),c=GREEN,lw=3,label='用训练序列估计');a.set(yticks=[0,1],ylim=(-.15,1.35));a.legend(loc='upper center',bbox_to_anchor=(.5,-.30),ncol=2,fontsize=16,frameon=False);end(f,16,'理想恒定速度偏差，恢复格距后纠正')
# 17 special missing clock A1
f,axs=plt.subplots(2,1,figsize=(6,4.8),sharex=True)
for a,v,title,c in [(axs[0],ordinary,'普通 A1 → 44A9',BLUE),(axs[1],special,'特殊 A1* → 4489',ORANGE)]:
 setup(a,8);events(a,positions(v),c=c,height=.55);bits_top(a,a1);a.set_title(title);a.axvline(10,c=RED,ls='--',lw=2)
axs[-1].scatter([10],[.55],marker='x',s=85,c=RED);axs[-1].set_xlabel('半格序号');end(f,17,'A1同步标记刻意缺一个正常clock转变')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
