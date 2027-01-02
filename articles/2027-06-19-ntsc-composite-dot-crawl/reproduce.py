"""Original static NTSC-inspired teaching model; not a compliant NTSC encoder/decoder."""
from pathlib import Path
from fractions import Fraction as F
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent
OUT=HERE/'assets'; OUT.mkdir(exist_ok=True)
FONT=next(p for p in [os.getenv('NTSC_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if p and Path(p).is_file())
INDEX=int(os.getenv('NTSC_FONT_INDEX','2'))
CMAP=TTFont(FONT,fontNumber=INDEX).getBestCmap()
W=960
N=64; R=12
q=np.array([1.,0.,-1.,0.])
carrier=np.tile(q,N//4); sign=(-1.)**np.arange(R)
y=np.full((R,N),.5)
a=np.broadcast_to(np.where(np.arange(N)<32,.25,-.25),(R,N)).copy()
def encode(y,a):
    return y+sign[:,None]*a*carrier
def notch(s):
    """Centered 3-tap notch; sample out of bounds by repeating the endpoint."""
    p=np.pad(s,((0,0),(2,2)),mode='edge')
    return (p[:,:-4]+2*p[:,2:-2]+p[:,4:])/4
def comb_pair(s):
    """Nonoverlapping (+,-) line pairs in a single field, same horizontal offset."""
    yp=(s[::2]+s[1::2])/2
    cp=(s[::2]-s[1::2])/2
    return np.repeat(yp,2,axis=0),np.repeat(cp,2,axis=0)
def amplitude_from_residual(c):
    """For each four-sample toy carrier block: mean(2*r*cos)."""
    return np.mean((2*c*carrier).reshape(R,-1,4),axis=2)
s=encode(y,a)
ny=notch(s); cy,cc=comb_pair(s)
assert np.array_equal(cy,y) and np.array_equal(cc,a*carrier)
assert np.max(abs(ny[:,2:-2]-y[:,2:-2]))==.125
# Unchanging, high horizontal frequency achromatic stripes (identical transmitted rows).
stripe_y=y+.25*carrier
stripe_s=encode(stripe_y,np.zeros_like(a))
stripe_n=notch(stripe_s)
stripe_n_a=amplitude_from_residual((stripe_s-stripe_n)*sign[:,None])
stripe_c_y,stripe_c_c=comb_pair(stripe_s)
assert np.array_equal(stripe_c_y,stripe_y) and not stripe_c_c.any()
assert np.all(stripe_n_a[:,1:-1]==.25*sign[:,None])
# Identical full pair sample arrays from two genuinely different source descriptions.
amb_a=np.full_like(y,.25); amb_y=y+sign[:,None]*amb_a*carrier
assert np.array_equal(encode(y,amb_a),encode(amb_y,np.zeros_like(a)))
# Pair with color amplitude change only, then with luma change only.
point_specs=[(.5,.5,.25,.25),(.75,.25,0.,0.),(.5,.5,.25,0.),(.7,.3,.25,.25)]
points=[]
for y0,y1,c0,c1 in point_specs:
    z0,z1=y0+c0,y1-c1
    yh,ch=(z0+z1)/2,(z0-z1)/2
    assert np.isclose(yh-y0,(y1-y0+c0-c1)/2)
    assert np.isclose(ch-c0,(y0-y1+c1-c0)/2)
    points.append(dict(y0=y0,y1=y1,c0=c0,c1=c1,s0=z0,s1=z1,yhat=yh,chat=ch,dy=yh-y0,dc=ch-c0))
a_boundary=np.broadcast_to(np.where(np.arange(R)[:,None]<5,.25,0),(R,N)).copy()
b_s=encode(y,a_boundary); by,bc=comb_pair(b_s)
assert np.allclose(by[4:6,::4],.625)
l_boundary=np.broadcast_to(np.where(np.arange(R)[:,None]<5,.7,.3),(R,N)).copy()
l_s=encode(l_boundary,np.full_like(a,.25)); ly,lc=comb_pair(l_s)
assert np.allclose(lc[4:6,::4],.45)
# Constant luma offset cancels on complete four-sample blocks in synchronous demod.
l_demod=amplitude_from_residual(lc)
assert np.allclose(l_demod,.25,atol=1e-15,rtol=0)
assert np.allclose(lc[4,:4],[.45,.2,-.05,.2],atol=1e-15,rtol=0)
# Temporal anti-phase pair: one toy edge translated by 8 samples in next frame.
yt0=np.where(np.arange(N)<32,.7,.3);yt1=np.where(np.arange(N)<40,.7,.3)
ct=.25*carrier
ty=(yt0+ct+yt1-ct)/2;tc=(yt0+ct-(yt1-ct))/2
assert np.allclose(abs(ty-yt0)[32:40],.2) and np.allclose(abs(tc-ct)[32:40],.2)
t_demod=np.mean((2*tc*carrier).reshape(-1,4),axis=1)
assert np.allclose(t_demod,.25,atol=1e-15,rtol=0)
# Exact nominal rates defined for teaching from NTSC 525-line 30000/1001-frame rate.
fh=525*F(30000,1001); fsc=F(455,2)*fh
samples_per_line=4*F(455,2);frame_cycles=525*F(455,2); field_cycles=frame_cycles/2
phase=[int((i*field_cycles%1)*360) for i in range(5)]
assert samples_per_line==910 and frame_cycles==F(238875,2) and phase==[0,270,180,90,0]
freq=np.linspace(0,.5,401);gain=np.cos(2*np.pi*freq)**2
# Verify analytic two-line equations on exactly representable multiples of 1/16.
rng=np.random.default_rng(20270102)
vals=rng.integers(-8,9,size=(4096,4))/16
z0=vals[:,0]+vals[:,2];z1=vals[:,1]-vals[:,3]
yhat=(z0+z1)/2;chat=(z0-z1)/2
assert np.array_equal(yhat-vals[:,0],(vals[:,1]-vals[:,0]+vals[:,2]-vals[:,3])/2)
assert np.array_equal(chat-vals[:,2],(vals[:,0]-vals[:,1]+vals[:,3]-vals[:,2])/2)
res={'scope':'Static normalized model, 12 consecutive transmitted rows in one field, 64-sample window, one color-difference axis, 4 samples per carrier cycle; no sync, blanking, burst, analog hardware, RF, or real display measurement','numpy_version':np.__version__,'seed':20270102,'rows':R,'columns':N,'edge':32,'points':points,'notch_vertical_edge_max_abs_interior_error':float(np.max(abs(ny[:,2:-2]-y[:,2:-2]))),'comb_vertical_edge_max_abs_error':float(np.max(abs(cy-y))),'stripe_notch_demod_interior_abs':float(abs(stripe_n_a[0,1])),'stripe_comb_color_residual_max_abs':float(abs(stripe_c_c).max()),'ambiguity_all_samples_equal':bool(np.array_equal(encode(y,amb_a),encode(amb_y,np.zeros_like(a)))),'temporal_moved_edge_samples':8,'temporal_max_abs_error_y':float(abs(ty-yt0).max()),'temporal_max_abs_error_c':float(abs(tc-ct).max()),'luma_boundary_post_demod_max_abs_amplitude_error':float(np.max(abs(l_demod-.25))),'temporal_post_demod_max_abs_amplitude_error':float(np.max(abs(t_demod-.25))),'fh_hz':float(fh),'fsc_hz':float(fsc),'samples_per_line_4fsc':int(samples_per_line),'frame_cycles':float(frame_cycles),'field_cycles':float(field_cycles),'field_start_phase_degrees':phase,'exact_random_pair_checks':len(vals)}
(HERE/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
# Original explanatory drawings. Text drawn only on white/light backgrounds or dedicated solid boxes;
# verify every individual glyph, bounds, font size, disjoint text bounds, contrast and nonempty ink.
BG='#f8fafc'; INK='#172b42'; GRAY='#405771'; BLUE='#104a95'; ORANGE='#b54a08'; GREEN='#08684e'; PALE='#e7edf5'; GRID='#afbfce'
def rgb(c):
    return tuple(int(c[i:i+2],16) for i in (1,3,5)) if isinstance(c,str) else c
def lum(c):
    v=[x/255 for x in rgb(c)];return sum(w*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x,w in zip(v,[.2126,.7152,.0722]))
def contrast(a,b):
    l=sorted([lum(a),lum(b)]);return (l[1]+.05)/(l[0]+.05)
def graymap(arr):
    return np.repeat(np.round(np.clip(arr,0,1)*255).astype(np.uint8)[:,:,None],3,axis=2)
def tintmap(y,a):
    # Artificial two-color display proxy (not YIQ conversion, gamma or standardized RGB).
    return np.round(np.clip(np.stack([y+.9*a,y-.45*a,y-.8*a],-1),0,1)*255).astype(np.uint8)
meta=[]
class Sheet:
    def __init__(self,title,sub=None):
        self.im=Image.new('RGB',(W,4000),BG);self.d=ImageDraw.Draw(self.im);self.boxes=[];self.y=34
        self.txt(40,self.y,title,43,INK);self.y+=68
        if sub:self.note(sub,GRAY)
    def txt(self,x,y,t,size=36,color=INK,anchor=None,back=BG,frame=None):
        t=str(t);assert size>=34 and all(ord(c) in CMAP or c.isspace() for c in t),(t,[c for c in t if ord(c) not in CMAP])
        font=ImageFont.truetype(FONT,size,index=INDEX)
        b=self.d.textbbox((x,y),t,font=font,anchor=anchor)
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=4000,(t,b)
        if frame:assert frame[0]+5<=b[0] and b[2]<=frame[2]-5 and frame[1]+5<=b[1] and b[3]<=frame[3]-5,(t,b,frame)
        for q in self.boxes:assert min(b[2],q[2])<=max(b[0],q[0]) or min(b[3],q[3])<=max(b[1],q[1]),(t,b,q)
        assert contrast(color,back)>=4.5,(color,back)
        before=self.im.crop(b).tobytes()
        self.d.text((x,y),t,fill=color,font=font,anchor=anchor)
        assert self.im.crop(b).tobytes()!=before,t
        self.boxes.append(b)
    def note(self,t,color=INK):
        self.txt(40,self.y,t,36,color);self.y+=58
    def line(self,xy,fill=GRID,width=4):
        self.d.line(xy,fill=fill,width=width)
    def box(self,b,fill=PALE,outline=GRID):
        self.d.rounded_rectangle(b,radius=15,fill=fill,outline=outline,width=3)
    def table(self,heads,rows,widths):
        for i,row in enumerate([heads]+rows):
            x=40; back=PALE if i%2 else BG
            if i%2:self.d.rectangle((40,self.y-3,920,self.y+52),fill=back)
            for t,w in zip(row,widths):
                self.txt(x+10,self.y,t,35,BLUE if i==0 else INK,back=back,frame=(x,self.y-5,x+w,self.y+55));x+=w
            self.y+=65
    def panel(self,label,arr):
        self.note(label)
        src=Image.fromarray(arr).resize((864,120),Image.Resampling.NEAREST)
        self.im.paste(src,(48,self.y));self.d.rectangle((48,self.y,912,self.y+120),outline=GRID,width=2)
        self.y+=148
    def plot(self,x,series,ylabel,xlabel,ylim,xticks=None):
        x=np.asarray(x);left,right,top,bot=140,905,self.y+65,self.y+365
        ymin,ymax=ylim;X=lambda a:left+(a-x.min())/(x.max()-x.min())*(right-left)
        Y=lambda a:bot-(a-ymin)/(ymax-ymin)*(bot-top)
        for v in np.linspace(ymin,ymax,5):
            self.line([(left,Y(v)),(right,Y(v))],GRID,2);self.txt(left-12,Y(v),f'{v:.2g}',34,GRAY,'rm')
        self.line([(left,top),(left,bot),(right,bot)],GRAY,4)
        self.txt(left,top-55,ylabel,34,GRAY)
        for v in (xticks if xticks is not None else np.linspace(x.min(),x.max(),5)):
            self.txt(X(v),bot+25,f'{v:.3g}',34,GRAY,'mt')
        self.txt(right,bot+72,xlabel,34,GRAY,'rt')
        for arr,col in series:self.line([(X(i),Y(j)) for i,j in zip(x,arr)],col,5)
        self.y=bot+125
    def block(self,t,sub=None):
        h=115 if sub else 76;b=(70,self.y,890,self.y+h);self.box(b)
        self.txt(480,self.y+12,t,38,BLUE,'mt',PALE,b)
        if sub:self.txt(480,self.y+62,sub,35,INK,'mt',PALE,b)
        self.y+=h
    def down(self):
        self.line([(480,self.y+5),(480,self.y+44)],GRAY,7)
        self.d.polygon([(468,self.y+36),(492,self.y+36),(480,self.y+51)],fill=GRAY)
        self.y+=58
    def save(self,n,role):
        h=self.y+20;assert h<=4000 and max(b[3] for b in self.boxes)<h
        p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,h));im.save(HERE/p)
        meta.append({'path':p,'type':'原创静态教学模型/计算结果','role':role,'width':im.width,'height':h,'minimum_font_px':34})
crop=np.s_[:,24:40]
f=Sheet('颜色的边界，亮度却出现了斑点','静态人工模型，横向截取边缘并放大。')
f.panel('原始两色示意（亮度同为0.5）',tintmap(y,a)[crop])
f.panel('单行陷波估计的亮度：边上有亮暗点',graymap(ny[crop]))
f.panel('两行相加估计的亮度：平坦',graymap(cy[crop]))
f.save(1,'同一人工颜色边界的真实亮度泄漏与消除')
f=Sheet('黄色插头只送一路复合视频','接线结构示意，不是实物拍摄。')
for i,(label,col,desc) in enumerate([('视频','#e7bd2c','亮度、色度、同步'),('左声道','#dddddd','独立音频'),('右声道','#d54944','独立音频')]):
    yy=f.y+45;f.line([(55,yy),(225,yy)],col,22);f.d.rounded_rectangle((225,yy-27,330,yy+27),radius=8,fill=col,outline=INK,width=3);f.d.rectangle((320,yy-6,375,yy+6),fill=GRAY)
    f.txt(400,yy-38,label,38,INK);f.txt(400,yy+12,desc,35,GRAY);f.y+=117
f.note('接口颜色是常见标记，插头本身不决定制式。')
f.save(2,'三根常见RCA连接与独立音视频信号路径')
f=Sheet('同一幅画，先分开亮度与颜色','人工颜色轴 A；并非实际 NTSC 的 RGB 矩阵。')
f.panel('双区域颜色示意',tintmap(y,a))
f.panel('亮度 Y：两边相同',graymap(y))
f.panel('颜色 A：正值浅，负值深',graymap(.5+a))
f.save(3,'分离人工亮度和彩色边界输入')
f=Sheet('一行的传输时间不是一张图','每条水平总行包含消隐和有效视频。')
yy=f.y+26
for x0,x1,c in [(50,230,PALE),(230,910,'#c4d7e9')]:f.d.rectangle((x0,yy,x1,yy+100),fill=c,outline=GRID,width=3)
f.txt(140,yy+15,'消隐',36,BLUE,'mt',PALE);f.txt(565,yy+15,'有效视频',36,BLUE,'mt','#c4d7e9')
f.y=yy+132;f.note('完整一行：约 63.556 微秒')
f.note(f'按 4 倍色副载波采样：{res["samples_per_line_4fsc"]} 点/行')
f.note('图中比例仅示意；本实验截取 64 点。')
f.save(4,'水平扫描周期、消隐及模型窗口区别')
f=Sheet('每个周期取四次样本','蓝：cos；橙：sin（仅用于说明相位）。')
x=np.arange(13);cs=np.tile([1,0,-1,0],4)[:13];sn=np.tile([0,1,0,-1],4)[:13]
f.plot(x,[(cs,BLUE),(sn,ORANGE)],'归一化载波值','采样编号 n',(-1,1),[0,4,8,12])
f.note('颜色幅度 A 乘上 cos，模型只用一轴。')
f.save(5,'四倍载波采样的正交载波相位关系')
f=Sheet('频率槽位错开半格','理想重复行的谱线位置示意，非实测频谱。')
for j,(label,offset,col) in enumerate([('亮度：整数倍行频',0,BLUE),('色度：半整数倍行频',.5,ORANGE)]):
    f.note(label,col);yy=f.y+85;f.line([(80,yy),(890,yy)],GRID,3)
    for k in range(8):
        xx=90+(k+offset)*100
        f.line([(xx,yy),(xx,yy-70)],col,6)
    f.y=yy+64
f.note('颜色副载波频率正好是 227.5 倍行频。')
f.save(6,'亮度行谐波与色度半整数谐波的交错')
f=Sheet('下一条传输行，载波相位翻转','相同横向偏移；同一场内相隔一个整行周期。')
x=np.arange(8)
f.plot(x,[(carrier[:8],BLUE),(-carrier[:8],ORANGE)],'瞬时载波','采样编号 n',(-1,1),[0,2,4,6,7])
f.note('蓝：第一传输行；橙：下一传输行。')
f.save(7,'实际载波两行反相采样')
f=Sheet('加法保留共同亮度，减法保留颜色','取 cos=1 的对应采样，两行输入完全一样。')
p=points[0]
f.table(['量','第一行','下一行'],[['亮度 Y',f'{p["y0"]:.2f}',f'{p["y1"]:.2f}'],['带符号色度','+0.25','−0.25'],['复合 S',f'{p["s0"]:.2f}',f'{p["s1"]:.2f}']],[330,270,260])
f.note(f'半和 = {p["yhat"]:.2f}，半差 = {p["chat"]:.2f}',GREEN)
f.note('半差仍是载波瞬时分量，不等于完整 RGB。')
f.save(8,'手算两行加减恢复亮度和瞬时色度')
f=Sheet('两种原图，复合波形完全一样','同一人工传输行对，完整 64 个样本均相等。')
f.panel('案例甲：有颜色，两行亮度一致',tintmap(y,amb_a)[:2])
f.panel('案例乙：无颜色，亮度行间交替',graymap(amb_y[:2]))
f.panel('两者共同的复合信号（灰度显示）',graymap(encode(y,amb_a)[:2]))
f.save(9,'整行模型的非唯一分解反例')
f=Sheet('单行陷波会拿掉某个亮度频率','三抽头模型：距离中心 −2、0、+2 样本。')
f.plot(freq,[(gain,BLUE)],'幅度增益','频率 / 采样率',(0,1),[0,.125,.25,.375,.5])
f.note('0.25 处为零，0.5 处又变成 1。')
f.note('这是陷波，不是标准电视低通滤波器。')
f.save(10,'真实三抽头陷波的幅频响应和边界')
f=Sheet('色度幅度突变时，陷波不再相消','上图为输入颜色幅度；下图为亮度误差。')
x=np.arange(26,39);f.plot(x,[(a[0,26:39],ORANGE)],'颜色 A','采样编号 n',(-.3,.3),[26,29,32,35,38])
f.plot(x,[(ny[0,26:39]-y[0,26:39],BLUE),(ny[1,26:39]-y[1,26:39],ORANGE)],'亮度误差','采样编号 n',(-.2,.2),[26,29,32,35,38])
f.note('蓝：第一行；橙：下一行。符号交替。')
f.save(11,'实际边缘泄漏位置、大小和两行反相')
f=Sheet('黑白细条纹也可能被解释成颜色','输入 Y=0.5+0.25cos，真实颜色为零。')
f.panel('真实亮度（四样本一周期）',graymap(stripe_y[:,8:32]))
f.panel('陷波后的亮度（内部无边缘处）',graymap(stripe_n[:,8:32]))
f.panel('陷波残差经同步解调后：人工色彩代理',tintmap(stripe_n[:,8:32],np.repeat(stripe_n_a[:,2:8],4,axis=1)))
f.save(12,'纯亮度纹理被三抽头模型误判成颜色')
f=Sheet('颜色沿传输行方向突变','模型中第4、5号行成一对；Y 都是 0.5。')
f.panel('原始颜色示意（第5号行起无色）',tintmap(y,a_boundary))
f.panel('两行梳状估计的亮度',graymap(by))
p=points[2];f.note(f'cos=1 时，半和 = {p["yhat"]:.3f}')
f.note(f'比真实亮度多 {p["dy"]:.3f}。')
f.save(13,'行间色度突变使梳状法产生横向挂点型误差')
f=Sheet('亮度沿传输行方向突变','颜色幅度恒为0.25，第4、5号行亮度不同。')
f.panel('原始亮度：第5号行起变暗',graymap(l_boundary))
f.panel('解调前色度残差（灰度偏置显示）',graymap(.5+lc))
p=points[3];f.note(f'cos=1 时，半差 = {p["chat"]:.2f}')
f.note('真实瞬时值0.25；恒定偏置多0.20。')
f.note('四点同步解调后，幅度仍为0.25。')
f.save(14,'行间亮度突变进入色度估计')
f=Sheet('把一整行存起来，才能同时求和差','下方是原理连接，未画真正的硬件电路。')
f.block('复合输入 S','一串随时间到达的采样')
f.down();f.block('保留前一整行','与当前行的同偏移样本对齐')
f.down();f.block('相加 / 相减，各除以 2','半和是 Y 估计；半差先校正载波符号')
f.down();f.block('色度同步解调','按行相位还原颜色分量')
f.save(15,'一行延迟缓冲与同步解调的功能链')
f=Sheet('传输相邻行不等于截图相邻像素行','隔行扫描概念图；只画 8 个显示行位置。')
for j in range(8):
    yy=f.y+20;col=BLUE if j%2==0 else ORANGE
    f.txt(50,yy,f'显示行 {j}',35,col)
    f.line([(280,yy+27),(885,yy+27)],col,7)
    f.txt(580,yy-14,'第一场' if j%2==0 else '第二场',34,col,'mt')
    f.y+=74
f.note('同一场：0 到 2 才是下一传输行。')
f.save(16,'同场顺序与两场合成空间行区别')
f=Sheet('隔一帧，色副载波再反相','按名义 525 行、每行 227.5 周期计算。')
f.note(f'一帧载波周期数：{res["frame_cycles"]:.1f}')
f.note(f'半帧场周期数：{res["field_cycles"]:.2f}')
f.table(['场起点编号','相位（度）'],[[i,p] for i,p in enumerate(phase)],[440,420])
f.note('仅场起点时间参考；不是某一像素的相位表。')
f.save(17,'精确计算场起点和帧相位循环')
f=Sheet('时间上的梳状滤波，遇到运动就会错','人工边缘向右移8个采样；同位置隔一帧反相。')
x=np.arange(24,48);f.plot(x,[(yt0[24:48],BLUE),(yt1[24:48],ORANGE),(ty[24:48],GREEN)],'亮度','采样编号 n',(0,1),[24,32,40,47])
f.note('蓝：前一帧；橙：后一帧；绿：半和。')
f.note('移动带内半和为0.5，原本两帧分别0.3、0.7。')
f.note('完整四点解调后，颜色幅度仍为0.25。')
f.save(18,'前后帧移动边界的时间梳状残影反例')
f=Sheet('信号一开始就分开，少做一次猜测','接口功能示意，非实物照片。')
f.block('复合视频 CVBS','Y 与调制色度在同一路')
f.down();f.block('接收端分离 Y / C','陷波、梳状或自适应估计')
f.y+=26
f.block('分离视频 S-Video','Y 和调制色度 C 使用不同信号路径')
f.down();f.block('接收端分别接收','仍需要色度解调，不需要这次混合分离')
f.save(19,'CVBS 与 S-Video 信号路径上的区别')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
for m in meta:
    with Image.open(HERE/m['path']) as im:assert im.size==(m['width'],m['height'])
print(json.dumps(res,ensure_ascii=False,indent=2))
