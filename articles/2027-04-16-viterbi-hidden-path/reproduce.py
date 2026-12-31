import json,itertools,math,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle,FancyArrowPatch
from fractions import Fraction
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=18)
title=font.copy();title.set_size(22)
plt.rcParams.update({'font.family':font.get_name(),'font.size':18,'axes.unicode_minus':False})
B='#176a9b';O='#dd7737';P='#8055a2';D='#243749';G='#aabac4'
pi=np.array([.6,.4]);A=np.array([[.85,.15],[.2,.8]]);E=np.array([[.8,.2],[.25,.75]])
obs=np.array([0,0,0,0,1,0,1,1]);T=len(obs)
def logprob(a):
 a=np.asarray(a,float);return np.log(a,out=np.full_like(a,-np.inf),where=a>0)
def viterbi(o,pi,A,E):
 o=np.asarray(o,int);k=len(pi);N=len(o)
 if N==0:return [],0.,np.empty((0,k)),np.empty((0,k),int)
 lp=logprob(pi);la=logprob(A);le=logprob(E)
 v=np.full((N,k),-np.inf);back=np.full((N,k),-1,int);v[0]=lp+le[:,o[0]]
 for t in range(1,N):
  for j in range(k):
   if not np.isfinite(le[j,o[t]]):continue
   c=v[t-1]+la[:,j];i=int(np.argmax(c))
   if np.isfinite(c[i]):v[t,j]=c[i]+le[j,o[t]];back[t,j]=i
 j=int(np.argmax(v[-1]))
 if not np.isfinite(v[-1,j]):return None,-np.inf,v,back
 path=[j]
 for t in range(N-1,0,-1):path.append(int(back[t,path[-1]]))
 return path[::-1],float(v[-1,j]),v,back
def score(z,o,pi,A,E):
 p=pi[z[0]]*E[z[0]][o[0]]
 for t in range(1,len(z)):p*=A[z[t-1]][z[t]]*E[z[t]][o[t]]
 return p
def exhaustive(o,pi,A,E):
 # use exact fractions of small integer-ratio inputs represented explicitly in oracle
 zlist=list(itertools.product(range(len(pi)),repeat=len(o)))
 p=[score(z,o,pi,A,E) for z in zlist]
 return zlist,p
path,lp,table,back=viterbi(obs,pi,A,E)
pf=[Fraction(3,5),Fraction(2,5)];af=[[Fraction(17,20),Fraction(3,20)],[Fraction(1,5),Fraction(4,5)]]
ef=[[Fraction(4,5),Fraction(1,5)],[Fraction(1,4),Fraction(3,4)]]
zlist,weights=exhaustive(obs,pf,af,ef);s=sum(weights);best=max(weights)
assert abs(math.exp(lp)-float(best))<1e-14
post=np.array([[float(sum(w for z,w in zip(zlist,weights) if z[t]==j)/s) for j in range(2)] for t in range(T)])
marg=list(np.argmax(post,axis=1));ind=list(np.argmax(E[:,obs],axis=0));greedy=[int(np.argmax(pi*E[:,obs[0]]))]
for t in range(1,T):greedy.append(int(np.argmax(A[greedy[-1]]*E[:,obs[t]])))
def strpath(p):return ''.join('IR'[j] for j in p)
choices=dict(emission_only=ind,greedy=greedy,viterbi=path,posterior=marg)
sc={k:float(score(z,obs,pf,af,ef)) for k,z in choices.items()}
# forward-backward on main for cross-check
f=np.zeros((T,2));b=np.ones((T,2));f[0]=pi*E[:,obs[0]]
for t in range(1,T):f[t]=(f[t-1]@A)*E[:,obs[t]]
for t in range(T-2,-1,-1):b[t]=A@(E[:,obs[t+1]]*b[t+1])
assert np.max(abs(f*b/f[-1].sum()-post))<1e-14
# random exact integer ratio models, include zeros and ties
rng=np.random.default_rng(603);trials=180;impossible=0;maxerr=0;totalpaths=0
for _ in range(trials):
 k=int(rng.integers(2,5));N=int(rng.integers(1,7));o=rng.integers(0,2,N)
 def row(n):
  ints=rng.integers(0,6,n);ints[0]+=int(np.sum(ints)==0)
  return [Fraction(int(x),int(sum(ints))) for x in ints]
 p=row(k);a=[row(k) for _ in range(k)];e=[row(2) for _ in range(k)]
 z,w=exhaustive(o,p,a,e);m=max(w);totalpaths+=len(z)
 pp,ll,v,bt=viterbi(o,np.array(p,float),np.array(a,float),np.array(e,float))
 if m==0:
  assert pp is None and ll==-np.inf;impossible+=1
 else:
  assert score(pp,o,p,a,e)==m
  maxerr=max(maxerr,abs(ll-math.log(float(m))))
