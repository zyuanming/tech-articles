from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,json
p=Path(__file__).parent;meta=[];ink='#273f52';bg='#f9f4e8';blue='#357b96';light='#c8e4e9';orange='#dfa05a';green='#2c8f76';gray='#b6c0c8'
def begin(t,h=650):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),bg);d=ImageDraw.Draw(im);tx(450,32,t,42,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),fill=c,font=f,anchor=anchor)
def rect(x,y,w,h,c=light,outline=ink):d.rectangle((x,y,x+w,y+h),fill=c,outline=outline,width=3)
def ln(a,b,c=ink,w=4):d.line([a,b],fill=c,width=w)
def dim(a,b,label,at):
 ln(a,b,ink,3)
 for x,y in [a,b]:
  if a[0]==b[0]:ln((x-10,y),(x+10,y),ink,3)
  else:ln((x,y-10),(x,y+10),ink,3)
 tx(*at,label,34)
def save(i,role):
 f=f'assets/{i:02}.png';im.save(p/f);meta.append(dict(path=f,width=900,height=H,min_font_px=34,role=role))
a4=(210,297);letter=(215.9,279.4);sizes=[(841,1189),(594,841),(420,594),(297,420),(210,297),(148,210),(105,148),(74,105),(52,74),(37,52),(26,37)]
sq2=math.sqrt(2);W=1000/2**.25;L=1000*2**.25
def paper(x,y,w,h,lab=None,c=light):
 rect(x,y,w,h,c)
 if lab:tx(x+w/2,y+h/2,lab,40)
begin('A4上的两个数字',700)
paper(302,134,210*1.25,297*1.25,'A4')
dim((302,548),(302+210*1.25,548),'210 mm',(433,586))
dim((598,134),(598,134+297*1.25),'297 mm',(706,322))
tx(450,665,'名义尺寸；不是凭视觉选出的长方形',34);save(1,'A4真实名义边长尺寸')
begin('照着长边的中点裁，两半再转90°')
paper(90,130,210*1.2,297*1.2);ln((90,130+297*.6),(342,130+297*.6),green,5)
tx(216,211,'上半');tx(216,394,'下半')
paper(529,160,148.5*1.2,210*1.2,'一半')
dim((529,449),(529+148.5*1.2,449),'148.5 mm',(617,482))
dim((747,160),(747,412),'210 mm',(797,289))
tx(450,587,'一半转向竖直，原短边变成新长边',34);save(2,'实际A4对半与旋转尺寸')
begin('如果纸是正方形')
paper(100,145,330,330);ln((100,310),(430,310),green,6)
paper(570,148,165,330)
tx(266,530,'原来1∶1');tx(653,530,'折后1∶2')
tx(450,600,'面积少一半，形状却明显变窄',34);save(3,'正方形不满足折半相似反例')
begin('如果纸的长边是短边的1.5倍')
paper(116,141,240,360);ln((116,321),(356,321),green,6)
paper(543,151,180,240)
tx(236,551,'原比1.500');tx(633,436,'新比1.333')
tx(450,602,'虽然更接近，但形状仍有变化',34);save(4,'3比2长方形折半反例')
begin('让两张纸缩放以后能重合',680)
paper(100,136,260,260*sq2);ln((100,136+130*sq2),(360,136+130*sq2),green,6)
tx(230,540,'短边 W');tx(67,319,'L',38)
paper(535,160,184,260);tx(627,460,'L/2');tx(775,290,'W')
tx(450,600,'原比 L/W ＝ 新比 W/(L/2)',40);save(5,'折半相似关系对应的四条边')
begin('根号2也能用一个正方形画出来',690)
paper(205,148,310,310);ln((205,458),(515,148),orange,8)
tx(360,503,'1');tx(163,303,'1');tx(352,290,'√2',39)
d.rectangle((205,531,205+310*sq2,573),fill=orange);tx(425,626,'把斜边横放：长度√(1²＋1²)',34);save(6,'单位正方形勾股构造根号二')
begin('原点：A0面积理想值1平方米')
paper(291,117,252,252*sq2,'A0')
tx(668,285,f'{L:.2f} mm');tx(417,517,f'{W:.2f} mm')
tx(450,598,'理想尺寸：短边约840.90，长边1189.21',34);save(7,'理想A0面积与比例求尺寸')
begin('A0连续四轮对半，得到16张A4',670)
x,y=134,150;ww,hh=632,632/sq2
for j in range(4):
 for i in range(4):
  rect(x+i*ww/4,y+j*hh/4,ww/4,hh/4,orange if (i,j)==(0,0) else light)
  tx(x+(i+.5)*ww/4,y+(j+.5)*hh/4,'A4',34)
