"""A discrete abstract rotating-storage scheduler, not an IBM 650 emulator."""
from pathlib import Path
import itertools, math, random, json, shutil, hashlib
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle, Circle, Wedge, FancyArrowPatch, Ellipse
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
N=12
def wait(t,p,n):
    if type(t) is not int or t<0 or type(n) is not int or n<=0 or type(p) is not int or not 0<=p<n:raise ValueError('nonnegative integer time, positive ring, legal slot')
    return (p-t%n)%n
def simulate(n,slots,compute,start=0,data=None,order=None):
    """Single I band, optional separate D band; both aligned; transfers cost one tick."""
    if type(n) is not int or n<=0 or type(start) is not int or start<0:raise ValueError('bad ring or time')
    if len(slots)!=len(compute) or len(set(slots))!=len(slots) or any(type(x) is not int or not 0<=x<n for x in slots) or any(type(x) is not int or x<0 for x in compute):raise ValueError('bad layout')
    if data is None:data=[None]*len(slots)
    if len(data)!=len(slots) or any(x is not None and (type(x) is not int or not 0<=x<n) for x in data):raise ValueError('bad data')
    if order is None:order=list(range(len(slots)))
    if any(type(i) is not int or not 0<=i<len(slots) for i in order):raise ValueError('bad order')
    t=start;trace=[]
    for i in order:
        ready=t;wi=wait(t,slots[i],n);f=t+wi;t=f+1;dw=0;ds=None
        if data[i] is not None:dw=wait(t,data[i],n);ds=t+dw;t=ds+1
        cs=t;t+=compute[i]
        trace.append({'i':i,'ready':ready,'fetch':f,'iwait':wi,'data':ds,'dwait':dw,'compute_start':cs,'end':t})
    return {'start':start,'end':t,'elapsed':t-start,'iwait':sum(z['iwait'] for z in trace),'dwait':sum(z['dwait'] for z in trace),'transfer':len(trace)+sum(z['data'] is not None for z in trace),'compute':sum(compute[z['i']] for z in trace),'trace':trace}
def oracle(n,slots,compute,start,data,order):
    """Independent tick-by-tick advancing phase, not modulo wait formula."""
    phase=start%n;t=start;ev=[]
    def tick():
        nonlocal phase,t
        phase+=1
        if phase==n:phase=0
        t+=1
    for i in order:
        ready=t
        while phase!=slots[i]:tick()
        f=t;tick();ds=None;dw=0
        if data[i] is not None:
            before=t
            while phase!=data[i]:tick()
            ds=t;dw=t-before;tick()
        cs=t
        for _ in range(compute[i]):tick()
        ev.append({'i':i,'ready':ready,'fetch':f,'iwait':f-ready,'data':ds,'dwait':dw,'compute_start':cs,'end':t})
    return ev,t
def verify(n,slots,c,start,d,order):
    a=simulate(n,slots,c,start,d,order);b,t=oracle(n,slots,c,start,d,order)
    assert a['trace']==b and a['end']==t
    assert a['elapsed']==sum(a[k] for k in ['iwait','dwait','compute','transfer'])
    return len(order)
# Exhaust all one-band layouts up to 3 instructions for n=2..6, computation0..2
cases=ops=0
for n in range(2,7):
    for k in range(1,min(n,3)+1):
        for slots in itertools.permutations(range(n),k):
            for c in itertools.product(range(3),repeat=k):
                for start in range(n):
                    ops+=verify(n,slots,c,start,[None]*k,list(range(k)));cases+=1
rng=random.Random(528)
for _ in range(500):
    n=rng.randint(1,24);k=rng.randint(0,n);slots=rng.sample(range(n),k);c=[rng.randrange(0,2*n+1) for _ in slots];d=[rng.choice([None,*range(n)]) for _ in slots];order=[rng.randrange(k) for _ in range(rng.randrange(40))] if k else []
    ops+=verify(n,slots,c,rng.randrange(4*n),d,order);cases+=1
for args in [(0,[],[]), (12,[0,0],[1,1]),(12,[12],[1]),(12,[0],[-1]),(12,[0],[1],-1)]:
    try:simulate(*args);raise AssertionError('invalid accepted')
    except ValueError:pass
