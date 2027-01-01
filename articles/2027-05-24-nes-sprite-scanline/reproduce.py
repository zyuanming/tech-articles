"""NES-like scanline selection teaching model; original shapes; no commercial assets."""
from pathlib import Path
from dataclasses import dataclass,replace
from PIL import Image,ImageDraw,ImageFont
import numpy as np
import hashlib,json,os
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next((f for f in [os.getenv('NES_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file()),None)
if FONT is None:raise RuntimeError('Chinese font required')
W=960;BG='#f7f5ef';INK='#193243';BLUE='#247ca2';ORANGE='#c95538';GREEN='#168a75';PALE='#e1eded';meta=[]
TILE=np.array([[int(c) for c in s] for s in ['00111100','01111110','11100111','11011011','11111111','11011011','01100110','00111100']],np.uint8)
COLORS=[(255,191,95),(93,205,206),(202,159,248),(169,223,123)]
BG_RGB=(28,45,62);BACK_OPAQUE=(95,108,124)
@dataclass(frozen=True)
class Sprite:
    id:int
    x:int
    top:int
    height:int=8
    palette:int=0
    tile:int=3
    transparent:bool=False
    behind:bool=False
    pattern:str='shape'
    @property
    def ybyte(self):return self.top-1
    @property
    def attrs(self):return self.palette|(32 if self.behind else 0)
    def row(self,y):
        if self.transparent:return np.zeros(8,np.uint8)
        if self.pattern=='solid':return np.ones(8,np.uint8)
        return TILE[(y-self.top)%8]
def select(sprites,y,limit=8):
    # Strictly visible display row teaching model, normal aligned OAM ordering.
    assert 0<=y<240 and len(sprites)<=64
    out=[]
    for sp in sprites:
        if sp.top<=y<sp.top+sp.height:
            out.append(sp)
            if len(out)==limit:break
    return out
def eligible(sprites,y):return [sp for sp in sprites if sp.top<=y<sp.top+sp.height]
def render(sprites,limit=8,bgmask=None):
    img=np.zeros((240,256,3),np.uint8)+np.array(BG_RGB,np.uint8)
    if bgmask is None:bgmask=np.zeros((240,256),bool)
    img[bgmask]=BACK_OPAQUE
    owner=np.full((240,256),-1,int)
    for y in range(240):
        for sp in select(sprites,y,limit):
            for j,op in enumerate(sp.row(y)):
                x=sp.x+j
                if x<256 and op and owner[y,x]<0:
                    owner[y,x]=sp.id
                    if not sp.behind or not bgmask[y,x]:img[y,x]=COLORS[sp.palette]
    return img,owner
def oracle(sprites):
    ys=np.arange(240)[:,None];top=np.array([s.ybyte for s in sprites])[None,:]
    h=np.array([s.height for s in sprites])[None,:]
    hit=(ys>top)&(ys<=top+h)
    choose=hit&(np.cumsum(hit,axis=1)<=8)
    return [[sp.id for sp,k in zip(sprites,row) if k] for row in choose]
def ids(s,y):return [p.id for p in s if p.top<=y<p.top+p.height]
def selected_ids(s,y):return [p.id for p in select(s,y)]
def omitted(s):return sum(len(eligible(s,y))-len(select(s,y)) for y in range(240))
def crop(img,rows=(36,55),cols=(0,224)):return img[rows[0]:rows[1],cols[0]:cols[1]]
def ghost(img,sp,rows=(36,55),cols=(0,224)):
    # Outline annotation, NOT rendered pixels. Canvas in original pixel coordinates, expanded later.
    arr=crop(img,rows,cols).copy()
    x=sp.x-cols[0];y=sp.top-rows[0]
    for i in range(8):
        if 0<=y< arr.shape[0] and i%2==0:arr[y,x+i]=(136,149,166)
        if 0<=y+7<arr.shape[0] and i%2==0:arr[y+7,x+i]=(136,149,166)
        if 0<=y+i<arr.shape[0] and i%2==0:
            arr[y+i,x]=(136,149,166);arr[y+i,x+7]=(136,149,166)
    return arr
def matrix(sprites,y0,y1,kind):
    rr=[]
    for y in range(y0,y1):
        e=ids(sprites,y);k=selected_ids(sprites,y)
        rr.append([str(y)]+['1' if sp.id in e and kind=='eligible' else '1' if sp.id in k else '0' if sp.id in e else '' for sp in sprites])
    return rr
class Sheet:
    def __init__(self):self.im=Image.new('RGB',(W,5000),BG);self.d=ImageDraw.Draw(self.im);self.y=27;self.boxes=[];self.sizes=[]
    def txt(self,s,x,y,size=40,fill=INK):
        f=ImageFont.truetype(FONT,size);b=self.d.textbbox((x,y),s,font=f,anchor='lt')
        assert 0<=b[0]<b[2]<=W and 0<=b[1]<b[3]<=5000,(s,b)
        assert all(b[2]<=c[0] or c[2]<=b[0] or b[3]<=c[1] or c[3]<=b[1] for c in self.boxes),(s,b)
        self.boxes.append(b);self.sizes.append(size);self.d.text((x,y),s,font=f,fill=fill,anchor='lt')
    def line(self,s,size=40,fill=INK):self.txt(s,35,self.y,size,fill);self.y+=size+27
    def title(self,s):self.line(s,48)
    def pic(self,label,a,maxw=880,nearest=True):
        self.line(label,39);z=Image.fromarray(a).convert('RGB');h=round(z.height*maxw/z.width);z=z.resize((maxw,h),Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS);self.im.paste(z,((W-maxw)//2,self.y));self.y+=h+34
    def pixel_panel(self,label,img,x0,y0,marks,bgcols=()):
        self.line(label,38)
        h,w=img.shape[:2];cell=64;l=(W-w*cell)//2+24;t=self.y+66
        self.txt('y/x',30,self.y+10,34)
        for j in range(w):
            xx=l+j*cell;col=x0+j
            self.d.rectangle((xx,self.y,xx+cell-2,self.y+55),fill='#aeb9c7' if col in bgcols else '#c8dde6')
            self.txt(str(col),xx+8,self.y+12,34)
        for i in range(h):
            yy=t+i*cell;self.txt(str(y0+i),l-64,yy+16,34)
            for j in range(w):
                xx=l+j*cell;self.d.rectangle((xx,yy,xx+cell-1,yy+cell-1),fill=tuple(img[i,j]))
        for x,y,col in marks:
            xx=l+(x-x0)*cell;yy=t+(y-y0)*cell
            self.d.rectangle((xx+2,yy+2,xx+cell-3,yy+cell-3),outline='white',width=7)
            self.d.rectangle((xx+3,yy+3,xx+cell-4,yy+cell-4),outline=col,width=4)
        self.y=t+h*cell+27
    def table(self,rows,colors=None):
        n=len(rows[0]);cell=890//n
        for j,row in enumerate(rows):
            for k,v in enumerate(row):
                s=str(v);x=35+k*cell;co=colors[j] if colors else PALE
                self.d.rectangle((x,self.y,x+cell-3,self.y+65),fill=co)
                f=ImageFont.truetype(FONT,34);assert self.d.textlength(s,font=f)<cell-17,(s,cell)
                if s:self.txt(s,x+9,self.y+12,34)
            self.y+=69
        self.y+=25
    def grid(self,header,rows,colors):
        n=len(header);size=880//n;start=(W-size*n)//2
        for j,row in enumerate([header]+rows):
            for k,v in enumerate(row):
                x=start+k*size;fill='#c8dde6' if j==0 or k==0 else colors(str(v),j-1,k-1)
                self.d.rectangle((x,self.y,x+size-3,self.y+58),fill=fill)
                s=str(v)
                if s:
                    f=ImageFont.truetype(FONT,34);tw=self.d.textlength(s,font=f)
                    assert tw<size-8,(s,size)
                    self.txt(s,round(x+(size-tw)/2),self.y+11,34)
            self.y+=61
        self.y+=25
    def numberline(self,xs,labels):
        l,r=65,895;b=self.y+100
        self.d.line((l,b,l+830,b),fill=INK,width=4)
        for i,x in enumerate(xs):
            xx=round(l+(r-l)*x/255);self.d.rectangle((xx,b-15,xx+round(7*(r-l)/255),b+15),fill=ORANGE if i==len(xs)-1 else BLUE)
            f=ImageFont.truetype(FONT,34);name=labels[i];tw=self.d.textlength(name,font=f)
            self.txt(name,round(xx-tw/2+10),b-65,34);s=str(x);tw=self.d.textlength(s,font=f)
            self.txt(s,round(xx-tw/2+10),b+28,34)
        self.y=b+90
    def end(self,n,role,typ='原创几何及硬件选择教学模型'):
        im=self.im.crop((0,0,W,self.y+4));p=OUT/f'{n:02d}.png';im.save(p,optimize=True)
        for b in self.boxes:
            assert b[3]<im.height
            a=np.asarray(im.crop(b));assert len(np.unique(a.reshape(-1,3),axis=0))>2,b
        with Image.open(p) as z:assert z.size==im.size
        meta.append(dict(path=f'assets/{n:02d}.png',type=typ,role=role,width=im.width,height=im.height,minimum_font_px=min(self.sizes)))
first=[Sprite(i,8+24*i,40,palette=i%4) for i in range(9)]
stagger=first[:-1]+[replace(first[-1],top=44)]
rfull,o=render(first);rst,osel=render(stagger);ideal,oi=render(stagger,64)
R={'model':'visible NTSC-like selection only, not cycle-accurate', 'positions':[{'id':p.id,'x':p.x,'top':p.top,'storedY':p.ybyte} for p in stagger],
   'aligned_omissions':omitted(first),'staggered_omissions':omitted(stagger),
   'rows':{str(y):{'candidates':ids(stagger,y),'selected':selected_ids(stagger,y)} for y in range(39,53)},
   'ninth_row_pixels':{str(y):int(np.count_nonzero(osel[y]==8)) for y in range(44,52)}}
assert R['aligned_omissions']==8 and R['staggered_omissions']==4
assert all(R['ninth_row_pixels'][str(y)]==0 for y in range(44,48))
assert all(R['ninth_row_pixels'][str(y)]>0 for y in range(48,52))
s=Sheet();s.title('最右侧的小东西只剩下半截');s.pic('若只按位置画出全部九个几何图块',crop(ideal));s.pic('每行最多八个时的实际模型结果',crop(rst));s.pic('第 9 个图块放大：上四行未画出',rst[44:52,200:208],maxw=380);s.end(1,'首次展示同一输入无限额与扫描线限制实际结果')
photo=HERE/'originals/photos/nes-console-set.jpg'
assert hashlib.sha1(photo.read_bytes()).hexdigest()=='8d0cf0ec525cbd6ee1d38f2df5df29497455e61a'
im=Image.open(photo).convert('RGB');R['photo']={'size':im.size,'bytes':len(photo.read_bytes()),'sha1':hashlib.sha1(photo.read_bytes()).hexdigest()}
s=Sheet();s.title('Nintendo Entertainment System');s.pic('Evan-Amos 拍摄的北美版 NES',np.asarray(im),nearest=False);s.line('主机与连接手柄；公有领域真实照片',37);s.end(2,'真实北美版NES主机和手柄','公有领域原照等比展示')
s=Sheet();s.title('一帧是 240 条横向像素行');screen=ideal.copy();screen[44,:]=(255,100,75);s.pic('256 × 240 像素，红线标记第 44 行',screen,maxw=690);s.line('行号从 0 开始，左上为 (0,0)',39);s.end(3,'全画面坐标与单条扫描线的空间关系')
s=Sheet();s.title('主 OAM：64 条精灵记录');grid=[]
for i in range(8):grid.append([str(i)]+[str(i*8+j) for j in range(8)])
s.grid(['表行']+[str(i) for i in range(8)],grid,lambda v,y,x:'#a7dccc' if int(v)<9 else '#e4e9eb')
s.line('绿色九条为本例的精灵编号',38);s.line('64 条 × 4 字节 = 256 字节',42);s.end(4,'64项主OAM容量与九条用例')
p=stagger[-1];rec=[p.ybyte,p.tile,p.attrs,p.x]
s=Sheet();s.title('一条记录的四个字节');s.table([['偏移','含义','十六进制'],[0,'存储 Y',f'{rec[0]:02X}'],[1,'图块号',f'{rec[1]:02X}'],[2,'属性',f'{rec[2]:02X}'],[3,'X',f'{rec[3]:02X}']],['#c8dde6']+['#e1eded']*4);s.line('精灵 8：左上角 (200,44)',39);s.line('写入 Y=43（不是 44），X=200',39);s.end(5,'第九条具体OAM字节字段与存储Y')
s=Sheet();s.title('这一行准备下一行要画的精灵');s.line('可见扫描线 43 的典型阶段',40);s.table([['PPU 点号','主要相关工作'],['1—64','清空次 OAM'],['65—256','为下一行筛选'],['257—320','取精灵图样数据']],['#c8dde6',PALE,PALE,'#a7dccc']);s.line('然后第 44 行按准备好的内容输出',38);s.line('硬件时序示意，非逐时钟模拟',36);s.end(6,'NTSC普通渲染扫描线43评估下一扫描线44')
s=Sheet();s.title('资格取决于 Y 范围，不看 X');s.grid(['行']+[str(p.id) for p in stagger],matrix(stagger,39,53,'eligible'),lambda v,y,x:'#a7dccc' if v=='1' else '#e4e9eb');s.line('1 = 这一行落在精灵 8 像素高范围内',36);s.line('空白 = 不在这一行的垂直范围',36);s.end(7,'具体13条扫描线与九个精灵的垂直资格矩阵')
s=Sheet();s.title('次 OAM 只有 8 个记录槽位');s.table([['槽','Y','图块','属性','X'],*[ [i,f'{p.ybyte:02X}',f'{p.tile:02X}',f'{p.attrs:02X}',f'{p.x:02X}'] for i,p in enumerate(select(stagger,44))]],['#c8dde6']+['#a7dccc']*8);s.line('表中四字节数据用十六进制表示',37);s.line('8 槽 × 4 字节 = 32 字节',41);s.line('精灵 8 符合资格，却没有第 9 槽',37);s.end(8,'实际第44行的32字节次OAM复制教学表')
eight,_=render(first[:8]);nine,_=render(first)
s=Sheet();s.title('八个刚好，九个同高度时超额');s.pic('八条记录：每个8×8都完整',crop(eight));s.pic('九条记录：固定顺序，末尾全缺',ghost(nine,first[-1]));s.line('灰虚线为第 9 个图块的预期边界',36);s.line('其 8 个扫描行都被省略',40);s.end(9,'8个与9个完全同高度的实际模型对照')
s=Sheet();s.title('相隔再远，只要共用同一行');s.line('第 44 行：九个图块 X 坐标',39);s.numberline([p.x for p in first],[str(p.id) for p in first]);s.line('编号 0 与 8 横向相距 192 像素',38);s.line('所有图块之间都没有横向重叠',38);s.end(10,'具体横向间距192与独立不重叠仍超行限')
s=Sheet();s.title('错开高度后，究竟哪几行消失？');s.grid(['行']+[str(p.id) for p in stagger],matrix(stagger,39,53,'selected'),lambda v,y,x:'#a7dccc' if v=='1' else '#f6d7ae' if v=='0' else '#e4e9eb');s.line('绿 1：选中；橙 0：有资格却被省略',35);s.line('精灵 8 在 44—47 被省略',40);s.line('48—51 被选中，恰好下半截',40);s.end(11,'垂直错位选中与漏选四行的真实矩阵')
s=Sheet();s.title('手算第 44 行与第 48 行');s.table([['目标行','有资格编号','选中编号'],[44,'0 至 8','0 至 7'],[48,'只有 8','只有 8']],['#c8dde6','#f6d7ae','#a7dccc']);s.pic('局部放大：精灵8实际图案',rst[44:52,200:208],maxw=450);s.line('第 44 行是图块内第 0 行，未取',37);s.line('第 48 行是图块内第 4 行，已取',37);s.end(12,'边界行手算与真实半截像素结果')
tr=[replace(stagger[0],transparent=True)]+stagger[1:];trimg,tro=render(tr);rmimg,rmo=render(stagger[1:])
assert 0 in selected_ids(tr,44) and 8 not in selected_ids(tr,44) and 8 in selected_ids(stagger[1:],44)
s=Sheet();s.title('全透明精灵仍耗掉一个槽');s.pic('编号 0 全透明：仍在主 OAM 前面',crop(trimg));s.pic('移除该条记录：编号 8 的上半出现',crop(rmimg));s.line('第 44 行的资格不检查图块的像素',37);s.end(13,'透明条目与直接移除的选择结果差异')
# original 2-bit tile row, demonstrate opacity after selection
row=TILE[2].tolist();plane0=sum(int(v)<<(7-j) for j,v in enumerate(row));assert plane0==231
s=Sheet();s.title('选中之后，才读取图块像素');s.grid(['列']+[str(i) for i in range(8)],[['值']+[str(v) for v in row]],lambda v,y,x:'#a7dccc' if v=='1' else '#e4e9eb');s.line('示意图样第 2 行：1 1 1 0 0 1 1 1',36);s.line(f'低位平面字节 {plane0:02X}；高位平面 00',39);s.line('颜色索引 0 透明，非零才可输出',37);s.end(14,'原创图样一行的2-bit图块位平面与透明')
# Sprite priority overlap: two selected sprites, ordinary ordering and transparent holes
a=Sprite(0,48,40,palette=0);b=Sprite(1,52,40,palette=1,pattern='solid')
imab,ownab=render([a,b]);imba,ownba=render([b,a])
assert ownab[44,52]==0 and ownba[44,52]==1 and ownab[42,52]==1
R['overlap']={'row44_x52_first_ab':int(ownab[44,52]),'row44_x52_first_ba':int(ownba[44,52]),'row42_x52_transparent_A':int(ownab[42,52])}
marks=[(52,44,'#982d74'),(52,42,'#14202d')]
s=Sheet();s.title('两个都选中，重叠处还要决定谁画');s.pixel_panel('A（金）在 OAM 前，B（青）在后',imab[40:48,48:60],48,40,marks);s.pixel_panel('只交换顺序，B 盖住 A 的重叠处',imba[40:48,48:60],48,40,marks);s.line('紫框 (52,44)：两者均不透明',37);s.line('黑框 (52,42)：A 透明而 B 不透明',37);s.end(15,'选中后的普通精灵像素优先与透明孔')
# Cyclic order of identical nine aligned objects, selections each of nine frames.
rotation=[]
for f in range(9):
    order=first[f:]+first[:f];rotation.append(selected_ids(order,44))
miss=[[i for i in range(9) if i not in rr][0] for rr in rotation]
counts=[sum(i in r for r in rotation) for i in range(9)]
assert miss==[8,0,1,2,3,4,5,6,7] and counts==[8]*9
R['rotation']={'omissions_by_frame':miss,'selected_frames_by_sprite':counts}
s=Sheet();s.title('每帧改变提交给 OAM 的顺序');s.grid(['帧']+[str(i) for i in range(9)],[[str(f)]+['1' if i in r else '0' for i in range(9)] for f,r in enumerate(rotation)],lambda v,y,x:'#a7dccc' if v=='1' else '#f6d7ae');s.line('9 帧，每一帧仍只有 8 个被选中',38);s.line('漏画顺序：8、0、1、2、3、4、5、6、7',36);s.end(16,'逐帧循环OAM排序的实际九帧选择')
s=Sheet();s.title('分摊漏画，不等于多画了图块');s.table([['精灵','固定顺序','轮转顺序'],*[ [i,9 if i<8 else 0,counts[i]] for i in range(9)]],['#c8dde6']+['#e1eded']*9);s.line('统计单位：在 9 帧中被选中的帧数',36);s.line('固定与轮转总有效次数均 72',38);s.end(17,'固定和轮转的每精灵九帧可见计数')
# composite 16x16 actors = four tiles each.
comp=[]
for i in range(5):
    for j in range(4):comp.append(Sprite(i*4+j,8+40*i+8*(j%2),40+8*(j//2),palette=i%4,pattern='solid'))
ci,_=render(comp,64);cr,_=render(comp)
assert len(eligible(comp,44))==10 and len(select(comp,44))==8 and omitted(comp)==32
R['composite']={'actors':5,'entries':20,'row44_candidates':ids(comp,44),'row44_selected':selected_ids(comp,44),'omitted_sprite_rows':omitted(comp)}
s=Sheet();s.title('一个 16×16 敌人可能占两槽');s.pic('五个组合物：各由四条 8×8 记录组成',ci[38:58,:200]);s.pic('逐行上限 8；固定顺序漏掉末尾组合物',cr[38:58,:200]);s.line('每个扫描行穿过每个组合物的两条记录',36);s.line('5 × 2 = 10 条资格记录，不是 5 条',37);s.end(18,'复合16x16物体的逐行槽数量和实际遗漏')
# logical half-open AABB collision independent of selection
def aabb(r1,r2):
    return r1[0]<r2[2] and r2[0]<r1[2] and r1[1]<r2[3] and r2[1]<r1[3]
enemy=(200,44,208,52);player=(200,44,208,48)
assert aabb(enemy,player) and not aabb(enemy,(208,44,216,48))
R['collision']={'enemy_box':enemy,'player_box':player,'overlap':aabb(enemy,player),'touch_only':False,'visible_enemy_pixels_in_player_box':int(np.count_nonzero(osel[44:48,200:208]==8))}
s=Sheet();s.title('消失的像素并不等于对象消失');s.pic('精灵实际输出局部（只画下半）',rst[44:52,200:208],maxw=340)
# Overlay exact AABB in standalone schematic, not actual pixels.
im2=Image.new('RGB',(8*60,8*60),BG_RGB);d=ImageDraw.Draw(im2);d.rectangle((0,0,479,479),outline=(93,205,206),width=9);d.rectangle((4,4,475,239),outline=(255,130,80),width=9)
s.pic('青框：逻辑敌人；橙框：逻辑玩家区域',np.asarray(im2),maxw=420);s.line('矩形重叠，软件仍可判定碰撞',39);s.line('这是半开 AABB 教学规则，不是 PPU 碰撞',34);s.end(19,'实际漏画区域与独立软件碰撞框')
# Sprite-to-background priority is separate from sprite ordering.
bg=np.zeros((240,256),bool);bg[40:48,52:56]=True
imfront,_=render([a,b],bgmask=bg);imback,ownback=render([replace(a,behind=True),b],bgmask=bg)
assert ownback[44,52]==0 and tuple(imback[44,52])==BACK_OPAQUE
R['bg_priority']={'test_xy':[52,44],'earlier_owner':int(ownback[44,52]),'display_rgb':imback[44,52].tolist()}
s=Sheet();s.title('精灵对背景的优先又是另一层');s.pixel_panel('A（金）在前；设有不透明背景',imfront[40:48,48:60],48,40,marks[:1],range(52,56));s.pixel_panel('A 改为背景后：灰色盖住它及后方 B',imback[40:48,48:60],48,40,marks[:1],range(52,56));s.line('灰色列头：x52—55，y40—47 的背景',36);s.line('紫框 (52,44)：A 在前但被背景遮住',36);s.end(20,'sprite-to-background优先级不等同OAM顺序')
# Independent brute selection oracle for random OAM occupancy, incl hidden, edge and 8x16.
rng=np.random.default_rng(6502);cases=0;lines=0
for t in range(200):
    n=int(rng.integers(0,65));h=8 if t%2==0 else 16
    ss=[Sprite(i,int(rng.integers(0,256)),int(rng.integers(1,257)),h) for i in range(n)]
    rng.shuffle(ss);ref=oracle(ss)
    for y in range(240):assert selected_ids(ss,y)==ref[y];lines+=1
    cases+=1
R['oracle']={'seed':6502,'cases':cases,'visible_rows':lines}
# Separate direct per-pixel oracle on the concrete output cases; candidate list from the independent selection oracle.
pixel_checks=0
for sequence,image,ownership,mask in [(stagger,rst,osel,np.zeros((240,256),bool)),(tr,trimg,tro,np.zeros((240,256),bool)),([a,b],imab,ownab,np.zeros((240,256),bool)),([replace(a,behind=True),b],imback,ownback,bg)]:
    chosen=oracle(sequence);byid={s.id:s for s in sequence}
    for yy in range(240):
        for xx in range(256):
            winner=next((byid[k] for k in chosen[yy] if byid[k].x<=xx<byid[k].x+8 and byid[k].row(yy)[xx-byid[k].x]),None)
            assert ownership[yy,xx]==(-1 if winner is None else winner.id)
            expected=(BACK_OPAQUE if mask[yy,xx] else BG_RGB) if winner is None or (winner.behind and mask[yy,xx]) else COLORS[winner.palette]
            assert tuple(image[yy,xx])==expected;pixel_checks+=1
R['oracle']['pixel_checks']=pixel_checks
(HERE/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n');(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(R,ensure_ascii=False,indent=2))