# specific impossible/tie
zero= viterbi([0,1],np.array([1.,0]),np.eye(2),np.eye(2))
assert zero[0] is None
tie=viterbi([0,0],np.array([.5,.5]),np.full((2,2),.5),np.full((2,2),.5))
assert tie[0]==[0,0]
long_o=np.tile(obs,250);longpath,longlog,_,_=viterbi(long_o,pi,A,E)
# direct unscaled probability DP for long sequence, demonstrates numeric underflow not zero true
direct=np.empty(len(long_o));d=pi*E[:,long_o[0]];direct[0]=max(d)
for t in range(1,len(long_o)):
 d=np.max(d[:,None]*A,axis=0)*E[:,long_o[t]];direct[t]=max(d)
zero_at=int(np.flatnonzero(direct==0)[0])+1
# posterior invalid example with zero transition: 3 states, find posterior-mode invalid path
invalid=None
for j in range(500):
 k=3;N=4;oo=rng.integers(0,2,N)
 p=np.full(k,1/k);aa=rng.integers(0,5,(k,k));ee=rng.integers(0,5,(k,2))
 if np.any(aa.sum(axis=1)==0) or np.any(ee.sum(axis=1)==0):continue
 aa=aa/aa.sum(axis=1)[:,None];ee=ee/ee.sum(axis=1)[:,None]
 zz,ww=exhaustive(oo,p,aa,ee);ss=sum(ww)
 if ss==0:continue
 pp=np.array([[sum(w for z,w in zip(zz,ww) if z[t]==j)/ss for j in range(k)] for t in range(N)])
 mm=list(np.argmax(pp,axis=1))
 if score(mm,oo,p,aa,ee)==0 and np.all(np.sort(pp,axis=1)[:,-1]-np.sort(pp,axis=1)[:,-2]>1e-8):
  vv=viterbi(oo,p,aa,ee)[0];invalid=dict(obs=oo.tolist(),pi=p.tolist(),A=aa.tolist(),E=ee.tolist(),marg=list(map(int,mm)),path=vv,posterior=pp.tolist());break
assert invalid
result=dict(pi=pi.tolist(),A=A.tolist(),E=E.tolist(),obs=obs.tolist(),choices={k:list(map(int,v)) for k,v in choices.items()},joint_scores=sc,likelihood=float(s),best_fraction=str(best),best_posterior=float(best/s),posterior=post.tolist(),table=np.exp(table).tolist(),back=back.tolist(),trials=trials,seed=603,total_exhaustive_paths=totalpaths,impossible_trials=impossible,max_log_error=maxerr,zero_case='no path',tie_case=tie[0],long=dict(N=len(long_o),log=longlog,first_zero_step=zero_at,final=direct[-1]),invalid_posterior=invalid)
(ROOT/'results.json').write_text(json.dumps(result,indent=2))
meta=[]
def fig(t,s=(7.2,4.7)):
 f,a=plt.subplots(figsize=s,dpi=110,layout='constrained');a.set_title(t,fontproperties=title);return f,a
def save(f,n,role):
 p=ROOT/'assets'/f'{n:02}.png';f.savefig(p);plt.close(f)
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:w,h=im.size
 meta.append(dict(path=f'assets/{n:02}.png',type='原创数值概率模型及动态规划实算图',role=role,width=w,height=h,minimum_font_px=23))
def strips(a,rows,labels,strings=None):
 for j,row in enumerate(rows):
  for t,k in enumerate(row):
   c=['#d3e7ef','#f7d8c0','#d9c8e9'][int(k)]
   a.add_patch(Rectangle((t,j),.88,.74,fc=c,ec=D,lw=1))
   a.text(t+.44,j+.37,strings[j][int(k)] if strings else ('I','R','S')[int(k)],ha='center',va='center')
 a.set(xlim=(-.1,len(rows[0])+.1),ylim=(len(rows)-.03,-.2),xticks=np.arange(len(rows[0]))+.44,xticklabels=np.arange(1,len(rows[0])+1),yticks=np.arange(len(rows))+.37,yticklabels=labels,xlabel='时刻')
 a.tick_params(length=0)
 for sp in a.spines.values():sp.set_visible(False)