SEQ=[0,1,2,3];SKIP=[0,3,6,9];C=[2]*4
a=simulate(N,SEQ,C);b=simulate(N,SKIP,C)
starts=[(simulate(N,SEQ,C,s)['elapsed'],simulate(N,SKIP,C,s)['elapsed']) for s in range(N)]
strides={str(s):simulate(N,[(j*s)%N for j in range(4)],C)['elapsed'] for s in range(1,N) if len({j*s%N for j in range(4)})==4}
# exhaustive phase layouts, fix entry0, 3 remaining
layouts=[]
for tail in itertools.permutations(range(1,N),3):
    ss=[0,*tail];z=simulate(N,ss,C);layouts.append((ss,z['elapsed']))
best=min(t for ss,t in layouts);best_layouts=[ss for ss,t in layouts if t==best]
mc=[1,3,2,1];ma=simulate(N,SKIP,mc);mb=simulate(N,[0,2,6,9],mc)
d=[2,7,0];dc=[2,3,1];da=simulate(N,[0,1,2],dc,data=d);db=simulate(N,[0,5,11],dc,data=d)
branch_a=[wait(3,j,N) for j in range(N)];branch_b=[wait(8,j,N) for j in range(N)]
branch_exp=[.8*x+.2*y for x,y in zip(branch_a,branch_b)]
loops=list(range(4))*5;la=simulate(N,SEQ,C,order=loops);lb=simulate(N,SKIP,C,order=loops)
res={'model':{'n':N,'compute':C,'sequential':SEQ,'staggered':SKIP},'sequence':a,'stagger':b,'start_elapsed':starts,'strides':strides,'all_layouts':{'count':len(layouts),'best':best,'best_layouts':best_layouts,'elapsed_histogram':dict(sorted(__import__('collections').Counter(t for ss,t in layouts).items()))},'mixed':{'compute':mc,'stride3':ma,'timed':mb},'data_example':{'data_phases':d,'compute':dc,'sequential':da,'timed':db},'branch':{'ready_phases':[3,8],'weights':[.8,.2],'wait_a':branch_a,'wait_b':branch_b,'expected':branch_exp,'best_phase':int(np.argmin(branch_exp))},'loops':{'order':loops,'sequential':la,'staggered':lb},'historical_arithmetic':{'rpm':12500,'rev_ms':60*1000/12500,'words_per_band':50,'word_pitch_us':60*1e6/(12500*50)},'validation':{'seed':528,'cases':cases,'instructions':ops}}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print({k:v for k,v in res.items() if k not in ('sequence','stagger','mixed','data_example','loops')})
print('mixed',ma['elapsed'],mb['elapsed'],'data',da['elapsed'],db['elapsed'],'loops',la['elapsed'],lb['elapsed'])
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';font_manager.fontManager.addfont(font)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':17,'axes.titlesize':20,'axes.labelsize':17,'xtick.labelsize':16,'ytick.labelsize':16,'legend.fontsize':16,'axes.unicode_minus':False})
blue='#2c77a5';green='#258f73';orange='#cc7441';purple='#8055a1';gray='#aeb8be'
meta=[]
def fig(h=4.5):return plt.subplots(figsize=(6.4,h),dpi=150)
def save(f,n,role):
    f.tight_layout(pad=.8);p=OUT/f'{n:02d}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
    w,h=Image.open(p).size
    meta.append({'path':f'assets/{n:02d}.png','role':role,'type':'原创磁鼓教学示意及实际离散事件统计','width':w,'height':h,'minimum_font_px':33})
def photo(n,name,role,license,author,sha):
    src=HERE/'originals'/'photos'/name;dest=OUT/f'{n:02d}.jpg';assert hashlib.sha256(src.read_bytes()).hexdigest()==sha;shutil.copyfile(src,dest);w,h=Image.open(dest).size
    meta.append({'path':f'assets/{n:02d}.jpg','role':role,'type':'真实历史设备原始照片（未改）','width':w,'height':h,'minimum_font_px':0,'license':license,'author':author,'original_sha256':sha})
