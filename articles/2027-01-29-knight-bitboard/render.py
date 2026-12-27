"""Knight destination bitboard experiment; original illustrative diagrams."""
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
import random
M=(1<<64)-1
Afile=sum(1<<(8*r) for r in range(8))
Hfile=Afile<<7
dirs=[(dx,dy) for dx,dy in [(1,2),(-1,2),(2,1),(-2,1),(1,-2),(-1,-2),(2,-1),(-2,-1)]]
def idx(s):return 8*(int(s[1])-1)+ord(s[0])-97
def sq(n):return chr(97+n%8)+str(n//8+1)
def bit(s):return 1<<idx(s)
def mask(dx):return M ^ ({1:Hfile,2:Hfile|(Hfile>>1),-1:Afile,-2:Afile|(Afile<<1)}[dx])
def shift(v,dx,dy):
 k=8*dy+dx;v &= mask(dx)
 return ((v<<k) if k>0 else (v>>-k))&M
def attacks(v):
 out=0
 for dx,dy in dirs:out|=shift(v,dx,dy)
 return out
def squares(v):return [sq(n) for n in range(64) if v>>n&1]
def ref(s):
 x,y=idx(s)%8,idx(s)//8
 return {chr(97+u)+str(v+1) for v in range(8) for u in range(8) if sorted([abs(x-u),abs(y-v)])==[1,2]}
for j in range(64):assert set(squares(attacks(1<<j)))==ref(sq(j))
rng=random.Random(29)
for _ in range(1024):
 v=rng.getrandbits(64);assert set(squares(attacks(v)))==set().union(*(ref(s) for s in squares(v)))
def board(d,mark={},labels={},origin=(153,129),cell=68):
 x,y=origin
 for row in range(8):
  for col in range(8):
   s=chr(97+col)+str(8-row);xx=x+col*cell;yy=y+row*cell
   d.rectangle((xx,yy,xx+cell-1,yy+cell-1),fill=mark.get(s,WHITE if (row+col)%2==0 else LG),outline=GRID,width=1)
   if s in labels:t(d,(xx+cell/2,yy+cell/2),labels[s],36,WHITE if mark.get(s) in (G,B,O,INK,"#467c64") else INK,'mm')
 for col in range(8):t(d,(x+(col+.5)*cell,y+8*cell+17),chr(97+col),36,INK,'mt')
 for row in range(8):t(d,(x-25,y+(row+.5)*cell),8-row,36,INK,'mm')
def center(s):return (153+(idx(s)%8+.5)*68,129+(7-idx(s)//8+.5)*68)
def fig(title,n,role,marks={},labels={},foot='',arrows=[]):
 i,d=c(790,title);board(d,marks,labels)
 for p,q in arrows:
  px,py=center(p);qx,qy=center(q);dist=math.hypot(qx-px,qy-py);ux=(qx-px)/dist;uy=(qy-py)/dist
  a(d,(px+31*ux,py+31*uy),(qx-37*ux,qy-37*uy),O,6)
 t(d,(425,765),foot,36,INK,'ms');save(i,n,role)
s='d4';v=bit(s);dest=squares(attacks(v))
fig('一匹马的八个几何落点','01-eight.png','中心格d4的8个几何落点',{**dict.fromkeys(dest,G),s:INK},{s:'N'},'黑 N：马；绿色：可能的落点')
fig('棋盘的每个格子对应一位','02-index.png','a1为0至h8为63的索引规则',{}, {sq(n):n for n in range(64)},'位编号 = 行×8 + 列（从0开始）')
fig('整个棋盘可以是一串64位数','03-one-bit.png','d4对应第27位的单位掩码',{s:INK},{sq(n):int(n==idx(s)) for n in range(64)},'d4：bit 27 = 1，其余为0')
fig('直接左移一位会跨过行边界','04-wrap.png','h4索引31左移一位误成a5索引32',{'h4':INK,'a5':O},{'h4':'31','a5':'32'},'h4 → a5：数位相邻，棋盘不相邻',[('h4','a5')])
i,d=c(825,'先屏蔽越界的来源列')
board(d,{sq(n):O if n%8 in (0,1) else B for n in range(64) if n%8 in (0,1,6,7)})
t(d,(425,738),'橙：向左2格时清除 A/B 列',36,O,'mt');t(d,(425,784),'蓝：向右2格时清除 G/H 列',36,B,'mt');save(i,'05-mask.png','水平跨两格时的来源列屏蔽，跨一格时仅屏蔽外侧列')
fig('右一格、上两格：左移17位','06-shift17.png','d4到e6索引27→44',{s:INK,'e6':G},{s:'27','e6':'44'},'2×8 + 1 = 17',[(s,'e6')])
fig('两格横移和一格竖移也一样','07-shift10.png','d4→f5偏移10与d4→b5偏移6',{s:INK,'f5':G,'b5':B},{s:'27','f5':'37','b5':'33'},'右2上1：+10；左2上1：+6',[(s,'f5'),(s,'b5')])
i,d=c(730,'八个方向，八次移位，再取并集')
for j,(dx,dy) in enumerate(dirs):
 y=125+j*65
 t(d,(45,y),f'{dx:+d}列  {dy:+d}行',36);t(d,(300,y),f'{8*dy+dx:+d} 位',36,G);t(d,(550,y),{1:'去H列',2:'去G/H列',-1:'去A列',-2:'去A/B列'}[dx],36,B)
t(d,(425,695),'左移为正，右移为负；结果用 OR 合并',36,INK,'ms');save(i,'08-directions.png','8种方向偏移与来源屏蔽完整表')
corner='a1';cd=squares(attacks(bit(corner)));fig('角落的马只有两个几何落点','09-corner.png','a1掩码运算输出b3和c2',{**dict.fromkeys(cd,G),corner:INK},{corner:'N'},'a1 → b3、c2；没有跨行错误')
counts={sq(n):attacks(1<<n).bit_count() for n in range(64)}
fig('逐个检验64个起始格','10-counts.png','全部64格几何落点计数热图',{s:('#467c64' if n==8 else '#9ac5aa' if n>=4 else '#efc4ad') for s,n in counts.items()},counts,'角落2格，靠边变少，中心最多8格')
own={'b3','f5'};enemy={'e6','e2'}
pseudo=set(dest)-own
fig('自己人的格子不能去','11-occupancy.png','d4几何落点减去己方占据格，余6格，敌方落点可捕获',{**dict.fromkeys(pseudo,G),**dict.fromkeys(enemy,B),**dict.fromkeys(own,O),s:INK},{s:'N',**dict.fromkeys(own,'己'),**dict.fromkeys(enemy,'敌')},'绿色/蓝色：候选；橙色：排除')
v2=bit('f4');d2=set(squares(attacks(v2)));both=set(dest)&d2;union=set(dest)|d2
fig('两匹马一起计算攻击格的并集','12-union.png','d4与f4的攻击集合，重复格被OR合并',{**dict.fromkeys(dest,G),**dict.fromkeys(d2,B),**dict.fromkeys(both,O),s:INK,'f4':INK},{s:'N','f4':'N'},f'绿d4、蓝f4、橙共同；合计{len(union)}格')
i,d=c(850,'被牵制的马可能一格也走不了')
board(d,{**dict.fromkeys(dest,'#f4d58d'),s:INK,'d1':INK,'d8':O,'h8':O},{s:'N','d1':'K','d8':'R','h8':'K'})
for p,q in [('d8','d4'),('d4','d1')]:
 x,y=center(p);xx,yy=center(q);a(d,(x,y+33),(xx,yy-34),O,5)
t(d,(425,748),'黑底：白方 N/K；橙底：黑方 R/K',36,INK,'mt')
t(d,(425,796),'黄：马的几何攻击格；橙箭头：车线',36,INK,'mt')
save(i,'13-pin.png','d4白马挡住d8黑车通往d1白王的直线；任意马移动使白王受攻')
photos=[('giant.jpg','Knight_on_chess_board_V%26A_Waterfront.jpg','Nkansahrexford','CC BY-SA 4.0','户外大型国际象棋马'),('medieval.jpg','Chess_Piece_in_the_Form_of_a_Knight_MET_DT225439.jpg','The Metropolitan Museum of Art','CC0 1.0','约1250年英国马棋子')]
for name,src,author,license,role in photos:
 p=P/'originals/photos'/name;im=Image.open(p);meta.append(dict(path=str(p.relative_to(P)),width=im.width,height=im.height,role=role,source='https://commons.wikimedia.org/wiki/File:'+src,author=author,license=license,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(P/'experiment.json').write_text(json.dumps(dict(all_64_match=True,random_1024_match=True,d4=dest,d4_mask=f'{v:016x}',corner=cd,counts=counts,own=sorted(own),enemy=sorted(enemy),pseudo=sorted(pseudo),f4=sorted(d2),overlap=sorted(both),union=sorted(union),offsets=[8*dy+dx for dx,dy in dirs]),ensure_ascii=False,indent=2)+'\n')
