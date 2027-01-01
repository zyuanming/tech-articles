"""Exact toy RGBA8 + depth tile renderer and attachment payload accounting, no GPU device tests."""
from pathlib import Path
from dataclasses import dataclass
import os,math,json,platform
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('TILE_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
CLEAR=(20,20,20,255);FAR=100
def integer(x,lo,hi,name):
    if isinstance(x,(bool,np.bool_)) or not isinstance(x,(int,np.integer)):raise ValueError(name)
    x=int(x)
    if not lo<=x<=hi:raise ValueError(name)
    return x
@dataclass(frozen=True)
class Frame:
    width:int
    height:int
    color:tuple
    depth:tuple
def checked(w,h,t,draws,loads,stores,back,memoryless):
    w=integer(w,1,64,'width');h=integer(h,1,64,'height');t=integer(t,1,64,'tile side')
    if type(draws) not in (list,tuple):raise ValueError('draw sequence')
    clean=[]
    for row in draws:
      if type(row) not in (list,tuple) or len(row)!=9:raise ValueError('draw shape')
      x0,y0,x1,y1=[integer(x,-128,128,'rect') for x in row[:4]]
      if x1<=x0 or y1<=y0:raise ValueError('nonempty rectangle')
      z=integer(row[4],0,99,'depth');rgb=tuple(integer(x,0,255,'channel') for x in row[5:8]);a=integer(row[8],1,255,'alpha')
      clean.append((x0,y0,x1,y1,z,rgb,a))
    if type(loads) not in (list,tuple) or len(loads)!=2 or any(type(x) is not str or x not in ('clear','load','dontCare') for x in loads):raise ValueError('load actions')
    if type(stores) not in (list,tuple) or len(stores)!=2 or any(type(x) is not str or x not in ('store','dontCare') for x in stores):raise ValueError('store actions')
    if type(memoryless) not in (list,tuple) or len(memoryless)!=2 or any(type(x) is not bool for x in memoryless):raise ValueError('memoryless flags')
    for i in range(2):
      if memoryless[i] and (loads[i]=='load' or stores[i]=='store'):raise ValueError('memoryless cannot load/store')
    if back is None:back=Frame(w,h,(None,)*(w*h),(None,)*(w*h))
    if type(back) is not Frame or type(back.width) is not int or type(back.height) is not int or back.width!=w or back.height!=h or type(back.color) is not tuple or type(back.depth) is not tuple or len(back.color)!=w*h or len(back.depth)!=w*h:raise ValueError('backing shape')
    for col in back.color:
      if col is not None and (type(col) is not tuple or len(col)!=4 or any(type(v)is not int or not 0<=v<=255 for v in col) or col[3]!=255):raise ValueError('backing color')
    for dep in back.depth:
      if dep is not None and (type(dep)is not int or not 0<=dep<=100):raise ValueError('backing depth')
    return w,h,t,clean,tuple(loads),tuple(stores),back
def blend(rgb,src,a):return tuple((a*x+(255-a)*y+127)//255 for x,y in zip(src,rgb[:3]))+(255,)
def initval(back,load,default,i):
    return default if load=='clear' else back[i] if load=='load' else None
def render(w,h,t,draws,loads=('clear','clear'),stores=('store','dontCare'),back=None,memoryless=(False,False)):
    w,h,t,ds,loads,stores,back=checked(w,h,t,draws,loads,stores,back,memoryless)
    outc=[None]*(w*h);outd=[None]*(w*h);bins=[];coverage=np.zeros((h,w),int);passed=np.zeros((h,w),int)
    stats={'tests':0,'opaque_pass':0,'transparent_pass':0,'depth_fail':0,'load_color':0,'load_depth':0,'store_color':0,'store_depth':0}
    for ty in range(0,h,t):
     for tx in range(0,w,t):
      rx=min(w,tx+t);by=min(h,ty+t)
      ids=[i for i,(x0,y0,x1,y1,z,rgb,a) in enumerate(ds) if x0<rx and tx<x1 and y0<by and ty<y1]
      bins.append({'rect':[tx,ty,rx,by],'draws':ids})
      locc={};locd={}
      for y in range(ty,by):
       for x in range(tx,rx):
        i=y*w+x;locc[x,y]=initval(back.color,loads[0],CLEAR,i);locd[x,y]=initval(back.depth,loads[1],FAR,i)
      stats['load_color']+=4*len(locc)*(loads[0]=='load');stats['load_depth']+=4*len(locd)*(loads[1]=='load')
      for j in ids:
       x0,y0,x1,y1,z,rgb,a=ds[j]
       for y in range(max(ty,y0),min(by,y1)):
        for x in range(max(tx,x0),min(rx,x1)):
         k=x,y;coverage[y,x]+=1;stats['tests']+=1
         if locd[k] is None:raise ValueError('undefined depth read')
         if z>=locd[k]:stats['depth_fail']+=1;continue
         passed[y,x]+=1
         if a==255:locc[k]=rgb+(255,);locd[k]=z;stats['opaque_pass']+=1
         else:
          if locc[k] is None:raise ValueError('undefined destination blend read')
          locc[k]=blend(locc[k],rgb,a);stats['transparent_pass']+=1
      for (x,y),v in locc.items():
        i=y*w+x
        if stores[0]=='store':outc[i]=v
        if stores[1]=='store':outd[i]=locd[x,y]
      stats['store_color']+=4*len(locc)*(stores[0]=='store');stats['store_depth']+=4*len(locd)*(stores[1]=='store')
    stats['logical_attachment_external_bytes']=sum(stats[x] for x in ['load_color','load_depth','store_color','store_depth'])
    return Frame(w,h,tuple(outc),tuple(outd)),stats,bins,coverage,passed
def oracle(w,h,draws,loads=('clear','clear'),stores=('store','dontCare'),back=None):
    # Independent pixel-first draw-order loop; no spatial bins, no shared blend implementation.
    if back is None:back=Frame(w,h,(None,)*(w*h),(None,)*(w*h))
    c=[];d=[];nt=op=tp=fail=0
    for y in range(h):
     for x in range(w):
        i=y*w+x;color=CLEAR if loads[0]=='clear' else back.color[i] if loads[0]=='load' else None;depth=FAR if loads[1]=='clear' else back.depth[i] if loads[1]=='load' else None
        for x0,y0,x1,y1,z,rr,gg,bb,a in draws:
          if not(x0<=x<x1 and y0<=y<y1):continue
          nt+=1
          if depth is None:raise ValueError('undefined depth')
          if z>=depth:fail+=1;continue
          if a==255:color=(rr,gg,bb,255);depth=z;op+=1
          else:
            if color is None:raise ValueError('undefined blend')
            vals=[]
            for v,q in zip(color[:3],(rr,gg,bb)):
                # exact integer rounding, independent scalar quotient/remainder
                q0,rem=divmod((255-a)*v+a*q,255);vals.append(q0+int(rem*2>=255))
            color=tuple(vals)+(255,);tp+=1
        c.append(color if stores[0]=='store' else None);d.append(depth if stores[1]=='store' else None)
    return Frame(w,h,tuple(c),tuple(d)),{'tests':nt,'opaque_pass':op,'transparent_pass':tp,'depth_fail':fail}
scene=[(0,0,8,8,8,36,100,150,255),(1,1,6,6,4,220,80,50,255),(3,0,8,4,6,65,170,120,255),(2,3,4,8,2,240,215,70,128)]
f,st,bs,cov,passed=render(8,8,4,scene);assert f==oracle(8,8,scene)[0]
# Uncached direct-to-external comparison: full clear 8B/pixel, test read depth 4B,
# opaque pass color/depth write8, transparent pass destination color read+write8.
direct={'clear':8*64,'depth_reads':4*st['tests'],'opaque_writes':8*st['opaque_pass'],'blend_reads_writes':8*st['transparent_pass']}
direct['total']=sum(direct.values())
allst=render(8,8,4,scene,stores=('store','store'))[1]
snap=[render(8,8,4,scene[:i],stores=('store','store'))[0] for i in range(1,5)]
# second pass: depth clear + smaller opaque rectangle, preserve old color or dontCare.
overlay=[(5,5,8,8,1,205,100,205,255)]
pres,ps,_,_,_=render(8,8,4,overlay,loads=('load','clear'),back=f)
dont,ds,_,_,_=render(8,8,4,overlay,loads=('dontCare','clear'),back=f)
assert pres==oracle(8,8,overlay,loads=('load','clear'),back=f)[0] and dont==oracle(8,8,overlay,loads=('dontCare','clear'),back=f)[0]
assert sum(q is None for q in dont.color)==55
assert render(8,8,4,scene,memoryless=(False,True))[0]==f
full_replacement=render(8,8,4,[scene[0]],loads=('dontCare','clear'),back=f)[0]
assert all(c is not None for c in full_replacement.color)
first_with_depth=render(8,8,4,scene,stores=('store','store'))[0]
late=[(5,5,8,8,7,205,100,205,255)]
keepdepth=render(8,8,4,late,loads=('load','load'),back=first_with_depth)[0]
cleardepth=render(8,8,4,late,loads=('load','clear'),back=first_with_depth)[0]
assert keepdepth.color[5*8+5]!=cleardepth.color[5*8+5]
assert keepdepth==oracle(8,8,late,loads=('load','load'),back=first_with_depth)[0]
# edge case 9x7 tile4, clipping all rectangle to frame
edge,e_stats,e_bins,_,_=render(9,7,4,[(0,0,9,7,2,30,100,200,255)])
assert len(e_bins)==6
# independent randomized tests, partial tiles and multiple passes, exact values and logical traffic counts.
rng=np.random.default_rng(20270102);cases=0;pixel_total=0;passcount=0
for _ in range(200):
  w=int(rng.integers(1,12));h=int(rng.integers(1,12));t=int(rng.integers(1,10))
  dr=[]
  for j in range(int(rng.integers(0,10))):
    x0=int(rng.integers(-3,w));y0=int(rng.integers(-3,h));x1=int(rng.integers(x0+1,w+4));y1=int(rng.integers(y0+1,h+4))
    dr.append((x0,y0,x1,y1,int(rng.integers(0,99)),*rng.integers(0,256,3).tolist(),int(rng.choice([1,64,128,254,255]))))
  a,q,_,_,_=render(w,h,t,dr,stores=('store','store'));b,z=oracle(w,h,dr,stores=('store','store'))
  assert a==b and all(q[k]==z[k] for k in z);assert q['logical_attachment_external_bytes']==8*w*h
  a2,q2,_,_,_=render(w,h,t,dr,loads=('load','load'),stores=('store','dontCare'),back=a)
  b2,z2=oracle(w,h,dr,loads=('load','load'),stores=('store','dontCare'),back=b)
  assert a2==b2 and all(q2[k]==z2[k] for k in z2);assert q2['logical_attachment_external_bytes']==12*w*h
  cases+=1;passcount+=2;pixel_total+=2*w*h
bad=[lambda:render(True,8,4,scene),lambda:render(8,8,0,scene),lambda:render(8,8,4.0,scene),lambda:render(8,8,4,[(0,0,0,1,2,0,0,0,255)]),lambda:render(8,8,4,[(0,0,1,1,2,0,0,0,True)]),lambda:render(8,8,4,[(0,0,1,1,2,256,0,0,255)]),lambda:render(8,8,4,scene,loads=('load','clear'),memoryless=(True,False)),lambda:render(8,8,4,scene,stores=('store','store'),memoryless=(False,True)),lambda:render(8,8,4,scene,loads=('clear','dontCare')),lambda:render(8,8,4,[scene[3]],loads=('dontCare','clear')),lambda:render(8,8,4,scene,back=Frame(8,8,(),())),lambda:render(8,8,4,[],loads=('invalid','clear')),lambda:render(1,1,1,[],back=Frame(True,1,(None,),(None,)))]
reject=0
for fn in bad:
 try:fn()
 except ValueError:reject+=1
 else:raise AssertionError('invalid accepted')
assert render(np.uint64(8),np.int32(8),np.uint64(4),scene)[0]==f
r={'frame':[8,8],'tile':4,'draws':scene,'tiles':bs,'stats':st,'direct_uncached':direct,'both_stored':allst,'coverage':cov.tolist(),'passed':passed.tolist(),'second_pass':{'load':ps,'dontCare':ds,'undefined_pixels':55},'edge_partial':{'bins':e_bins,'stats':e_stats},'oracle':{'scenes':cases,'passes':passcount,'pixels':pixel_total,'invalid_rejected':reject,'unsigned_valid':True,'memoryless_equivalent':True,'complete_dontCare_overwrite':True,'depth_load_differs_from_clear':True}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,2400),BG);self.d=ImageDraw.Draw(self.im);self.box=[];self.sizes=[];self.text(title,44,26,46);self.y=100
    if sub:self.text(sub,44,self.y,34,GRAY);self.y+=72
 def text(self,s,x,y,size=36,c=INK):
    f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),str(s),font=f,anchor='lt');assert b[0]>=0 and b[2]<=W and b[1]>=0 and b[3]<2400,(s,b)
    assert all(b[2]<=a[0] or a[2]<=b[0] or b[3]<=a[1] or a[3]<=b[1] for a in self.box),(s,b)
    self.box.append(b);self.sizes.append(size);self.d.text((x,y),str(s),font=f,fill=c,anchor='lt')
 def line(self,p,c=INK,width=4):self.d.line(p,fill=c,width=width,joint='curve')
 def note(self,s,c=INK):self.text(s,44,self.y,34,c);self.y+=55
 def table(self,heads,rows,widths):
    xs=[40]
    for ww in widths:xs.append(xs[-1]+ww)
    yy=self.y
    for i,a in enumerate(heads):self.text(a,xs[i]+8,yy,34,BLUE)
    yy+=56
    for j,row in enumerate(rows):
      if j%2==0:self.d.rectangle((40,yy-8,920,yy+46),fill='#e8efee')
      for i,a in enumerate(row):self.text(str(a),xs[i]+8,yy,34)
      yy+=61
    self.y=yy+12
 def chart(self,series,ylim,yticks,ticks,xname,yname):
    self.text(yname,44,self.y,34);top=self.y+62;bot=top+430;left=145;right=900;lo,hi=ylim;n=len(series[0][0])
    P=lambda x,y:(int(left+(right-left)*x/(n-1)),int(bot-(bot-top)*(y-lo)/(hi-lo)))
    for a in yticks:
      _,b0=P(0,a);self.line([(left,b0),(right,b0)],PALE,2);self.text(f'{a:g}',30,b0-15,34,GRAY)
    for a in ticks:
      b0,_=P(a,lo);self.text(str(a),b0-15,bot+14,34,GRAY)
    self.line([(left,top),(left,bot),(right,bot)],INK,3)
    for yy,c,l in series:self.line([P(i,v) for i,v in enumerate(yy)],c,5)
    self.y=bot+70;self.text(xname,580,self.y,34);self.y+=56
    for yy,c,l in series:self.line([(44,self.y+17),(110,self.y+17)],c,6);self.text(l,130,self.y,34);self.y+=54
 def save(self,n,role):
    hh=int(self.y+32);assert max(b[3] for b in self.box)<hh
    for b in self.box:assert max(hi-lo for lo,hi in self.im.crop(b).getextrema())>15,(role,b)
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'原创GPU渲染教学及实算图','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
def picture(s,a,label,x=44,width=872):
    s.text(label,x,s.y,36,BLUE);s.y+=55
    a=np.asarray(a);im=Image.fromarray(np.round(np.clip(a,0,1)*255).astype('uint8'))
    h=round(im.height*width/im.width);s.im.paste(im.resize((width,h),Image.Resampling.NEAREST),(x,s.y));s.y+=h+28
