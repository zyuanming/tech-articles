import numpy as np, json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Polygon, Rectangle
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).parent
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
font=FontProperties(fname=F,size=18); title=FontProperties(fname=F,size=22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':18,'axes.unicode_minus':False})
blue='#176a9b'; orange='#e47b39'; purple='#7955ac'; dark='#22374a'
meta=[]
def fig(t, size=(7.2,4.7)):
    f,a=plt.subplots(figsize=size,dpi=110,layout='constrained'); a.set_title(t,fontproperties=title); return f,a
def save(f,name,role):
    p=ROOT/'assets'/name; f.savefig(p,facecolor='white'); plt.close(f)
    with Image.open(p) as im: im.verify()
    with Image.open(p) as im: w,h=im.size
    meta.append(dict(path='assets/'+name,type='原创程序计算或结构示意',role=role,width=w,height=h,minimum_font_px=23))
def mesh(a,p,tris,labels=None,colors=None):
    p=np.asarray(p)
    for i,t in enumerate(tris):
        a.add_patch(Polygon(p[t],closed=True,facecolor=(colors or [blue,orange])[i%len(colors or [blue,orange])],alpha=.23,edgecolor=dark,lw=2))
    a.scatter(*p.T,c=dark,s=48,zorder=3)
    if labels is not None:
        for (x,y),v in zip(p,labels): a.annotate(str(v),(x,y),xytext=(8,8),textcoords='offset points',fontsize=18)
    a.autoscale();a.margins(.2);a.set_aspect('equal');a.axis('off')
def stream(a,seq,y,label,color=blue,x0=0,step=1):
    a.text(x0-.15,y+.63,label,fontsize=19,ha='left')
    for k,v in enumerate(seq):
        x=x0+k*step
        a.add_patch(Rectangle((x,y-.3),step*.88,.65,fc=color,alpha=.18,ec=color,lw=2))
        a.text(x+step*.44,y,str(v),ha='center',va='center',fontsize=18)
def canvas(a,xlim,ylim):
    a.set(xlim=xlim,ylim=ylim);a.axis('off')
p=np.array([[0,0],[1,0],[1,1],[0,1]])
tri=np.array([[0,1,2],[0,2,3]])
# positions in xyz, normals, uv: float32 records 32 bytes
quad=np.array([[x,y,0,0,0,1,x,y] for x,y in p],dtype=np.float32)
def dedup(records, keycols=None):
    ids={};unique=[];idx=[]
    for row in records:
        key=row.tobytes() if keycols is None else row[keycols].tobytes()
        if key not in ids: ids[key]=len(unique);unique.append(row.copy())
        idx.append(ids[key])
    return np.array(unique,dtype=np.float32),np.array(idx,dtype=np.int64)
qflat=quad[tri.ravel()];qv,qi=dedup(qflat)
assert qv[qi].tobytes()==qflat.tobytes()
def grid(n):
    rec=np.array([[x,y,0,0,0,1,x/n,y/n] for y in range(n+1) for x in range(n+1)],dtype=np.float32)
    ids=[]
    for y in range(n):
        for x in range(n):
            i=y*(n+1)+x;ids.extend([i,i+1,i+n+2,i,i+n+2,i+n+1])
    return rec,np.array(ids)
def info(v,i,width=2):
    packed=i.astype(np.uint16 if width==2 else np.uint32)
    assert np.array_equal(packed,i)
    return dict(vertices=len(v),corners=len(i),flat_bytes=v[i].nbytes,vertex_bytes=v.nbytes,index_bytes=packed.nbytes,indexed_bytes=v.nbytes+packed.nbytes)
grids={str(n):info(*grid(n),width=2 if (n+1)**2<=65536 else 4) for n in [1,2,4,8,16,32,64,128,255,256,512]}
# cube face normal, all vertices carry UVs local to face, CCW as seen from outside
faces=[
([(0,0,0),(0,1,0),(1,1,0),(1,0,0)],(0,0,-1)),
([(0,0,1),(1,0,1),(1,1,1),(0,1,1)],(0,0,1)),
([(0,0,0),(1,0,0),(1,0,1),(0,0,1)],(0,-1,0)),
([(0,1,0),(0,1,1),(1,1,1),(1,1,0)],(0,1,0)),
([(0,0,0),(0,0,1),(0,1,1),(0,1,0)],(-1,0,0)),
([(1,0,0),(1,1,0),(1,1,1),(1,0,1)],(1,0,0))]
cube=np.array([(*xyz,*normal,*uv) for positions,normal in faces for xyz,uv in zip(positions,p)],dtype=np.float32)
ci=np.concatenate([tri.ravel()+4*j for j in range(6)])
cf=cube[ci];cv,cix=dedup(cf);wv,wi=dedup(cf,[0,1,2])
assert cv[cix].tobytes()==cf.tobytes()
for row in cube.reshape(6,4,8):
    assert np.dot(np.cross(row[1,:3]-row[0,:3],row[2,:3]-row[0,:3]),row[0,3:6])>0
# make UV seam across squares, separate face layouts, even though normal shared
left=np.array([[x,y,0,0,0,1,x,y] for x,y in p],np.float32)
right=left.copy();right[:,0]+=1
sf=np.concatenate([left[tri.ravel()],right[tri.ravel()]])
sv,si=dedup(sf);bad,badi=dedup(sf,[0,1,2])
assert sv[si].tobytes()==sf.tobytes()
# actual triangle centre interpolated UVs right first triangle
expected=right[tri[0],6:8].mean(axis=0)
wrong=bad[badi[6:9],6:8].mean(axis=0)
# cube simple Lambert model per face (normalized light)
light=np.array([1,2,3])/np.sqrt(14)
correct=np.maximum(0,cf[:,3:6]@light); incorrect=np.maximum(0,wv[wi,3:6]@light)
rng=np.random.default_rng(928)
for _ in range(150):
    a=rng.integers(-4,5,(rng.integers(1,30),8)).astype(np.float32)
    stream_data=a[rng.integers(0,len(a),rng.integers(1,100))]
    v,i=dedup(stream_data);assert v[i].tobytes()==stream_data.tobytes()
result=dict(quad=info(qv,qi),quad_indices=qi.tolist(),grids=grids,cube=info(cv,cix),cube_position_only=info(wv,wi),cube_wrong_normal_corners=int(np.count_nonzero(np.any(wv[wi,3:6]!=cf[:,3:6],axis=1))),cube_correct_light=correct.tolist(),cube_wrong_light=incorrect.tolist(),cube_wrong_light_corners=int(np.count_nonzero(correct!=incorrect)),seam=info(sv,si),seam_position_only_vertices=len(bad),uv_expected=expected.tolist(),uv_wrong=wrong.tolist(),random_tests=150,seed=928)
(ROOT/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
# 01 comparison split
f,a=fig('两种数据，相同的两个三角形')
mesh(a,np.vstack([p,p+[2,0]]),[[0,1,2],[0,2,3],[4,5,6],[4,6,7]])
a.text(.5,-.34,'6个顶点记录',ha='center');a.text(2.5,-.34,'4个记录 + 6个索引',ha='center');a.set(xlim=(-.3,3.3),ylim=(-.5,1.35))
save(f,'01.png','首图展示完全相同几何的两份数据表示')
f,a=fig('四个几何角，两组三角形');mesh(a,p,tri,['A','B','C','D']);a.text(.5,.24,'ABC',ha='center');a.text(.28,.7,'ACD',ha='center');save(f,'02.png','固定正方形的角和两个三角形')
f,a=fig('不带索引：共享角也重复写')
stream(a,list('ABCACD'),1,'顶点记录');canvas(a,(-.2,6.2),(.35,2));save(f,'03.png','逐三角形展开六条记录')
f,a=fig('带索引：字典与访问顺序')
stream(a,list('ABCD'),2.3,'顶点表');stream(a,qi,0.8,'索引表',orange);canvas(a,(-.2,6.2),(.2,3.4));save(f,'04.png','实际字典和从零开始的索引序列')
f,a=fig('一次索引同时选中多种属性')
for y,label,value,c in [(2.1,'位置 (xyz)','1, 1, 0',blue),(1.1,'法线 (xyz)','0, 0, 1',purple),(.1,'纹理 (uv)','1, 1',orange)]:
    a.add_patch(Rectangle((0,y),4,.8,fc=c,alpha=.15,ec=c));a.text(.15,y+.4,label,va='center');a.text(3.75,y+.4,value,ha='right',va='center')
a.plot([4.08,4.25,4.25,4.08],[.1,.1,2.9,2.9],color=dark,lw=2);a.text(4.95,1.5,'索引 2\n选择整条',ha='center',va='center');a.annotate('',(4.25,1.5),(4.5,1.5),arrowprops=dict(arrowstyle='->',lw=2));canvas(a,(-.1,5.9),(-.1,3));save(f,'05.png','一个索引选择位置法线纹理的全记录')
f,a=fig('正方形实际数组缓冲区字节')
a.barh([1],qflat.nbytes,color=orange);a.barh([0],qv.nbytes,color=blue);a.barh([0],len(qi)*2,left=qv.nbytes,color=purple)
a.text(qflat.nbytes/2,1,str(qflat.nbytes),ha='center',va='center',color='white');a.text(qv.nbytes/2,0,str(qv.nbytes),ha='center',va='center',color='white');a.annotate('12 B 索引',(134,0),(150,-.65),arrowprops=dict(arrowstyle='->'),ha='center')
a.set(yticks=[0,1],yticklabels=['带索引','不带索引'],xlabel='字节',ylim=(-.9,1.5),xlim=(0,210));save(f,'06.png','比较真实32字节记录及16位索引的数组字节')
f,a=fig('规则网格，共享关系迅速增加')
v,i=grid(4);mesh(a,v[:,:2],i.reshape(-1,3));a.text(2,-.85,'32个三角形 · 25个顶点',ha='center');a.set(ylim=(-1.1,4.5));save(f,'07.png','4×4方格的实际三角网格和顶点数量')
f,a=fig('越大的规则网格，重复记录越多')
ns=np.array([1,2,4,8,16,32,64,128]);a.plot(ns,[grids[str(n)]['corners'] for n in ns],'-o',color=orange,label='展开记录');a.plot(ns,[grids[str(n)]['vertices'] for n in ns],'-o',color=blue,label='唯一记录');a.set(xscale='log',yscale='log',xlabel='每边方格数',ylabel='记录数');a.legend();save(f,'08.png','实算网格顶点记录数随网格扩大变化')
f,a=fig('是否省空间，取决于重复程度')
u=np.linspace(.05,1,100);a.plot(u,u+2/32,color=blue,label='16位索引');a.plot(u,u+4/32,color=orange,label='32位索引');a.axhline(1,color=dark,ls='--');a.scatter([.9375,.875],[1,1],color=[blue,orange],s=65);a.set(xlabel='唯一记录数 / 展开记录数',ylabel='索引方案 / 展开方案字节',ylim=(0,1.2),xlim=(0,1));a.legend(loc='upper left');save(f,'09.png','字节比例与共享率的精确盈亏线')
# 3D cube projected
f,a=fig('立方体：同一个角碰到三个面')
def proj(q): 
    q=np.asarray(q);return np.stack([q[...,0]-.65*q[...,1],q[...,2]-.38*q[...,0]-.38*q[...,1]],axis=-1)
for j,c in [(3,blue),(5,orange),(1,purple)]:
    pp=proj(np.array(faces[j][0]));a.add_patch(Polygon(pp,fc=c,ec=dark,lw=2,alpha=.3))
q=proj([1,1,1]);a.scatter(*q,c=dark,s=85,zorder=5);a.annotate('(1,1,1)',q,xytext=(100,30),textcoords='offset points',arrowprops=dict(arrowstyle='->',lw=1.5));a.autoscale();a.margins(.25);a.set_aspect('equal');a.axis('off');save(f,'10.png','同一立方体位置连接三个可见面')
f,a=fig('同一位置，三个不同的法线')
for y,n,c in [(2.3,'(0, 1, 0)',blue),(1.3,'(1, 0, 0)',orange),(.3,'(0, 0, 1)',purple)]:
    a.add_patch(Rectangle((0,y),4.5,.75,fc=c,alpha=.17,ec=c));a.text(.15,y+.375,'(1, 1, 1)',va='center');a.text(4.3,y+.375,n,ha='right',va='center')
a.text(.1,3.1,'位置');a.text(3.1,3.1,'法线');canvas(a,(-.1,4.7),(0,3.6));save(f,'11.png','立方体角点三组实际不同法线属性')
f,a=fig('立方体：三个数据方案')
vals=[len(cf),len(cv),len(wv)];a.barh(range(3),vals,color=[orange,blue,purple]);a.set(yticks=range(3),yticklabels=['展开','正确共享','位置合并（错误）'],xlabel='顶点记录数',xlim=(0,40));a.invert_yaxis(); 
for j,v in enumerate(vals):a.text(v+.7,j,str(v),va='center')
save(f,'12.png','真实构造的36/24/8记录数量及错误方案')
f,a=fig('只按位置合并，会拿错法线')
# per-corner actual light, display faces 1 to 6
for ax in [a]:
    pass
arr=np.vstack([correct.reshape(6,6),incorrect.reshape(6,6)])
im=a.imshow(arr,vmin=0,vmax=1,cmap='YlGnBu',aspect='auto');a.axhline(5.5,color='white',lw=4);a.set(xticks=range(6),xticklabels=range(1,7),yticks=range(12),yticklabels=['-z','+z','-y','+y','-x','+x']*2,xlabel='每面的6个三角角点');a.text(5.65,2.5,'正确',va='center',ha='left',color=dark,fontsize=16);a.text(5.65,8.5,'错误',va='center',ha='left',color=dark,fontsize=16);a.set_xlim(-.5,6.6)
f.colorbar(im,ax=a,label='亮度');save(f,'13.png','同一灯光下实际每角点的点积亮度对比')
f,a=fig('平面也可能必须拆顶点')
mesh(a,np.vstack([p,p+[1,0]]),[[0,1,2],[0,2,3],[4,5,6],[4,6,7]])
a.plot([1,1],[0,1],lw=6,color=purple,alpha=.8);a.text(.5,.45,'左图块',ha='center');a.text(1.5,.45,'右图块',ha='center');a.text(1,-.25,'UV接缝',ha='center',color=purple);a.set(ylim=(-.4,1.2),xlim=(-.2,2.2));save(f,'14.png','两相邻平面使用各自UV坐标')
f,a=fig('接缝同一点：左边 u=1，右边 u=0')
a.plot([0,1],[.8,.8],color=blue,lw=6);a.plot([1,2],[.8,.8],color=orange,lw=6);a.scatter([1,1],[.8,.8],s=95,c=purple,zorder=3);a.text(.2,1.03,'u=0');a.text(.9,1.03,'u=1',ha='right');a.text(1.1,.55,'u=0');a.text(1.9,.55,'u=1',ha='right');a.axvline(1,ls='--',color=purple);canvas(a,(-.1,2.1),(.25,1.35));save(f,'15.png','接缝一维UV端点的不连续性')
f,a=fig('右侧三角形的重心：UV读取错误')
mesh(a,p[tri[0]]+np.array([1,0]),[[0,1,2]]);centre=(p[tri[0]]+[1,0]).mean(axis=0);a.scatter(*centre,c=purple,s=100,zorder=5);a.annotate('正确 u=2/3\n错误 u=1',centre,xytext=(-120,40),textcoords='offset points',arrowprops=dict(arrowstyle='->'));a.set(xlim=(.7,2.3),ylim=(-.2,1.25));save(f,'16.png','用实际三角形重心插值展示错误UV')
f,a=fig('索引宽度变化也有成本')
nn=['128','255','256','512'];xx=np.arange(len(nn));vert=np.array([grids[n]['vertex_bytes'] for n in nn])/1048576;ind=np.array([grids[n]['index_bytes'] for n in nn])/1048576
a.bar(xx,vert,color=blue,label='顶点记录');a.bar(xx,ind,bottom=vert,color=orange,label='索引');a.set(xticks=xx,xticklabels=[n+'\n'+('16位' if int(n)<=255 else '32位') for n in nn],xlabel='每边方格数',ylabel='MiB');a.legend(loc='upper left');save(f,'17.png','16位到32位索引的实际内存变化')
(ROOT/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print(json.dumps(result,ensure_ascii=False))