f,a=fig('传感器跳了一下，机器真的停过吗？')
strips(a,[obs,ind,path],['读数','只看当帧','模型最佳'],[['低','高'],['I','R'],['I','R']]);save(f,1,'人工观测与两种实际状态推断差异')
f,a=fig('真实状态不可直接看到')
strips(a,[[0,0,1,1],[0,1,1,0]],['假定状态','可能读数'],[['I','R'],['低','高']]);save(f,2,'隐藏状态与可能带误差观测之间的关系示意')
f,a=fig('开始时：空闲60%，运行40%')
a.bar([0,1],pi,color=[B,O]);a.set(xticks=[0,1],xticklabels=['I 空闲','R 运行'],ylabel='初始概率',ylim=(0,.8))
for j,z in enumerate(pi):a.text(j,z+.03,f'{z:.2f}',ha='center')
save(f,3,'实际初始分布')
f,a=fig('下一时刻的状态转移概率')
im=a.imshow(A,vmin=0,vmax=1,cmap='Blues');a.set(xticks=[0,1],xticklabels=['I','R'],yticks=[0,1],yticklabels=['I','R'],xlabel='下一状态',ylabel='当前状态')
for y in range(2):
 for x in range(2):a.text(x,y,f'{A[y,x]:.2f}',ha='center',va='center',color='white' if A[y,x]>.5 else D)
save(f,4,'模型实际转移矩阵')
f,a=fig('同一机器状态能产生不同的传感器读数')
xx=np.arange(2);a.bar(xx-.17,E[:,0],width=.34,color=B,label='低');a.bar(xx+.17,E[:,1],width=.34,color=O,label='高');a.set(xticks=xx,xticklabels=['I 空闲','R 运行'],ylabel='条件概率',ylim=(0,1.2));a.legend(loc='upper center',ncol=2);save(f,5,'实际两状态发射概率分布')
f,a=fig('只选发射概率最大的状态，容易跳变')
strips(a,[obs,ind,greedy],['观测','逐帧发射','逐步贪心'],[['低','高'],['I','R'],['I','R']]);save(f,6,'逐帧发射与单路径贪心实际结果')
f,a=fig('路径和观测的联合概率因子')
vals=[float(pi[0]*E[0,obs[0]])]+[float(A[path[t-1],path[t]]*E[path[t],obs[t]]) for t in range(1,T)]
a.bar(np.arange(1,9),vals,color=[B if path[t]==0 else O for t in range(T)]);a.set(xticks=range(1,9),xlabel='时刻',ylabel='该步概率因子',ylim=(0,.8));save(f,7,'最佳路径实际初始和各转移-发射乘积')
f,a=fig('8个时刻有256条可能状态路径')
size=[2**t for t in range(1,9)];a.semilogy(range(1,9),size,'-o',color=O);a.set(xticks=range(1,9),xlabel='时刻数',ylabel='完整路径数量（对数轴）');a.annotate('256',(8,256),(5.8,160),arrowprops=dict(arrowstyle='->'));save(f,8,'两状态路径穷举规模的指数增长')
f,a=fig('第一列：初始概率乘低读数概率')
v0=np.exp(table[0]);a.bar([0,1],v0,color=[B,O]);a.set(xticks=[0,1],xticklabels=['I','R'],ylabel='路径联合概率',ylim=(0,.6))
for i,v in enumerate(v0):a.text(i,v+.03,f'{v:.2f}',ha='center')
save(f,9,'Viterbi第一列两个实际路径分数')
f,a=fig('第2列I：两条路径竞争同一终点')
cand=v0*A[:,0]*E[0,obs[1]];a.bar([0,1],cand,color=[B,O]);a.set(xticks=[0,1],xticklabels=['I→I','R→I'],ylabel='路径联合概率',ylim=(0,.4))
for i,v in enumerate(cand):a.text(i,v+.015,f'{v:.5f}',ha='center')
save(f,10,'同终点的两个实际候选分数及取最大')
f,a=fig('各终点的最好前缀分数（数值×1000）')
arr=np.exp(table).T;im=a.imshow(np.log10(arr),cmap='Blues',aspect='auto');a.set(xticks=range(8),xticklabels=range(1,9),yticks=[0,1],yticklabels=['I','R'],xlabel='时刻')
for y in range(2):
 for x in range(8):a.text(x,y,f'{arr[y,x]*1000:.3g}',ha='center',va='center',fontsize=16,color='white' if np.log10(arr[y,x])>-1.5 else D)
