from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,math,json,hashlib
from collections import Counter
p=Path(__file__).parent;meta=[];ink='#273d50';bg='#faf5ea';blue='#367d94';light='#c8e0e6';orange='#e29b55';green='#2a8d76';gray='#bccbd0'
def begin(t,h=650):
 global im,d,H
 H=h;im=Image.new('RGB',(900,h),bg);d=ImageDraw.Draw(im);tx(450,32,t,42,anchor='mt')
def tx(x,y,t,s=34,c=ink,anchor='mm'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s,index=2);b=d.textbbox((x,y),str(t),font=f,anchor=anchor);assert b[0]>=0 and b[1]>=0 and b[2]<=900 and b[3]<=H,(t,b);d.text((x,y),str(t),fill=c,font=f,anchor=anchor)
def rect(x,y,w,h,c):d.rounded_rectangle((x,y,x+w,y+h),radius=7,fill=c)
def ln(a,b,c=ink,w=4):d.line([a,b],fill=c,width=w)
def save(i,role):
 f=f'assets/{i:02}.png';im.save(p/f);meta.append(dict(path=f,width=900,height=H,min_font_px=34,role=role))
def boxes(seq,x,y,w=58,h=76,highlight=(),colors=None):
 for i,v in enumerate(seq):
  xx=x+i*(w+6);rect(xx,y,w,h,orange if i in highlight else (colors[i] if colors else light));tx(xx+w/2,y+h/2,str(v),34)
a=[4,2,0,4,2,1,3,2,0,4,1,4];counts=np.bincount(a,minlength=5);cs=counts.cumsum();sorted_a=np.repeat(np.arange(5),counts).tolist()
rec=[(2,'A'),(1,'B'),(2,'C'),(0,'D'),(1,'E'),(2,'F')]
def stable_count(records,K):
 c=[0]*K
 for k,v in records:c[k]+=1
 pos=[];running=0
 for count in c:
  pos.append(running);running+=count
 start=pos.copy();out=[None]*len(records);trace=[]
 for k,v in records:
  i=pos[k];out[i]=(k,v);pos[k]+=1;trace.append((k,v,i))
 return out,c,start,trace
sr,rc,rs,tr=stable_count(rec,3)
rng=np.random.default_rng(20261230)
for _ in range(500):
 n=int(rng.integers(0,101));K=int(rng.integers(1,51));rr=[(int(v),i) for i,v in enumerate(rng.integers(0,K,size=n))]
 assert stable_count(rr,K)[0]==sorted(rr,key=lambda x:x[0])
