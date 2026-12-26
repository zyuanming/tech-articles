from pathlib import Path
import json,numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).parent
W,H=64,48;M=16
def source(pattern=False):
 im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
 d.rounded_rectangle((0,0,63,47),radius=12,fill=(30,45,60,255),outline=(207,165,80,255),width=3)
 d.rounded_rectangle((4,4,59,43),radius=8,outline=(106,131,128,255),width=1)
 # Tiny ornamental diamond kept entirely inside each fixed corner.
 for x,y in [(10,10),(53,10),(10,37),(53,37)]:
  d.polygon([(x,y-4),(x+4,y),(x,y+4),(x-4,y)],fill=(235,196,108,255))
 if pattern:
  for x in (20,28,36,44):
   for y in (20,28):
    d.ellipse((x-1,y-1,x+2,y+2),fill=(112,151,155,255))
 return np.array(im)
def mix(src,w,h,m=M,mode='stretch'):
 if w<=2*m or h<=2*m:raise ValueError('Both dimensions need positive middle patches')
 im=Image.fromarray(src);out=Image.new('RGBA',(w,h))
 xs=[0,m,src.shape[1]-m,src.shape[1]];ys=[0,m,src.shape[0]-m,src.shape[0]]
 X=[0,m,w-m,w];Y=[0,m,h-m,h]
 for i in range(3):
  for j in range(3):
   patch=im.crop((xs[j],ys[i],xs[j+1],ys[i+1]));dx=X[j+1]-X[j];dy=Y[i+1]-Y[i]
   if j!=1 and i!=1:tile=patch
   elif mode=='stretch':tile=patch.resize((dx,dy),Image.Resampling.BILINEAR)
   elif mode=='tile':
    tile=Image.new('RGBA',(dx,dy))
    for yy in range(0,dy,patch.height):
     for xx in range(0,dx,patch.width):tile.paste(patch,(xx,yy))
   else:raise ValueError(mode)
   out.paste(tile,(X[j],Y[i]))
 return np.array(out)
def corners(a,m=M):
 return [a[:m,:m],a[:m,-m:],a[-m:,:m],a[-m:,-m:]]
src=source();pattern=source(True);data={'source':src,'pattern_source':pattern}
stats={'source_size':[W,H],'margins':[M]*4,'source_middle':[W-2*M,H-2*M],'cases':[]}
for name,w,h in [('wide',240,100),('small',96,64),('tall',130,180)]:
 stretched=np.asarray(Image.fromarray(src).resize((w,h),Image.Resampling.BILINEAR))
 fixed=mix(src,w,h)
 nd=[int(np.count_nonzero(np.any(a!=b,axis=2)))for a,b in zip(corners(src),corners(fixed))]
 naive=[int(np.count_nonzero(np.any(a!=b,axis=2)))for a,b in zip(corners(src),corners(stretched))]
 assert nd==[0]*4 and any(naive)
 stats['cases'].append(dict(name=name,size=[w,h],nine_slice_middle=[w-2*M,h-2*M],corner_pixels_each=M*M,nine_slice_corner_diff=nd,whole_stretch_corner_diff=naive))
 data[name+'_whole']=stretched;data[name+'_nine']=fixed
data['pattern_stretch']=mix(pattern,240,100,mode='stretch');data['pattern_tile']=mix(pattern,240,100,mode='tile')
controls=[]
for w,h in [(24,100),(32,100),(33,33)]:
 try:
  a=mix(src,w,h);state='accepted';data[f'edge_case_{w}_{h}']=a
 except ValueError:state='rejected'
 controls.append(dict(size=[w,h],status=state))
stats['min_controls']=controls
assert controls==[{'size':[24,100],'status':'rejected'},{'size':[32,100],'status':'rejected'},{'size':[33,33],'status':'accepted'}]
np.savez_compressed(P/'measurements.npz',**data)
(P/'measurements.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
Image.fromarray(src).save(P/'panel-source.png')
print(json.dumps(stats,ensure_ascii=False))
