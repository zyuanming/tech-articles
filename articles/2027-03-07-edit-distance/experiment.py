"""Exact Levenshtein DP, independent whole-string BFS, and reproducible figures."""
from pathlib import Path
from collections import deque,Counter
from itertools import product
import json,unicodedata,sys,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle,FancyBboxPatch
from PIL import Image
P=Path(__file__).resolve().parent;O=P/'assets';O.mkdir(exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';assert Path(font).exists()
font_manager.fontManager.addfont(font);plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':18,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
BLUE='#176b91';ORANGE='#b05c28';GREEN='#24795b';RED='#a13944';GRAY='#677785';PURPLE='#80559a'
s='plne';t='plane';candidates=['plane','pane','pine','plan','planet','phone','plant','apple']
def dp(a,b,ins=1,delete=1,replace=1):
 d=[[0]*(len(b)+1) for _ in range(len(a)+1)]
 for i in range(1,len(a)+1):d[i][0]=i*delete
 for j in range(1,len(b)+1):d[0][j]=j*ins
 for i,x in enumerate(a,1):
  for j,y in enumerate(b,1):d[i][j]=min(d[i-1][j]+delete,d[i][j-1]+ins,d[i-1][j-1]+(replace if x!=y else 0))
 return d
def dist(a,b,*cost):return dp(a,b,*cost)[-1][-1]
D=dp(s,t)
def traceback(a,b,d):
 i,j=len(a),len(b);path=[(i,j)];ops=[]
 while i or j:
  if i and j and d[i][j]==d[i-1][j-1]+(a[i-1]!=b[j-1]):
   ops.append(('match' if a[i-1]==b[j-1] else 'replace',a[i-1],b[j-1]));i-=1;j-=1
  elif i and d[i][j]==d[i-1][j]+1:
   ops.append(('delete',a[i-1],''));i-=1
  else:
   assert j and d[i][j]==d[i][j-1]+1;ops.append(('insert','',b[j-1]));j-=1
  path.append((i,j))
 return path[::-1],ops[::-1]
path,ops=traceback(s,t,D);assert sum(o[0]!='match' for o in ops)==D[-1][-1]
assert ''.join(o[1] for o in ops)==s and ''.join(o[2] for o in ops)==t
rank=sorted([(c,dist(s,c)) for c in candidates],key=lambda q:(q[1],q[0]))
weighted=sorted([(c,dist(s,c,2,1,1)) for c in candidates],key=lambda q:(q[1],q[0]))
assert dist(s,t,2,1,1)==2 and dist(t,s,2,1,1)==1
# Independent state-graph BFS: directly edit entire strings; no prefix recurrence.
alphabet='ab';words=[''.join(p) for n in range(5) for p in product(alphabet,repeat=n)]
def neighbors(w,alpha):
 for i in range(len(w)):
  yield w[:i]+w[i+1:]
  for c in alpha:
   if c!=w[i]:yield w[:i]+c+w[i+1:]
 for i in range(len(w)+1):
  for c in alpha:yield w[:i]+c+w[i:]
def bfs(start,alpha='ab',bound=4):
 seen={start:0};q=deque([start])
 while q:
  w=q.popleft()
  if seen[w]==bound:continue
  for n in neighbors(w,alpha):
   if n not in seen:seen[n]=seen[w]+1;q.append(n)
 return seen
checked=0;err=0;hist=Counter();visited=0
for a in words:
 z=bfs(a);visited+=len(z)
 for b in words:
  assert b in z
  d=dist(a,b);err+=d!=z[b];checked+=1;hist[d]+=1
assert checked==961 and err==0
# explicit transpose comparison: neighbors extended by adjacent swap; find short path for form/from
u,v='form','from';ordinary=dist(u,v);swaps=[u[:i]+u[i+1]+u[i]+u[i+2:] for i in range(len(u)-1)]
assert ordinary==2 and v in swaps
raw1='猫';raw2='狗';comp1='é';comp2='e\u0301'
def repr_unicode(a,b):
 return {'a':a,'b':b,'codepoints_a':[f'U+{ord(c):04X}' for c in a],'codepoints_b':[f'U+{ord(c):04X}' for c in b],'bytes_a':[f'{x:02X}' for x in a.encode()],'bytes_b':[f'{x:02X}' for x in b.encode()],'distance_codepoints':dist(a,b),'distance_bytes':dist(a.encode(),b.encode()),'distance_nfc':dist(unicodedata.normalize('NFC',a),unicodedata.normalize('NFC',b))}
ch=repr_unicode(raw1,raw2);ac=repr_unicode(comp1,comp2)
calls=0
def recursive(i,j):
 global calls
 calls+=1
 if not i:return j
 if not j:return i
 return min(recursive(i-1,j)+1,recursive(i,j-1)+1,recursive(i-1,j-1)+(s[i-1]!=t[j-1]))
assert recursive(len(s),len(t))==D[-1][-1]
R={'query':s,'target':t,'rank':rank,'weighted_insert_2':weighted,'weighted_direction_example':{'input_to_candidate':dist(s,t,2,1,1),'candidate_to_input':dist(t,s,2,1,1)},'matrix':D,'path':path,'ops':ops,'hand_cell':{'ij':[2,3],'up':D[1][3]+1,'left':D[2][2]+1,'diagonal':D[1][2]+1,'value':D[2][3]},'matched_cell':{'ij':[3,4],'up':D[2][4]+1,'left':D[3][3]+1,'diagonal':D[2][3],'value':D[3][4]},'naive_recursive_calls':calls,'dp_cells':(len(s)+1)*(len(t)+1),'dp_interior_cells':len(s)*len(t),'bfs':{'alphabet':alphabet,'max_input_length':4,'depth_bound':4,'pairs':checked,'mismatches':err,'histogram':dict(hist),'visited_state_sum':visited,'a_layers':dict(Counter(bfs('a').values()))},'weighted_replace_3_example':{'a':'ab','b':'ac','standard':dist('ab','ac'),'weighted':dist('ab','ac',1,1,3)},'transpose':{'a':u,'b':v,'ordinary':ordinary,'adjacent_swap_distance':1},'unicode':{'database':unicodedata.unidata_version,'chinese':ch,'accent':ac},'versions':{'python':sys.version.split()[0],'numpy':np.__version__,'matplotlib':matplotlib.__version__}}
(P/'results.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print(json.dumps(R,ensure_ascii=False,indent=2))
meta=[]
def fig(title,x='',y='',size=(6,4.3)):
 f,a=plt.subplots(figsize=size);a.set(title=title,xlabel=x,ylabel=y);a.grid(alpha=.14);return f,a
def end(f,i,role):
 f.tight_layout(pad=.8);p=O/f'{i:02}.png';f.savefig(p,dpi=150,facecolor='white');plt.close(f)
 with Image.open(p) as im:im.load();meta.append({'path':'assets/'+p.name,'width':im.width,'height':im.height,'role':role,'type':'原创精确整数编辑距离实验图','minimum_font_px':33})
def blank(title,size=(6,3.7),xy=(0,1,0,1)):
 f,a=fig(title,size=size);a.set(xlim=xy[:2],ylim=xy[2:]);a.axis('off');return f,a
def box(a,x,y,label,c=BLUE,w=.18,h=.18,sz=20):
 a.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=.012',facecolor='#f4f7f8',edgecolor=c,lw=2));a.text(x,y,label,ha='center',va='center',fontsize=sz,color=c)
def arr(a,p,q,c=GRAY):
 a.annotate('',xy=q,xytext=p,arrowprops={'arrowstyle':'->','lw':2.2,'color':c})
def rankplot(ordered,title,i,role):
 f,a=fig(title,'编辑成本','',size=(6,5.1));names,vals=zip(*ordered);a.barh(list(reversed(names)),list(reversed(vals)),color=[ORANGE if c=='plane' else BLUE for c in reversed(names)]);a.set_xlim(0,max(vals)+.8);a.set_xticks(range(max(vals)+1));[a.text(v+.12,i,str(v),va='center') for i,v in enumerate(reversed(vals))];end(f,i,role)
def matrix(title,i,role,mode='full'):
 f,a=fig(title,'目标字符串 plane','输入字符串 plne',size=(6,4.7));m,n=len(s),len(t);a.set(xlim=(-.5,n+.5),ylim=(m+.5,-.5),xticks=range(n+1),xticklabels=['空']+list(t),yticks=range(m+1),yticklabels=['空']+list(s),aspect='equal');a.grid(False)
 for r in range(m+1):
  for c in range(n+1):
   col='#e9f3ee' if (mode=='path' and (r,c) in path) else '#eaf1f5' if r==0 or c==0 else 'white'
   if mode=='full' and (r,c)==(m,n):col='#d9eddf'
   a.add_patch(Rectangle((c-.5,r-.5),1,1,facecolor=col,edgecolor='#c5d0d6',lw=1.1))
   if mode!='init' or r==0 or c==0:a.text(c,r,str(D[r][c]),ha='center',va='center',fontsize=20,color=GREEN if mode=='path' and (r,c) in path else BLUE)
 if mode=='path':
  for (r,c),(rr,cc) in zip(path,path[1:]):
   # small arrows between cells, stay away from numbers
   d=np.array([cc-c,rr-r],float);d=d/np.linalg.norm(d);p=np.array([c,r])+.25*d;q=np.array([cc,rr])-.26*d;arr(a,p,q,GREEN)
 end(f,i,role)
# 01 actual toy suggestion list
rankplot(rank,'输入 plne：玩具词库的实际排名',1,'搜索建议的真实距离排序及并列候选')
# 02 three operations
f,a=blank('三种允许的基本操作',size=(6,4.4))
for yy,lab,left,right,c in [(.78,'插入','plne','plane',GREEN),(.46,'删除','plane','plne',ORANGE),(.14,'替换','plne','pine',BLUE)]:
 a.text(.04,yy,lab,va='center',color=c);box(a,.37,yy,left,c,w=.25,sz=20);arr(a,(.51,yy),(.63,yy),c);box(a,.79,yy,right,c,w=.25,sz=20)
end(f,2,'三个单位编辑操作的三个真实单步示例')
# 03 length lower bound and two scripts
f,a=blank('能做到一步，不必走两步',size=(6,4.0))
for y,ls,c in [(.70,['plne','plane'],GREEN),(.25,['plne','plae','plane'],ORANGE)]:
 xs=np.linspace(.16,.84,len(ls))
 for x,w in zip(xs,ls):box(a,x,y,w,c,w=.24,sz=19)
 for x,z in zip(xs,xs[1:]):arr(a,(x+.13,y),(z-.13,y),c)
a.text(.5,.90,'插入：成本 1',ha='center',color=GREEN);a.text(.5,.48,'替换，再插入：成本 2',ha='center',color=ORANGE);end(f,3,'两条合法编辑路径与最短成本区别')
# 04 prefix visual
f,a=blank('一个格子，只处理两个前缀',size=(6,3.7))
for y,w,k,col in [(.68,s,2,BLUE),(.28,t,3,GREEN)]:
 for i,c in enumerate(w):box(a,.18+i*.16,y,c,col if i<k else GRAY,w=.12,h=.20)
 a.text(.12,y+.17,('输入前 2 位' if y>.5 else '目标前 3 位'),color=col)
end(f,4,'D[2,3]只处理pl与pla的前缀')
matrix('从空串开始填边界',5,'初始化首行与首列的距离',mode='init')
# 06 local mismatch recurrence as 2x2 cells with labels
def local(cell,title,i,role):
 r,c=cell
 f,a=blank(title,size=(6,4.1))
 vals=[(D[r-1][c-1],0 if s[r-1]==t[c-1] else 1,f'左上 D({r-1},{c-1})',PURPLE),(D[r-1][c],1,f'上方 D({r-1},{c})',ORANGE),(D[r][c-1],1,f'左方 D({r},{c-1})',BLUE)]
 for x,(num,add,lab,col) in zip([.18,.50,.82],vals):
  box(a,x,.69,f'{num}+{add}={num+add}',col,w=.26,h=.20,sz=21)
  a.text(x,.88,lab,ha='center',color=col,fontsize=17)
  arr(a,(x,.57),(.5+(x-.5)*.23,.32),col)
 box(a,.5,.18,f'D({r},{c}) = '+str(D[r][c]),GREEN,w=.40,h=.20,sz=22)
 end(f,i,role)
local((2,3),'pl → pla：取三个来源中最小值',6,'手算不匹配格D[2,3]的三来源')
local((3,4),'pln → plan：末尾同为 n',7,'匹配末尾的斜向零成本')
matrix('填完 30 个格子，答案在右下',8,'完整DP表与最终距离')
# 09 shared subproblem diagram
f,a=blank('不同递归分支会碰到同一格',size=(6,4.2))
for x,y,lab,c in [(.5,.84,'D(4,5)',BLUE),(.24,.52,'D(3,5)',BLUE),(.76,.52,'D(4,4)',BLUE),(.5,.18,'D(3,4)',GREEN)]:
 box(a,x,y,lab,c,w=.30,h=.15,sz=19)
for p,q in [((.42,.75),(.30,.61)),((.58,.75),(.70,.61)),((.3,.43),(.43,.27)),((.7,.43),(.57,.27))]:arr(a,p,q)
end(f,9,'重叠子问题D[3,4]被多个递归来源请求')
# 10 compute count vs table
f,a=fig('小例子也有大量重复计算','计算方式','次数 / 格数');v=[calls,(len(s)+1)*(len(t)+1)];a.bar(['朴素递归调用','DP 表格总数'],v,color=[ORANGE,GREEN]);[a.text(i,x+max(v)*.025,str(x),ha='center') for i,x in enumerate(v)];a.set_ylim(0,max(v)*1.17);end(f,10,'真实递归调用数与30个表格状态')
matrix('回溯结果：最短路径的正向执行',11,'回溯路径形成具体编辑计划',mode='path')
# 12 edit script alignment
f,a=blank('回溯得到的实际字母对齐',size=(6,3.5))
for i,(op,x,y) in enumerate(ops):
 xx=.20+i*.15;col=GREEN if op=='insert' else BLUE
 box(a,xx,.70,x or '—',col,w=.115,h=.18)
 box(a,xx,.30,y or '—',col,w=.115,h=.18)
 arr(a,(xx,.59),(xx,.41),col)
 a.text(xx,.10,'插入' if op=='insert' else '保留',ha='center',fontsize=17,color=col)
a.text(.025,.70,'输入',ha='left',va='center',fontsize=17);a.text(.025,.30,'目标',ha='left',va='center',fontsize=17)
end(f,12,'最短回溯对齐并定位插入a')
# 13 BFS graph example a -> bb
f,a=blank('不用前缀表，直接搜索整串状态',size=(6,4.2))
for x,y,w,c in [(.50,.86,'a',BLUE),(.18,.52,'b',GREEN),(.5,.52,'ab',BLUE),(.82,.52,'ba',BLUE),(.5,.15,'bb',GREEN)]:
 box(a,x,y,w,c,w=.22,h=.15,sz=22)
for p,q in [((.42,.77),(.24,.61)),((.5,.77),(.5,.61)),((.58,.77),(.76,.61)),((.25,.43),(.44,.24)),((.5,.43),(.5,.24)),((.75,.43),(.56,.24))]:arr(a,p,q)
a.text(.03,.33,'部分边',color=GRAY,fontsize=17)
end(f,13,'独立BFS整串图的部分两层路径')
# 14 histogram oracle result
f,a=fig('961 对小字符串：两种算法一致','实际最短距离','有序对数量');kk=sorted(hist);vv=[hist[k] for k in kk];a.bar(kk,vv,color=GREEN);[a.text(k,v+max(vv)*.025,str(v),ha='center') for k,v in zip(kk,vv)];a.set(xticks=kk,ylim=(0,max(vv)*1.2));end(f,14,'31×31有序字符串对与独立BFS校验')
rankplot(weighted,'插入成本改为 2 后的排名',15,'实际重新计算带权成本导致候选排名变化')
# 16 transpose comparison
f,a=blank('普通编辑距离没有交换操作',size=(6,4.0))
for yy,ls,c in [(.70,['form','from'],GREEN),(.25,['form','frrm','from'],BLUE)]:
 xs=np.linspace(.16,.84,len(ls))
 for x,w in zip(xs,ls):box(a,x,yy,w,c,w=.24,sz=20)
 for x,z in zip(xs,xs[1:]):arr(a,(x+.13,yy),(z-.13,yy),c)
a.text(.5,.90,'允许相邻交换：1 步',ha='center',color=GREEN);a.text(.5,.48,'只允许普通编辑：2 步',ha='center',color=BLUE);end(f,16,'普通Levenshtein相邻互换代价2而扩展代价1')
# 17 byte diagram
f,a=blank('一个汉字的码点与 UTF-8 字节',size=(6,4.0))
for y,key in [(.73,'a'),(.28,'b')]:
 word=ch[key];a.text(.09,y,word,fontsize=27,va='center',color=BLUE);a.text(.24,y+.16,ch['codepoints_'+key][0],fontsize=18,ha='center',color=GRAY)
 for j,b in enumerate(ch['bytes_'+key]):box(a,.47+j*.16,y,b,BLUE if j==0 else ORANGE,w=.12,h=.19,sz=19)
end(f,17,'两个汉字逐码点距离1但逐字节距离2')
# 18 canonical decomposition
f,a=blank('外观相同，码点序列可能不同',size=(6,4.2))
a.text(.12,.78,'é',fontsize=30,fontfamily='DejaVu Sans',color=BLUE,va='center');box(a,.46,.78,'U+00E9',BLUE,w=.29,sz=18)
a.text(.12,.46,'é',fontsize=30,fontfamily='DejaVu Sans',color=GREEN,va='center');box(a,.46,.46,'U+0065',GREEN,w=.29,sz=18);box(a,.81,.46,'U+0301',GREEN,w=.29,sz=18)
a.text(.52,.21,'NFC 后都为 U+00E9',ha='center',fontsize=19,color=PURPLE)
a.text(.52,.05,'码点距离：2 → 0',ha='center',fontsize=20,color=PURPLE)
end(f,18,'组合字符规范化前后真实码点距离')
(P/'figure-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
