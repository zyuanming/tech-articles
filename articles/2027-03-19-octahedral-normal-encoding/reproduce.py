from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from PIL import Image
from matplotlib.patches import Polygon
base=Path(__file__).resolve().parent
dest=base/'assets';dest.mkdir(exist_ok=True)
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
titlefont=FontProperties(fname=font.get_file(),size=21)
plt.rcParams.update({'font.family':font.get_name(),'font.size':19,'axes.unicode_minus':False,'figure.facecolor':'#fbfaf6','axes.facecolor':'#fbfaf6','axes.spines.top':False,'axes.spines.right':False})
blue='#18689b';orange='#c96730';green='#197f75';purple='#8554a6'
meta=[]
def fig(title,x='',y='',height=4.8):
 f,a=plt.subplots(figsize=(7.2,height),layout='constrained');a.set_title(title,fontproperties=titlefont,pad=12);a.set_xlabel(x,fontproperties=font);a.set_ylabel(y,fontproperties=font);return f,a
def text(a,x,y,s,**kw):a.text(x,y,s,fontproperties=font,**kw)
def save(f,num,role):
 p=dest/(f'{num:02}.png');f.savefig(p,dpi=100);plt.close(f)
 with Image.open(p) as im: im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path='assets/'+p.name,width=w,height=h,role=role,type='原创数值模型或实算图',minimum_font_px=23))
def unit(v):
 return v/np.linalg.norm(v,axis=-1,keepdims=True)
def signnz(v):return np.where(v>=0,1.,-1.)
def enc(v):
 p=v/np.sum(np.abs(v),axis=-1,keepdims=True)
 xy=p[...,:2]
 folded=(1-np.abs(xy[...,::-1]))*signnz(xy)
 return np.where(p[...,2,None]<0,folded,xy)
def dec(p):
 x,y=np.moveaxis(p,-1,0);z=1-np.abs(x)-np.abs(y)
 q=np.stack([x,y,z],axis=-1)
 q[...,:2]=np.where(z[...,None]<0,(1-np.abs(p[...,::-1]))*signnz(p),p)
 return unit(q)
def quant(v,bits):
 scales=2**np.array(bits)-1
 c=np.rint((v*.5+.5)*scales).astype(int)
 return c,2*c/scales-1
def octq(v,bits=(8,8)):return dec(quant(enc(v),bits)[1])
def xyzq(v,bits):return unit(quant(v,bits)[1])
def angle(a,b):
 return np.rad2deg(np.arctan2(np.linalg.norm(np.cross(a,b),axis=-1),np.sum(a*b,axis=-1)))
N=65536;i=np.arange(N);z=1-2*(i+.5)/N;phi=i*np.pi*(3-np.sqrt(5));r=np.sqrt(1-z*z);v=np.column_stack([r*np.cos(phi),r*np.sin(phi),z]);methods=[octq(v),xyzq(v,(5,6,5)),xyzq(v,(8,8,8))]
names=['八面体16位','XYZ 5/6/5','XYZ 8/8/8'];colors=[blue,orange,green];errs=[angle(v,w) for w in methods]
stats=[dict(mean=float(e.mean()),p95=float(np.percentile(e,95)),max=float(e.max())) for e in errs]
# CPU sphere orthographic; actual numerical illumination, not engine photo
k=320;yy,xx=np.mgrid[0:k,0:k];X=(xx+.5-k/2)/(k*.48);Y=-(yy+.5-k/2)/(k*.48);mask=X*X+Y*Y<=1
norm=np.stack([X[mask],Y[mask],np.sqrt(1-X[mask]**2-Y[mask]**2)],axis=-1)
light=unit(np.array([.7,.2,1.]));half=unit(np.array([.35,.18,1.]))
def shade(n):
 diff=np.maximum(n@light,0);spec=np.maximum(n@half,0)**96
 return .08+.56*diff+.36*spec
orig=shade(norm);sv=[shade(octq(norm)),shade(xyzq(norm,(5,6,5)))]
def view(values):
 a=np.full((k,k),.96);a[mask]=values;return a
f,axes=plt.subplots(1,2,figsize=(7.2,4.4),layout='constrained')
for a,img,label in zip(axes,[view(sv[0]),view(sv[1])],[names[0],names[1]]):
 a.imshow(img,cmap='gray',vmin=0,vmax=1,interpolation='nearest');a.set_title(label,fontproperties=font);a.axis('off')
f.suptitle('同为16位，模型着色细节不同',fontproperties=titlefont);save(f,1,'实际CPU球面着色对照，同16位预算')
# arrows on cross-section
f,a=fig('单位法线只需要方向','横向','竖向')
t=np.linspace(0,2*np.pi,361);a.plot(np.cos(t),np.sin(t),color='#a4adb5')
for ang,c in [(20,blue),(75,orange),(160,green),(-40,purple)]:
 u=np.deg2rad(ang);a.arrow(0,0,np.cos(u)*.94,np.sin(u)*.94,width=.012,head_width=.08,length_includes_head=True,color=c)
