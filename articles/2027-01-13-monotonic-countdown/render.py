from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json
R=Path(__file__).resolve().parent;OUT=R/'assets/images'
S=json.loads((R/'simulations.json').read_text());A=json.loads((R/'actual-clock.json').read_text())
BG='#f6f3eb';INK='#173345';BLUE='#27729e';TEAL='#14806e';ORANGE='#c25f26';PALE='#e1e7e7';WHITE='#ffffff'
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def t(d,p,s,sz=36,c=INK,anchor=None):d.text(p,str(s),font=ImageFont.truetype(F,sz),fill=c,anchor=anchor)
def new(h,title):
 im=Image.new('RGB',(960,h),BG);d=ImageDraw.Draw(im);t(d,(45,30),title,46);return im,d
def box(d,b,c=WHITE):d.rounded_rectangle(b,15,fill=c,outline='#bfcbca',width=2)
def save(im,n):im.save(OUT/(n+'.png'),optimize=True)
def graph(case,fn,title,xmax,notes):
 im,d=new(980,title);r=S[case]['rows'];l,top,w,h=105,220,745,460;bottom=top+h
 for y in [0,2,4,6,8,10,12]:
  yy=bottom-h*y/12;d.line((l,yy,l+w,yy),fill=PALE,width=3);t(d,(l-16,yy),y,36,anchor='rm')
 for x in range(0,xmax+1,2):
  xx=l+w*x/xmax;t(d,(xx,bottom+48),x,36,anchor='mm')
 d.line((l,top,l,bottom,l+w,bottom),fill=INK,width=4)
 t(d,(l,153),'剩余时间 / 秒',38)
 t(d,(480,804),'模型经过时间 / 秒',38,anchor='mm')
 xx=l+w*4/xmax;d.line((xx,top,xx,bottom),fill='#bbb6a6',width=3)
 for k,col in [('wall_remaining',ORANGE),('mono_remaining',BLUE)]:
  pts=[(l+w*z['real']/xmax,bottom-h*z[k]/12) for z in r]
  d.line(pts,fill=col,width=8)
  for x,y in pts:d.ellipse((x-6,y-6,x+6,y+6),fill=col)
 t(d,(55,102),'── 日历时钟',36,ORANGE);t(d,(500,102),'── 单调时钟',36,BLUE)
 t(d,(480,885),notes,38,anchor='mm')
 t(d,(480,940),'时钟注入回放 · 无实际等待',36,anchor='mm')
 save(im,fn)
graph('back','back','时间回拨 6 秒，倒计时变长',16,'日历第 16 秒归零，单调第 10 秒归零')
graph('forward','forward','时间前拨 6 秒，倒计时提前结束',10,'日历第 4 秒归零，单调第 10 秒归零')
im,d=new(900,'模型中的同一时刻：第 4 秒')
for i,z in enumerate(S['back']['rows'][2:4]):
 y=145+i*340;box(d,(55,y,905,y+305))
 t(d,(85,y+24),'拨慢前' if i==0 else '拨慢后',42)
 t(d,(85,y+102),f'日历读数 {z["wall"]}    单调读数 {z["mono"]}',42)
 t(d,(85,y+180),f'日历剩余 = 10 − ({z["wall"]} − 100) = {z["wall_remaining"]}',39,ORANGE)
 t(d,(85,y+245),f'单调剩余 = 10 − ({z["mono"]} − 0) = {z["mono_remaining"]}',39,BLUE)
t(d,(480,852),'模型时刻不变，仅注入日历偏移',39,anchor='mm');save(im,'jump')
im,d=new(950,'真实读取两个系统时钟')
t(d,(52,108),f'Python {A["python"]} · {A["system"]}',40)
for i,(k,label) in enumerate([('time','日历时钟'),('monotonic','单调时钟')]):
 ci=A['clock_info'][k];y=195+i*340;box(d,(55,y,905,y+298))
 t(d,(85,y+20),f'{label}  {k}()',42,ORANGE if i==0 else BLUE)
 impl=ci['implementation'].split('(')[1].split(')')[0]
 t(d,(85,y+95),impl,40)
 t(d,(85,y+167),f'不倒退：{"是" if ci["monotonic"] else "否"}   可突变调整：{"是" if ci["adjustable"] else "否"}',38)
 t(d,(85,y+236),f'标称分辨率：{ci["resolution"]*1e9:g} ns',38)