def diag(h=4.5):
    f,a=fig(h);a.set_xlim(0,6);a.set_ylim(0,h);a.axis('off');return f,a
def box(a,x,y,w,h,s,fc='#e8f2f7',fs=17):
    a.add_patch(Rectangle((x,y),w,h,facecolor=fc,edgecolor='#536f82',lw=1.5));a.text(x+w/2,y+h/2,s,ha='center',va='center',fontsize=fs)
def arrow(a,x,y,xx,yy,**kw):a.add_patch(FancyArrowPatch((x,y),(xx,yy),arrowstyle='-|>',mutation_scale=18,color='#526775',linewidth=1.8,**kw))
def ring(a,places:dict,title):
    a.axis('off');a.set_aspect('equal');a.set_xlim(-1.55,1.55);a.set_ylim(-1.32,1.62)
    for k in range(N):
        th=90-k*30
        a.add_patch(Wedge((0,0),1.07,th-15,th+15,width=.40,facecolor=blue if k in places else '#e8edf0',edgecolor='white',linewidth=2))
        r=1.21;xx=r*math.cos(math.radians(th));yy=r*math.sin(math.radians(th));a.text(xx+(.13 if k==0 else 0),yy,str(k),ha='center',va='center',fontsize=16)
        if k in places:
            x=.87*math.cos(math.radians(th));y=.87*math.sin(math.radians(th))
            a.text(x,y,places[k],ha='center',va='center',color='white',fontsize=17)
    a.set_title(title,pad=18);a.annotate('固定读头',(0,1.04),(0,1.46),ha='center',arrowprops={'arrowstyle':'-|>','color':'#526775'},fontsize=17)
    a.add_patch(FancyArrowPatch((.20,.48),(-.48,.05),connectionstyle='arc3,rad=.52',arrowstyle='-|>',color=orange,lw=2,mutation_scale=22))
    a.text(0,-.1,'鼓逆时针转',ha='center',fontsize=16)
def timeline(a,tr,title,labels=False):
    for row,e in enumerate(tr['trace']):
        y=len(tr['trace'])-1-row
        spans=[(e['ready'],e['iwait'],orange),(e['fetch'],1,blue)]
        if e['data'] is not None:spans.extend([(e['data']-e['dwait'],e['dwait'],orange),(e['data'],1,purple)])
        spans.append((e['compute_start'],e['end']-e['compute_start'],green))
        for x,w,c in spans:
            if w:a.broken_barh([(x,w)],(y-.33,.66),facecolors=c,edgecolor='white',lw=.5)
        if labels:a.text(e['end']+.35,y,str(e['end']),va='center',fontsize=16)
    a.set_yticks(range(len(tr['trace'])),list('ABCD')[:len(tr['trace'])][::-1]);a.set_xlabel('模型时隙 t');a.set_title(title);a.set_ylim(-.65,len(tr['trace'])-.35)
def legend(a,data=False):
    items=[('等转动',orange),('取指',blue),('执行',green)]
    if data:items.insert(2,('取数据',purple))
    a.legend(handles=[Rectangle((0,0),1,1,color=c,label=l) for l,c in items],loc='upper center',bbox_to_anchor=(.5,-.38 if data else -.2),ncol=2 if data else 3,fontsize=15)
photo(1,'museoscienza-d1171.jpg','IBM 650实际鼓体及磁头线路','CC BY-SA 4.0','Museo nazionale della scienza e della tecnologia Leonardo da Vinci, Milano','4658ddc9cfc71174da737e25baf36941100f96d1bc4186c527f41359f83883bb')
photo(2,'smithsonian-ibm650.jpg','史密森尼馆藏IBM650前面板','Public domain (author dedication)','Alkivar','919da4a6c6a18725619be43bf189e1f7fce80275d028b4d2debcabc230e896aa')
# 3 concept unrolled two bands
f,a=diag(4.8)
for j,y in enumerate([2.85,1.72]):
    a.text(.12,y+.36,f'带{j}',va='center')
    for i in range(6):box(a,.9+i*.79,y,.73,.75,str(i),fc='#d3e9f4' if i==2 else '#edf2f5',fs=16)
