"""SQLite WAL pinned-reader experiment visualizations, based on actual SQLite outputs."""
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
ex=json.loads((P/'experiment.json').read_text());A0=ex['pinned_from_zero'];B2=ex['pinned_from_two'];C=ex['auto_no_reader'];D=ex['auto_pinned']
sizes=[0]+[r['sizes']['wal'] for r in A0['trace']]
def bars(d,vals,colors,y=450,w=700,x=85,maxval=None,hh=290):
 maxval=maxval or max(vals);dx=w/len(vals)
 for j,(v,co) in enumerate(zip(vals,colors)):
  xx=x+j*dx+dx/2;ht=hh*v/maxval;d.rectangle((xx-dx*.30,y-ht,xx+dx*.30,y),fill=co);t(d,(xx,y-ht-12),f'{v:,}',36,co,'ms');t(d,(xx,y+18),j,36,INK,'mt')
def pill(d,x,y,txt,col=G,w=110,h=64):
 d.rounded_rectangle((x,y,x+w,y+h),radius=10,fill=col);t(d,(x+w/2,y+h/2),txt,36,WHITE,'mm')
def frames(d,vals,y,colors=None):
 for j,v in enumerate(vals):
  pill(d,45+j*128,y,str(v),colors[j] if colors else B,112,74)
i,d=c(720,'同一个读事务没写入，WAL却一直变大')
# labels alternate high y for readability
for j in range(1,7):
 yy=135+j*70;v=sizes[j];t(d,(43,yy+22),f'{j}次',36,INK,'lm');d.rectangle((140,yy,140+v/24752*520,yy+46),fill=B);t(d,(150+v/24752*520,yy+22),f'{v:,}',36,B,'lm')
t(d,(425,666),'文件逻辑字节数；同一读事务始终读0',36,INK,'ms')
save(i,'01-growth.png','实际SQLite六次独立更新的WAL字节数增长，读事务不变')
i,d=c(580,'实验里有三个相关文件')
for j,(name,label,v,col) in enumerate([('demo.db','主数据库',8192,G),('demo.db-wal','追加修改页',24752,B),('demo.db-shm','共享WAL索引等',32768,O)]):
 yy=135+j*135;t(d,(50,yy),name,38,col);t(d,(50,yy+55),label,36,INK);t(d,(800,yy+55),f'{v:,} B',38,col,'rm');l(d,[(45,yy+105),(805,yy+105)],GRID,3)
save(i,'02-files.png','第六次提交后实际主库WAL SHM逻辑文件长度')
i,d=c(630,'读连接R先取得值0，写连接W继续提交')
t(d,(45,130),'R：一次BEGIN，读0并保持事务',36,G)
l(d,[(120,220),(765,220)],G,8);pill(d,55,185,'0',G,85,70);pill(d,685,185,'0',G,85,70)
t(d,(45,330),'W：六次独立更新并提交',36,B);frames(d,[1,2,3,4,5,6],405)
t(d,(425,590),'程序调用按先后执行；事务在时间上重叠',36,INK,'ms');save(i,'03-timeline.png','真实两个独立连接，R事务跨过全部六次W独立提交')
i,d=c(550,'第六次提交后，三个连接看到不同快照')
for j,(lab,v,col) in enumerate([('R：旧读事务',0,G),('W：完成写入',6,B),('新连接：此刻开始读取',6,O)]):
 yy=130+j*130;t(d,(45,yy+38),lab,36,col,'lm');pill(d,675,yy,str(v),col,115,75)
t(d,(425,530),'真实SELECT输出，不是假设的值',36,INK,'ms');save(i,'04-read-values.png','三个连接的实际查询值，旧0、写6、新6')
i,d=c(610,'一个WAL帧保存的是完整数据库页')
d.rectangle((45,132,805,220),fill=INK);t(d,(425,176),'WAL 文件头：32 B',40,WHITE,'mm')
d.rectangle((45,270,805,340),fill=O);t(d,(425,303),'一个帧头：24 B',40,WHITE,'mm')
d.rectangle((45,340,805,500),fill=B);t(d,(425,420),'页数据：4096 B',44,WHITE,'mm')
t(d,(425,570),'一帧 = 4120 B（示意非按比例）',36,INK,'ms');save(i,'05-format.png','SQLite官方格式与实际页大小，文件头32帧头24页4096')
i,d=c(720,'实际读出六个帧的页号和提交标记')
for x,lab in [(80,'帧号'),(290,'字节偏移'),(510,'页号'),(705,'提交时页数')]:t(d,(x,125),lab,36,G,'mm')
for j,rec in enumerate(A0['frames']):
 yy=190+j*75
 for x,v in [(80,rec['index']),(290,rec['offset']),(510,rec['page']),(705,rec['commit_db_pages'])]:t(d,(x,yy),v,36,INK,'mm')
 l(d,[(45,yy+34),(805,yy+34)],GRID,2)
