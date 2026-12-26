from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,math
import numpy as np
R=Path(__file__).resolve().parent;OUT=R/'assets/images'
J=json.loads((R/'measurements.json').read_text()); terms=J['terms']; C=np.array(J['count']); Q=np.array([int(t in J['query'].split()) for t in terms])
BG='#f5f3eb'; INK='#182f42'; BLUE='#346e9b'; TEAL='#15816d'; ORANGE='#b76120'; PALE='#e5ecec'; WHITE='#ffffff'
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def t(d,p,s,sz=36,c=INK,anchor=None): d.text(p,str(s),font=ImageFont.truetype(F,sz),fill=c,anchor=anchor)
def new(h,title):
 im=Image.new('RGB',(960,h),BG);d=ImageDraw.Draw(im);t(d,(45,32),title,46);return im,d
def box(d,b,c=WHITE):d.rounded_rectangle(b,18,fill=c,outline='#c7d5d7',width=3)
def save(im,s):im.save(OUT/(s+'.png'),optimize=True)
def bar(d,y,x,val,color,scale=620):
 d.rounded_rectangle((x,y,x+scale,y+40),9,fill=PALE)
 if val>0:d.rounded_rectangle((x,y,x+val*scale,y+40),9,fill=color)
 t(d,(x+scale+18,y+20),f'{val:.3f}',36,anchor='lm')
def score_panel(d,y,label,vals,sort=True):
 t(d,(55,y),label,40);order=np.argsort(-np.array(vals),kind='stable') if sort else list(range(5))
 for j,i in enumerate(order):
  yy=y+85+j*86;t(d,(67,yy+20),chr(65+i),40,anchor='lm');bar(d,yy,135,vals[i],TEAL if i==1 else BLUE)
im,d=new(1300,'同样的查询，排名变了')
t(d,(55,104),'查询：渲染 错位',43,ORANGE)
score_panel(d,190,'只按词频（余弦）',J['tf_scores'])
score_panel(d,710,'加入 IDF（余弦）',J['tfidf_scores'])
t(d,(65,1240),'绿色 B 是唯一含有“错位”的笔记。',36)
save(im,'ranking')
im,d=new(850,'五条人工分词的笔记')
for i,s in enumerate(J['docs']):
 y=150+i*125;box(d,(48,y,912,y+104)); t(d,(77,y+52),chr(65+i),42,anchor='lm')
 x=145
 for word in s.split():
  color=ORANGE if word=='错位' else (BLUE if word=='渲染' else INK)
  t(d,(x,y+52),word,40,color,anchor='lm');x+=125
t(d,(480,802),'空格就是分词边界，重复词保留',36,anchor='mm');save(im,'corpus')
im,d=new(1000,'每个词占一列')
x0=147;y0=220; step=97;rh=103
for j,w in enumerate(terms):
 t(d,(x0+j*step+43,156),w,36,anchor='mm')
 if w in J['query'].split():
  d.rounded_rectangle((x0+j*step-6,113,x0+j*step+92,y0+6*rh-5),7,outline=ORANGE,width=5)
for i,row in enumerate([*C,Q]):
 y=y0+i*rh;t(d,(65,y+39),'ABCDE查'[i],39,anchor='mm')
 for j,v in enumerate(row):
  x=x0+j*step;d.rounded_rectangle((x,y,x+84,y+78),11,fill=['#e7edea','#b7d5e4','#6ca7c4','#376a9b'][v])
  t(d,(x+42,y+39),int(v),40,'white' if v==3 else INK,anchor='mm')