a.set_aspect('equal');a.set_xlim(-1.25,1.25);a.set_ylim(-1.1,1.1);save(f,2,'二维剖面示例：长度固定，只记录方向')
f,a=fig('只存 x，不能区分上下','x','z')
a.plot(np.cos(t),np.sin(t),color='#a4adb5');a.axvline(.6,color='gray',ls='--');a.scatter([.6,.6],[.8,-.8],s=110,c=[blue,orange])
text(a,.54,.88,'上方',ha='right');text(a,.54,-.87,'下方',ha='right');a.set_aspect('equal');a.set_xlim(-1.15,1.18);a.set_ylim(-1.1,1.1);save(f,3,'上下半球同投影的反例剖面')
f,a=fig('从圆沿射线缩到菱形','x','z');a.plot(np.cos(t),np.sin(t),color='#a4adb5',label='单位圆')
a.add_patch(Polygon([[1,0],[0,1],[-1,0],[0,-1]],closed=True,fill=False,edgecolor=blue,lw=3))
for th in [25,50,135,220,300]:
 b=np.array([np.cos(np.deg2rad(th)),np.sin(np.deg2rad(th))]);p=b/sum(abs(b));a.plot([0,b[0]],[0,b[1]],color=orange,lw=1.6);a.scatter(*p,color=blue,s=60)
a.set_aspect('equal');a.set_xlim(-1.13,1.13);a.set_ylim(-1.13,1.13);save(f,4,'L1投影的二维切片，蓝点至边界')
def square(a):
 a.set_aspect('equal');a.set_xlim(-1.08,1.08);a.set_ylim(-1.08,1.08);a.set_xticks([-1,0,1]);a.set_yticks([-1,0,1]);a.add_patch(Polygon([[-1,-1],[1,-1],[1,1],[-1,1]],fill=False,edgecolor='gray',lw=2))
def diamond(a,fill=False):
 a.add_patch(Polygon([[1,0],[0,1],[-1,0],[0,-1]],closed=True,facecolor='#d7ebef' if fill else 'none',edgecolor=blue,lw=2.5))
f,a=fig('上半球平放成中央菱形','u','v');square(a);diamond(a,True);text(a,0,.14,'北极',ha='center',va='center');a.scatter([0],[0],color=blue,s=18);save(f,5,'z>=0未经折叠直接占中央菱形')
f,a=fig('下半球的四个面翻到四角','u','v');square(a);diamond(a,True)
for sx in [-1,1]:
 for sy in [-1,1]:
  a.add_patch(Polygon([[sx,0],[0,sy],[sx,sy]],closed=True,facecolor='#ead4bd',edgecolor=orange,lw=2,alpha=.85))
  a.scatter([sx],[sy],color=orange,s=35)
text(a,0,0,'上',ha='center',va='center');text(a,.7,.7,'下',ha='center');save(f,6,'四角区域是折叠的下半球，四角同南极')
q=unit(np.array([[2.,1.,2.],[2.,1.,-2.]]));e=enc(q);c,dq=quant(e,(8,8));qq=dec(dq);ae=angle(q,qq)
f,a=fig('同一 x、y 投影，折叠后不同','u','v');square(a);diamond(a,True)
a.scatter(e[:,0],e[:,1],s=150,c=[blue,orange]);a.annotate('0.4, 0.2',e[0],xytext=(-.7,.05),fontproperties=font,arrowprops=dict(arrowstyle='->'));a.annotate('0.8, 0.6',e[1],xytext=(-.4,.79),fontproperties=font,arrowprops=dict(arrowstyle='->'));save(f,7,'贯穿例(2,1,±2)/3编码后的真实位置')
f,a=fig('折叠相当于翻过赤道边','u','v');a.set_aspect('equal');a.set_xlim(-.05,1.05);a.set_ylim(-.05,1.05);a.plot([0,1],[1,0],color=blue,lw=3);a.arrow(.4,.2,.4,.4,width=.01,head_width=.065,color=orange,length_includes_head=True)
a.scatter([.4,.8],[.2,.6],c=[blue,orange],s=80);text(a,.1,.15,'翻前');text(a,.67,.75,'翻后');a.set_xticks([0,.5,1]);a.set_yticks([0,.5,1]);save(f,8,'下半球正象限关于u+v=1反射')
f,a=fig('反折后恢复三维分量','分量','八面体坐标')
p=q[1]/np.abs(q[1]).sum();a.bar([0,1,2],p,color=[blue,green,orange]);a.set_xticks([0,1,2],['x','y','z']);a.axhline(0,color='gray');a.set_ylim(-.55,.55);save(f,9,'解码反射后真实中间坐标(0.4,0.2,-0.4)')
f,a=fig('整数格点不是无限精度','u','v');square(a);diamond(a)
g=np.linspace(-1,1,8);gx,gy=np.meshgrid(g,g);a.scatter(gx,gy,s=35,color='gray');ex=e[1];e3=quant(ex,(3,3))[1];a.scatter(*ex,s=125,color=blue);a.scatter(*e3,s=130,facecolors='none',edgecolors=orange,lw=3);a.plot([ex[0],e3[0]],[ex[1],e3[1]],color=orange,lw=2);save(f,10,'3+3位网格放大示意，实际实验用8+8位')
f,a=fig('8+8位实际单点误差','例子','角度误差（度）');a.bar([0,1],ae,color=[blue,orange]);a.set_xticks([0,1],['上半球','下半球'],fontproperties=font)
for j,num in enumerate(ae):text(a,j,num+.02,f'{num:.3f}°',ha='center')
a.set_ylim(0,max(ae)+.14);save(f,11,'贯穿两点的真实量化恢复角误差')
f,a=fig('六万多个方向的误差累计','角误差（度）','样本比例')
for e0,name,cl in zip(errs,names,colors):
 e0=np.sort(e0);a.plot(e0,(np.arange(N)+1)/N,label=name,color=cl,lw=2.8)