t(d,(425,682),'同一第2页，记录六次提交后的版本',36,INK,'ms');save(i,'06-frame-table.png','实际二进制按大端解析帧索引偏移页号commit数据库页数')
i,d=c(590,'旧读事务的读取边界不跟着写入改变')
t(d,(45,135),'主库的页版本0',36,G);pill(d,45,200,'0',G,105,78)
l(d,[(172,190),(172,350)],O,7);t(d,(182,188),'R 的边界',36,O)
for j,v in enumerate(range(1,7)):pill(d,195+j*101,270,str(v),B,90,73)
t(d,(425,415),'读R只能使用边界以内的页版本',36,G,'mm');t(d,(425,475),'新读事务可读取第6次已提交版本',36,B,'mm')
save(i,'07-end-mark.png','读R end mark格0，后续WAL页版本均超界；其他新读可读6')
i,d=c(600,'第一次检查点跑了，但没有回填一帧')
for j,(lab,v,col) in enumerate([('busy',0,INK),('WAL中帧数',6,B),('已回填帧数',0,O)]):
 yy=135+j*140;t(d,(50,yy+37),lab,40,col,'lm');pill(d,660,yy,str(v),col,120,76)
t(d,(425,570),'PASSIVE 实际返回 (0, 6, 0)',36,INK,'ms');save(i,'08-passive.png','SQLite实际PRAGMA wal_checkpoint(PASSIVE)返回0,6,0')
i,d=c(610,'若此时用新页覆盖主库，旧读如何找0？')
pill(d,75,155,'主库0',G,225,88);frames(d,[1,2,3,4,5,6],320)
a(d,(742,312),(287,250),O,7)
t(d,(555,178),'错误假设：把6直接覆盖0',36,O,'mm')
t(d,(425,565),'旧R的0版本会失去来源，因此不能这样回填',36,INK,'ms');save(i,'09-checkpoint-limit.png','概念反例：旧版本只在主库，不能写回超出旧read mark的页')
i,d=c(665,'直接比较主库文件内容，前三次完全相同')
for j,label in enumerate(['开始实验前','六次写提交后','PASSIVE之后','读事务结束并再次PASSIVE']):
 yy=125+j*108;t(d,(45,yy),label,36,INK);h=A0['db_sha'][j];t(d,(45,yy+51),h[:16]+'…',36,G if j<3 else B)
t(d,(425,640),'实际SHA256摘要前16位；最后一项变化',36,INK,'ms')
save(i,'10-mainhash.png','实际主库字节SHA：初始、写后、受阻CP相同，解除读后变化')
i,d=c(570,'结束旧读事务，六帧终于都可回填')
frames(d,[1,2,3,4,5,6],155,[G]*6);a(d,(745,235),(560,335),G,7);pill(d,290,340,'主库6',G,270,95)
t(d,(425,510),'PASSIVE 实际返回 (0, 6, 6)',36,INK,'ms');save(i,'11-after-release.png','结束R后检查点覆盖全部6帧，主库持有最终页版本，不代表六个物理写入')
i,d=c(570,'回填完成，并不等于文件立即变小')
for j,(label,v,col) in enumerate([('旧读存在 / 检查点受限',24752,O),('旧读结束 / 检查点完成',24752,G),('TRUNCATE成功后',0,B)]):
 yy=130+j*132;t(d,(45,yy),label,36,col)
 d.rectangle((45,yy+55,45+v/24752*600,yy+100),fill=col);t(d,(65+v/24752*600,yy+78),f'{v:,} B',36,col,'lm')
save(i,'12-size.png','实际逻辑文件大小：受限24752、完整CP24752、TRUNCATE0')
i,d=c(610,'如果读事务在第2次写入之后才开始')
t(d,(45,112),'先写1、2，读取2并保持事务',36,INK)
frames(d,[1,2,3,4,5,6],180,[G,G,B,B,B,B]);l(d,[(297,165),(297,320)],O,7);t(d,(297,327),'R边界',36,O,'mt')
t(d,(425,430),'PASSIVE → (0, 6, 2)',40,G,'mm');t(d,(425,500),'实际读R保持2；新读得到6',36,INK,'mm')
save(i,'13-midreader.png','第二组实际实验，end mark2、PASSIVE回填2，R维持2')
i,d=c(710,'自动检查点已设为每1帧，仍可能增长')
for j,lab in enumerate(['无长期读事务','旧读事务从0开始']):
 yy=130+j*235;t(d,(45,yy),lab,36,G if not j else B)
 for n,row in enumerate((C if not j else D)['trace']):
  v=row['sizes']['wal'];xx=80+n*124;ht=v/24752*120;d.rectangle((xx,yy+175-ht,xx+75,yy+175),fill=G if not j else B);t(d,(xx+37,yy+183),n+1,36,INK,'mt')
 t(d,(805,yy+6),f'{(C if not j else D)["trace"][-1]["sizes"]["wal"]:,} B',36,G if not j else B,'rm')
t(d,(425,685),'同尺度：六次写入；实际逻辑文件长度',36,INK,'ms');save(i,'14-auto.png','两组自动CP阈值1的对照：无reader全部4152，pinned随写入增长至24752')
i,d=c(680,'查询结果拿到了，读事务却可能还开着')
for j,(label,state,col) in enumerate([('BEGIN + SELECT','开启',B),('fetchall：拿到结果','开启',B),('cursor.close：关闭游标','开启',O),('COMMIT：结束显式事务','结束',G)]):
 yy=125+j*120;t(d,(45,yy+30),label,36,col,'lm');pill(d,665,yy,state,col,130,66)
t(d,(425,640),'实际 in_transaction：True → False',36,INK,'ms')
save(i,'15-gap.png','真实Python显式事务SELECT fetchall与cursor.close后仍有事务，COMMIT才结束')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