photo=Image.open(p/'originals/photos/moon.jpg');photo.load();w,h=photo.size;x0=w//2-256;y0=h//2-256
crop=photo.convert('L').crop((x0,y0,x0+512,y0+512));arr=np.asarray(crop);hist=np.bincount(arr.ravel(),minlength=256);flat=np.repeat(np.arange(256,dtype=np.uint8),hist);assert np.array_equal(flat,np.sort(arr.ravel()));result=Image.fromarray(flat.reshape(512,512));median=tuple(int(flat[i]) for i in [len(flat)//2-1,len(flat)//2])
begin('真正参与计算的512×512像素',730)
im.paste(crop.resize((512,512)),(194,112));tx(450,669,'Apollo 11原图中央裁剪，保留8位灰度',34);save(1,'实际分析输入的中心512×512灰度裁剪')
begin('先换成12个简单的整数')
boxes(a,64,200);tx(450,341,'每个数在0至4之间',38);tx(450,580,'我们只关心数值排序，不比较任何两个数的大小',34);save(2,'贯穿小数组输入值')
begin('读一个数，对应位置加1',760)
for i in range(5):
 y=136+i*107;c=np.bincount(a[:i],minlength=5);tx(104,y+34,'开始' if i==0 else f'读{a[i-1]}',34)
 boxes(c,233,y,106,66,highlight=() if i==0 else [a[i-1]])
tx(497,103,'计数格索引：0、1、2、3、4',34)
tx(450,724,'前4次实际读数；橙格是刚增加的位置',34);save(3,'数组前四步计数状态')
begin('12个数最后只需要5个计数格',690)
for j,k in enumerate(counts):
 x=135+j*156;rect(x,520-k*76,90,k*76,blue);tx(x+45,520-k*76-28,k,34);tx(x+45,562,j)
tx(450,628,'横轴：整数值；柱高：出现次数',34);save(4,'实际完整小数组计数')
begin('从0到4依次取出，就已排好序')
boxes(sorted_a,64,216,colors=[['#d6e8e9','#d4dfc2','#f2d3aa','#ddc6dd','#bcd7e0'][i] for i in sorted_a])
for i,(k,end) in enumerate(zip(counts,cs)):
 start=end-k;x=64+64*start;ln((x,330),(x+64*k-6,330),blue,6);tx(x+(64*k-6)/2,382,f'{k}个',34)
tx(450,582,'按计数复制每个值，并不需要交换原数组',34);save(5,'按计数构建已排序数组')
begin('累计计数直接告诉我们第几小',750)
for i,k in enumerate(counts):
 y=138+i*111;tx(100,y+30,i,38);n=cs[i];rect(215,y,n*43,60,blue);tx(802,y+30,f'{n}个',34)
tx(450,716,'横向柱：小于等于这个值的累计数量',34);save(6,'小数组累计计数用于定位排名')
begin('但记录还带着自己的身份',690)
for i,(v,tag) in enumerate(rec):
 x=99+i*122;rect(x,180,108,140,light);tx(x+54,219,str(v),40);tx(x+54,282,tag,38)
tx(450,402,'数字是排序键，字母是关联记录',36)
tx(450,585,'A、C、F都是键2，排序后仍可能需要原顺序',34);save(7,'有重复键的关联记录真实输入')
begin('预先给每一组键留出位置')
for i,k in enumerate([0,1,2]):
 x=[145,328,633][i];tx(x,159,f'键{k}',36);tx(x,216,f'起点{rs[i]}',34)
for left,right in [(91,199),(213,443),(457,809)]:ln((left,281),(right,281),blue,5)
for i in range(6):
 x=91+i*122;rect(x,310,108,103,[light,'#eacfa8','#eacfa8','#c5dbe7','#c5dbe7','#c5dbe7'][i]);tx(x+54,364,i,40)
tx(450,552,'键0占位置0；键1占1–2；键2占3–5',34);save(8,'排好序以后每类键的起始位置')
begin('扫描原记录，写入相应组的下一个空位',790)
out=[None]*6
for j in range(6):tx(281+j*94,104,j,34)
for i,(k,v,j) in enumerate(tr):
 out[j]=v;y=135+i*99;tx(114,y+30,f'{k}{v}',34);boxes([v or '·' for v in out],237,y,88,64,highlight=[j])
tx(450,755,'每次只移动该键的写指针，橙格为新写入',34);save(9,'六次稳定计数排序实际状态')
begin('相同键保持原顺序，才叫稳定',720)
for y,items,label in [(170,[f'{k}{v}' for k,v in sr],'正向扫描'),(390,[f'{k}{v}' for k,v in stable_count(rec[::-1],3)[0]],'反向扫描')]:
 tx(120,y+42,label,34);boxes(items,247,y,91,78)
tx(450,656,'相同起点写指针规则，反向扫描会反转同键次序',34);save(10,'正确稳定与错误反向扫描结果比较')
begin('真实月面裁剪的256桶计数',730)
mx=int(max(hist));X=lambda z:153+z*2.62;Y=lambda cnt:555-cnt/mx*360
for j in [0,64,128,192,255]:
 xx=X(j);tx(xx,601,str(j),34)
for v in [0,mx//2,mx]:
 yy=Y(v);ln((153,yy),(830,yy),gray,2);tx(133,yy,str(v),34,anchor='rm')
for i,c in enumerate(hist):
 ln((X(i),555),(X(i),Y(c)),blue,3)
tx(450,655,'横轴：灰度值；纵轴：像素数；共262144个',34)
tx(450,696,f'实际出现{int(np.count_nonzero(hist))}种灰度',34);save(11,'实际512²月面图全部256灰度计数')
begin('排序后，像素的位置完全被打乱',730)
im.paste(result,(194,112));tx(450,669,'这是同批像素按数值升序重排，不是图像增强',34);save(12,'真实月面灰度像素按排序重排后的图')
begin('小范围整数，计数格比数据少得多',670)
for i,(t,n,c) in enumerate([('计数桶',256,orange),('读入像素',arr.size,blue),('输出像素',arr.size,green)]):
 y=165+i*140;tx(120,y+28,t,34);
 if n==256:ln((255,y),(255,y+55),c,4)
 else:rect(255,y,435*n/arr.size,55,c)
 tx(790,y+28,f'{n}',34)
tx(450,629,'标记表示极小的256桶；其余两柱按统一比例',34);save(13,'照片计数排序实际循环数量量级')
begin('键值再稀疏，就不该开满所有格')
boxes([0,7,10**9],105,180,213,95)
tx(450,338,'只有3个整数，却跨越十亿个索引',36)
tx(450,448,'开1,000,000,001个8字节计数格',34);tx(450,515,'≈8.0 GB，只为存三个数的计数',40)
tx(450,606,'此时换比较排序或稀疏数据结构更合理',34);save(14,'巨大稀疏键域直接计数开销反例')
q=p/'originals/photos/moon.jpg';meta.append(dict(path=str(q.relative_to(p)),width=w,height=h,role='NASA Apollo 11真实月面轨道照片'))
(p/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(p/'calculation.json').write_text(json.dumps(dict(input=a,counts=counts.tolist(),prefix=cs.tolist(),sorted=sorted_a,records=rec,stable_records=sr,stable_trace=tr,stable_random_cases=500,photo_size=[w,h],crop_box=[x0,y0,x0+512,y0+512],pixels=arr.size,crop_sha256=hashlib.sha256(arr.tobytes()).hexdigest(),sorted_sha256=hashlib.sha256(flat.tobytes()).hexdigest(),histogram=hist.tolist(),median_pair=median,min=int(flat[0]),max=int(flat[-1]),distinct=int(np.count_nonzero(hist))),indent=2)+'\n')
