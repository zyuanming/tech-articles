"""Original numerical coordinate precision and rebasing model. No game engine or device benchmark."""
from pathlib import Path
from fractions import Fraction
import os,json,math,random,warnings
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;OUT=HERE/'assets';OUT.mkdir(exist_ok=True)
FONT=next(f for f in [os.getenv('ORIGIN_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/System/Library/Fonts/PingFang.ttc'] if f and Path(f).is_file())
def scalar(x):
    if isinstance(x,(bool,np.bool_)) or not isinstance(x,(int,float,np.integer,np.floating)):raise ValueError('real scalar')
    if isinstance(x,np.integer):x=int(x)
    if isinstance(x,int) or (isinstance(x,np.floating) and (np.finfo(x.dtype).nmant>np.finfo(np.float64).nmant or np.finfo(x.dtype).maxexp>np.finfo(np.float64).maxexp)):
        if not -10**16<=x<=10**16:raise ValueError('world range')
    z=float(x)
    if not math.isfinite(z) or not -10**16<=z<=10**16:raise ValueError('finite within range')
    return z
def vec3(a):
    if type(a) not in (list,tuple) or len(a)!=3:raise ValueError('three coordinates')
    return np.array([scalar(v) for v in a],dtype=np.float64)
def relative(world,origin):
    # Store input world and origin as binary64, subtract there, then narrow to local binary32.
    return (vec3(world)-vec3(origin)).astype(np.float32)
def narrow_first(world,origin):return vec3(world).astype(np.float32)-vec3(origin).astype(np.float32)
fr=Fraction
def f32(x):return float(np.float32(float(x)))
def f64(x):return float(x)
def ulp32(x):
    a=np.float32(x);return float(np.nextafter(a,np.float32(np.inf),dtype=np.float32))-float(a)
def ulp64(x):return math.nextafter(float(x),math.inf)-float(x)
# ULP table and precise rounding ties.
bases=[1,1000,10000,100000,1000000,2**24,100000000,1000000000000]
spacing=[{'x':x,'f32_next_gap':ulp32(x),'f64_next_gap':ulp64(x)} for x in bases]
assert ulp32(2**24)==2 and float(np.float32(2**24+1))==2**24 and float(np.float32(2**24+3))==2**24+4
below=float(np.float32(2**24))-float(np.nextafter(np.float32(2**24),np.float32(-np.inf),dtype=np.float32));assert below==1
ties=[{'integer':2**24+i,'float32':f32(2**24+i)} for i in range(-3,7)]
# Actual separate conversion of exact positions vs incremental binary32 addition.
step=fr(1,100);frames=list(range(0,21));move={}
for base in [0,10000,1000000,100000000]:
    direct=[];acc=[];v=f32(base)
    for i in frames:
        true=fr(base)+i*step
        direct.append(f32(true)-base);acc.append(v-base)
        v=float(np.float32(np.float32(v)+np.float32(.01)))
    move[str(base)]={'direct':direct,'incremental':acc,'reference':[float(i*step) for i in frames]}
# Thin pair and camera-relative subtraction.
pairs=[]
for base in [0,10000,1000000,100000000,10**12,10**16]:
    ca=fr(base);p=ca+fr(1,100);qw=[float(p),0.,0.];qc=[float(ca),0.,0.]
    early=float(narrow_first(qw,qc)[0]);late=float(relative(qw,qc)[0])
    pairs.append({'base':base,'true_separation':.01,'narrow_first':early,'subtract_first':late,'double_pair_difference':float(p)-float(ca)})
# Rebase demonstration: base1e8, camera moves 1cm/frame from0 to12m, two fixed world points.
base=10**8
camera=[fr(base)+i*step for i in range(1201)]
objects=[fr(base)+fr(2345,1000),fr(base)+fr(2355,1000)]
origin=float(base);origins=[];local_cam=[];local_obj=[];relative_old=[];relative_direct=[];rel_from_local=[];truth_rel=[];rebase_events=[]
for i,ca in enumerate(camera):
    c64=float(ca)
    if abs(c64-origin)>=4.:
        old=origin;origin=c64;rebase_events.append({'frame':i,'old_origin':old,'new_origin':origin,'delta':origin-old})
    origins.append(origin-base)
    lc=float(relative((c64,0,0),(origin,0,0))[0]);local_cam.append(lc)
    lo=float(relative((float(objects[0]),0,0),(origin,0,0))[0]);local_obj.append(lo)
    relative_old.append(float(narrow_first((float(objects[0]),0,0),(c64,0,0))[0]))
    relative_direct.append(float(relative((float(objects[0]),0,0),(c64,0,0))[0]))
    rel_from_local.append(float(np.float32(np.float32(lo)-np.float32(lc))))
    truth_rel.append(float(objects[0]-ca))
assert [z['frame'] for z in rebase_events]==[400,800,1200]
def max_abs(a):return float(max(abs(fr(x)-(objects[0]-ca)) for x,ca in zip(a,camera)))
rebase_errors={'narrow_first':max_abs(relative_old),'subtract_first':max_abs(relative_direct),'two_local_subtract':max_abs(rel_from_local),'reconstructed_camera':max(abs(fr(float(base+o))+fr(l)-x) for o,l,x in zip(origins,local_cam,camera))}
rebase_errors['reconstructed_camera']=float(rebase_errors['reconstructed_camera'])
# frame400 cross-origin interpolation: previous scene representation transformed into new basis.
i=400;previous=local_cam[i-1];current=local_cam[i];old_origin=base+origins[i-1];new_origin=base+origins[i]
prev_in_new=f32(float(camera[i-1])-new_origin);naive_delta=current-previous;correct_delta=current-prev_in_new
interp={'frame':i,'previous_local':previous,'new_local':current,'previous_in_new_origin':prev_in_new,'naive_delta':naive_delta,'correct_delta':correct_delta,'true_delta':float(step)}
# Object coordinates after event and physical-distance difference.
snapshots=[]
for i in [0,399,400,401,799,800,1200]:
    o=base+origins[i]
    a,b=[float(relative((float(q),0,0),(o,0,0))[0]) for q in objects]
    snapshots.append({'frame':i,'origin_shift':origins[i],'camera_local':local_cam[i],'object_a_local':a,'object_b_local':b,'pair_local_separation':b-a,'camera_relative':rel_from_local[i]})
# Independent exact rational co-ordinates and verified error decomposition.
rng=random.Random(20270102);random_checks=0;zero_diff_checks=0;random_max={}
for B in [0,10**3,10**6,10**8,10**12,2**40,10**16]:
    em=fr(0)
    for i in range(180):
        # At limit1e16 keep same sign and offset inside accepted world coordinate domain.
        sign=rng.choice([-1,1]);center=sign*B
        if B==10**16:center-=sign*5000
        c0=fr(center)+fr(rng.randrange(-1000,1001),1000)
        world=c0+fr(rng.randrange(-5000,5001),1000)
        wd=float(world);cd=float(c0);diff=wd-cd;got=float(relative((wd,0,0),(cd,0,0))[0]);exact=world-c0
        e=abs(fr(got)-exact);em=max(em,e)
        bound=abs(fr(wd)-world)+abs(fr(cd)-c0)+abs(fr(diff)-(fr(wd)-fr(cd)))+abs(fr(got)-fr(diff))
        assert e<=bound
        if diff==0:zero_diff_checks+=1
        # Binary32 nearest-rounding bound from neighbors of computed binary32 value, including zero.
        lo=float(np.nextafter(np.float32(got),np.float32(-np.inf),dtype=np.float32));hi=float(np.nextafter(np.float32(got),np.float32(np.inf),dtype=np.float32))
        assert abs(fr(got)-fr(diff))<=max(fr(got)-fr(lo),fr(hi)-fr(got))/2
        random_checks+=1
    random_max[str(B)]=float(em)
# 3-axis translation exact dyadic identity under local representation.
three=relative([100000000.5,-100000000.25,3.125],[100000000.,-100000000.,3.]);assert np.array_equal(three,[.5,-.25,.125])
bad=[lambda:relative([0,0],(0,0,0)),lambda:relative(np.zeros(3),(0,0,0)),lambda:relative([True,0,0],(0,0,0)),lambda:relative([float('nan'),0,0],(0,0,0)),lambda:relative([float('inf'),0,0],(0,0,0)),lambda:relative([10**17,0,0],(0,0,0)),lambda:relative([1j,0,0],(0,0,0)),lambda:relative([0,0,0],(0,0,False)),lambda:relative([0,0,0],(0,0,np.uint64(2**64-1)))]
for f in bad:
    try:f()
    except ValueError:pass
    else:raise AssertionError('invalid accepted')
ext=0
if np.finfo(np.longdouble).nmant>np.finfo(np.float64).nmant:
 for z in [np.nextafter(np.longdouble(10**16),np.longdouble(np.inf)),np.nextafter(np.longdouble(-10**16),np.longdouble(-np.inf))]:
    try:relative([z,0,0],(0,0,0))
    except ValueError:ext+=1
    else:raise AssertionError('extended boundary')
assert np.array_equal(relative([np.uint32(5),0,0],[np.uint64(3),0,0]),[2,0,0])
with warnings.catch_warnings():
    warnings.simplefilter('error',RuntimeWarning)
    assert np.array_equal(relative([np.float16(3.5),np.float16(-2),np.float16(0)],[np.float16(1.5),np.float16(-3),np.float16(0)]),[2,1,0])
    assert np.array_equal(narrow_first([np.float16(3.5),0,0],[np.float16(1.5),0,0]),[2,0,0])
r={'spacing':spacing,'ties':ties,'spacing_below_2p24':below,'move':move,'pairs':pairs,'rebase':{'events':rebase_events,'snapshots':snapshots,'errors':rebase_errors,'interpolation':interp,'frame_data':{'origin_shift':origins,'camera_local':local_cam,'object_local':local_obj,'narrow_first':relative_old,'subtract_first':relative_direct,'two_local_subtract':rel_from_local,'truth':truth_rel}},'oracle':{'rational_checks':random_checks,'zero_difference_checked':zero_diff_checks,'float16_without_runtime_warnings':True,'max_by_base':random_max,'invalid':len(bad),'extended_invalid':ext,'three_axes_unsigned_passed':True}}
(HERE/'results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
BG='#f7f5ee';INK='#193243';BLUE='#16769a';ORANGE='#cb5930';GREEN='#158673';GRAY='#677b82';PURPLE='#865d9a';PALE='#dce8eb';W=960;meta=[]
class Sheet:
 def __init__(self,title,sub=''):
    self.im=Image.new('RGB',(W,1800),BG);self.d=ImageDraw.Draw(self.im);self.y=38;self.txt(40,self.y,title,43,INK);self.y+=74
    if sub:self.txt(40,self.y,sub,32,GRAY);self.y+=65
 def txt(self,x,y,t,size=36,color=INK,anchor=None):self.d.text((x,y),str(t),font=ImageFont.truetype(FONT,size),fill=color,anchor=anchor)
 def note(self,t,color=GRAY):self.txt(40,self.y,t,34,color);self.y+=58
 def line(self,xy,fill=GRAY,width=4):self.d.line(xy,fill=fill,width=width)
 def table(self,heads,rows,widths):
    for rowi,row in enumerate([heads]+rows):
      x=40
      if rowi%2:self.d.rectangle((40,self.y-4,920,self.y+53),fill=PALE)
      for val,w in zip(row,widths):self.txt(x+10,self.y,str(val),34,BLUE if not rowi else INK);x+=w
      self.y+=65
 def plot(self,x,series,xlabel,ylabel,ylim=None,marks=None):
    x=np.array(x);left,right,top,bot=140,910,self.y+60,self.y+420
    ymin,ymax=ylim or (min(float(np.min(v[0])) for v in series),max(float(np.max(v[0])) for v in series));X=lambda a:left+(a-x.min())/(x.max()-x.min())*(right-left);Y=lambda a:bot-(a-ymin)/(ymax-ymin)*(bot-top)
    for v in np.linspace(ymin,ymax,5):self.line([(left,Y(v)),(right,Y(v))],PALE,2);self.txt(left-10,Y(v),f'{v:.3g}',32,GRAY,'rm')
    for v in np.linspace(x.min(),x.max(),5):self.txt(X(v),bot+10,f'{int(v)}' if float(v).is_integer() else f'{v:.3g}',32,GRAY,'mt')
    self.line([(left,top),(left,bot),(right,bot)],GRAY,4);self.txt(left,top-45,ylabel,32,GRAY);self.txt(right,bot+55,xlabel,32,GRAY,'rt')
    for arr,color in series:self.line([(X(a),Y(b)) for a,b in zip(x,arr)],color,5)
    if marks:
      for xx,yy in marks:
        a,b=X(xx),Y(yy);self.d.ellipse((a-9,b-9,a+9,b+9),fill=ORANGE)
    self.y=bot+105
 def save(self,n,role):
    p=f'assets/{n:02}.png';im=self.im.crop((0,0,W,self.y+28));im.save(HERE/p);meta.append({'path':p,'type':'原创空间坐标精度示意及真实数值结果','role':role,'width':im.width,'height':im.height,'minimum_font_px':32})
s=Sheet('相距1厘米的两点，可能变成重合','同一几何形状，改变全局坐标。');s.table(['世界基点(m)','先float32','先减后转'],[[f"{z['base']:.0e}",f"{z['narrow_first']:.5f}",f"{z['subtract_first']:.5f}"] for z in pairs[:5]],[320,260,280]);s.note('列为两点差值(m)，参考均0.01。');s.note('10^8 m基点：局部示意（距离放大）。');
for label,sep,col in [('先窄化',pairs[3]['narrow_first'],ORANGE),('先减后转',pairs[3]['subtract_first'],GREEN)]:
 yy=s.y+55;s.txt(40,yy,label,34,INK,'lm');s.line([(390,yy),(870,yy)],PALE,5);s.d.ellipse((380,yy-10,400,yy+10),fill=BLUE);xx=390+480*sep/.015;s.d.ellipse((xx-10,yy-10,xx+10,yy+10),outline=col,width=5);s.y+=100
s.note('蓝实点与彩色空圈为两个几何点。');s.save(1,'不同世界尺度真实两点差值')
s=Sheet('浮点不是均匀刻度的尺','实际float32正向相邻数间距。');s.table(['坐标(m)','下一数间距(m)'],[[f'{z["x"]:g}',f'{z["f32_next_gap"]:.8g}'] for z in spacing],[440,410]);s.save(2,'实际ULP与世界坐标')
s=Sheet('2^24处跨过浮点刻度边界','向左一格为1，向右一格为2。');s.table(['输入减2^24','储存值减2^24'],[[z['integer']-2**24,int(z['float32'])-2**24] for z in ties],[440,410]);s.note('1舍到0；3舍到4（中点取偶）。');s.save(3,'2^24附近舍入平局')
s=Sheet('为什么位置翻倍，间距也翻倍？','float32有效精度24个二进制位。');s.note('区间 [2^e,2^(e+1))',INK);s.note('可表示间距 = 2^(e−23)',BLUE);s.table(['e','间距(m)'],[[0,'1.19209e−7'],[20,.125],[24,2],[26,8]],[420,430]);s.note('仅指正规正数；跨幂边界要分左右。');s.save(4,'二进制有效精度与间距关系')
s=Sheet('每帧移动1 cm：绝对坐标舍入','橙：10^6 m 附近；蓝：真实位移。');ds=move['1000000'];s.plot(frames,[(ds['reference'],BLUE),(ds['direct'],ORANGE)],'帧编号','位移(m)',(0,.23));s.note('每帧独立舍入绝对位置再减基点。');s.save(5,'绝对float32连续运动的阶梯')
s=Sheet('直接累计小步，可能完全不动','橙：float32逐步+0.01；蓝：参考。');s.plot(frames,[(ds['reference'],BLUE),(ds['incremental'],ORANGE)],'帧编号','位移(m)',(0,.23));s.note('10^6 m处，0.01 m小于半格0.03125。');s.save(6,'逐帧float32积累停滞')
s=Sheet('先丢低位，再减相机救不回来','世界基点10^8 m；两位置仅相差0.01。');s.table(['步骤','物体','相机'],[['存float64','1e8+.01','1e8'],['先float32','1e8','1e8'],['相减','0 m','']],[240,360,260]);s.note('原来那0.01 m已经被舍入掉。');s.save(7,'错误先转换后相减')
s=Sheet('先用double减，再缩为float32','原位置和相机都保留binary64精度。');s.table(['阶段','值'],[['相机位置','1e8'],['物体位置','1e8+.01（约）'],['double差','约0.01 m'],['float32局部','约0.01 m']],[370,480]);s.note('恢复的是局部表示精度，不是已丢信息。');s.save(8,'正确相机相对计算')
s=Sheet('局部坐标与世界坐标只是换原点','人工一维示意；实体固定，相机移动。');left,right=190,840;y=s.y+150;s.line([(left,y),(right,y)],GRAY,4)
for x,t,co,dy in [(left,'O 局部原点',BLUE,-90),(left+220,'C 相机',GREEN,65),(left+490,'P 物体',ORANGE,-65)]:
 s.d.ellipse((x-12,y-12,x+12,y+12),fill=co);s.txt(x,y+dy,t,34,co,'mm')
s.line([(left+220,y+108),(left+490,y+108)],GREEN,4);s.y=y+155;s.note('P−C 是相机相对位移；P−O 是局部坐标。');s.save(9,'原点相机物体三坐标关系')
s=Sheet('重定位时移动的是坐标基准','世界点保持不变，局部数值一起更新。');s.table(['对象','旧局部(m)','新局部(m)'],[['相机','4','0'],['物体A','2.345','−1.655'],['物体B','2.355','−1.645']],[260,300,300]);s.note('O′=O+4；每个 local′=world−O′。');s.save(10,'实际重定位初始手算关系')
s=Sheet('重定位让相机局部坐标保持较小','1201帧，1cm/帧；阈值4m。');s.plot(np.arange(1201),[(local_cam,BLUE)],'帧编号','相机局部(m)',(0,4.1));s.note('实际第400、800、1200帧重定位。');s.save(11,'真实重定位相机局部轨迹')
s=Sheet('同一个实体，相对位置不应跳变','蓝：参考；橙：先窄化；绿：先相减。');s.plot(np.arange(1201),[(truth_rel,BLUE),(relative_old,ORANGE),(relative_direct,GREEN)],'帧编号','物体相对相机(m)',(-13,4));s.note('绿色与参考几乎重合；橙色为阶梯。');s.save(12,'真实相机相对位置对比')
s=Sheet('切换前后检查两个固定世界点','物体A/B相隔.01 m；局部数值会变号。');s.table(['帧','原点偏移','A 局部','B 局部'],[[z['frame'],f"{z['origin_shift']:.0f}",f"{z['object_a_local']:.3f}",f"{z['object_b_local']:.3f}"] for z in snapshots],[180,220,230,230]);s.note('新旧表示对应同一对世界坐标。');s.save(13,'真实各帧局部实体位置')
s=Sheet('跨原点插值，不能混用两套坐标','帧399→400；相机实际前进.01 m。');s.table(['量','局部坐标/差(m)'],[['399旧基准',f"{previous:.5f}"],['400新基准',f"{current:.5f}"],['直接相减',f"{naive_delta:.5f}"],['399换新基准',f"{prev_in_new:.5f}"],['正确相减',f"{correct_delta:.5f}"]],[440,400]);s.save(14,'真实跨帧错误位移及再表达')
s=Sheet('不能只平移相机或只平移角色','重定位是整套局部坐标的统一基准切换。');s.table(['需一致处理','示例'],[['位置','实体、相机、碰撞形状'],['历史位置','插值、上一帧快照'],['其他空间缓存','粒子、包围盒'],['纯位移/速度','瞬时平移不直接改变']],[290,570]);s.save(15,'基准切换的坐标依赖')
s=Sheet('double也会丢掉1厘米','极远世界坐标，原始精度已有限。');s.table(['基点(m)','float64下一格','两点double差'],[[f"{z['base']:.0e}",f"{ulp64(z['base']):.3e}",f"{z['double_pair_difference']:.6g}"] for z in pairs[1:]],[260,340,260]);s.note('10^16 m处两点已存成相同double。');s.save(16,'实际double极大尺度的精度限制')
s=Sheet('整个运动的实际最大绝对误差','固定人工场景1201帧；单位m。');s.table(['计算方式','最大误差'],[['先窄化',f"{rebase_errors['narrow_first']:.3e}"],['double相减后转',f"{rebase_errors['subtract_first']:.3e}"],['两局部数相减',f"{rebase_errors['two_local_subtract']:.3e}"],['重建相机世界位置',f"{rebase_errors['reconstructed_camera']:.3e}"]],[570,290]);s.note('参考为精确有理数定义的路径。');s.save(17,'真实逐帧位置误差')
s=Sheet('随机有理数位置：误差仍取决于尺度','每尺度180组；包含正负世界坐标。');s.table(['尺度(m)','最大绝对误差(m)'],[[('2^40' if int(B)==2**40 else f'{int(B):.0e}'),f"{e:.3e}"] for B,e in random_max.items()],[400,440]);s.note('不把极远double的失准藏起来。');s.save(18,'真实随机尺度误差')
s=Sheet('独立有理数核对，不靠显示观感','比较精确世界差与各次浮点舍入边界。');s.table(['验证','结果'],[['随机有理数坐标对',random_checks],['float32中点与相邻间距','通过'],['3轴及无符号参数','通过'],['非法输入拒绝',len(bad)],['扩展精度越界',ext]],[580,280]);s.save(19,'实际独立精度和输入边界验证')
(HERE/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'spacing':spacing,'pairs':pairs,'events':rebase_events,'snapshots':snapshots,'errors':rebase_errors,'interpolation':interp,'oracle':r['oracle']},ensure_ascii=False))