a.legend(prop=FontProperties(fname=font.get_file(),size=16));a.set_xlim(0,4);a.set_ylim(0,1.03);save(f,12,'65536近均匀方向的实测CDF')
f,a=fig('三个编码的角误差统计','方法','角误差（度）')
r=np.arange(3);a.bar(r-.18,[s['mean'] for s in stats],.36,color=blue,label='平均');a.bar(r+.18,[s['max'] for s in stats],.36,color=orange,label='样本最大');a.set_xticks(r,['Oct16','XYZ16','XYZ24']);a.legend(prop=font);save(f,13,'采样平均/最大，不冒称严格全局最坏')
f,a=fig('误差随方向变化','原向量 z','平均角误差（度）')
zs=np.linspace(-1,1,21);cent=(zs[:-1]+zs[1:])/2
for e0,name,cl in zip(errs,names,colors):
 means=[e0[(z>=lo)&(z<hi)].mean() for lo,hi in zip(zs[:-1],zs[1:])];a.plot(cent,means,lw=2.5,color=cl,label=name)
a.legend(prop=FontProperties(fname=font.get_file(),size=16));save(f,14,'按原球面高度分20带统计')
f,axes=plt.subplots(1,2,figsize=(7.2,4.6),layout='constrained')
upper=max(float(np.max(np.abs(s-orig))) for s in sv)
for a,s,name in zip(axes,sv,names):
 a.imshow(view(np.abs(s-orig)),cmap='magma',vmin=0,vmax=upper,interpolation='nearest');a.set_title(name,fontproperties=font);a.axis('off')
f.suptitle('着色绝对误差（共用色标）',fontproperties=titlefont)
# set outside sphere zero so background dark for both
for a,s in zip(axes,sv):
 arr=np.zeros((k,k));arr[mask]=np.abs(s-orig);a.images[0].set_data(arr)
f.colorbar(axes[0].images[0],ax=axes,orientation='horizontal',fraction=.08,pad=.02);save(f,15,'同一软件着色器以未量化方向为参考的误差图')
a1=unit(np.array([.02,.02,-1.]));a2=unit(np.array([-.02,-.02,-1.]));p1,p2=enc(np.array([a1,a2]));pm=(p1+p2)*.5;nm=dec(pm);expected=unit(a1+a2);seam_error=float(angle(nm,expected))
f,a=fig('跨接缝直接求平均会翻到北极','u','v');square(a);diamond(a,True)
a.plot([p1[0],p2[0]],[p1[1],p2[1]],color=orange,ls='--');a.scatter([p1[0],p2[0]],[p1[1],p2[1]],s=100,color=orange);a.scatter(*pm,s=110,color=blue);text(a,-.8,.25,'中点＝北极',bbox=dict(facecolor='#d7ebef',edgecolor='none',pad=2));save(f,16,'接缝反例：两近南极方向在编码平面相距远')
res={'numpy':np.__version__,'samples':N,'statistics':dict(zip(names,stats)),'example':{'vectors':q.tolist(),'encoded':e.tolist(),'codes':c.tolist(),'decoded':qq.tolist(),'angles_deg':ae.tolist()},'sphere':{'pixel_count':int(mask.sum()),'mae':[float(np.mean(np.abs(s-orig))) for s in sv],'max':[float(np.max(np.abs(s-orig))) for s in sv]},'seam':{'p1':p1.tolist(),'p2':p2.tolist(),'angle_between_deg':float(angle(a1,a2)),'average_error_deg':seam_error},'unquantized_max_error_deg':float(angle(v,dec(enc(v))).max())}
(base/'results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');(base/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