f.colorbar(im,ax=a,label='log10 联合概率');save(f,11,'每个时间各状态实际DP分数与颜色尺度')
f,a=fig('回溯箭头：从最终最好状态逆向追踪')
for t in range(1,T):
 for j in range(2):
  i=back[t,j]
  if i>=0:
   c=O if path[t]==j and path[t-1]==i else G
   a.add_patch(FancyArrowPatch((t,j),(t-1,i),arrowstyle='-|>',mutation_scale=13,color=c,lw=2 if c==O else 1,shrinkA=13,shrinkB=13))
for t in range(T):
 for j in range(2):
  a.scatter(t,j,s=140,c=O if path[t]==j else '#dae6ec',edgecolors=D,zorder=4)
a.set(xticks=range(T),xticklabels=range(1,T+1),yticks=[0,1],yticklabels=['I','R'],ylim=(1.4,-.4),xlabel='时刻',xlim=(-.4,T-.6));save(f,12,'真实回溯指针与最佳完整路径')
f,a=fig('四种选择的完整路径联合概率')
labels=['逐帧发射','逐步贪心','Viterbi','边际最大'];vals=list(sc.values());a.barh(range(4),np.array(vals)*1000,color=[G,G,O,P]);a.set(yticks=range(4),yticklabels=labels,xlabel='联合概率 × 1000',xlim=(0,max(vals)*1450));a.invert_yaxis()
for j,v in enumerate(vals):a.text(v*1000+max(vals)*20,j,f'{v*1000:.4f}',va='center')
save(f,13,'四种路径真实联合概率比较')
f,a=fig('逐时刻后验概率：把所有路径一起计入')
a.plot(range(1,9),post[:,0],'-o',color=B,label='I 后验');a.plot(range(1,9),post[:,1],'-o',color=O,label='R 后验');a.axhline(.5,ls='--',color=G);a.set(xticks=range(1,9),xlabel='时刻',ylabel='给定整个观察后的概率',ylim=(0,1.05));a.legend(loc='center left');save(f,14,'全路径穷举计算的真实边际后验')
f,a=fig('边际最优不一定等于整条路径最优')
strips(a,[obs,path,marg],['读数','路径最大','边际最大'],[['低','高'],['I','R'],['I','R']]);save(f,15,'真实逐时刻后验最大与整路径最大比较')
f,a=fig('某些路径根本不合法：概率为零')
strips(a,[invalid['marg'],invalid['path']],['边际最大','合法最佳'],[['A','B','C'],['A','B','C']]);save(f,16,'实际三状态零转移反例，边际选择出现不合法路径')
f,a=fig('直接连乘最终下溢，取对数仍可计算')
# actual max probability DP vs log DP plot subset
_,_,longtab,_=viterbi(long_o,pi,A,E)
a.plot(np.arange(1,len(long_o)+1),np.max(longtab,axis=1),color=B,label='对数域')
nz=np.flatnonzero(direct>0);a.plot(nz+1,np.log(direct[nz]),ls='--',color=O,label='直接连乘的对数');a.axvline(zero_at,color=P,ls='--');a.annotate('第825时刻全零',(zero_at,-740),(1050,-400),arrowprops=dict(arrowstyle='->',color=P),color=P);a.set(xlabel='时刻',ylabel='最佳前缀联合概率的自然对数');a.legend(loc='lower left');save(f,17,'2000时刻实际概率下溢及对数域稳定结果')
f,a=fig('180组小模型：独立穷举核验')
a.bar([0,1],[trials-impossible,impossible],color=[B,O]);a.set(xticks=[0,1],xticklabels=['存在路径','无可能路径'],ylabel='随机模型组数',ylim=(0,trials*1.1))
for i,n in enumerate([trials-impossible,impossible]):a.text(i,n+4,str(n),ha='center')
save(f,18,'精确Fraction穷举交叉验证实际组数')
(ROOT/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print(json.dumps(result,indent=2))