def panels(s,items,width=422):
    xx=[44,494]
    hh=0
    for i,(a,label) in enumerate(items):
        s.text(label,xx[i],s.y,34,BLUE)
        a=np.asarray(a);im=Image.fromarray(np.round(np.clip(a,0,1)*255).astype('uint8'))
        h=round(im.height*width/im.width);s.im.paste(im.resize((width,h),Image.Resampling.NEAREST),(xx[i],s.y+55));hh=max(hh,h)
    s.y+=55+hh+30
def gray(a):return np.repeat(np.asarray(a)[...,None],3,-1)

def frame_image(f,undef=(215,207,187,255)):
    return np.array([undef if c is None else c for c in f.color],np.uint8).reshape(f.height,f.width,4)[...,:3]/255
def grid_frame(s,fr,label,grid=None,width=500):
    s.text(label,44,s.y,36,BLUE);s.y+=60;hh=round(width*fr.height/fr.width);a=Image.fromarray(np.round(frame_image(fr)*255).astype('uint8'));s.im.paste(a.resize((width,hh),Image.Resampling.NEAREST),(44,s.y))
    if grid:
      for i in range(grid,fr.width,grid):s.line([(44+width*i/fr.width,s.y),(44+width*i/fr.width,s.y+hh)],'#ffffff',5)
      for i in range(grid,fr.height,grid):s.line([(44,s.y+hh*i/fr.height),(44+width,s.y+hh*i/fr.height)],'#ffffff',5)
    s.y+=hh+25
