"""BT.709 matrix and deliberately specified centered chroma experiment (not a codec)."""
from pathlib import Path
import os,math,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('CHROMA_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None);assert FONT
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
K=np.array([.2126,.7152,.0722])
def image_array(a):
    a=np.asarray(a)
    if a.ndim!=3 or a.shape[-1]!=3 or min(a.shape[:2])<1 or a.dtype.kind not in 'iuf':raise ValueError('nonempty HxWx3 real')
    if not np.all(np.isfinite(a)) or np.min(a)<0 or np.max(a)>1:raise ValueError('RGB outside [0,1] before float64 conversion')
    a=a.astype(float)
    if not np.all(np.isfinite(a)) or np.min(a)<0 or np.max(a)>1:raise ValueError('RGB outside [0,1] after float64 conversion')
    return a
def forward(a):
    a=image_array(a);y=a@K;b=(a[:,:,2]-y)/1.8556;r=(a[:,:,0]-y)/1.5748
    return np.stack([y,b,r],-1)
def inverse(a):
    y,b,r=np.moveaxis(a,-1,0);red=y+1.5748*r;blue=y+1.8556*b;green=(y-K[0]*red-K[2]*blue)/K[1]
    return np.stack([red,green,blue],-1)
def blocks(a,sy,sx):
    h,w=a.shape
    p=np.pad(a,((0,(-h)%sy),(0,(-w)%sx)),mode='edge')
    return p.reshape((p.shape[0]//sy,sy,p.shape[1]//sx,sx)).mean(axis=(1,3))
def upscale(a,h,w,sy,sx,oy,ox,method):
    if method not in ('nearest','linear'):raise ValueError('method')
    if method=='nearest':
        yi=np.clip(np.floor((np.arange(h)-oy)/sy+.5).astype(int),0,a.shape[0]-1)
        xi=np.clip(np.floor((np.arange(w)-ox)/sx+.5).astype(int),0,a.shape[1]-1)
        return a[yi[:,None],xi]
    xp=ox+sx*np.arange(a.shape[1]);yp=oy+sy*np.arange(a.shape[0])
    rows=np.array([np.interp(np.arange(w),xp,row) for row in a])
    return np.array([np.interp(np.arange(h),yp,col) for col in rows.T]).T
def simulation(rgb,mode='420',method='linear',wrong=False):
    if mode not in ('444','422','420') or method not in ('nearest','linear') or not isinstance(wrong,bool):raise ValueError('mode/method/wrong')
    a=forward(rgb);h,w=a.shape[:2];sy,sx={'444':(1,1),'422':(1,2),'420':(2,2)}[mode]
    y=a[:,:,0];bs=blocks(a[:,:,1],sy,sx);rs=blocks(a[:,:,2],sy,sx)
    oy=(sy-1)/2;ox=0 if wrong else (sx-1)/2
    b=upscale(bs,h,w,sy,sx,oy,ox,method);r=upscale(rs,h,w,sy,sx,oy,ox,method)
    rec=inverse(np.stack([y,b,r],-1))
    return rec,bs,rs
def rgb_from_planes(y,b,r):
    return inverse(np.stack(np.broadcast_arrays(y,b,r),-1))
# RGB values with same nonlinear Y'; all safely in gamut.
col_a=rgb_from_planes(.5,.18,-.18);col_b=rgb_from_planes(.5,-.18,.18)
mat=np.array([[col_a,col_b],[col_a,col_b]])
letters={'A':['01110','10001','10001','11111','10001','10001','10001'],'B':['11110','10001','10001','11110','10001','10001','11110'],'C':['01111','10000','10000','10000','10000','10000','01111']}
src=np.full((24,34,3),.5);src[:12,:]=col_a;src[12:,:]=.13
for j,ch in enumerate('ABC'):
    mask=np.array([[a=='1' for a in row] for row in letters[ch]])
    v=src[2:9,3+9*j:8+9*j];v[mask]=col_b
    v=src[14:21,3+9*j:8+9*j];v[mask]=.8
edge=np.empty((8,12,3));edge[:,:6]=col_a;edge[:,6:]=col_b
stripes=np.empty((12,12,3));stripes[:,::2]=col_a;stripes[:,1::2]=col_b
horizontal=stripes.transpose(1,0,2).copy()
y,x=np.mgrid[0:65,0:97];smooth=rgb_from_planes(.45+.1*np.sin(x/25)+.07*np.cos(y/15),.16*np.cos(x/17)*np.cos(y/19),.15*np.sin((x+y)/25))
modes=['444','422','420']
def metrics(src,rec):
    clipped=np.clip(rec,0,1);m=float(np.mean((clipped-src)**2));return {'mse':m,'psnr_db':None if m<1e-28 else -10*math.log10(m),'max_abs':float(np.max(abs(clipped-src))),'unclipped_count':int(np.count_nonzero((rec< -1e-12)|(rec>1+1e-12)))}
exp={n:{m+'_'+method:metrics(s,simulation(s,m,method)[0]) for m in modes for method in ['nearest','linear']} for n,s in [('text',src),('vertical_stripes',stripes),('horizontal_stripes',horizontal),('smooth',smooth),('edge',edge)]}
# Independent scalar oracle: explicit source weighting and bilinear reference, tiny odd/singleton domains.
rng=np.random.default_rng(20270102);nt=0;err=0.
for h in range(1,9):
 for w in range(1,9):
    a=rng.random((h,w,3));raw=forward(a)
    ref=np.empty_like(raw)
    for yy in range(h):
     for xx in range(w):
      rr,gg,bb=a[yy,xx];v=.2126*rr+.7152*gg+.0722*bb;ref[yy,xx]=[v,(bb-v)/1.8556,(rr-v)/1.5748]
    assert np.allclose(ref,raw,atol=1e-15);assert np.allclose(inverse(raw),a,atol=1e-15)
    for mode,(sy,sx) in zip(modes,[(1,1),(1,2),(2,2)]):
     for method in ['nearest','linear']:
      for wrong in [False,True]:
       rec,bs,rs=simulation(a,mode,method,wrong)
       for j,co in enumerate([bs,rs],1):
        rb=np.array([[sum(ref[min(h-1,i*sy+dy),min(w-1,k*sx+dx),j] for dy in range(sy) for dx in range(sx))/(sy*sx) for k in range((w+sx-1)//sx)] for i in range((h+sy-1)//sy)])
        assert np.allclose(rb,co,atol=1e-15)
       expected=np.empty_like(rec)
       for yy in range(h):
        for xx in range(w):
         fy=(yy-(sy-1)/2)/sy;fx=(xx-(0 if wrong else (sx-1)/2))/sx
         def get(co):
          ii,jj=math.floor(fy),math.floor(fx);a0,b0=fy-ii,fx-jj
          at=lambda i,j:co[max(0,min(co.shape[0]-1,i)),max(0,min(co.shape[1]-1,j))]
          if method=='nearest':return at(math.floor(fy+.5),math.floor(fx+.5))
          return sum(u*v*at(ii+i,jj+j) for i,u in enumerate([1-a0,a0]) for j,v in enumerate([1-b0,b0]))
         l=ref[yy,xx,0];cb=get(bs);cr=get(rs);r=l+1.5748*cr;b=l+1.8556*cb;g=(l-.2126*r-.0722*b)/.7152;expected[yy,xx]=r,g,b
       e=float(np.max(abs(rec-expected)));err=max(err,e);assert e<2e-15;nt+=1
bad=[lambda:simulation([]),lambda:simulation(np.zeros((0,1,3))),lambda:simulation(np.zeros((1,1,4))),lambda:simulation(np.full((1,1,3),float('nan'))),lambda:simulation(np.full((1,1,3),-1)),lambda:simulation(np.full((1,1,3),2)),lambda:simulation(np.full((1,1,3),True)),lambda:simulation(src,'411'),lambda:simulation(src,method='cubic'),lambda:simulation(src,wrong=1)]
rejected=0
for fn in bad:
 try:fn()
 except ValueError:rejected+=1
 else:raise AssertionError('invalid accepted')
# Validate in the actual original dtype before narrowing to float64.
extended_checks=[]
ld=np.longdouble
above=np.nextafter(ld(1),ld(2))
negative=ld('-1e-400')
for name,value in [('above_one',above),('tiny_negative',negative)]:
    if not (value>1 or value<0):continue  # tiny negative may already be zero in platforms with no extended exponent
    a=np.full((1,1,3),value,dtype=ld)
    for entry in (image_array,forward,simulation):
        try:entry(a)
        except ValueError:pass
        else:raise AssertionError('out-of-range extended input accepted')
    extended_checks.append({'case':name,'value':str(value),'narrowed':float(value),'rejected_all_three':True})
positive=ld('1e-400')
if positive>0:
    a=np.full((1,1,3),positive,dtype=ld)
    accepted=image_array(a)
    assert float(positive)==accepted[0,0,0] and np.all(np.isfinite(accepted))
    extended_checks.append({'case':'tiny_positive','value':str(positive),'narrowed':float(positive),'accepted':True})
rec_edge,eb,er=simulation(edge);wrong_edge=simulation(edge,wrong=True)[0]
right_profile=upscale(eb,8,12,2,2,.5,.5,'linear')[0];wrong_profile=upscale(eb,8,12,2,2,.5,0,'linear')[0]
# Synthetic pure chroma sample sequence, linear interpolation edge.
p=np.array([[-.2,.2]])
r={'color_a':col_a.tolist(),'color_b':col_b.tolist(),'hand':forward(mat).tolist(),'hand_reconstructed':simulation(mat,'420','nearest')[0].tolist(),'edge_cb_correct':right_profile.tolist(),'edge_cb_wrong':wrong_profile.tolist(),'edge_wrong_metrics':metrics(edge,wrong_edge),'metrics':exp,'oracle':{'cases':nt,'maximum_abs_difference':err,'invalid_rejected':rejected,'extended_dtype_checks':extended_checks}}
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
    self.im.crop((0,0,W,hh)).save(OUT/f'{n:02d}.png');meta.append({'path':f'assets/{n:02d}.png','type':'原创色度采样模型及实算图','role':role,'width':W,'height':hh,'minimum_font_px':min(self.sizes)})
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
s=Sheet('同样的像素数，颜色却丢了','原创宽34×高24测试图；逐像素放大');panels(s,[(src,'原始 R′G′B′'),(simulation(src)[0],'4:2:0 线性插值')]);s.note('上排等Y′彩字发糊，下排灰字仍清楚。');s.save(1,'原始同尺寸彩字与灰字的真实采样对照')
a=forward(src)
s=Sheet('把一幅图拆成三张平面','灰图仅表示各平面的数值');picture(s,gray(a[:,:,0]),'Y′ 亮度信号',width=500);panels(s,[(gray(.5+a[:,:,1]),'Cb（零值画成中灰）'),(gray(.5+a[:,:,2]),'Cr（零值画成中灰）')]);s.save(2,'实际Y与两个色差的图像分离')
s=Sheet('相同Y′可以有不同颜色','两种人工颜色；R′G′B′与色差均无量纲');panels(s,[(np.tile(col_a,(2,4,1)),'颜色A'),(np.tile(col_b,(2,4,1)),'颜色B')]);s.table(['分量','A','B'],[[n,f'{v:.4f}',f'{w:.4f}'] for n,v,w in zip(['R′','G′','B′','Y′','Cb','Cr'],list(col_a)+[.5,.18,-.18],list(col_b)+[.5,-.18,.18])],[240,300,300]);s.save(3,'两种等Y颜色的实际成分')
s=Sheet('四个像素，各有三项信号','2×2手算块；左A右B，两行相同');picture(s,mat,'R′G′B′ 原块',width=430);s.table(['位置','Y′','Cb','Cr'],[['左列','.5','+.18','−.18'],['右列','.5','−.18','+.18']],[230,210,210,190]);s.save(4,'2×2等Y异色输入的实际分量')
s=Sheet('色度平面到底少了几个格子','2×2亮度点全保留；每色度平面同理'); 
for title,sy,sx in [('4:4:4',1,1),('4:2:2',1,2),('4:2:0',2,2)]:
    s.text(title,44,s.y,40,BLUE);y0=s.y+68
    for yy in range(2):
     for xx in range(2):
      x0=360+180*xx;y1=y0+105*yy;s.d.rectangle((x0-35,y1-35,x0+35,y1+35),outline=GRAY,width=3);s.d.ellipse((x0-9,y1-9,x0+9,y1+9),fill=INK)
    for yy in range(0,2,sy):
     for xx in range(0,2,sx):
      x0=360+180*(xx+(sx-1)/2);y1=y0+105*(yy+(sy-1)/2);s.d.ellipse((x0-19,y1-19,x0+19,y1+19),outline=ORANGE,width=6)
    s.y=y0+190
s.note('黑点：Y′；橙圈：每个色度平面的采样位置。');s.save(5,'三个采样网格的空间几何')
s=Sheet('1080p一帧要存多少样本？','1920×1080；无对齐填充、无压缩、8位');s.table(['格式','Y′+Cb+Cr 字节'],[[':'.join(m),format(1920*1080+2*((1920+sx-1)//sx)*((1080+sy-1)//sy),',')] for m,(sy,sx) in zip(modes,[(1,1),(1,2),(2,2)])],[240,580]);s.note('4:2:0 每帧名义数据量是4:4:4的一半。');s.save(6,'实际平面样本及字节数')
s=Sheet('平均之后，色差的正负相消','同一个2×2色块；均值滤波');s.table(['平面','四个值','平均'],[['Cb','+.18 −.18 +.18 −.18','0'],['Cr','−.18 +.18 −.18 +.18','0']],[120,570,170]);s.note('Y′仍保留四个0.5；Cb、Cr各只剩一个0。');s.save(7,'2×2色差均值手算')
s=Sheet('恢复三通道之后，原色已找不回','相同2×2彩块；最近邻重建');panels(s,[(mat,'输入'),(simulation(mat,'420','nearest')[0],'4:2:0重建')]);s.note('色差为0、Y′=.5，于是变成中灰。');s.save(8,'真实不可逆色差抵消反例')
s=Sheet('左置与居中不是同一个坐标','像素中心按整数坐标记；4:2:0前四列')
for label,ox in [('居中 center',.5),('左置 left',0)]:
    s.text(label,44,s.y,36,BLUE);yo=s.y+90
    for yy in range(2):
     for xx in range(4):
      px=180+190*xx;py=yo+100*yy;s.d.ellipse((px-10,py-10,px+10,py+10),fill=INK)
      if yy==0:s.text(str(xx),px-12,yo-44,34,GRAY)
    for xx in [ox,2+ox]:
      px=180+190*xx;py=yo+50;s.d.ellipse((px-22,py-22,px+22,py+22),outline=ORANGE,width=6)
    s.y=yo+170
s.note('黑点：Y′；橙圈：色差采样中心。');s.save(9,'两类实际定义的采样位置几何差')
s=Sheet('同一组色差，怎样插到整数像素？','居中：样本位置0.5、2.5；值−0.2、+0.2');s.table(['x','插值权重（右）','恢复色差'],[['0','边界夹紧','−0.2'],['1','0.25','−0.1'],['2','0.75','+0.1'],['3','边界夹紧','+0.2']],[140,410,290]);s.save(10,'线性插值位置和权重手算')
s=Sheet('读错半个像素，颜色边沿偏移','Y′完全相同，只有色差位置被读错');picture(s,edge,'输入（12×8）',width=640);panels(s,[(rec_edge,'居中正确重建'),(wrong_edge,'错当左置重建')]);s.save(11,'同一色差数据两种位置实际彩色边沿')
s=Sheet('半像素误解改变色差过渡','实际水平色差Cb；同一批样本');s.chart([(right_profile,BLUE,'正确居中'),(wrong_profile,ORANGE,'错当左置')],(-.23,.23),[-.18,0,.18],[0,3,6,9,11],'x 像素中心','Cb');s.note('错置使色差过渡向左移动，Y′没有动。');s.save(12,'实际误读采样中心的色差曲线')
s=Sheet('最近邻与线性插值的不同','保持中心位置不变；实际重建');panels(s,[(simulation(edge,'420','nearest')[0],'最近邻'),(rec_edge,'线性')]);s.note('最近邻在样本间跳；线性逐渐过渡。');s.save(13,'同一采样下的两类重建滤波器')
s=Sheet('不先滤波，可能把彩纹变成底色','交替的Cb +0.18、−0.18，沿x采样');s.table(['规则','缩小后的6个值'],[['隔点取样','+.18 +.18 +.18 +.18 +.18 +.18'],['成对平均','0 0 0 0 0 0']],[190,670]);s.note('均值抑制此交替纹；直接取偶数列会混叠。');s.save(14,'隔点采样与预滤波的混叠反例')
s=Sheet('4:2:2只减横向色度采样','每一格为同Y′的A或B；线性重建');panels(s,[(stripes,'竖纹输入（沿x变）'),(horizontal,'横纹输入（沿y变）')]);panels(s,[(simulation(stripes,'422')[0],'竖纹4:2:2'),(simulation(horizontal,'422')[0],'横纹4:2:2')]);s.save(15,'实际横纵频率不同的4:2:2反例')
s=Sheet('奇数边长不是直接舍去最后一列','3×5亮度网格，4:2:0边缘重复教学约定');yy=s.y+25
for j in range(4):
 for i in range(6):
    x0=110+i*120;y0=yy+j*92;fill=PALE if j==3 or i==5 else '#ffffff';s.d.rectangle((x0,y0,x0+120,y0+92),fill=fill,outline=GRAY,width=2)
    s.text(f'{min(j,2)},{min(i,4)}',x0+19,y0+25,34)
for j in range(0,4,2):
 for i in range(0,6,2):
    x0=110+i*120;y0=yy+j*92;s.d.rectangle((x0,y0,x0+240,y0+184),outline=ORANGE,width=5)
s.y=yy+410;s.note('浅蓝：复制边缘；橙框：每个色差均值块。');s.note('原Y′ 3×5；两张Cb、Cr分别2×3。');s.save(16,'奇数尺寸边沿扩展的实际坐标')
s=Sheet('用全图误差比较不同内容','RGB领域裁剪至[0,1]后的MSE；线性重建');s.table(['输入','4:2:2','4:2:0'],[[n,f"{exp[k]['422_linear']['mse']:.3e}",f"{exp[k]['420_linear']['mse']:.3e}"] for n,k in [('彩＋灰字','text'),('竖纹','vertical_stripes'),('横纹','horizontal_stripes'),('缓变色场','smooth')]], [250,300,300]);s.note('数值是本模型结果，不是编码器质量排名。');s.save(17,'不同图案的实际采样误差')
s=Sheet('平滑的颜色过渡损失小得多','97×65人工色场；非真实照片');panels(s,[(smooth,'原图'),(simulation(smooth)[0],'4:2:0重建')]);s.note('实际误差仍非零；同样不等于无损。');s.save(18,'平滑色场实际重建对照')
s=Sheet('范围转换决定数字黑白与色差零点','8位数字信号，BT.709名义有限范围');s.table(['信号','最小','中间','最大'],[['Y′码','16','—','235'],['Cb/Cr码','16','128','240']],[240,190,210,210]);s.note('Y′=0映射16；零色差映射128。');s.note('本实验不进行这些整数舍入。');s.save(19,'BT.709名义有限范围示意')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False))

