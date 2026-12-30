"""Draw conceptual backing-store diagrams from actual Go results.json."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent
R=json.loads((P/'results.json').read_text())
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
INK='#183047'; BLUE='#176b91'; GREEN='#22785d'; RED='#b73935'; ORANGE='#a96524'; GRAY='#586976'; PALE='#eef3f6'
W=800
meta=[]
def font(size): return ImageFont.truetype(FONT,size)
def create(i,title,height,role):
 global im,d
 im=Image.new('RGB',(W,height),'#ffffff');d=ImageDraw.Draw(im)
 t(36,24,title,38,INK)
 meta.append(dict(path=f'assets/{i:02}.png',width=W,height=height,role=role,type='原创结构示意及真实运行结果',minimum_font_px=28))
def t(x,y,s,size=32,color=INK,anchor='lt'):
 d.text((x,y),str(s),font=font(size),fill=color,anchor=anchor)
def line(x1,y1,x2,y2,col=GRAY,width=4):
 d.line((x1,y1,x2,y2),fill=col,width=width)
def arrow(x1,y1,x2,y2,col=GRAY):
 import math
 line(x1,y1,x2,y2,col,5)
 a=math.atan2(y2-y1,x2-x1)
 d.polygon([(x2,y2),(x2-16*math.cos(a-.46),y2-16*math.sin(a-.46)),(x2-16*math.cos(a+.46),y2-16*math.sin(a+.46))],fill=col)
def cells(vals,x,y,step=132,high=76,cols=None,labels=False):
 for j,v in enumerate(vals):
  c=(cols or {}).get(j,BLUE)
  d.rounded_rectangle((x+j*step,y,x+(j+1)*step-6,y+high),radius=10,fill='#f2f5f7',outline=c,width=4)
  t(x+j*step+(step-6)/2,y+high/2,v,37,c,'mm')
  if labels: t(x+j*step+(step-6)/2,y-13,j,28,GRAY,'ms')
def bracket(x1,x2,y,s,col):
 line(x1,y-10,x1,y,col);line(x1,y,x2,y,col);line(x2,y-10,x2,y,col);t((x1+x2)/2,y+10,s,30,col,'mt')
def arr(x,y,label,vals,step=112,cols=None):
 t(x,y+36,label,30,INK,'lm');cells(vals,x+176,y,step=step,cols=cols)
def tag(x,y,s,c=BLUE):
 d.rounded_rectangle((x,y,x+310,y+60),radius=10,fill=PALE);t(x+155,y+30,s,30,c,'mm')
def save(i):
 dest=P/'assets'/f'{i:02}.png';im.save(dest,optimize=True)
 with Image.open(dest) as check:check.load();assert check.size==(W,meta[-1]['height'])
def numstr(xs):return '['+','.join(map(str,xs))+']'
A=R['reuse']['before']['array'];reuse=R['reuse']['after'];limited=R['limited']['after']
assert A==[10,20,30,40] and reuse['right']==[99,40] and limited['right']==[30,40]
# 01 actual results, split into 2 rows (mobile friendly)
create(1,'同样追加 99，右边却不同',454,'实际 Go 首屏现象：两组右侧结果')
for y,key,col in [(104,'reuse',RED),(254,'limited',GREEN)]:
 v=R[key]['after'];t(40,y,('left := a[:2]' if key=='reuse' else 'left := a[:2:2]'),32,INK)
 t(40,y+46,'out',30,GRAY);cells(v['out'],130,y+37,step=100,high=64)
 t(458,y+46,'right',30,GRAY);cells(v['right'],570,y+37,step=95,high=64,cols={0:col})
t(40,412,'实际输出 · 每组从同一初始数组开始',28,GRAY);save(1)
create(2,'数组赋值：复制的是整数',350,'数组赋值值语义与独立存储')
v=R['array_copy'];arr(40,104,'a',v['a']);arr(40,218,'b',v['b'],cols={0:GREEN});t(40,314,'b[0] = 77；a 的元素不变',28,GRAY);save(2)
create(3,'两个切片，看同一个数组',350,'一份底层数组上的两个视图')
cells(A,102,158,step=150,labels=True);bracket(102,396,249,'left = '+numstr(R['reuse']['before']['left']),BLUE);bracket(402,696,249,'right = '+numstr(R['reuse']['before']['right']),GREEN)
t(40,312,'两个切片指向各自的起始元素',28,GRAY);save(3)
create(4,'容量是从起点向后数',450,'以不同起点解释 len 和 cap 的区别')
cells(A,102,108,step=150)
bracket(102,396,203,'left 长度 '+str(R['reuse']['before']['left_len']),BLUE)
bracket(102,696,280,'left 容量 '+str(R['reuse']['before']['left_cap']),ORANGE)
bracket(402,696,368,'right 长度、容量均为 '+str(R['reuse']['before']['right_cap']),GREEN);save(4)
create(5,'下标访问 ≠ 重新切片',400,'实际越界 panic 与重新切片')
t(40,108,'left[2]',35,INK);tag(300,97,'运行时 panic',RED)
t(40,205,'left[:3]',35,INK);cells(R['bounds']['reslice'],300,194,step=140,high=65,cols={2:GREEN})
t(40,300,'限容量后：left[:3]',33,INK);t(430,303,'仍会 panic',32,RED)
save(5)
create(6,'写入的是数组下标 2',390,'append 首次写入的位置及旧right起点')
cells(A,102,140,step=150,labels=True);arrow(471,86,471,131,RED);t(500,86,'99',36,RED)
cells(reuse['array'],102,267,step=150,cols={2:RED})
arrow(745,182,745,260,GRAY);t(40,351,'旧 right 的首项恰好位于此处',28,GRAY);save(6)
create(7,'起点相同，长度可以不同',450,'原切片值未更新而返回切片变长')
cells(reuse['array'],102,125,step=150,cols={2:RED})
bracket(102,396,225,'left  len='+str(reuse['left_len']),BLUE)
bracket(102,546,306,'out  len='+str(reuse['out_len']),GREEN)
t(40,387,'两者 cap='+str(reuse['out_cap'])+'；指向同一个首元素',31,GRAY);save(7)
create(8,'容量限制在前两个元素',395,'完整切片表达式容量边界')
cells(A,102,140,step=150,labels=True)
bracket(102,396,235,'len=2  cap=2',GREEN)
line(399,113,399,224,RED,6);arrow(510,286,406,222,RED);t(520,270,'容量边界',28,RED)
t(40,346,'后两个位置不属于 left 的容量范围',28,GRAY);save(8)
create(9,'装不下，追加到新存储',460,'容量不足时复制旧前缀并追加')
t(40,102,'旧数组',30);cells(limited['array'],102,151,step=150)
for x in (174,324):arrow(x,238,x,289,GREEN)
t(40,260,'复制',28,GREEN)
t(40,326,'新',30);cells(limited['out'],102,305,step=150,cols={2:RED})
t(570,303,'…',38,GRAY)
t(40,413,'新切片 cap ≥ len：此处实际 cap='+str(limited['out_cap']),30,GRAY);save(9)
create(10,'限制容量并不会禁止写入',330,'限容量的共享前缀，append前修改')
v=R['limited_prefix'];t(40,100,'left[0] = 77',35,RED);arrow(174,143,174,170,RED);cells(v['array'],102,180,step=150,cols={0:RED});t(40,275,'实际 a 的第一个数已经改变',28,GRAY);save(10)
create(11,'追加之后再写 out[0]',540,'前缀修改在复用与分配路径的差异')
for y,key,col in [(100,'reuse',RED),(330,'limited',GREEN)]:
 v=R[key]['write_out'];t(40,y,'普通切片' if key=='reuse' else '限容量切片',32,col)
 arr(40,y+42,'a',v['array'],step=125,cols={0:col});arr(40,y+120,'out',v['out'],step=125,cols={0:RED})
save(11)
create(12,'容量边界：一次追加 2 或 3 个',495,'实际多值append恰好装满或超出')
for y,key,col in [(100,'fits',RED),(305,'exceeds',GREEN)]:
 v=R[key];t(40,y,'总长 '+str(v['out_len'])+'：'+('复用' if v['same_first'] else '新存储'),32,col)
 t(40,y+54,'a',30);cells(v['array'],102,y+39,step=133,cols={2:col,3:col});t(40,y+127,'right = '+numstr(v['right']),29,col)
save(12)
create(13,'copy：复制到另一段存储',360,'make+copy实验与复制数量')
v=R['copy'];arr(40,100,'原 a',v['array'],step=125);arr(40,230,'新 b',v['b'],step=125,cols={0:GREEN})
t(510,247,'copy 返回 '+str(v['n']),30,GRAY);save(13)
create(14,'复制指针，不复制所指整数',506,'浅复制指针槽和目标地址关系')
for y,title in [(91,'复制完成后'),(302,'修改目标，再改 b[0] 指向')]:
 t(40,y,title,30,INK)
# separate pointer slots, both initially point to x
tag(55,137,'a[0]',BLUE);tag(435,137,'b[0]',GREEN)
arrow(210,197,365,243,BLUE);arrow(590,197,435,243,GREEN)
t(400,260,'x = 10',34,INK,'mm')
tag(55,348,'a[0]',BLUE);tag(435,348,'b[0]',GREEN)
arrow(210,408,210,443,BLUE);arrow(590,408,590,443,GREEN)
t(210,472,'x = '+str(R['pointer_copy']['a_value']),34,BLUE,'mm');t(590,472,'z = '+str(R['pointer_copy']['b_value']),34,GREEN,'mm');save(14)
create(15,'返回值改变的是切片长度',550,'函数忽略和接收append结果的两次实测')
for y,key,col in [(105,'ignored',RED),(330,'assigned',GREEN)]:
 v=R['returned'][key];t(40,y,'_ = add(s)' if key=='ignored' else 's = add(s)',34,col)
 arr(40,y+42,'a',v['array'],step=125,cols={2:RED})
 arr(40,y+120,'s  len='+str(v['len']),v['s'],step=125,cols={2:GREEN})
save(15)
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print('Generated',len(meta),'figures')
