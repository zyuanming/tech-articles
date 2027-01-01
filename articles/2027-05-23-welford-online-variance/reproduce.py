"""Exact and binary64 Welford/Chan variance experiments, figures and numeric record."""
from pathlib import Path
from fractions import Fraction as F
from PIL import Image,ImageDraw,ImageFont
import numpy as np
import math,json,os,sys
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('WELFORD_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None)
if FONT is None:raise RuntimeError('Chinese font required')
W=960;BG='#f7f5ef';INK='#193243';BLUE='#247ca2';ORANGE='#c95538';GREEN='#168a75';PALE='#e1eded';meta=[]
def update(s,x):
    n,m,t=s;n+=1;delta=x-m;m2=m+delta/n;t2=t+delta*(x-m2);return n,m2,t2
def online(xs,exact=False):
    s=(0,F(0),F(0)) if exact else (0,0.,0.);states=[]
    for x in xs:
        s=update(s,F(x) if exact else float(x));states.append(s)
    return s,states
def merge(a,b):
    na,ma,ta=a;nb,mb,tb=b
    if na==0:return b
    if nb==0:return a
    n=na+nb;d=mb-ma
    return n,ma+d*nb/n,ta+tb+d*d*na*nb/n
def reference(xs):
    v=[F(x) for x in xs];n=len(v)
    if not n:return (0,F(0),F(0))
    m=sum(v)/n;t=sum((x-m)**2 for x in v)
    return n,m,t
def naive(xs):
    s=0.;q=0.
    for x in xs:s+=x;q+=x*x
    n=len(xs);return q/n-(s/n)**2,q/n,(s/n)**2
def two_pass(xs):
    m=math.fsum(xs)/len(xs);return math.fsum((x-m)**2 for x in xs)/len(xs)
def vp(s):return float(s[2]/s[0])
def vs(s):return float(s[2]/(s[0]-1))
def serializable(s):return [s[0],float(s[1]),float(s[2])]
class Sheet:
    def __init__(self):self.im=Image.new('RGB',(W,5000),BG);self.d=ImageDraw.Draw(self.im);self.y=27;self.boxes=[];self.sizes=[]
    def txt(self,s,x,y,size=40,fill=INK):
        f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),s,font=f,anchor='lt')
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=5000,(s,b)
        assert all(b[2]<=c[0] or c[2]<=b[0] or b[3]<=c[1] or c[3]<=b[1] for c in self.boxes),(s,b)
        self.boxes.append(b);self.sizes.append(size);self.d.text((x,y),s,font=f,fill=fill,anchor='lt')
    def line(self,s,size=40,fill=INK):self.txt(s,35,self.y,size,fill);self.y+=size+27
    def title(self,s):self.line(s,48)
    def table(self,rows,colors=None):
        n=len(rows[0]);cell=890//n
        for j,row in enumerate(rows):
            for k,v in enumerate(row):
                s=str(v);x=35+k*cell;co=colors[j] if colors else PALE
                self.d.rectangle((x,self.y,x+cell-3,self.y+68),fill=co)
                f=ImageFont.truetype(FONT,34);assert self.d.textlength(s,font=f)<cell-17,(s,cell)
                self.txt(s,x+9,self.y+14,34)
            self.y+=72
        self.y+=26
    def graph(self,series,labels,lo,hi,yticks,xlabel,colors,height=360,xmarkers=()):
        l,r,t,b=140,912,self.y+20,self.y+height+20
        for v in yticks:
            yy=round(b-(b-t)*(v-lo)/(hi-lo));self.d.line((l,yy,r,yy),fill='#cddadd',width=2)
            self.txt(f'{v:g}',14,yy-15,34)
        self.d.line((l,t,l,b,r,b),fill=INK,width=3)
        N=max(map(len,series));assert N>1
        for marker in xmarkers:
            xx=round(l+(r-l)*marker/(N-1));self.d.line((xx,t,xx,b),fill='#819ba0',width=3)
        for vals,col in zip(series,colors):
            xy=[]
            for i,v in enumerate(vals):
                if v is None:continue
                assert lo-1e-8<=v<=hi+1e-8,(v,lo,hi)
                xy.append((round(l+(r-l)*i/(N-1)),round(b-(b-t)*(v-lo)/(hi-lo))))
            if len(xy)>1:self.d.line(xy,fill=col,width=6)
            if N<=30:
                for x,y in xy:self.d.ellipse((x-6,y-6,x+6,y+6),fill=col)
        self.y=b+23;self.line(xlabel,37)
        for lab,col in zip(labels,colors):
            self.d.line((35,self.y+17,90,self.y+17),fill=col,width=8);self.txt(lab,110,self.y,37);self.y+=59
    def numberline(self,vals,marks,lo,hi,step=2):
        l,r=85,875;b=self.y+120
        self.d.line((l,b,r,b),fill=INK,width=4)
        for v in range(int(lo),int(hi)+1,step):
            xx=round(l+(r-l)*(v-lo)/(hi-lo));self.d.line((xx,b-8,xx,b+8),fill=INK,width=3)
            f=ImageFont.truetype(FONT,34);ss=str(v);tw=self.d.textlength(ss,font=f);self.txt(ss,round(xx-tw/2),b+15,34)
        for v,col in vals:
            xx=round(l+(r-l)*(v-lo)/(hi-lo));self.d.ellipse((xx-12,b-12,xx+12,b+12),fill=col,outline='white',width=2)
        for v,name,col,dy in marks:
            xx=round(l+(r-l)*(v-lo)/(hi-lo));self.d.line((xx,b,xx,b+dy+38),fill=col,width=4)
            f=ImageFont.truetype(FONT,36);tw=self.d.textlength(name,font=f);self.txt(name,round(min(max(10,xx-tw/2),W-tw-10)),b+dy,36,col)
        self.y=b+84
    def bars(self,items,mx,unit):
        for name,v,col in items:
            self.line(f'{name}：{v:g} {unit}',38);w=round(880*v/mx);assert 0<=w<=880
            self.d.rectangle((40,self.y,920,self.y+35),fill='#dce6e8');self.d.rectangle((40,self.y,40+w,self.y+35),fill=col);self.y+=61
    def end(self,n,role):
        im=self.im.crop((0,0,W,self.y+4));p=OUT/f'{n:02d}.png';im.save(p,optimize=True)
        for b in self.boxes:
            assert b[3]<im.height
            a=np.asarray(im.crop(b));assert len(np.unique(a.reshape(-1,3),axis=0))>2,b
        with Image.open(p) as z:assert z.size==im.size
        meta.append(dict(path=f'assets/{n:02d}.png',type='原创数值实验或手算示意',role=role,width=im.width,height=im.height,minimum_font_px=min(self.sizes)))
