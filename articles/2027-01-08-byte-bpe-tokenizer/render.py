from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).parent;out=P/'assets/images';r=json.loads((P/'measurements.json').read_text())
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bg='#f6f1e8';ink='#173746';blue='#226f84';red='#b74a3c';gold='#ac792a'
def canvas(h):i=Image.new('RGB',(960,h),bg);return i,ImageDraw.Draw(i)
def t(d,x,y,v,size=38,c=ink):
 f=ImageFont.truetype(F,size);b=d.textbbox((x,y),v,font=f);assert b[0]>=0 and b[1]>=0 and b[2]<=960 and b[3]<=d._image.height,(v,b);d.text((x,y),v,font=f,fill=c)
def save(i,n):i.save(out/n,optimize=True)
# actual two separately trained tokenizers, same vocab size
im,d=canvas(1040);t(d,30,18,'同样五个汉字，同样大小的词表',46)
t(d,35,110,'输入：上海天气好',56)
t(d,35,210,'英文语料训练：15 个 token',43,red)
e=r['english']['example'];colors=['#f2d7cf','#eadcbe','#f2d7cf','#eadcbe','#f2d7cf']
for j,ch in enumerate(e['text']):
 x=32+j*180;t(d,x+63,310,ch,43)
 for k in range(3):
  a=x+k*60;d.rounded_rectangle((a,385,a+55,473),radius=6,fill=colors[j],outline=ink,width=1);t(d,a+7,405,f'{e["pieces"][j*3+k]["bytes"][0]:02X}',35,ink)
t(d,35,545,'中文语料训练：2 个 token',43,blue)
d.rounded_rectangle((35,645,724,790),radius=9,fill=blue);t(d,155,684,r['chinese']['example']['pieces'][0]['display'],52,'white')
d.rounded_rectangle((740,645,926,790),radius=9,fill=blue);t(d,798,684,r['chinese']['example']['pieces'][1]['display'],52,'white')
t(d,35,900,'两词表均269项；两次真实训练及编码。',40)
t(d,35,965,'非已训练语言模型的 tokenizer。',37)
save(im,'same-input.png')
# utf8 bytes decomposition exact
im,d=canvas(820);t(d,30,18,'不是每一个 token 都是一整个字符',45)
t(d,35,105,'“上”在 UTF-8 中由三个字节表示。',41)
for j,(x,b) in enumerate(zip([65,355,645],e['bytes'][:3])):
 d.rounded_rectangle((x,225,x+250,400),radius=10,fill='#e7e8dc')
 t(d,x+73,255,f'{b:02X}',65,blue)
 t(d,x+40,435,'字节 '+str(j+1),41)
t(d,35,560,'英文训练的分词器把这三个字节',42)
t(d,35,626,'分别变成三个 token。',42)
t(d,35,728,'图中两位十六进制数是字节的可读标记，不是ID。',35)
save(im,'utf8-bytes.png')
# initial pair frequencies
im,d=canvas(920);t(d,30,18,'小语料里，哪个相邻符号对重复最多？',46)
t(d,35,115,'实际训练：cat × 4，cats × 3，cap × 2',40)
pairs=sorted(r['toy']['trace'][0]['pair_counts'],key=lambda p:-p['count'])
for j,p in enumerate(pairs):
 y=225+j*140;t(d,38,y+16,' + '.join(p['pair']),43)
 d.rounded_rectangle((275,y,275+p['count']*59,y+85),radius=6,fill=blue if j==0 else '#92b6b7');t(d,305+p['count']*59,y+18,str(p['count']),44,blue)
t(d,35,822,'c + a 共9次，先成为新词片 ca。',43)
save(im,'pair-count.png')
# four true merge rounds
im,d=canvas(1040);t(d,30,18,'4 次实际合并，词表增加4项',46)
for x,lab in [(40,'本轮规则'),(410,'频次'),(580,'cat / cats / cap')]:t(d,x,108,lab,37)
for j,row in enumerate(r['toy']['trace']):
 y=190+j*187;left,right=row['rule'];d.rounded_rectangle((30,y,930,y+156),radius=9,fill='#e5e9dd')
 t(d,45,y+13,left+' + '+right,43,blue)
 t(d,430,y+15,str(row['count']),44)
 for k,w in enumerate(['cat','cats','cap']):
  t(d,580,y+8+k*45,' | '.join(row['after'][w]),35)