def cpic(a):return frame_image(a)
s=Sheet('同一张画，可以分四块完成','实际8×8模型渲染；每块4×4像素')
panels(s,[(cpic(f),'整图结果'),(cpic(f),'同一结果，分块示意')]);y=s.y-30-422;x=494
s.line([(x+211,y),(x+211,y+422)],'#ffffff',5);s.line([(x,y+211),(x+422,y+211)],'#ffffff',5);s.note('白线仅标块边界，不属于画面。');s.save(1,'同一真实渲染结果及tile划分')
s=Sheet('每个像素有颜色与深度两个槽','本教学格式：RGBA8 4B，D32 4B')
s.table(['附件','单像素','8×8全图'],[['颜色','4B','256B'],['深度','4B','256B'],['合计','8B','512B']],[250,280,310]);s.note('深度示意为0至100的小整数，可由float32精确表示。');s.save(2,'同一模型两个附件容量')
s=Sheet('四个绘制命令，各占屏幕不同区域','矩形覆盖的整数像素；半开坐标区间')
for i,a in enumerate(scene):
    x0,y0,x1,y1,z,rr,gg,bb,alpha=a;s.text(f'{chr(65+i)}  深度{z}',44,s.y+55,36,BLUE)
    x=430;y=s.y;sc=28
    s.d.rectangle((x,y,x+8*sc,y+8*sc),fill='#e7e6dd',outline=GRAY,width=3);s.d.rectangle((x+x0*sc,y+y0*sc,x+x1*sc-1,y+y1*sc-1),fill=(rr,gg,bb),outline=GRAY,width=2);s.text('不透明' if alpha==255 else '半透明',700,s.y+55,34)
    s.y+=8*sc+26
