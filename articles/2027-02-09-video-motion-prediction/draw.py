from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import subprocess,json,math
root=Path(__file__).parent;meta=[]
def begin(title,h=690):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),'#f7f5ef');d=ImageDraw.Draw(im);tx(450,42,title,43,anchor='mt')
def tx(x,y,t,s=34,c='#273a4c',anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),font=f,fill=c,anchor=anchor)
def box(x,y,w,h,c='#35788b',outline=None):d.rectangle((x,y,x+w,y+h),fill=c,outline=outline,width=4)
def line(a,b,c='#325b73',w=5):d.line([a,b],fill=c,width=w)
def save(n,role):
 p=f'assets/{n:02}.png';im.save(root/p);meta.append(dict(path=p,width=900,height=H,min_font_px=34,role=role))
def paste(arr,x,y,scale=1):
 a=Image.fromarray(arr.astype('uint8')).resize((int(arr.shape[1]*scale),int(arr.shape[0]*scale)),Image.Resampling.NEAREST);im.paste(a,(x,y))
W,H0,N=320,192,60
rng=np.random.default_rng(260230)
yy,xx=np.indices((H0,W))
bg=np.zeros((H0,W,3),np.uint8)
bg[:,:,0]=(30+((xx//8+yy//8)%2)*25+xx//8).astype('uint8')
bg[:,:,1]=(50+yy//2).astype('uint8');bg[:,:,2]=70+((xx//16)%4)*23
yy2,xx2=np.indices((64,64))
obj=np.empty((64,64,3),np.uint8);obj[:,:,0]=210;obj[:,:,1]=(60+((xx2//4+yy2//4)%2)*130).astype('uint8');obj[:,:,2]=60+yy2*2
# fixed asymmetric texture yields unambiguous 16x16 test region
obj[12:30,8:32,0]=rng.integers(140,255,size=(18,24),dtype='uint8')
frames=[]
for i in range(N):
 a=bg.copy();x=16+4*i;a[64:128,x:x+64]=obj;frames.append(a)
F=np.stack(frames)
raw=F.tobytes()
def run(args,inp=None):return subprocess.run(args,input=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout
metrics={};dec={}
for name,g in [('intra',1),('inter',60)]:
 p=root/'originals'/f'{name}.mp4'
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H0}','-r','12','-i','-','-an','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-g',str(g),'-bf','0','-sc_threshold','0','-threads','1',str(p)]
 run(cmd,raw)
 fr=json.loads(run(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=pict_type,pkt_size','-of','json',str(p)]))['frames']
 arr=np.frombuffer(run(['ffmpeg','-v','error','-i',str(p),'-f','rawvideo','-pix_fmt','rgb24','-']),dtype='uint8').reshape(F.shape);dec[name]=arr
 delta=arr.astype('float64')-F.astype('float64');mse=float(np.mean(delta**2))
 metrics[name]={'size_bytes':p.stat().st_size,'frames':[{'type':a['pict_type'],'size':int(a['pkt_size'])} for a in fr],'mae_rgb':float(np.mean(abs(delta))),'psnr_rgb_db':10*math.log10(255**2/mse)}
 assert len(fr)==N and arr.shape==F.shape
assert all(x['type']=='I' for x in metrics['intra']['frames'])
assert metrics['inter']['frames'][0]['type']=='I' and all(x['type']=='P' for x in metrics['inter']['frames'][1:])
P,C=F[10],F[11];Y,X=76,72
block=C[Y:Y+16,X:X+16];scores={str(dx):int(np.sum(abs(block.astype('int32')-P[Y:Y+16,X+dx:X+dx+16].astype('int32')))) for dx in range(-8,9)}
best=min(scores,key=scores.get);assert best=='-4' and scores[best]==0
same=np.abs(C.astype('int16')-P.astype('int16'));prediction=P.copy()
# illustrative oracle copy only where the translated object actually sits
prediction[64:128,60:124]=P[64:128,56:120]
err=np.abs(C.astype('int16')-prediction.astype('int16'))
def label2(a,b):tx(230,135,a,36);tx(670,135,b,36)
begin('同一段原创动画，两个相邻画面')
label2('第10帧','第11帧');paste(P,60,200,1.1);paste(C,488,200,1.1);box(60+56*1.1,200+64*1.1,64*1.1,64*1.1,None,'#fff');box(488+60*1.1,200+64*1.1,64*1.1,64*1.1,None,'#fff');tx(450,500,'两帧之间方块右移4像素',38);line((370,570),(530,570),'#35788b',8);d.polygon([(530,570),(503,551),(503,589)],fill='#35788b');save(1,'实际源动画相邻帧')
begin('不动的背景无需反复猜测')
label2('前一帧局部','当前帧局部');paste(P[8:40,8:72],65,220,5);paste(C[8:40,8:72],515,220,5);tx(450,530,'这两个局部 RGB 字节全部相同',34);save(2,'真实静止背景像素对照')
begin('原地相减，移动的纹理也变成差值')
paste(np.clip(same*3,0,255),90,150,2.25);tx(450,640,'RGB绝对差×3，截断至255',34);save(3,'两帧真实逐RGB绝对差')
begin('先从当前帧选一个16×16块')
paste(C,90,155,2.25)
box(90+X*2.25,155+Y*2.25,16*2.25,16*2.25,None,'#fff')
tx(450,640,f'当前块左上角：({X}, {Y}) 像素',34);save(4,'实际选取的当前图块')
begin('在上一帧寻找相似内容')
paste(P,90,155,2.25)
box(90+(X-8)*2.25,155+Y*2.25,32*2.25,16*2.25,None,'#fff')
box(90+(X-4)*2.25,155+Y*2.25,16*2.25,16*2.25,None,'#f1a637')
tx(450,640,'白框扫描范围；橙框最佳候选',34);save(5,'真实搜索窗口及最优位置')
begin('偏移多少，差值最小？')
xs=list(range(-8,9));m=max(scores.values())
for i,x in enumerate(xs):box(100+i*40,465-310*scores[str(x)]/m,28,310*scores[str(x)]/m,'#c6754a' if x!=-4 else '#2c948d')
line((95,465),(795,465),'#244357',3)
for x in [-8,-4,0,4,8]:tx(114+(x+8)*40,520,str(x),34)
tx(450,115,'SAD（相对最高柱）',34);tx(450,585,'候选块横向偏移（像素）',34);tx(450,640,'−4 像素处绝对差为0',34);save(6,'真实17候选SAD扫描')
begin('最佳块与当前块实际相同')
label2('前帧偏移−4','当前帧目标');paste(P[Y:Y+16,X-4:X-4+16],120,200,16);paste(block,525,200,16);tx(450,550,'256个像素、768个RGB分量',34);tx(450,610,'全部一致',42);save(7,'真实最优匹配像素')
begin('向量与残差承担不同职责')
for i,(t,c) in enumerate([('前帧参考','#8bb1bd'),('位移取样','#dda974'),('再加残差','#73aa9b')]):
 x=60+i*275;box(x,210,245,150,c);tx(x+123,285,t,36)
for x in [315,590]:line((x,285),(x+20,285),'#30485b',5)
tx(450,465,'先预测内容，再记录没预测对的变化',34);save(8,'概念性的预测加残差过程')
begin('旧位置本应露出背景，却留了条带')
paste(prediction,90,150,2.25);box(90+56*2.25,150+64*2.25,4*2.25,64*2.25,None,'#fff');line((216,366),(155,445),'#fff',5);tx(450,640,'白框：只搬移方块，留下旧位置条带',34);save(9,'真实固定背景与移动块构造的部分预测')
begin('预测之后仍须传递剩余误差')
paste(np.clip(err*3,0,255),90,150,2.25);tx(450,640,'RGB绝对差×3，截断至255',34);save(10,'遮挡露出背景的真实残差反例')
begin('实际编码：I帧与P帧的分组')
for i in range(2):
 y=170+i*170;tx(110,y+35,'全I' if i==0 else 'I+P',34)
 for j in range(60):box(200+(j%30)*19,y+(j//30)*43,15,36,'#c6744e' if metrics[('intra','inter')[i]]['frames'][j]['type']=='I' else '#387c91')
tx(450,555,'橙：I帧；蓝：P帧',34);save(11,'ffprobe的逐帧类型60×2')
begin('实际每帧数据大小差异')
maxv=max(x['size'] for v in metrics.values() for x in v['frames'])
for nm,c in [('intra','#c6754a'),('inter','#287f8e')]:
 a=metrics[nm]['frames'];d.line([(95+700*i/59,495-340*v['size']/maxv) for i,v in enumerate(a)],fill=c,width=5)
line((95,495),(795,495),'#2e4b5c',3);tx(55,155,str(maxv),34);tx(55,495,'0',34);tx(95,545,'0',34);tx(795,545,'59',34)
tx(450,120,'每帧包大小（字节）',34);tx(450,545,'帧编号（从0起）',34);tx(270,610,'全I帧',34,'#c6754a');tx(630,610,'I+P',34,'#287f8e');save(12,'真实ffprobe帧包大小曲线')
begin('同样60帧，MP4文件字节数')
m=max(v['size_bytes'] for v in metrics.values())
for i,(nm,c) in enumerate([('intra','#c6754a'),('inter','#287f8e')]):
 y=180+i*190;tx(105,y+35,'全I' if i==0 else 'I+P');box(190,y,465*metrics[nm]['size_bytes']/m,70,c);tx(760,y+35,metrics[nm]['size_bytes'],34)
tx(450,595,'同编码器配置，仅变GOP长度',34);save(13,'两个真实封装MP4文件大小')
begin('解码回来的同一帧')
label2('全I帧解码','I+P 解码');paste(dec['intra'][11],60,200,1.1);paste(dec['inter'][11],488,200,1.1)
tx(450,510,'从真实MP4解码的RGB输出',34);save(14,'真实解码帧视觉对照')
begin('相同CRF不代表完全相同画质',640)
for i,(nm,c) in enumerate([('intra','#c6754a'),('inter','#287f8e')]):
 y=165+i*180;v=metrics[nm];tx(155,y+38,'全I' if i==0 else 'I+P');tx(465,y+30,f"PSNR {v['psnr_rgb_db']:.2f} dB",38,c);tx(465,y+92,f"RGB MAE {v['mae_rgb']:.2f}",34)
tx(450,565,'所有60帧、按源RGB比较',34);save(15,'真实误差与PSNR，非感知质量保证')
(root/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(root/'calculation.json').write_text(json.dumps({'source_size':[W,H0,N],'fps':12,'x264_preset':'medium','crf':18,'seed':260230,'scores':scores,'best_dx':best,'metrics':metrics,'naive_nonzero':int(np.count_nonzero(np.any(same,axis=2))),'predicted_nonzero':int(np.count_nonzero(np.any(err,axis=2)))},indent=2))