ln((x+ww/2,y),(x+ww/2,y+hh),green,7);ln((x,y+hh/2),(x+ww,y+hh/2),green,7)
tx(450,625,'理想尺寸，横置A0；每次沿当前长边对半',34);save(8,'A0四次裁切的16等分')
begin('实际标准用整数毫米',830)
tx(100,110,'规格');tx(345,110,'名义尺寸');tx(728,110,'实际比值')
for i,(w,l) in enumerate(sizes[:7]):
 y=160+i*85;tx(100,y,f'A{i}',36);tx(345,y,f'{w} × {l} mm',34);tx(728,y,f'{l/w:.5f}',34,blue);ln((55,y+41),(845,y+41),gray,2)
tx(450,794,'最后一列：长边 ÷ 短边；√2≈1.41421',34);save(9,'ISO标准A0–A6实际比例差异')
begin('裁出的148.5 mm与标准148 mm')
for x,w,lab in [(125,148.5,'对半裁'),(530,148,'标准A5')]:
 paper(x,145, w*1.5,315,lab);tx(x+w*.75,502,f'{w} × 210 mm')
tx(450,599,'实际短边相差0.5 mm；图中不夸大此差值',34);save(10,'A4物理对半与A5名义尺寸微小差异')
def pagecontent(x,y,w,h):
 paper(x,y,w,h);rect(x+.12*w,y+.10*h,.76*w,.18*h,blue,None)
 for i in range(6):
  ln((x+.12*w,y+(.36+i*.087)*h),(x+.81*w,y+(.36+i*.087)*h),ink,max(2,int(w/50)))
begin('缩小不是把字体压扁，而是同倍缩放',700)
pagecontent(104,138,260,260*sq2);pagecontent(545,138,260/sq2,260)
tx(234,545,'A4内容100%');tx(637,441,'A5约70.7%')
tx(450,646,'高、宽与所有字号都乘同一个缩放系数',34);save(11,'A4内容缩至理想A5同比例')
begin('A4与美国Letter并不是同样的纸',700)
x,y=294,130;scale=1.5
d.rectangle((x,y,x+a4[0]*scale,y+a4[1]*scale),fill=light,outline=blue,width=5)
d.rectangle((x,y,x+letter[0]*scale,y+letter[1]*scale),outline=orange,width=6)
tx(450,99,'左上角对齐',34);tx(450,607,'蓝：A4 210×297 mm',34,blue);tx(450,657,'橙：Letter 215.9×279.4 mm',34,ink)
save(12,'真实名义A4与Letter共左上角叠加对比')
begin('A4放进Letter：缩小到94.07%',710)
scale=1.58;ratio=min(letter[i]/a4[i] for i in [0,1]);x=280;y=130;ww,hh=letter[0]*scale,letter[1]*scale
paper(x,y,ww,hh,None,'#f8dfb9');w,h=a4[0]*ratio*scale,a4[1]*ratio*scale;xx=x+(ww-w)/2
d.rectangle((xx,y,xx+w,y+h),fill=light,outline=blue,width=5)
tx(450,606,f'缩后宽{a4[0]*ratio:.2f} mm，高279.4 mm')
tx(450,657,f'左右各留{(letter[0]-a4[0]*ratio)/2:.2f} mm（忽略打印机边距）',34)
save(13,'按最小比例适配Letter的真实数值')
# Photos metadata
for fn,role in [('museum.jpg','巴塞罗那科学博物馆A0至A8实际大小展品'),('fold.jpg','A4对半折实际纸张')]:
 q=p/'originals/photos'/fn;im=Image.open(q);meta.append(dict(path=str(q.relative_to(p)),width=im.width,height=im.height,role=role))
(p/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(p/'calculation.json').write_text(json.dumps(dict(ideal_a0=[W,L],sizes=[dict(format=f'A{i}',w=w,h=h,ratio=h/w,ideal_area_m2=2**-i,actual_area_m2=w*h/1e6) for i,(w,h) in enumerate(sizes)],ideal_adjacent_scale=1/sq2,a4_to_a5=min(148/210,210/297),letter_fit=ratio,letter_fit_width_mm=a4[0]*ratio,letter_margin_mm=(letter[0]-a4[0]*ratio)/2),indent=2)+'\n')