t(d,(480,880),'API 属性读取 · 非测量精度',36,anchor='mm');save(im,'clock-info')
im,d=new(820,'真实读取：短时间内两钟很接近')
t(d,(52,105),'请求每次 sleep 100 ms，累计读数 / ms',37)
for x,lab in [(155,'样本'),(470,'日历差值'),(787,'单调差值')]:t(d,(x,205),lab,39,anchor='mm')
for z in A['samples']:
 y=270+z['i']*91;box(d,(53,y,907,y+72));t(d,(155,y+36),z['i'],39,anchor='mm')
 t(d,(470,y+36),f'{z["wall_elapsed_ns"]/1e6:.3f}',39,ORANGE,anchor='mm');t(d,(787,y+36),f'{z["mono_elapsed_ns"]/1e6:.3f}',39,BLUE,anchor='mm')
t(d,(480,790),'顺序取样；未调整系统时钟',36,anchor='mm');save(im,'actual')
im,d=new(1100,'回调迟到，不能只减一次')
t(d,(60,117),'剩余秒数（起始 10 秒）',38)
for x,lab in [(150,'模型时刻 / 秒'),(480,'每回调减 1'),(790,'按截止时刻')]:t(d,(x,200),lab,37,anchor='mm')
for i,z in enumerate(S['delayed']):
 y=265+i*105;box(d,(52,y,908,y+81),'#fff4e7' if z['real']==6 else WHITE)
 for x,val,col in [(150,z['real'],INK),(480,z['callback_decrement'],ORANGE),(790,z['deadline'],BLUE)]:t(d,(x,y+41),val,43,col,anchor='mm')
t(d,(480,940),'第 2 秒后，下一次回调在第 6 秒',37,anchor='mm')
t(d,(480,1008),'第 10 秒：按次数仍剩 5 秒，按截止为 0',37,anchor='mm');save(im,'callbacks')
im,d=new(1090,'系统休眠的五秒算不算？')
t(d,(52,111),'假设第 2 秒入睡，第 7 秒醒来',39)
x=58;y=190;scale=56
for a,b,col,lab in [(0,2,BLUE,'清醒'),(2,7,PALE,'休眠 5 秒'),(7,15,BLUE,'清醒')]:
 d.rectangle((x+a*scale,y,x+b*scale,y+70),fill=col)
 t(d,(x+(a+b)*scale/2,y+35),lab,36,WHITE if col==BLUE else INK,anchor='mm')
for v in [0,2,7,15]:t(d,(x+v*scale,y+107),v,36,anchor='mm')
for x,lab in [(145,'模型秒数'),(480,'包含休眠剩余'),(790,'不含休眠剩余')]:t(d,(x,385),lab,37,anchor='mm')
for i,z in enumerate(S['suspend']):
 y=443+i*103;box(d,(53,y,907,y+80),'#fff4e7' if z['real']==10 else WHITE)
 for x,val,col in [(145,z['real'],INK),(480,z['continuous_remaining'],TEAL),(790,z['awake_remaining'],BLUE)]:t(d,(x,y+40),val,43,col,anchor='mm')
t(d,(480,1017),'纯函数模型 · 非实际设备休眠',38,anchor='mm');save(im,'suspend')
meta=[]
for p in sorted(OUT.glob('*.png')):
 with Image.open(p) as im:im.load();meta.append(dict(path='assets/images/'+p.name,width=im.width,height=im.height,min_font_px=36,identity='真实系统采样数据图' if p.stem in ('clock-info','actual') else '实际运行的确定性注入数据图，不是实机回拨/挂起'))
(R/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