R={'versions':{'python':sys.version.split()[0],'numpy':np.__version__}}
# Two simulated frame streams, same mean, different dispersion.
stable=[15.,16.,17.]*40;jitter=[8.,16.,24.]*40
a,_=online(stable);b,_=online(jitter)
R['frame_compare']={'n':120,'stable':serializable(a),'jitter':serializable(b),'stable_std':math.sqrt(vp(a)),'jitter_std':math.sqrt(vp(b))}
s=Sheet();s.title('平均 16 ms，不代表一样稳定');s.graph([stable[:30],jitter[:30]],['稳定序列','抖动序列'],0,25,[0,5,10,15,20,25],'横轴：前 30 帧；纵轴：毫秒',[BLUE,ORANGE]);s.line(f'120 帧标准差：{math.sqrt(vp(a)):.3f} 与 {math.sqrt(vp(b)):.3f} ms',38);s.end(1,'同均值但不同帧抖动的计算实例')
x=[10,14,12,18,16];q,h=online(x,True);R['toy']={'input':x,'steps':[[n,str(m),str(t)] for n,m,t in h],'mean':float(q[1]),'M2':float(q[2]),'population':vp(q),'sample':vs(q),'std_population':math.sqrt(vp(q))}
s=Sheet();s.title('方差从离均值有多远开始');s.table([['耗时 x','x−14','平方'],*[ [v,v-14,(v-14)**2] for v in x]],['#c8dde6']+['#e1eded']*5);s.line('平方和 M2 = 40 ms²，均值 = 14 ms',39);s.end(2,'同五个帧时间围绕均值的实际偏差和平方')
s=Sheet();s.title('均值怎样从 10 移至 12？');s.numberline([(10,BLUE),(14,ORANGE)],[(12,'新均值 12',GREEN,-65)],8,16);s.line('旧均值 10，新数据 14',40);s.line('增量 (14−10) / 2 = 2 ms',40);s.end(3,'两点均值增量的数轴')
s=Sheet();s.title('第 4 个样本，均值不是向 18 移一半');s.numberline([(10,BLUE),(12,BLUE),(14,BLUE),(18,ORANGE)],[(12,'旧均值',BLUE,-100),(13.5,'新均值',GREEN,-52)],8,20);s.line('四点新均值 13.5，移动量 1.5 ms',39);s.line('旧点已有三个，新点只占四分之一',37);s.end(4,'第四点到来时均值只向新点移动四分之一')
s=Sheet();s.title('均值变了，旧数据的偏差也变');s.table([['旧点','旧偏差 x−12','新偏差 x−13.5'],[10,-2,-3.5],[14,2,.5],[12,0,-1.5]],['#c8dde6']+['#e1eded']*3);s.table([['旧平方和','新平方和','增加'],[8,14.75,6.75]],['#c8dde6','#a7dccc']);s.end(5,'旧三点中心移动后平方和增加真实6.75')
s=Sheet();s.title('不用回看旧点：增量拆成两部分');s.bars([('旧三点均值移动增加',6.75,BLUE),('新点到新均值的平方',20.25,ORANGE),('合计',27,GREEN)],30,'ms²');s.line('条形同尺度，满格 30 ms²',37);s.line('6 × 4.5 = 27 ms²',42);s.end(6,'M2增量等价于前后两个偏差的乘积')
s=Sheet();s.title('逐帧只保留三个量');s.table([['n','均值 μ','M2','总体方差'],*[ [n,f'{float(m):g}',f'{float(t):g}',f'{float(t/n):.3f}'.rstrip('0').rstrip('.')] for n,m,t in h]],['#c8dde6']+['#e1eded']*5);s.line('均值用 ms，M2 与方差用 ms²',38);s.end(7,'五帧Welford状态与总体方差的逐步演算')
s=Sheet();s.title('同一个 M2，两种分母');s.table([['口径','计算','结果 ms²'],['总体','40 / 5',8],['样本','40 / 4',10]],['#c8dde6',PALE,'#a7dccc']);s.line('总体标准差：√8 ≈ 2.828 ms',39);s.line('样本标准差：√10 ≈ 3.162 ms',39);s.end(8,'总体/样本方差分母与标准差单位')
# Exact variance unchanged under adding a constant; actual floating implementations.
off_results=[]
for k in [0,4,6,8,10,12,14]:
    base=0 if k==0 else 10.**k;xs=[base+v for v in x];ref=vp(reference(xs));bad,u,v=naive(xs);w=vp(online(xs)[0]);tw=two_pass(xs)
    off_results.append({'base':base,'reference':ref,'naive':bad,'E2':u,'mean2':v,'welford':w,'two_pass':tw})