t(d,(480,902),'“查”是查询，不计入五份语料',36,anchor='mm')
t(d,(480,956),'橙框标出“渲染”“错位”',36,ORANGE,anchor='mm');save(im,'counts')
im,d=new(820,'只按词频：A 仍然分更高')
qnorm=np.linalg.norm(Q)
for i in range(2):
 y=145+i*330;box(d,(45,y,915,y+290));a=C[i];dot=int((a*Q).sum());s=' + '.join(str(int(z*z)) for z in a if z)
 t(d,(75,y+25),f'{chr(65+i)}：点积 = {dot}',42)
 t(d,(75,y+91),f'文档长度 = √({s})',39)
 t(d,(75,y+153),f'查询长度 = √{int((Q*Q).sum())}',36)
 t(d,(75,y+220),f'{dot} ÷ ({np.linalg.norm(a):.3f} × {qnorm:.3f}) ≈ {J["tf_scores"][i]:.3f}',38,TEAL if i else BLUE)
save(im,'tf-cosine')
im,d=new(750,'文档频率不是词出现次数')
for i,w in enumerate(['图层','渲染','错位']):
 j=terms.index(w);y=145+i*170;t(d,(62,y+38),w,40,anchor='lm')
 for k,row in enumerate(C):
  x=235+k*100;box(d,(x,y,x+77,y+82),TEAL if row[j]>0 else PALE);t(d,(x+39,y+41),chr(65+k),39,WHITE if row[j]>0 else INK,anchor='mm')
 t(d,(900,y+41),f'DF={J["df"][j]}',37,anchor='rm')
t(d,(65,677),'绿色：文档含有该词，每份只计一次',37,TEAL);save(im,'df')
im,d=new(820,'越少见，IDF 权重越高')
for i,w in enumerate(['图层','渲染','错位']):
 j=terms.index(w);df=J['df'][j];val=J['idf'][j];y=146+i*200;box(d,(53,y,907,y+165))
 t(d,(75,y+25),f'{w}（{df}/5 篇）',40)
 t(d,(75,y+93),f'1 + ln(6/{1+df}) ≈ {val:.3f}',41,ORANGE if w=='错位' else INK)
t(d,(480,784),'固定这 5 份文档计算',36,anchor='mm');save(im,'idf')
im,d=new(1270,'乘上 IDF 后再比较')
qs=J['qraw'];t(d,(55,115),'查询未归一化向量（非零列）',38)
qparts='  '.join(f'{w} {qs[terms.index(w)]:.3f}' for w in J['query'].split())
t(d,(55,178),qparts,39,ORANGE)
for i in range(2):
 a=J['raw'][i];dot=J['raw_dots'][i];norm=J['norms'][i];score=J['tfidf_scores'][i];y=261+i*460
 box(d,(50,y,910,y+421)); t(d,(80,y+28),f'{chr(65+i)} 的非零权重',42)
 pp=[f'{w} {a[j]:.3f}' for j,w in enumerate(terms) if a[j]]
 t(d,(80,y+102),'   '.join(pp[:2]),38)
 if len(pp)>2:t(d,(80,y+166),'   '.join(pp[2:]),38)
 j=terms.index('渲染' if i==0 else '错位')
 t(d,(80,y+232),f'点积：{a[j]:.3f} × {qs[j]:.3f} ≈ {dot:.3f}',38)
 t(d,(80,y+297),f'长度：文档 {norm:.3f} / 查询 {J["qnorm"]:.3f}',36)
 t(d,(80,y+365),f'{dot:.3f} ÷ ({norm:.3f} × {J["qnorm"]:.3f}) ≈ {score:.3f}',38,TEAL if i else BLUE)
t(d,(480,1230),'图中小数舍入，仅供手算参考',36,anchor='mm');save(im,'weighted')
im,d=new(1300,'近义词让同一套检索失效')
score_panel(d,145,'查询：渲染 偏移',J['controls']['渲染 偏移']['scores'])
score_panel(d,695,'查询：偏移',J['controls']['偏移']['scores'])
t(d,(55,1225),'“偏移”未出现在已拟合词表中',38,ORANGE)
save(im,'controls')
metadata=[]
for p in sorted(OUT.glob('*.png')):
 with Image.open(p) as im: im.load();metadata.append(dict(path='assets/images/'+p.name,width=im.width,height=im.height,min_font_px=36,identity='真实 scikit-learn 实验输入/输出的原创教学可视化，非线上产品实拍'))
(R/'figure-metadata.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
