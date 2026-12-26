from pathlib import Path
import json,numpy as np
from scipy.ndimage import gaussian_filter
P=Path(__file__).parent
# Toy optical navigation model, NOT actual sensor images or firmware.
rng=np.random.default_rng(2610)
surface=np.rint(np.clip(gaussian_filter(rng.normal(128,95,(40,40)),.65),0,255)).astype('uint8')
N=18;x0=10;y0=10;mx=3;my=2
def frames(s):
 return s[y0:y0+N,x0:x0+N],s[y0+my:y0+my+N,x0+mx:x0+mx+N]
def sad(a,b):
 patch=a[4:14,4:14].astype('int16')
 return np.array([[np.abs(patch-b[4+dy:14+dy,4+dx:14+dx].astype('int16')).sum() for dx in range(-4,5)] for dy in range(-4,5)])
def run(s):
 a,b=frames(s);scores=sad(a,b);inds=np.argwhere(scores==scores.min())
 return a,b,scores,[{'dx':int(x-4),'dy':int(y-4),'sad':int(scores[y,x])} for y,x in inds]
a,b,scores,best=run(surface)
uniform=np.full((40,40),128,dtype='uint8');u,v,us,ub=run(uniform)
stripe=np.tile(np.array([35,35,220,220]*10,dtype='uint8'),(40,1));sa,sb,ss,sp=run(stripe)
assert best==[{'dx':-3,'dy':-2,'sad':0}]
assert len(ub)==81 and len(sp)>1
data={'sensor_motion_in_surface_pixels':{'dx':mx,'dy':my},'frame_shape':[N,N],'template_bounds_xywh':[4,4,10,10],'search_dx_dy_range':[-4,4],'normal_best':best,'uniform_minima':len(ub),'stripe_minima':len(sp),'stripe_best':sp,'normal_scores':scores.tolist(),'uniform_scores':us.tolist(),'stripe_scores':ss.tolist(),'note':'Generated desk-like textures, exact integer translations; no physical mouse data.'}
(P/'measurements.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
np.savez_compressed(P/'measurements.npz',surface=surface,a=a,b=b,scores=scores,uniform_a=u,uniform_b=v,uniform_scores=us,stripe_a=sa,stripe_b=sb,stripe_scores=ss)
print(data['normal_best'],data['uniform_minima'],data['stripe_minima'])