R['offsets']=off_results
z=off_results[5]
s=Sheet();s.title('方差不受整体平移影响');s.table([['原始 ms','加 10^12 后的 ms'],*[ [v,f'10^12 + {v}'] for v in x]],['#c8dde6']+['#e1eded']*5);s.line('所有差值与离均值的偏差不变',39);s.line('精确总体方差仍为 8 ms²',41);s.end(9,'同一组数加大常量后精确方差不变')
s=Sheet();s.title('两个巨大数相减，丢掉小结果');s.line('偏置 10^12 后，float64 实际计算',37);s.table([['项目','实际 float64'],['均方',f'{z["E2"]:.17g}'],['均值的平方',f'{z["mean2"]:.17g}'],['两者相减',f'{z["naive"]:g}']],['#c8dde6',PALE,PALE,'#f6d7ae']);s.line(f'精确 8；Welford {z["welford"]:g} ms²',39);s.end(10,'实际大偏置均方减平方的灾难性抵消')
s=Sheet();s.title('逐步增大共同偏置');s.table([['偏置','朴素方差','Welford'],*[ ['0' if v['base']==0 else f'10^{int(math.log10(v["base"]))}',f'{v["naive"]:.4g}',f'{v["welford"]:.6g}'] for v in off_results]],['#c8dde6']+['#e1eded']*7);s.line('各组高精度参考都是 8 ms²',37);s.end(11,'多偏置尺度下的真实float64算法对照')
B=10**16;orig=[B,B+1,B];floats=list(map(float,orig));R['lost_input']={'int_offsets':[v-B for v in orig],'float_offsets':[int(v)-B for v in floats],'ulp':math.ulp(float(B)),'reference_int_var':vp(reference(orig)),'reference_float_var':vp(reference(floats)),'welford':vp(online(floats)[0])}
s=Sheet();s.title('输入时就丢了的一位，无法找回');s.table([['真实偏移','float64 偏移'],*[ [k,int(float(B+k))-B] for k in range(5)]],['#c8dde6']+['#e1eded']*5);s.line('基准 10^16，相邻可表示值差 2',38);s.line('真实偏移 0、1、0，转浮点后全为 0',36);s.end(12,'binary64相邻间距及输入量化反例')
fwd=[float(B),float(B+2)];rev=fwd[::-1];F1,H1=online(fwd);F2,H2=online(rev)
R['mean_rounding']={'offsets':[0,2],'reference':vp(reference(fwd)),'forward':serializable(F1),'reverse':serializable(F2),'forward_population':vp(F1),'reverse_population':vp(F2),'mean_offsets':[int(F1[1])-B,int(F2[1])-B]}
s=Sheet();s.title('输入可表示，均值仍可能舍入');s.table([['加入次序','均值偏移','总体方差'],['0 再 2',int(F1[1])-B,vp(F1)],['2 再 0',int(F2[1])-B,vp(F2)]],['#c8dde6',PALE,'#f6d7ae']);s.line('基准 10^16；精确均值偏移 1',38);s.line('精确总体方差为 1，不是 2 或 0',38);s.end(13,'Welford自身均值舍入和顺序敏感的反例')
# Batch merge: two subgroups.
A=online(x[:3],True)[0];Bstate=online(x[3:],True)[0];total=merge(A,Bstate);assert total==q
R['merge_toy']={'A':serializable(A),'B':serializable(Bstate),'combined':serializable(total),'correction':float((Bstate[1]-A[1])**2*A[0]*Bstate[0]/total[0])}
s=Sheet();s.title('把五帧分给两个线程');s.numberline([(10,BLUE),(12,BLUE),(14,BLUE),(16,ORANGE),(18,ORANGE)],[(12,'A 均值 12',BLUE,-65),(17,'B 均值 17',ORANGE,-65)],8,20);s.line('A 三帧：M2 = 8；B 两帧：M2 = 2',39);s.end(14,'两组原数据、均值与组内平方和')
s=Sheet();s.title('合并时补回组间均值差');s.bars([('A 内部平方和',8,BLUE),('B 内部平方和',2,ORANGE),('组间校正',30,GREEN),('合并总 M2',40,GREEN)],40,'ms²');s.line('条形同尺度，满格 40 ms²',37);s.line('校正项 5² × 3 × 2 / 5 = 30',38);s.end(15,'实际两组Chan合并的组间校正分解')
# 180 simulated frames with regime change and four parallel partitions.
load=[15.,16.,17.]*30+[20.,24.,28.]*30
S,H=online(load);parts=[load[:45],load[45:90],load[90:135],load[135:]]
summ=[online(v)[0] for v in parts];p1=merge(summ[0],summ[1]);p2=merge(summ[2],summ[3]);allm=merge(p1,p2);assert abs(vp(allm)-vp(S))<1e-10
R['load_change']={'n':len(load),'cutoff':90,'serial':serializable(S),'chunks':[serializable(z) for z in summ],'merge_ab':serializable(p1),'merge_cd':serializable(p2),'merged':serializable(allm),'window':30}
s=Sheet();s.title('四个分块，无需传回 180 个原值');s.table([['分块','n','均值','M2'],*[ [str(i+1),n,f'{m:g}',f'{t:g}'] for i,(n,m,t) in enumerate(summ)]],['#c8dde6']+['#e1eded']*4);s.line(f'两两合并 → n={allm[0]}，均值={allm[1]:g} ms',38);s.line(f'最终 M2={allm[2]:g} ms²',39);s.end(16,'模拟180帧多分块串并行合并实算')
cum_mean=[m for n,m,t in H];cum_std=[math.sqrt(t/n) for n,m,t in H]
rolling_mean=[];rolling_std=[]
for i in range(len(load)):
    z=reference(load[max(i-29,0):i+1]);rolling_mean.append(float(z[1]));rolling_std.append(math.sqrt(vp(z)))
