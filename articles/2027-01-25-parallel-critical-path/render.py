"""Render actual GNU Make timing and deterministic DAG schedules from experiment.json."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json,hashlib
import numpy as np
P=Path(__file__).parent;A=P/'assets';A.mkdir(exist_ok=True)
W=850;BG='#f5f2e8';INK='#26382f';G='#25795e';O='#bf6433';B='#326f98';GRID='#cedbd2';WHITE='#fffefa';LG='#daeadf';BL='#d3e7f3'
def f(s=36):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2)
def t(d,p,s,z=36,col=INK,anchor=None):d.text(p,str(s),font=f(z),fill=col,anchor=anchor)
def c(h,title):
 i=Image.new('RGB',(W,h),BG);d=ImageDraw.Draw(i);t(d,(35,25),title,44,G);return i,d
def l(d,pts,col=INK,w=5):d.line(pts,fill=col,width=w)
def a(d,p,q,col=G,w=5):
 l(d,[p,q],col,w);ang=math.atan2(q[1]-p[1],q[0]-p[0]);d.polygon([q,(q[0]-18*math.cos(ang-.45),q[1]-18*math.sin(ang-.45)),(q[0]-18*math.cos(ang+.45),q[1]-18*math.sin(ang+.45))],fill=col)
meta=[]
def save(i,n,role):
 i.save(A/n,optimize=True);meta.append(dict(path='assets/'+n,width=i.width,height=i.height,min_font_px=36,role=role))
J=json.loads((P/'experiment.json').read_text());dur=J['durations'];deps=J['deps']
C={'A':'#25795e','B':'#326f98','C':'#b66a34','D':'#7e568f','E':'#457b81','F':'#99575b','C1':'#b66a34','C2':'#985728'}
def bars(d,i,items,maxv,x0=70,w=675):
 for j,(name,val,col) in enumerate(items):
  y=155+j*155;t(d,(x0,y-60),name,38,INK);d.rectangle((x0,y,x0+w*val/maxv,y+64),fill=col);t(d,(x0+w*val/maxv+12,y+32),f'{val:g}秒',36,col,'lm')
i,d=c(505,'14秒的工作量，8秒就能完成')
bars(d,i,[('1个理想工作位',14,B),('4个理想工作位',8,G)],14,w=605)
t(d,(425,470),'理想模型；不是真实编译基准',36,INK,'ms')
save(i,'01-time.png','理想固定任务时长下1路14/4路8秒')
pos={'A':(140,200),'B':(140,540),'C':(425,170),'D':(425,365),'E':(425,550),'F':(700,365)}
def graph(title,colors=None,edge_high=(),labels=None,footer='箭头：前项完成后，后项才能开始'):
 i,d=c(730,title);colors=colors or {};labels=labels or {}
 for v,pre in deps.items():
  for u in pre:
   p=pos[u];q=pos[v];a(d,(p[0]+60,p[1]),(q[0]-60,q[1]),O if (u,v) in edge_high else '#778c82',7 if (u,v) in edge_high else 4)
 for k,(x,y) in pos.items():
  col=colors.get(k,G);d.rounded_rectangle((x-63,y-55,x+63,y+55),radius=14,fill=col,outline=INK,width=2)
  t(d,(x,y-10),k,42,WHITE,'mm');t(d,(x,y+25),labels.get(k,f'{dur[k]}秒'),36,WHITE,'mm')
 t(d,(425,690),footer,36,INK,'ms')
 return i,d
i,d=graph('用箭头表示6个任务的先后关系',colors=C)
save(i,'02-deps.png','真实模型依赖边、任务时长')
i,d=c(640,'入度：每项还要等几个前置任务')
for j,k in enumerate(dur):
 x=52+(j%3)*255;y=133+(j//3)*220
 d.rounded_rectangle((x,y,x+230,y+175),radius=13,fill=WHITE,outline=G if not deps[k] else GRID,width=4)
 t(d,(x+115,y+45),k,46,G,'mt');t(d,(x+115,y+112),f'{len(deps[k])} 项',40,INK,'mt')
t(d,(425,600),'入度为0，可以安排执行',36,G,'ms')
save(i,'03-indegree.png','所有任务初始未完成前置数')
gray='#7f8c87'
i,d=graph('最开始，只有A、B能够开始',colors={k:G if k in ('A','B') else gray for k in dur},labels={k:'就绪' if k in ('A','B') else '等待' for k in dur},footer='绿色：已就绪；灰色：依赖未满足')
save(i,'04-ready.png','初始就绪任务 A/B 与未满足状态')
i,d=graph('A完成，C和D就可以开始',colors={k:B if k=='A' else G if k in ('B','C','D') else gray for k in dur},labels={k:'完成' if k=='A' else '就绪' if k in ('B','C','D') else '等待' for k in dur},edge_high=(('A','C'),('A','D')),footer='这里只演示处理A这一事件；B尚未完成')
save(i,'05-release.png','抽象Kahn完成A事件释放C/D，B尚未完成')
i,d=c(630,'合法执行顺序可以不止一种')
for j,order in enumerate(['ABCDEF','BEADCF']):
 y=160+j*190;t(d,(45,y-56),f'方案{j+1}',38,G)
 for k,n in enumerate(order):
  x=45+k*126;d.rounded_rectangle((x,y,x+118,y+85),radius=10,fill=C[n]);t(d,(x+59,y+42),n,44,WHITE,'mm')
t(d,(425,580),'两种都满足全部箭头的先后约束',36,G,'ms')
save(i,'06-valid-orders.png','两条不同的实际合法拓扑序')
i,d=c(540,'如果A和C互相等待，就卡住了')
for x,n in ((205,'A'),(645,'C')):
 d.ellipse((x-75,195,x+75,345),fill=C[n]);t(d,(x,270),n,50,WHITE,'mm')
a(d,(280,230),(570,230),O,7);a(d,(570,310),(280,310),O,7)
t(d,(425,150),'A完成，C才能开始',36,INK,'mt');t(d,(425,385),'C完成，A才能开始',36,INK,'mt')
t(d,(425,510),'有向环阻止得到完整合法顺序',36,O,'ms')
save(i,'07-cycle.png','两节点依赖环示意；不是所有节点都无进展')
i,d=graph('最慢的一条依赖链决定时间下界',colors={k:O if k in ('A','C','F') else gray for k in dur},edge_high=(('A','C'),('C','F')),footer='A → C → F：3 + 4 + 1 = 8 秒')
save(i,'08-critical.png','最长有依赖路径的8秒下界')
def gantt(key,title,h,footer):
 sch=J['model'][key];p=int(key);ms=sch['makespan'];i,d=c(h,title);x0=130;scale=650/ms;top=160;gap=98
 for w in range(p):
  y=top+w*gap;t(d,(40,y+30),str(w+1),38,INK,'lm');d.rectangle((x0,y,x0+650,y+65),fill=WHITE,outline=GRID,width=2)
 for j in range(ms+1):
  x=x0+j*scale;l(d,[(x,top-25),(x,top+(p-1)*gap+66)],GRID,2)
  if ms<=8 or j%2==0:t(d,(x,top+(p-1)*gap+83),str(j),36,INK,'mt')
 for e in sch['events']:
  y=top+e['worker']*gap;x1=x0+scale*e['start'];x2=x0+scale*e['end'];d.rectangle((x1,y,x2,y+65),fill=C[e['id']],outline=WHITE,width=2);t(d,((x1+x2)/2,y+33),e['id'],36,WHITE,'mm')
 t(d,(425,h-36),footer,36,G,'ms')
 return i,d
i,d=gantt('1','1路并行：按字母选择就绪任务',410,'共14秒；数字为累计时间（秒）');save(i,'09-one.png','单工作位排程，全部任务不重叠')
i,d=gantt('2','2路并行，已经能达到8秒',510,'工作位2最后空闲，F仍要等待C');save(i,'10-two.png','实际算法模拟两工作位的可行8秒排程')
i,d=gantt('4','4路并行：空闲更多但并没更快',715,'最多3个任务同时运行，第四位一直空闲');save(i,'11-four.png','四工作位模型，空闲槽和8秒终点')
i,d=c(860,'工作量下界与关键路径下界')
for j,p in enumerate((1,2,4,8)):
 y=130+j*130;t(d,(35,y+18),f'{p}路',38,INK)
 maxv=14;work=14/p;end=max(work,8)
 d.rectangle((150,y,150+420*work/maxv,y+42),fill=B)
 d.rectangle((150,y+49,150+420*8/maxv,y+91),fill=O)
 t(d,(585,y+20),f'{work:g}',36,B,'lm');t(d,(585,y+70),'8',36,O,'lm');t(d,(810,y+46),f'{end:g}秒',36,G,'rm')
t(d,(45,715),'■ 总工作量/P',36,B);t(d,(415,715),'■ 关键路径8秒',36,O)
t(d,(425,825),'最右数字：取两条下界中较大值',36,G,'ms')
save(i,'12-bound.png','两类理论下界，增加工作位最终只受关键路径限制')
# actual run -j4 first trial as real event intervals (not per-worker assignments)
trial=J['actual']['4']['trials'][0]
i,d=c(930,'GNU Make -j4 实际任务记录')
x0=115;w=680;maxms=math.ceil(trial['wall_ms']/200)*200
for j,e in enumerate(sorted(trial['rows'],key=lambda r:r['id'])):
 y=140+j*100;t(d,(40,y+29),e['id'],38,INK,'lm');d.rectangle((x0,y,x0+w,y+60),fill=WHITE,outline=GRID,width=2)
 d.rectangle((x0+w*e['start_ms']/maxms,y,x0+w*e['end_ms']/maxms,y+60),fill=C[e['id']])
for ms in range(0,maxms+1,400):
 x=x0+w*ms/maxms;l(d,[(x,130),(x,700)],GRID,2);t(d,(x,770),str(ms),36,INK,'mt')
t(d,(425,900),'事件日志绘制；横轴毫秒，每行一个任务',36,INK,'ms')
save(i,'13-make-trace.png','实际Make -j4第一次试验中每任务起止时间，非工人分配')
i,d=c(675,'真实Make实验的3次中位时间')
maxv=max(x['median_ms'] for x in J['actual'].values())
for j,(n,x) in enumerate(J['actual'].items()):
 y=125+j*150;val=x['median_ms'];t(d,(45,y),f'-j{n}',38,INK)
 d.rectangle((180,y,180+460*val/maxv,y+70),fill=G if n!='1' else B)
 t(d,(810,y+35),f'{val/1000:.3f}s',36,INK,'rm')
t(d,(425,600),'休眠任务每模型秒150ms；实测含开销',36,INK,'ms')
save(i,'14-real-time.png','真实GNU Make三次中位，每任务睡眠缩放且计入开销')
i,d=c(650,'拆开关键任务，模型时间变成6秒')
sch=J['split'];x0=130;scale=650/6;top=140;gap=93
for w0 in range(4):
 y=top+w0*gap;t(d,(40,y+30),str(w0+1),38,INK,'lm');d.rectangle((x0,y,x0+650,y+65),fill=WHITE,outline=GRID,width=2)
for j in range(7):
 x=x0+j*scale;l(d,[(x,top-20),(x,top+3*gap+66)],GRID,2);t(d,(x,top+3*gap+78),str(j),36,INK,'mt')
for e in sch['events']:
 y=top+e['worker']*gap;x1=x0+scale*e['start'];x2=x0+scale*e['end'];d.rectangle((x1,y,x2,y+65),fill=C[e['id']],outline=WHITE,width=2);t(d,((x1+x2)/2,y+33),e['id'],36,WHITE,'mm')
t(d,(425,605),'把C拆成两个独立2秒任务，总工作量不变',36,G,'ms')
save(i,'15-split.png','原C拆成2+2独立并行的全新模拟排程')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
