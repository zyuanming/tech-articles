from pathlib import Path
import csv
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).parent;out=P/'assets/images'
r={v['stage']:v for v in csv.DictReader((P/'measurements.csv').open())}
ctrl=list(csv.DictReader((P/'shared-control.csv').open()))
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bg='#f5f1e8';ink='#183748';blue='#1b7185';red='#b54c3a';gold='#b47b22'
def canvas(h):im=Image.new('RGB',(960,h),bg);return im,ImageDraw.Draw(im)
def t(d,x,y,v,size=38,c=ink):
 f=ImageFont.truetype(font,size);b=d.textbbox((x,y),v,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(v,b);d.text((x,y),v,font=f,fill=c)
def save(i,n):i.save(out/n,optimize=True)
def mib(s,k):return int(r[s][k])//1024
# Actual PSS total (region only)
im,d=canvas(900);t(d,30,18,'16 MiB 的数据，fork 后仍只占约 16 MiB',44)
t(d,30,110,'同一匿名映射的父子进程 PSS 合计',39)
groups=[('fork 前',['parent_before_fork']),('刚 fork 后',['parent_after_fork','child_before_write']),('子进程写一半',['child_after_write','parent_after_child_write']),('子进程退出',['parent_after_child_exit'])]
for j,(label,ss) in enumerate(groups):
 y=200+j*145;v=sum(mib(s,'pss_kib')for s in ss);t(d,30,y+15,label,37);d.rounded_rectangle((345,y,345+v*21,y+85),radius=6,fill=red if j==2 else blue);t(d,355+v*21,y+18,str(v),43)
t(d,35,810,'单位 MiB；仅数据页，不含进程其它开销。',36)
save(im,'actual-pss.png')
# hypothetical pages shared, separate virtual maps
im,d=canvas(860);t(d,30,18,'两个地址空间，可以指向同一批数据页',45)
for j,(label,y) in enumerate([('父进程虚拟页',145),('物理数据页',390),('子进程虚拟页',635)]):
 t(d,35,y+12,label,38)
 for k in range(4):
  x=335+k*145
  d.rounded_rectangle((x,y,x+123,y+115),radius=8,fill=blue if j==1 else '#e0e8e6',outline=ink,width=3);t(d,x+37,y+31,'ABCD'[k],50,'white' if j==1 else ink)
for k in range(4):
 x=335+k*145+61;d.line((x,260,x,390),fill=blue,width=6);d.line((x,505,x,635),fill=blue,width=6)
t(d,35,800,'示意：父子映射各自独立，底层数据页共享。',36)
save(im,'shared-mappings.png')
# write one page
im,d=canvas(1010);t(d,30,18,'子进程写一页，才为这一页建立私有副本',44)
t(d,35,130,'父进程',42);t(d,35,685,'子进程',42)
for j,y in enumerate([135,690]):
 for k in range(3):
  x=320+k*185;d.rounded_rectangle((x,y,x+145,y+100),radius=8,fill='#e4eae6',outline=ink,width=3);t(d,x+42,y+21,'ABC'[k],50)
# parent A, B, C; child A, B', C
for k,name in enumerate(['A','B','C']):
 x=320+k*185;d.rounded_rectangle((x,405,x+145,525),radius=9,fill=blue);t(d,x+44,430,name,53,'white')
 d.line((x+70,235,x+70,405),fill=blue,width=6)
 if k!=1:d.line((x+70,525,x+70,690),fill=blue,width=6)
d.rounded_rectangle((505,551,650,653),radius=9,fill=red);t(d,548,569,"B′",53,'white');d.line((575,653,575,690),fill=red,width=6)
t(d,35,525,'发生写入',37,red);d.line((210,576,500,602),fill=red,width=6)
t(d,35,875,'A、C保持共享；B及B′现在各自独占。',42)
t(d,35,945,'原理示意；数据页粒度取决于系统与映射。',36)
save(im,'cow-page.png')
# real content and measured metrics
im,d=canvas(775);t(d,30,18,'写完后，两边看到的数据值不同',46)
for j,(lab,s,col) in enumerate([('父进程','parent_after_child_write',blue),('子进程','child_after_write',red)]):
 x=32+j*464;d.rounded_rectangle((x,140,x+430,620),radius=16,fill='#e7e9e0');t(d,x+22,163,lab,49,col)
 t(d,x+22,250,'首字节：'+r[s]['first_byte'],48,col)
 t(d,x+22,335,'中点字节：'+r[s]['mid_byte'],43)
 t(d,x+22,430,'私有脏页：'+str(mib(s,'private_dirty_kib'))+' MiB',37)
 t(d,x+22,505,'共享脏页：'+str(mib(s,'shared_dirty_kib'))+' MiB',37)
t(d,35,690,'本次原始值为42；子进程只改前一半页面的首字节。',36)
save(im,'real-values.png')
# PSS formula current partition
im,d=canvas(960);t(d,30,18,'RSS 为什么会重复计算共享页？',47)
for j,(label,x,col) in enumerate([('父进程独占',35,blue),('共同引用',345,gold),('子进程独占',655,red)]):
 t(d,x,135,label,39,col);d.rounded_rectangle((x,215,x+270,370),radius=10,fill=col);t(d,x+45,260,'8 MiB',56,'white')
t(d,35,460,'父 RSS：8 + 8 = 16 MiB',43,blue)
t(d,35,530,'父 PSS：8 + 8÷2 = 12 MiB',43,blue)
t(d,35,620,'子 RSS：8 + 8 = 16 MiB',43,red)
t(d,35,690,'子 PSS：8 + 8÷2 = 12 MiB',43,red)
t(d,35,805,'合计 PSS：12 + 12 = 24 MiB',46)
t(d,35,890,'分摊值对应本例实际测量；不是整机内存统计。',36)
save(im,'pss-accounting.png')
# actual bytes vs pages
im,d=canvas(720);t(d,30,18,'前一半数据页，每页只改一个字节',46)
for j,(label,num,col) in enumerate([('真正写入的字节','2,048 B',red),('新增驻留数据页（PSS 合计增量）','8 MiB',blue)]):
 y=130+j*226;d.rounded_rectangle((30,y,930,y+185),radius=12,fill='#e4e9df')
 t(d,55,y+15,label,42);t(d,55,y+80,num,64,col)
t(d,35,620,'2,048 个 4 KiB 页，每页一个字节。',43)
save(im,'page-granularity.png')
# actual separate control
im,d=canvas(850);t(d,30,18,'私有映射与共享映射，语义不一样',46)
for j,(name,label,col) in enumerate([('MAP_PRIVATE','私有匿名映射',blue),('MAP_SHARED','共享匿名映射',red)]):
 x=32+j*464;d.rounded_rectangle((x,150,x+430,680),radius=16,fill='#e6e9e0')
 t(d,x+20,172,name,41,col);t(d,x+20,245,label,37);t(d,x+20,345,'子写入后：77',43)
 val=next(v['first_byte'] for v in ctrl if v['mapping']==name and v['stage']=='parent_after_child_exit')
 t(d,x+20,460,'父读取：'+val,51,col);t(d,x+20,570,'子进程已退出',36)
t(d,35,765,'另一组真实实验：同样初值42，子进程改为77。',36)
save(im,'shared-control.png')