for y in [2.85,1.72]:arrow(a,2.82,y+1.05,2.82,y+.76)
a.text(2.82,4.15,'固定磁头选择对应带',ha='center',fontsize=18);arrow(a,4.55,1.16,1.2,1.16);a.text(2.9,.65,'鼓面沿圆周移动（展开示意）',ha='center');save(f,3,'鼓沿圆周转动，多带各有固定读写位置')
#4 ring model
f,a=fig(5.4);ring(a,{8:'目标'},'12槽教学环：t=0时槽0经过磁头');save(f,4,'离散槽和相位')
# 5 waiting sawtooth for target 4
f,a=fig();slots=list(range(N));vv=[wait(s,4,N) for s in slots];bb=a.bar(slots,vv,color=orange);a.bar_label(bb,padding=3,fontsize=15);a.set_xticks(slots);a.set_xlabel('当前相位');a.set_ylabel('到槽4的等待');a.set_ylim(0,13);a.set_title('同一个地址，等待取决于现在位置');save(f,5,'固定目标实际旋转等待')
#6 fields with labels
f,a=diag(3.6)
for x,w,txt,cap in [(.25,1.1,'OP','2位'),(1.4,2.15,'D','4位'),(3.6,2.15,'I','4位')]:
 box(a,x,1.58,w,.85,txt,'#e5f1f5');a.text(x+w/2,1.15,cap,ha='center')
a.text(.8,2.75,'操作',ha='center');a.text(2.48,2.75,'数据地址',ha='center');a.text(4.65,2.75,'后继地址',ha='center');a.text(3,.42,'十进制指令字段；符号位未画',ha='center',fontsize=16);save(f,6,'IBM650两地址指令字段概念')
#7 circular sequential layout
f,a=fig(5.5);ring(a,{k:v for k,v in zip(SEQ,'ABCD')},'连续布置 A、B、C、D');save(f,7,'连续四指令的物理槽')
#8 stagger
f,a=fig(5.5);ring(a,{k:v for k,v in zip(SKIP,'ABCD')},'跳格布置：0、3、6、9');save(f,8,'按执行耗时错开的物理槽')
#9 timing long
f,a=fig(5.1);timeline(a,a0:=res['sequence'],'连续布局：42时隙',True);a.set_xlim(0,45);a.set_xticks([0,12,24,36,42]);legend(a);save(f,9,'连续布局逐条指令实际等待/运行')
#10 timing short
f,a=fig(5.1);timeline(a,b0:=res['stagger'],'错开布局：12时隙',True);a.set_xlim(0,14);a.set_xticks([0,3,6,9,12]);legend(a);save(f,10,'同程序错格逐条状态')
#11 start phase
f,a=fig();s=np.array(starts);a.plot(range(N),s[:,0],'-o',color=orange,lw=2,label='连续');a.plot(range(N),s[:,1],'-o',color=green,lw=2,label='错开');a.set_xlabel('启动时的鼓相位');a.set_ylabel('四条指令总时隙');a.set_xticks(range(0,12,2));a.legend();a.set_title('改变初始相位，二者都等入口');save(f,11,'12种起始相位真实总耗时')
#12 stride sweep
f,a=fig();x=np.array([int(z) for z in strides]);v=list(strides.values());bb=a.bar(x,v,color=[green if s==3 else blue for s in x]);a.bar_label(bb,padding=3,fontsize=15);a.set_xticks(range(1,12));a.set_xlabel('两条邻接指令的槽间距');a.set_ylabel('总时隙');a.set_ylim(0,max(v)*1.2);a.set_title('等距布局扫描：4、6、8会撞槽，排除');save(f,12,'合法固定步长真实表现')
#13 varying times
f,a=fig(4.8);cats=['固定间距3','按耗时放置'];val=[ma['iwait'],mb['iwait']];use=[ma['compute']+ma['transfer'],mb['compute']+mb['transfer']]
a.bar(cats,use,color=green,label='取指+执行');a.bar(cats,val,bottom=use,color=orange,label='等待');a.set_ylabel('总时隙');a.set_ylim(0,max(ma['elapsed'],mb['elapsed'])*1.3);a.legend();a.set_title('执行耗时变化：1、3、2、1');save(f,13,'固定步长非普适，与按耗时布局对照')
#14 two bands aligned phases
f,a=diag(5.4)
a.text(.1,4.8,'指令带',fontsize=18)
a.text(.1,2.7,'数据带',fontsize=18)
for iy,places in [(3.7,{0:'A',5:'B',11:'C'}),(1.55,{2:'a',7:'b',0:'c'})]:
 for i in range(N):
    w=.43;x=.3+i*.46;box(a,x,iy,w,.7,places.get(i,' '),'#cce8de' if i in places else '#f2f4f5',fs=15)
    a.text(x+w/2,iy-.26,str(i),ha='center',fontsize=15)
