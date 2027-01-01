"""Offline byte-range and event simulation of delivery-order abstractions. No networking."""
from pathlib import Path
import os,json,random,statistics
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next(f for f in [os.getenv('HOL_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file())
def integer(a,lo,hi):
    if isinstance(a,(bool,np.bool_)) or not isinstance(a,(int,np.integer)):raise ValueError('integer')
    a=int(a)
    if not lo<=a<=hi:raise ValueError('range')
    return a
class Ranges:
    """Retain all received ranges for educational overlap consistency; not transport stack."""
    def __init__(self,n):self.n=integer(n,0,4096);self.parts=[]
    def add(self,start,data):
        start=integer(start,0,self.n)
        if type(data) is not bytes or start+len(data)>self.n:raise ValueError('bytes and length')
        if not data:return
        end=start+len(data)
        # Validate every overlap before modifying any state.
        for a,b in self.parts:
            lo=max(a,start);hi=min(a+len(b),end)
            if lo<hi and b[lo-a:hi-a]!=data[lo-start:hi-start]:raise ValueError('conflicting overlap')
        temp=sorted(self.parts+[(start,data)],key=lambda z:z[0]);out=[]
        for a,b in temp:
            if not out or a>out[-1][0]+len(out[-1][1]):out.append((a,b));continue
            l,p=out[-1];cut=l+len(p)-a
            if len(b)>cut:out[-1]=(l,p+b[cut:])
        self.parts=out
    def prefix(self):return self.parts[0][1] if self.parts and self.parts[0][0]==0 else b''
    def spans(self):return [[a,a+len(b)] for a,b in self.parts]
payload={'A':b'abcd','B':b'WXYZ'}
rec={s+str(i):{'stream':s,'offset':2*i,'data':payload[s][2*i:2*i+2]} for s in ['A','B'] for i in (0,1)}
def sim(order,events):
    # order: legal per-stream serialized records; events: validated synthetic tuples
    if type(order) not in (list,tuple) or len(order)!=4 or any(type(z) is not str for z in order) or set(order)!=set(rec) or order.index('A0')>order.index('A1') or order.index('B0')>order.index('B1'):raise ValueError('record order')
    if type(events) not in (list,tuple) or len(events)>100:raise ValueError('event list')
    checked=[]
    for z in events:
        if type(z) not in (tuple,list) or len(z)!=3:raise ValueError('event')
        t,pn,names=z;t=integer(t,0,10000);pn=integer(pn,0,10000)
        if type(names) not in (tuple,list) or not 1<=len(names)<=4 or any(type(v) is not str or v not in rec for v in names) or len(set(names))!=len(names):raise ValueError('record group')
        checked.append((t,pn,tuple(names)))
    # Abstract TCP record = 1-byte stream label, length marker 2, and 2 payload bytes.
    # This is not any real wire encoding. QUIC model delivers only the abstract resource data.
    stream=Ranges(16);qr={s:Ranges(4) for s in payload};finish={k:{s:None for s in payload} for k in ('tcp','quic')};timeline=[];pn_seen={}
    for t,pn,names in sorted(checked):
        if pn in pn_seen and pn_seen[pn]!=names:raise ValueError('packet label reused with inconsistent abstract contents')
        pn_seen[pn]=names
        for name in names:
            z=rec[name];s=z['stream'];o=z['offset'];d=z['data']
            stream.add(4*order.index(name),bytes((1 if s=='A' else 2,2))+d)
            qr[s].add(o,d)
        b=stream.prefix();tcp_data={'A':b'','B':b''}
        for i in range(0,len(b)//4*4,4):
            piece=b[i:i+4];sr='A' if piece[0]==1 else 'B';assert piece[1]==2;tcp_data[sr]+=piece[2:]
        quic_data={s:qr[s].prefix() for s in payload}
        for key,ds in [('tcp',tcp_data),('quic',quic_data)]:
            for s,d in ds.items():
                assert payload[s].startswith(d)
                if len(d)==4 and finish[key][s] is None:finish[key][s]=t
        timeline.append({'t':t,'pn':pn,'records':list(names),'tcp_received':stream.spans(),'tcp_prefix':len(b),'tcp_payload':{s:d.decode() for s,d in tcp_data.items()},'quic_received':{s:qr[s].spans() for s in payload},'quic_payload':{s:d.decode() for s,d in quic_data.items()}})
    return {'finish':finish,'timeline':timeline}
order=['A0','A1','B0','B1'];main_events=[(10,0,('A0',)),(30,2,('B0',)),(40,3,('B1',)),(80,4,('A1',))]
hand=sim(order,main_events);assert hand['finish']=={'tcp':{'A':80,'B':80},'quic':{'A':80,'B':40}}
no_loss=sim(order,[(10,0,('A0',)),(20,1,('A1',)),(30,2,('B0',)),(40,3,('B1',))])
same_packet=sim(order,[(10,0,('A0',)),(30,2,('B1',)),(80,3,('A1','B0'))]);assert same_packet['finish']['quic']=={'A':80,'B':80}
same_stream=sim(order,[(10,0,('A0',)),(20,1,('A1',)),(30,3,('B1',)),(80,4,('B0',))]);assert same_stream['finish']['quic']['B']==80
dup=sim(order,main_events+[(35,2,('B0',)),(90,5,('B0',))]);assert dup['finish']==hand['finish']
empty=sim(order,[]);assert empty['timeline']==[] and all(v is None for d in empty['finish'].values() for v in d.values())
partial=sim(order,[(10,0,('A0',)),(30,2,('B0',)),(40,3,('B1',))]);assert partial['finish']=={'tcp':{'A':None,'B':None},'quic':{'A':None,'B':40}}
same_time1=sim(order,[(10,0,('A0',)),(40,1,('A1',)),(40,2,('B0',)),(40,3,('B1',))]);same_time2=sim(order,[(10,0,('A0',)),(40,3,('A1',)),(40,2,('B0',)),(40,1,('B1',))]);assert same_time1['finish']==same_time2['finish']=={'tcp':{'A':40,'B':40},'quic':{'A':40,'B':40}} and same_time1['timeline']!=same_time2['timeline']
try:sim(order,[(1,0,('A0','B0')),(2,0,('B0','A0'))])
except ValueError:pn_order_rejected=True
else:raise AssertionError('packet label reused with reordered records')
# independent byte oracle for range assembly and event delivery.
def oracle(order,events):
    tb={};qb={s:{} for s in payload};done={k:{s:None for s in payload} for k in ['tcp','quic']}
    for t,pn,names in sorted(events):
        for k in names:
            e=rec[k];i=order.index(k);s=e['stream'];d=e['data'];o=e['offset']
            for j in range(4):tb[4*i+j]=1
            for j,z in enumerate(d):qb[s][o+j]=z
        p=0
        while p in tb:p+=1
        for s in payload:
            idx=[order.index(s+'0'),order.index(s+'1')]
            if all(4*(i+1)<=p for i in idx) and done['tcp'][s] is None:done['tcp'][s]=t
            if all(j in qb[s] for j in range(4)) and done['quic'][s] is None:done['quic'][s]=t
    return done
rng=random.Random(20270102);range_checks=0;conflicts=0
for _ in range(240):
    n=rng.randrange(1,100);src=bytes(rng.randrange(256) for _ in range(n));a=Ranges(n);d={}
    for j in range(30):
        l=rng.randrange(n+1);u=rng.randrange(l,n+1);a.add(l,src[l:u])
        for i in range(l,u):d[i]=src[i]
        k=0
        while k in d:k+=1
        assert a.prefix()==src[:k];assert {i:z for start,dat in a.parts for i,z in enumerate(dat,start)}==d
        range_checks+=1
    if d:
        p=next(iter(d));prev=a.parts.copy()
        try:a.add(p,bytes([d[p]^1]))
        except ValueError:conflicts+=1
        else:raise AssertionError('conflict accepted')
        assert a.parts==prev
stats=[];event_checks=0;examples={}
for p in [0,.1,.25,.5]:
    improvements=[];all_delta=[];loss_trials=0;strict=0
    for trial in range(400):
        queues=[['A0','A1'],['B0','B1']];o=[]
        while any(queues):j=rng.choice([i for i,q in enumerate(queues) if q]);o.append(queues[j].pop(0))
        events=[];lost=0
        for j,k in enumerate(o):
            t=10*(j+1)
            if rng.random()<p:events.append((t+rng.randrange(70,111),j+4,(k,)));lost+=1
            else:events.append((t,j,(k,)))
        # occasional duplicate event, same abstract packet label and payload.
        if rng.random()<.2:
            t,pn,names=rng.choice(events);events.append((t+5,pn,names))
        z=sim(o,events)['finish'];y=oracle(o,events);assert z==y
        ds=[z['tcp'][s]-z['quic'][s] for s in payload];assert min(ds)>=0
        all_delta.extend(ds);strict+=sum(v>0 for v in ds);loss_trials+=lost>0
        improvements.append(max(z['tcp'].values())-max(z['quic'].values()))
        event_checks+=1
    stats.append({'p':p,'trials':400,'trials_with_loss':loss_trials,'streams':800,'streams_earlier':strict,'mean_completion_delta':statistics.mean(all_delta),'max_completion_delta':max(all_delta),'mean_all_resources_completion_delta':statistics.mean(improvements)})
# Range merge hand example.
rr=Ranges(8);merge=[]
for o,d in [(4,b'ef'),(0,b'ab'),(6,b'gh'),(2,b'cd'),(1,b'bc')]:
 rr.add(o,d);merge.append({'offset':o,'data':d.decode(),'spans':rr.spans(),'prefix':rr.prefix().decode()})
bad=[lambda:Ranges(-1),lambda:Ranges(True),lambda:Ranges(4097),lambda:Ranges(4).add(-1,b'a'),lambda:Ranges(4).add(True,b'a'),lambda:Ranges(4).add(4,b'a'),lambda:Ranges(4).add(0,bytearray(b'a')),lambda:Ranges(4).add(0.5,b'a'),lambda:sim(['A1','A0','B0','B1'],[]),lambda:sim(order,[(1,0,('Q',))]),lambda:sim(order,[(1,0,('A0','A0'))]),lambda:sim(order,[(1,0,('A0',)),(2,0,('B0',))]),lambda:sim(order,[(True,0,('A0',))]),lambda:sim(order,[(1,-1,('A0',))]),lambda:sim(order,[(1,0,())])]
for f in bad:
    try:f()
    except ValueError:pass
    else:raise AssertionError('invalid accepted')
assert Ranges(np.uint32(0)).prefix()==b''
r={'hand':hand,'no_loss':no_loss['finish'],'same_packet':same_packet,'same_stream':same_stream,'dup_finish':dup['finish'],'merge':merge,'random':stats,'oracle':{'range_checks':range_checks,'conflict_rejections_atomic':conflicts,'event_checks':event_checks,'invalid':len(bad),'empty_partial_same_time_passed':True,'packet_label_order_rejected':pn_order_rejected}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,1600),BG);self.d=ImageDraw.Draw(self.im);self.y=38;self.txt(40,self.y,title,43,INK);self.y+=74
    if sub:self.txt(40,self.y,sub,32,GRAY);self.y+=65
 def txt(self,x,y,t,size=36,color=INK,anchor=None):self.d.text((x,y),str(t),font=ImageFont.truetype(FONT,size),fill=color,anchor=anchor)
 def note(self,t,color=GRAY):self.txt(40,self.y,t,34,color);self.y+=58
 def line(self,xy,fill=GRAY,width=4):self.d.line(xy,fill=fill,width=width)
 def table(self,heads,rows,widths):
    for rowi,row in enumerate([heads]+rows):
      x=40
      if rowi%2:self.d.rectangle((40,self.y-4,920,self.y+53),fill=PALE)
      for val,w in zip(row,widths):self.txt(x+10,self.y,str(val),34,BLUE if not rowi else INK);x+=w
      self.y+=65
 def record(self,names,marked=()):
    for i,name in enumerate(names):
      x=40+220*i;co=ORANGE if name in marked else BLUE
      self.d.rounded_rectangle((x,self.y,x+206,self.y+78),radius=8,outline=co,width=4,fill=PALE);self.txt(x+103,self.y+39,name,38,co,'mm')
    self.y+=104
 def save(self,n,role):
    p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,self.y+28));im.save(HERE/p);meta.append({'path':p,'type':'原创网络协议离线事件示意和实算结果','role':role,'width':im.width,'height':im.height,'minimum_font_px':32})
s=Sheet('同一次丢失，两个资源完成时间不同','离线模型；A 第二段补到时间80 ms。');s.table(['结构','A完成','B完成'],[['共用TCP序列','80 ms','80 ms'],['独立流内序列','80 ms','40 ms']],[420,220,220]);s.note('差异来自有序交付边界，而非传输容量。');s.save(1,'实际两个传输抽象完成时间')
s=Sheet('HTTP/2 的流是帧层标识','教学4字节记录，不是真实线上格式。');s.record(order);s.note('1字节流标记 + 1字节固定长度标记');s.note('+ 2字节负载 = 每记录4字节。');s.table(['记录','流','数据'],[[z,rec[z]['stream'],rec[z]['data'].decode()] for z in order],[260,280,310]);s.save(2,'抽象多路复用记录')
s=Sheet('TCP 只看到一条有序字节序列','每条教学记录4字节；真实帧头不同。');s.record(['0–3','4–7','8–11','12–15'],['4–7']);s.table(['偏移','记录'],[[f'[{i*4},{(i+1)*4})',n] for i,n in enumerate(order)],[420,420]);s.note('A1 缺的不是整条连接的全部数据。');s.save(3,'TCP统一字节偏移')
s=Sheet('包的到达时间固定相同','初次 A1 丢失；80 ms 补到。');s.table(['时间 ms','记录','状态'],[[10,'A0','到达'],[20,'A1','未到达'],[30,'B0','到达'],[40,'B1','到达'],[80,'A1','补到']],[280,240,340]);s.save(4,'两模型共同离线到达事件')
s=Sheet('先收到的B字节只能留在缺口之后','40 ms、TCP 抽象全局偏移。');s.record(['A0','缺A1','B0','B1'],['缺A1']);s.note('已收到 [0,4) 和 [8,16)。');s.note('应用当前只能读 [0,4)。');s.save(5,'全局接收区间及连续前缀')
s=Sheet('TCP 前缀何时变长？','只交付自偏移0连续的字节。');s.table(['ms','收到区间','前缀长'],[[z['t'],','.join(f'[{a},{b})' for a,b in z['tcp_received']),z['tcp_prefix']] for z in hand['timeline']],[160,470,230]);s.note('80 ms 补齐缺口，前缀由4变16。');s.save(6,'实际TCP prefix演进')
s=Sheet('HTTP/2 帧层此时能读取什么？','只按已交付的完整教学记录拆分。');s.table(['ms','A已交付','B已交付'],[[z['t'],z['tcp_payload']['A'] or '—',z['tcp_payload']['B'] or '—'] for z in hand['timeline']],[240,300,310]);s.save(7,'实际上层帧交付时间')
s=Sheet('独立流，各自从偏移0开始','同一QUIC连接的抽象资源A与B。');s.note('A：偏移0…3');s.record(['a (0)','b (1)','c (2)','d (3)'],['c (2)','d (3)']);s.note('B：偏移0…3');s.record(['W (0)','X (1)','Y (2)','Z (3)']);s.note('A缺2、3，不属于B的偏移空间。');s.save(8,'每流独立偏移')
s=Sheet('包编号不等于流偏移','教学PN标签；初次PN1丢失。');s.table(['PN','记录','流偏移'],[[0,'A0','A [0,2)'],[1,'A1 丢失','A [2,4)'],[2,'B0','B [0,2)'],[3,'B1','B [2,4)'],[4,'A1补到','A [2,4)']],[180,300,370]);s.note('恢复数据用新PN，流范围不变。');s.save(9,'包标识与流字节范围区别')
s=Sheet('独立流的连续前缀分别前进','实际教学 QUIC 交付。');s.table(['ms','A已交付','B已交付'],[[z['t'],z['quic_payload']['A'] or '—',z['quic_payload']['B'] or '—'] for z in hand['timeline']],[240,300,310]);s.note('B于40 ms完成，A仍等至80 ms。');s.save(10,'真实每流交付演进')
s=Sheet('两个模型的完成时间差','完成时刻从t=0计，不是传输时长。');left=240;right=860;Y=s.y+60;X=lambda t:left+(right-left)*t/80;
for i,(label,t,color) in enumerate([('TCP A',80,BLUE),('TCP B',80,BLUE),('每流 A',80,GREEN),('每流 B',40,GREEN)]):
 y=Y+i*85;s.txt(40,y,label,34,INK,'lm');s.line([(left,y),(right,y)],PALE,5);s.line([(left,y),(X(t),y)],color,12);s.d.ellipse((X(t)-10,y-10,X(t)+10,y+10),fill=color)
for t in range(0,81,20):s.txt(X(t),Y+4*85-25,str(t),32,GRAY,'mt')
s.y=Y+4*85+32;s.note('时间 ms；全部完成时刻均80 ms。');s.save(11,'资源完成与全局完成区别')
s=Sheet('同一流内仍然必须等缺口','B1在30 ms先到，B0在80 ms补到。');s.table(['ms','A','B'],[[z['t'],z['quic_payload']['A'] or '—',z['quic_payload']['B'] or '—'] for z in same_stream['timeline']],[240,300,320]);s.note('B的后两个字节并不能先交付。');s.save(12,'同一QUIC流内HOL仍存在')
s=Sheet('一个包也可以含多个流的帧','A1与B0同一抽象包丢失，80 ms补到。');s.table(['ms','已收记录','B已交付'],[[z['t'],','.join(z['records']),z['quic_payload']['B'] or '—'] for z in same_packet['timeline']],[200,360,300]);s.note('两流都缺数据，B仍到80 ms才完成。');s.save(13,'共同包丢失多流反例')
s=Sheet('接收区间合并，而不是按包拼接','下面是实际区间合并的五步。');s.table(['新增','范围','连续字节'],[[z['data'],','.join(f'[{a},{b})' for a,b in z['spans']),z['prefix'] or '—'] for z in merge],[200,390,260]);s.note('最后 bc 重叠一致，无重复交付。');s.save(14,'实际区间合并与重复')
s=Sheet('独立排序不等于独占带宽','概念示意：两个流共用连接传输预算。');yt=s.y+45;yb=yt+190;
for x,l in [(240,'A 流'),(720,'B 流')]:
 s.d.rounded_rectangle((x-145,yt-40,x+145,yt+40),radius=10,fill=PALE,outline=BLUE,width=4);s.txt(x,yt,l,38,BLUE,'mm');s.line([(x,yt+40),(480,yb-50)],GREEN,5)
s.d.rounded_rectangle((180,yb-50,780,yb+50),radius=10,fill=PALE,outline=ORANGE,width=4);s.txt(480,yb,'共用连接传输预算',40,ORANGE,'mm');s.y=yb+80;s.note('拥塞窗口、连接级流控、发送调度。');s.save(15,'共享发送约束')
s=Sheet('数据齐了，头部解码仍可能等待','概念示意：QPACK动态表依赖。');s.note('B流头部引用一个尚未收到的表项。');yt=s.y+45;yb=yt+185;
for x,t,w,col in [(260,'B头部',300,BLUE),(700,'B数据',300,BLUE)]:
 s.d.rounded_rectangle((x-w//2,yt-40,x+w//2,yt+40),radius=10,fill=PALE,outline=col,width=4);s.txt(x,yt,t,38,col,'mm')
s.d.rounded_rectangle((70,yb-45,450,yb+45),radius=10,fill=PALE,outline=ORANGE,width=4);s.txt(260,yb,'动态表项未到达',36,ORANGE,'mm');s.line([(260,yb-45),(260,yt+40)],ORANGE,6);s.d.polygon([(260,yt+40),(245,yt+65),(275,yt+65)],fill=ORANGE);s.txt(480,yb,'QPACK编码器流',34,GRAY,'lm');s.y=yb+75;s.note('依赖满足后，头部才能完整解码。');s.save(16,'应用层压缩依赖')
s=Sheet('同一离线事件，随机丢失试验','每行400次、800个资源完成记录。');s.table(['每记录初丢概率','有丢失试验','提前资源数'],[[f"{z['p']:.2f}",z['trials_with_loss'],z['streams_earlier']] for z in stats],[310,280,270]);s.note('提前数=TCP完成时间大于独立流时间。');s.save(17,'固定种子随机丢失试验')
s=Sheet('提前的是部分资源，不一定是全体','每个资源完成时间差，单位 ms。');s.table(['概率','平均差','最大差','全完差均值'],[[z['p'],f"{z['mean_completion_delta']:.2f}",z['max_completion_delta'],f"{z['mean_all_resources_completion_delta']:.2f}"] for z in stats],[190,220,190,260]);s.note('离线模型差值，不是浏览器性能基准。');s.save(18,'实际平均及最大完成差')
s=Sheet('独立逐字节集合与区间实现核对','乱序、一致重叠、重复、冲突原子拒绝。');s.table(['验证','结果'],[['区间接收对照',range_checks],['冲突拒绝且原样',conflicts],['完整事件对照',event_checks],['非法输入拒绝',len(bad)]],[560,300]);s.save(19,'实际独立逐字节oracle')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'hand':hand,'random':stats,'oracle':r['oracle']},ensure_ascii=False))