s.save(3,'四个实际绘制矩形区域与深度')
s=Sheet('先分桶：哪些命令碰到这块？','4个tile；同一命令可进入多个桶')
x0=90;y0=s.y;b=365
for j,z in enumerate(bs):
 x=x0+j%2*b;y=y0+j//2*b;s.d.rectangle((x,y,x+b,y+b),outline=BLUE,width=4,fill=PALE);s.text(f'块 {j} ({z["rect"][0]},{z["rect"][1]})',x+24,y+34,37,BLUE);s.text(' '.join(chr(65+i) for i in z['draws']),x+24,y+140,48)
s.y=y0+2*b+25;s.note('括号为块左上角(x,y)，桶内仍按绘制顺序。');s.save(4,'实际四个tile的命令桶')
s=Sheet('一个tile内，依次处理四次覆盖','左上块；A背景→B红→C绿→D透明')
cut=lambda fr:cpic(fr)[:4,:4]
panels(s,[(cut(snap[0]),'处理A'),(cut(snap[1]),'处理B')]);panels(s,[(cut(snap[2]),'处理C'),(cut(snap[3]),'处理D')]);s.save(5,'同一4×4 tile四个实际渲染阶段')
s=Sheet('挑一个重叠像素跟踪深度','坐标(x,y)=(3,3)，清深度100')
s.table(['绘制','z','判定','写后深度'],[['A',8,'通过',8],['B',4,'通过',4],['C',6,'失败',4],['D',2,'通过混合',4]],[170,170,270,250]);s.note('深度越小越近；透明D不写深度。');s.save(6,'一个实际重叠像素的深度测试及透明不写深度')
s=Sheet('透明像素还要读原来的颜色','D覆盖(3,3)，alpha=128/255；旧色来自B')
col=snap[1].color[3*8+3];fin=snap[3].color[3*8+3]
s.table(['通道','D源色','B原色','输出'],[[k,scene[3][5+i],col[i],fin[i]] for i,k in enumerate('RGB')],[220,210,210,200]);s.note('每通道按整数加权、就近舍入，alpha保持255。');s.save(7,'重叠像素实际RGBA8混合运算')
s=Sheet('不同像素实际经过多少测试','每格是覆盖次数/通过次数；同一8×8场景')
x0=115;yy=s.y+68;sc=94
s.text('x',44,s.y,34,BLUE);s.text('y',44,yy-8,34,BLUE)
for x in range(8):s.text(str(x),x0+x*sc+32,s.y+14,34,GRAY)
for y in range(8):s.text(str(y),68,yy+y*sc+25,34,GRAY)
for y in range(8):
 for x in range(8):
  xx=x0+x*sc;yy0=yy+y*sc;s.d.rectangle((xx,yy0,xx+sc,yy0+sc),fill=PALE if cov[y,x]==passed[y,x] else '#f3d9c9',outline=GRAY,width=1);s.text(f'{cov[y,x]}/{passed[y,x]}',xx+10,yy0+25,34)
