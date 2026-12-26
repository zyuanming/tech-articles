from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).parent;r=json.loads((root/'measurements.json').read_text());out=root/'assets/images';FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
bg='#f7f3e8';ink='#1a3342';blue='#1c6d82';red='#bc4d38';gray='#dfe6e1';amber='#c38634'
def canvas(h):i=Image.new('RGB',(960,h),bg);return i,ImageDraw.Draw(i)
def label(d,x,y,s,size=38,color=ink):
 f=ImageFont.truetype(FONT,size);b=d.textbbox((x,y),s,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(s,b)
 d.text((x,y),s,font=f,fill=color)
def save(i,n):i.save(out/n,optimize=True)
i,d=canvas(850);label(d,35,18,'16 个提交，Git 只另外测试了 4 个',44)
label(d,35,110,'已确认端点：v01 正常，v16 失败',38)
d.rounded_rectangle((30,190,930,650),radius=16,fill='#142a36')
for j,case in enumerate(r['tests']):
 label(d,65,215+j*86,case['line'],35,'#ffb0a2' if case['bad'] else '#a9e2c2')
label(d,65,575,'first bad: '+r['found'][:7]+' (v11)',40,'white')
label(d,35,735,'实际日志摘录，非真实项目代码或截图。',36)
save(i,'actual-run.png')
i,d=canvas(600);label(d,35,20,'要检查的错误：下标 4 超出宽度 4',43)
for j in range(5):
 x=65+j*165;d.rounded_rectangle((x,160,x+140,300),radius=10,fill=blue if j<4 else '#f4ddd4',outline=ink,width=3)
 label(d,x+53,199,str(j),53,'white' if j<4 else red)
label(d,65,350,'格号 0、1、2、3 都是有效位置。',42)
label(d,65,430,'x = 4 应返回 False（不在范围内）。',40,red)
save(i,'bug.png')
def timeline(d,y,good,bad,probe=None):
 x0=50;step=54
 for n in range(1,17):
  x=x0+(n-1)*step;col=blue if n==good else red if n==bad else gray
  d.rounded_rectangle((x,y,x+47,y+72),radius=5,fill=col,outline=amber if n==probe else ink,width=5 if n==probe else 1)
  label(d,x+2,y+12,str(n),33,'white' if n in (good,bad) else ink)
 # candidate first bad in (good,bad]
 a=x0+good*step;b=x0+(bad-1)*step+47
 d.line((a,y+95,b,y+95),fill=amber,width=5);d.line((a,y+85,a,y+105),fill=amber,width=4);d.line((b,y+85,b,y+105),fill=amber,width=4)
def statefig(name,steps):
 height=690 if len(steps)==2 else 920;i,d=canvas(height);label(d,30,18,'候选范围怎样一步步缩小',47)
 for j,(name,g,b,n) in enumerate(steps): 
  y=120+j*230;label(d,35,y,name,40);timeline(d,y+75,g,b,n)
 label(d,35,height-105,'蓝：正常端点  红：失败端点',35)
 label(d,35,height-53,'橙线：候选范围  橙框：下一次测试',35)
 save(i,namepath)
# row labels dynamic from actual results
namepath='rounds-1.png'
statefig(namepath,[('起点：v01 正常，v16 失败',1,16,8),('v08 正常：范围变为 v09～v16',8,16,12),('v12 失败：范围变为 v09～v12',8,12,10)])
namepath='rounds-2.png'
statefig(namepath,[('v10 正常：范围只剩 v11、v12',10,12,11),('v11 失败：只剩 v11',10,11,None)])
# difference shown actual code
i,d=canvas(620);label(d,35,18,'第 11 版：grid.py 的条件多了一个等号',44)
d.rounded_rectangle((35,125,925,475),radius=14,fill='#142a36')
for j,line in enumerate([s for s in r['diff'].splitlines() if s.startswith(' def') or s.startswith('-    ') or s.startswith('+    ')]):
 label(d,60,165+j*83,line,34,'#f0b7b0' if line.startswith('-') else '#a9e2c2' if line.startswith('+') else 'white')
label(d,35,515,'左边界不变，右边界误把下标 4 纳入。',38)
save(i,'actual-diff.png')
i,d=canvas(620);label(d,35,18,'自动测试脚本必须区分三类结果',45)
for j,(code,text,col) in enumerate([('0','目标错误未出现',blue),('1','目标错误出现',red),('125','当前版本无法测定',amber)]):
 y=125+j*150;d.rounded_rectangle((45,y,245,y+94),radius=10,fill=col);label(d,90,y+15,code,45,'white');label(d,300,y+14,text,43)
save(i,'exit-codes.png')
# a model counterexample not actual run
i,d=canvas(590);label(d,35,20,'回归曾被修复又出现，二分会偏离',44)
for j,bad in enumerate([0,0,1,1,0,0,1,1]):
 x=65+j*105;y=180;col=red if bad else blue
 d.rounded_rectangle((x,y,x+85,y+100),radius=8,fill=col);label(d,x+25,y+27,str(j+1),40,'white')
label(d,45,340,'第 3 版第一次失败，第 5 版修复。',41)
label(d,45,425,'第 7 版又失败：不能假定只有一次转变。',38)
label(d,45,520,'蓝：正常  红：失败（示意，非本次实测）',35)
save(i,'nonmonotonic.png')
