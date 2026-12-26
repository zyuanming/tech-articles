from pathlib import Path
import json,numpy as np
from PIL import Image, ImageDraw
P=Path(__file__).parent
W,H=64,16;sw=17
red=np.array([225.,77.,48.]);blue=np.array([39.,111.,218.]);white=(245,243,227)
def sprite(color,kind):
 im=Image.new('RGB',(sw,H),tuple(color.astype('uint8')));d=ImageDraw.Draw(im)
 if kind=='star':
  d.polygon([(8,2),(10,6),(14,6),(11,9),(12,13),(8,11),(4,13),(5,9),(2,6),(6,6)],fill=white)
 else:d.ellipse((3,3,13,12),fill=white)
 return np.asarray(im,dtype=np.float64)
A=sprite(red,'star');B=sprite(blue,'circle')
def atlas(pad,neighbor=blue):
 a=np.broadcast_to(neighbor,(H,W,3)).copy()
 start=pad;a[:,start:start+sw]=A
 a[:,0:start]=A[:,0:1];a[:,start+sw:start+sw+pad]=A[:,-1:]
 bstart=start+sw+2*pad;a[:,bstart:bstart+sw]=sprite(neighbor,'circle')
 return a,start,bstart
def bilinear(a,x,y):
 # x,y in texel-edge coordinates at the current level.
 h,w,_=a.shape;xx=x-.5;yy=y-.5;i=np.floor(xx).astype(int);j=np.floor(yy).astype(int);fx=xx-i;fy=yy-j
 ax=np.clip(i,0,w-1);bx=np.clip(i+1,0,w-1);ay=np.clip(j,0,h-1);by=np.clip(j+1,0,h-1)
 return ((1-fx)*(1-fy))[...,None]*a[ay,ax]+(fx*(1-fy))[...,None]*a[ay,bx]+((1-fx)*fy)[...,None]*a[by,ax]+(fx*fy)[...,None]*a[by,bx]
def image(a,start,level=0,n=192):
 xx=start+(np.arange(n)+.5)*sw/n;yy=(np.arange(n)+.5)*H/n
 X,Y=np.meshgrid(xx/(2**level),yy/(2**level));return bilinear(a,X,Y)
def down(a):
 h,w,_=a.shape;return a.reshape(h//2,2,w//2,2,3).mean(axis=(1,3))
series={}
for pad in [0,2,8]:
 base,start,bstart=atlas(pad)
 # With 8 columns of padding at each facing boundary (and at A left), B ends at column 58; 6 trailing texels remain.
 arr=[base]
 for _ in range(3):arr.append(down(arr[-1]))
 data={}
 for j,a in enumerate(arr):
  data[f'level{j}']=a
  data[f'render{j}']=image(a,start,j)
  x=np.array((start+sw)/(2**j));y=np.array((H/2)/(2**j))
  data[f'edge{j}']=bilinear(a,x,y)
 alt,_,_=atlas(pad,np.array([20.,180.,89.]))
 altarr=[alt]
 for _ in range(3):altarr.append(down(altarr[-1]))
 data['neighbor_delta']=np.array([np.max(np.abs(data[f'edge{j}']-bilinear(a,np.array((start+sw)/(2**j)),np.array((H/2)/(2**j)))))for j,a in enumerate(altarr)])
 series[pad]=(start,bstart,data)
sep=image(A,0)
blank,start,_=atlas(2);blank[:,start+sw:start+sw+2]=0
blank_edge=bilinear(blank,np.array(float(start+sw)),np.array(float(H/2)))
assert np.array_equal(blank_edge,red/2)
arrays={'source_a':A,'source_b':B,'separate':sep,'blank_atlas':blank,'blank_render':image(blank,start)}
stats={}
for pad,(start,bstart,data) in series.items():
 stats[str(pad)]=dict(start=start,bstart=bstart,edge=[data[f'edge{j}'].tolist()for j in range(4)],neighbor_delta_max_channel=data['neighbor_delta'].tolist())
 for k,a in data.items():arrays[f'p{pad}_{k}']=a
for k in list(arrays):
 if 'render' in k or k=='separate':arrays[k]=np.rint(np.clip(arrays[k],0,255)).astype('uint8')
np.savez_compressed(P/'measurements.npz',**arrays)
edge=series[0][2]['edge0'];assert np.allclose(edge,(red+blue)/2)
assert np.array_equal(series[2][2]['edge0'],red)
assert np.array_equal(series[2][2]['edge1'],red)
assert series[2][2]['neighbor_delta'][3]>0
assert series[8][2]['neighbor_delta'][3]==0
stats['blank_control']={'edge':blank_edge.tolist(),'identity':'opaque black padding in this test only'}
stats['source']={'width':sw,'height':H,'atlas_width':W,'atlas_height':H,'red':red.tolist(),'blue':blue.tolist(),'edge_uv_no_pad':sw/W,'separate_edge':bilinear(A,np.array(float(sw)),np.array(float(H/2))).tolist(),'last_screen_pixel_center_no_pad':series[0][2]['render0'][96,-1].tolist()}
(P/'measurements.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(stats,indent=2))