s.y=yy+8*sc+28;s.note('橙底：有候选片元未通过深度测试。');s.save(8,'覆盖与深度通过次数的实际空间图')
s=Sheet('无缓存外存模型，每次测试都穿过边界','不是真实immediate GPU；仅附件有效字节')
s.table(['操作','模型字节'],[['清颜色与深度',direct['clear']],['读深度测试',direct['depth_reads']],['不透明写两附件',direct['opaque_writes']],['透明读写颜色',direct['blend_reads_writes']],['总计',direct['total']]],[590,250]);s.save(9,'实际场景无缓存外部附件流量计数')
s=Sheet('tile模型只在pass边界访问外部附件','同一场景；本地完成清除、深度与混合')
s.table(['动作','颜色','深度'],[['读旧值','0B','0B'],['块内多次运算','本地','本地'],['pass末写回','256B','0B']], [290,280,280]);s.note(f"本模型合计{st['logical_attachment_external_bytes']}B；若深度也存则{allst['logical_attachment_external_bytes']}B。");s.save(10,'清除并只存颜色的实际tile逻辑附件流量')
s=Sheet('loadAction决定开始时的附件状态','三种规则不是三种清屏方式')
s.table(['动作','块内初值','外部读'],[['clear','指定清除值','不需旧值'],['load','保留上次值','有'],['dontCare','未定义','不需旧值']],[270,330,240]);s.note('dontCare不保证填0，更不保证保留旧内容。');s.save(11,'三种render pass load初值语义')
s=Sheet('下一pass只画右下角，就不能乱丢背景','同一第二pass：右下3×3紫矩形')
panels(s,[(cpic(pres),'color.load'),(cpic(dont),'color.dontCare')]);s.note('浅米色表示未定义，不代表硬件输出该色。');s.save(12,'实际两pass部分覆盖保留与未定义反例')
s=Sheet('深度不再使用，为什么还要存？','同一8×8 pass；深度在本地可正常工作')
s.table(['store组合','末尾有效写回'],[['颜色store / 深度dontCare','256B'],['颜色store / 深度store','512B']],[620,230]);s.note('若后续需要深度，必须保留或重新生成。');s.save(13,'同一实际场景两种store选择的流量')
s=Sheet('memoryless只适用于临时附件','Metal支持的Apple GPU；概念图')
for title,sub in [('颜色：后续需要','普通纹理：clear / store'),('深度：仅在当前pass','memoryless：clear / dontCare')]:
 s.d.rounded_rectangle((44,s.y,916,s.y+140),radius=12,fill=PALE);s.text(title,65,s.y+15,40,BLUE);s.text(sub,65,s.y+78,34);s.y+=170