a.text(3,.55,'同一相位可对应两个不同的带地址',ha='center',fontsize=16);save(f,14,'不同带的数据和指令实际布局')
#15 data timeline
f,axs=plt.subplots(2,1,figsize=(6.4,7.0),dpi=150)
timeline(axs[0],da,f'连续指令：{da["elapsed"]}时隙');timeline(axs[1],db,f'按取数据时机布局：{db["elapsed"]}时隙')
for ax in axs:ax.set_xlim(0,da['elapsed']+1)
legend(axs[1],True);save(f,15,'加入实际数据访问后两布局时序')
#16 branch
f,a=fig(5.7);x=np.arange(N);a.plot(x,branch_a,'--o',label='从相位3到达',color=blue);a.plot(x,branch_b,'--o',label='从相位8到达',color=purple);a.plot(x,branch_exp,'-o',label='80%/20%期望',color=orange,lw=2.5);a.set_xticks(range(0,12,2));a.set_xlabel('汇合指令的槽');a.set_ylabel('等待时隙');a.legend(loc='upper center',bbox_to_anchor=(.5,-.20),ncol=2,fontsize=15);a.set_title('两条控制流到达同一指令');save(f,16,'分支汇合等待与概率权重')
#17 collision of hypothetical fifth
f,a=fig(5.5);ring(a,{0:'A',3:'B',6:'C',9:'D'},'第五条理想槽回到0：与A冲突');a.set_xlim(-1.55,1.85);a.text(1.12,1.49,'E：理想位置\n已被占',ha='center',va='center',fontsize=16,color='#a9502a');a.add_patch(FancyArrowPatch((.86,1.25),(.11,.96),arrowstyle='-|>',mutation_scale=18,color='#a9502a',lw=2));save(f,17,'容量与模循环导致的槽冲突')
#18 loops
f,a=fig();for_x=np.arange(1,6);a.plot(for_x,[la['trace'][4*i-1]['end'] for i in for_x],'-o',color=orange,label='连续');a.plot(for_x,[lb['trace'][4*i-1]['end'] for i in for_x],'-o',color=green,label='错开')
a.set_xticks(for_x);a.set_xlabel('完成循环次数');a.set_ylabel('累计时隙');a.legend();a.set_title('同四条指令循环5次，包含回跳等待');save(f,18,'重复路径的真实累计时隙')
#19 conceptual SOAP
f,a=diag(4.7);box(a,.45,3.6,5.1,.7,'符号程序：A → B → C → D');arrow(a,3,3.6,3,3.02);box(a,.45,2.3,5.1,.72,'按时序与空位为符号挑地址','#e1efe6');arrow(a,3,2.3,3,1.72);box(a,.45,1.0,5.1,.72,'真实地址：0 → 3 → 6 → 9');a.text(3,.42,'教学示例，不是SOAP原程序界面',ha='center',fontsize=16);save(f,19,'符号汇编与物理布局概念')
#20 fixed extra external wait
f,a=fig();v=[0,12,40,100];x=np.arange(len(v));a.plot(x,[a0['elapsed']+w for w in v],'-o',label='连续总时隙',color=orange);a.plot(x,[b0['elapsed']+w for w in v],'-o',label='错开总时隙',color=green);a.set_xticks(x,[str(w) for w in v]);a.set_xlabel('假设共同额外输入输出耗时');a.set_ylabel('总时隙');a.legend();a.set_title('额外I/O会稀释布局加速比例');save(f,20,'额外固定开销对总时间的影响')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