t(d,35,970,'每轮重新统计相邻符号对；不是提前固定长度。',36)
save(im,'merge-rounds.png')
# new input cata actual token IDs
im,d=canvas(790);t(d,30,18,'新字符串不在语料里，也可以组合已有片段',43)
for j,ex in enumerate([r['toy']['examples'][1],r['toy']['examples'][3]]):
 y=145+j*278;t(d,35,y,'输入 '+ex['text'],43);t(d,365,y+3,str(ex['count'])+' 个token',41,blue)
 for k,part in enumerate(ex['pieces']):
  x=55+k*450;d.rounded_rectangle((x,y+85,x+395,y+210),radius=10,fill=blue)
  t(d,x+30,y+97,part['display'],48,'white');t(d,x+170,y+108,'ID '+str(ex['ids'][k]),38,'white')
t(d,35,720,'不同的片段有各自词表编号；新词不必新建词条。',36)
save(im,'new-word.png')
# actual EN/ZH corpus and count comparators
im,d=canvas(860);t(d,30,18,'词表预算相同，合并机会却分配给不同语料',43)
for x,s in [(40,'目标文本'),(420,'英文训练'),(695,'中文训练')]:t(d,x,110,s,39)
for j,(lab,counts) in enumerate([('上海天气好',[r['english']['example']['count'],r['chinese']['example']['count']]),('weather',[r['heldout'][2]['count'],r['heldout'][4]['count']]),('猫脸表情',[r['heldout'][0]['count'],r['heldout'][3]['count']])]):
 y=225+j*170;d.rounded_rectangle((30,y,930,y+125),radius=10,fill='#e4e8de');t(d,45,y+30,lab,43)
 for k,num in enumerate(counts):t(d,460+k*275,y+27,str(num),56,blue if num==min(counts) else red)
t(d,35,760,'单位：token 数量；同为256初始字节+13合并。',36)
save(im,'same-size-tradeoff.png')
# unseen emoji 4 bytes tokens actual
im,d=canvas(790);t(d,30,18,'没见过的表情也能由基本字节表示',46)
t(d,35,105,'猫脸表情 U+1F431（训练语料未出现）',42)
ex=r['heldout'][0]
for j,part in enumerate(ex['pieces']):
 x=35+j*228;d.rounded_rectangle((x,240,x+211,420),radius=9,fill='#e5e9dd');t(d,x+65,275,part['display'],62,blue);t(d,x+35,450,'ID '+str(ex['ids'][j]),40)
t(d,35,585,'UTF-8 4字节 → 4 token → 解码为原表情',40)
t(d,35,710,'实际字节级输出，逐字节保留，而非猜字义。',36)
save(im,'unseen-emoji.png')
# pipeline actual saved tokenizer and ID
im,d=canvas(935);t(d,30,18,'文本如何变成语言模型接收的数字？',46)
steps=[('文本输入','上海天气好'),('UTF-8 字节','15 个字节'),('训练好的 BPE 规则','上海天气 | 好'),('映射到词表ID','268，267'),('解码恢复','上海天气好')]
for j,(name,value) in enumerate(steps):
 y=115+j*150;d.rounded_rectangle((35,y,925,y+113),radius=12,fill=blue if j==3 else '#e4e8dd');c='white' if j==3 else ink;t(d,55,y+15,name,39,c);t(d,510,y+15,value,41,c)
 if j<4:d.line((475,y+113,475,y+149),fill=ink,width=4)
t(d,35,880,'本次中文语料 tokenizer 的实际ID，非通用编号。',36)
save(im,'encode-decode.png')