s.note('memoryless不能使用load或store保留本纹理。');s.save(14,'Metal临时深度附件与普通最终纹理的区别')
s=Sheet('大型屏幕：一份附件就是数MB','1920×1080；RGBA每通道8位，深度32位')
n=1920*1080
s.table(['载荷','字节','MiB'],[['单附件',f'{4*n:,}',f'{4*n/2**20:.2f}'],['两附件',f'{8*n:,}',f'{8*n/2**20:.2f}'],['两附件各读写',f'{16*n:,}',f'{16*n/2**20:.2f}']],[245,360,240]);s.note('60帧每秒：各读写一次两附件约1.99 GB/s。');s.save(15,'1080p理想有效附件容量及60帧带宽示例')
s=Sheet('拆成两个pass会增加中间载荷','等大两张RGBA8中间图；示例1920×1080')
s.table(['中间步骤','逻辑字节'],[['pass1写两张图',f'{8*n:,}'],['pass2读两张图',f'{8*n:,}'],['中间合计',f'{16*n:,}']],[550,300]);s.note('若满足同tile局部依赖，可不必写回这两张。');s.note('不含最终颜色、纹理采样及其它开销。');s.save(16,'中间附件跨pass保留的完整有效载荷')
s=Sheet('tile越大，片上附件空间也越大','RGBA8+D32；仅样本数据，不代表芯片容量')
s.table(['边长','1×采样','4×采样'],[[t0,f'{8*t0*t0:,}B',f'{32*t0*t0:,}B'] for t0 in [4,16,32]],[220,310,310]);s.note('4×MSAA仅是每像素4份样本的理想账。');s.note('真实实现可压缩/重配tile，也可能产生溢写。');s.save(17,'不同tile边长与样本数的逻辑局部存储')
s=Sheet('最后一块不一定是完整方形','9×7帧缓冲，tile边长4；实际6块')
grid_frame(s,edge,'实际覆盖结果及块边界',grid=4,width=720);s.note(f"只计有效63像素，颜色写回{e_stats['store_color']}B。");s.save(18,'非整倍数边界tile的实际尺寸及逻辑载荷')
s=Sheet('不依赖tile，逐像素核对同一结果','独立参考遍历整个绘制序列；精确整数混合')
s.table(['验证','实际数量'],[['随机场景',cases],['两pass比较',passcount],['像素结果核对',pixel_total],['非法输入拒绝',reject]],[550,300]);s.note('同时逐项核对通过/失败数与逻辑流量。');s.save(19,'随机场景独立pixel oracle和边界测试')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n');print(json.dumps(r,ensure_ascii=False))

