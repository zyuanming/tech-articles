from pathlib import Path
from collections import deque
import numpy as np
import scipy
from scipy import ndimage
from PIL import Image
import json
R=Path(__file__).resolve().parent
D4=[(0,-1),(1,0),(0,1),(-1,0)]
D8=D4+[(1,-1),(1,1),(-1,1),(-1,-1)]
def flood(gray,seed,neighbors,tolerance=0):
 h,w=gray.shape;x,y=seed
 eligible=np.abs(gray.astype(int)-int(gray[y,x]))<=tolerance
 dist=np.full((h,w),-1,dtype=int);dist[y,x]=0;q=deque([(x,y)])
 while q:
  x,y=q.popleft()
  for dx,dy in neighbors:
   a,b=x+dx,y+dy
   if 0<=a<w and 0<=b<h and eligible[b,a] and dist[b,a]<0:
    dist[b,a]=dist[y,x]+1;q.append((a,b))
 mask=dist>=0
 start=np.zeros_like(eligible);start[seed[1],seed[0]]=True
 structure=ndimage.generate_binary_structure(2,1 if len(neighbors)==4 else 2)
 expected=ndimage.binary_propagation(start,structure=structure,mask=eligible)
 assert np.array_equal(mask,expected)
 return dist
size=31;center=(15,15);Y,X=np.indices((size,size));m=np.abs(X-15)+np.abs(Y-15)
diamond=np.full((size,size),255,dtype=np.uint8);diamond[m==10]=35
# one entire second pixel layer thickens the outline, blocking diagonal motion
thick=diamond.copy();thick[m==11]=35
gap=diamond.copy();gap[5,15]=255
gray=np.array([[235,235,235,230,219,205,190,170,130,90,50]],np.uint8)
images=dict(diamond=diamond,thick=thick,gap=gap,gray=gray)
cases={}
def case(name,which,seed,neighbors,tol=0):
 img=images[which];dist=flood(img,seed,neighbors,tol)
 cases[name]=dict(image=which,seed=list(seed),neighbors=len(neighbors),tolerance=tol,count=int((dist>=0).sum()),distances=dist.tolist())
case('diamond4','diamond',center,D4)
case('diamond8','diamond',center,D8)
case('thick8','thick',center,D8)
case('gap4','gap',center,D4)
for t in [0,20,65]:
 case(f'gray{t}','gray',(0,0),D4,t)
assert cases['diamond4']['count']==181
assert cases['diamond8']['count']==921
assert cases['thick8']['count']==181
assert cases['gap4']['count']==922
assert [cases[f'gray{t}']['count'] for t in [0,20,65]]==[3,5,8]
data=dict(scipy=scipy.__version__,numpy=np.__version__,images={k:v.tolist() for k,v in images.items()},cases=cases)
(R/'measurements.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
print({k:v['count'] for k,v in cases.items()})