R['load_change']['final_cumulative_std']=cum_std[-1];R['load_change']['final_rolling_std']=rolling_std[-1];R['load_change']['final_rolling_mean']=rolling_mean[-1]
s=Sheet();s.title('负载变化，全历史均值跟得慢');s.graph([cum_mean,rolling_mean],['全历史在线均值','最近最多 30 帧均值'],14,26,[14,18,22,26],'横轴：180 帧，竖线后换负载；单位 ms',[BLUE,ORANGE],height=420,xmarkers=(89.5,));s.end(17,'前90低耗时后90高耗时累计与窗口均值')
s=Sheet();s.title('两段不同负载，整体标准差会升高');s.graph([cum_std,rolling_std],['全历史总体标准差','最近最多 30 帧标准差'],0,8,[0,2,4,6,8],'横轴：180 帧，竖线后换负载；单位 ms',[BLUE,ORANGE],height=420,xmarkers=(89.5,));s.end(18,'负载变化后的历史方差与局部方差真实差异')
# Independent rational oracle: 400 exact tests (including empty, singleton, constant); floating comparison across offsets.
rng=np.random.default_rng(1962);checks=0;err={str(k):0. for k in [0,3,8,12]}
for i in range(400):
    n=int(rng.integers(0,81));base=[0,10**3,10**8,10**12][i%4];k=[0,3,8,12][i%4]
    # Dyadic values exactly represented across the chosen range.
    v=[F(base)+F(int(z),8) for z in rng.integers(-40,41,n)]
    if i%13==0:v=[F(base)]*n
    ref=reference(v);he,hh=online(v,True);assert ref==he
    cut=int(rng.integers(0,n+1));assert merge(online(v[:cut],True)[0],online(v[cut:],True)[0])==ref
    fl=online([float(z) for z in v])[0]
    if n:
        assert reference([float(z) for z in v])==ref
        error=abs(vp(fl)-vp(ref));err[str(k)]=max(err[str(k)],error)
        assert math.isfinite(vp(fl))
    checks+=1
R['checks']={'exact_cases':checks,'seed':1962,'max_population_absolute_error_by_base_exponent':err}
s=Sheet();s.title('400 组精确校验，浮点另当别论');s.table([['输入基准','float64 最大绝对误差'],*[ ['0' if k=='0' else '10^'+k,f'{v:.3g} ms²'] for k,v in err.items()]],['#c8dde6']+['#e1eded']*4);s.line('有理数单路和分组合并均与两遍参考相同',35);s.line('浮点误差是此批实验最大值，非上界',36);s.end(19,'有理数独立oracle与有限浮点误差实测')
(HERE/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(R,ensure_ascii=False,indent=2))

