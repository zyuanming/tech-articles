from pathlib import Path
import json, numpy as np
from scipy import ndimage
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).parent
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
# Original grayscale test card: patterns and real type rasterized at 320x220.
im=Image.new('L',(320,220),28);d=ImageDraw.Draw(im)
d.rounded_rectangle((16,15,304,205),radius=18,fill=235)
d.rectangle((28,27,292,47),fill=35)
d.text((39,25),'BLUR / 模糊',font=ImageFont.truetype(font,20),fill=248)
for j in range(9): d.rectangle((39+j*12,66,44+j*12,117),fill=35)
for j in range(6): d.rectangle((158,66+j*10,272,69+j*10),fill=35)
d.ellipse((34,132,100,198),fill=75)
d.polygon([(120,193),(155,130),(190,193)],fill=45)
d.text((204,129),'Aa',font=ImageFont.truetype(font,57),fill=25)
a=np.asarray(im,dtype=np.float64)
sigma=4.; radius=12
x=np.arange(-radius,radius+1)
k=np.exp(-x*x/(2*sigma*sigma));k/=k.sum()
kernel=np.outer(k,k)
direct=ndimage.convolve(a,kernel,mode='nearest')
horizontal=ndimage.convolve1d(a,k,axis=1,mode='nearest')
separable=ndimage.convolve1d(horizontal,k,axis=0,mode='nearest')
q=lambda a:np.rint(np.clip(a,0,255)).astype(np.uint8)
early=ndimage.convolve1d(q(horizontal).astype(np.float64),k,axis=0,mode='nearest')
# Nonseparable example: elongated Gaussian rotated by 45 degrees.
grid=np.arange(-3,4)
X,Y=np.meshgrid(grid,grid);U=(X+Y)/np.sqrt(2);V=(X-Y)/np.sqrt(2)
rot=np.exp(-.5*(U*U/4+V*V/.64));rot/=rot.sum()
np.savez_compressed(P/'measurements.npz',original=a,direct=direct,horizontal=horizontal,separable=separable,early=early,kernel=kernel,k=k,rotated=rot)
stats={'sigma':sigma,'radius':radius,'shape':list(a.shape),'input':'original grayscale raster test card','boundary':'nearest','numpy':np.__version__,'scipy':__import__('scipy').__version__,'direct_vs_sep_max_float_abs':float(np.max(np.abs(direct-separable))),'rounded_direct_vs_sep_different_pixels':int(np.count_nonzero(q(direct)!=q(separable))),'early_round_different_pixels':int(np.count_nonzero(q(early)!=q(separable))),'early_round_max_byte_abs':int(np.max(np.abs(q(early).astype('int16')-q(separable).astype('int16')))),'direct_weights_per_pixel':625,'separable_weights_per_pixel':50,'rotated_minor':float(np.linalg.det(rot[3:5,3:5]))}
assert stats['rounded_direct_vs_sep_different_pixels']==0 and stats['early_round_different_pixels']>0
(P/'measurements.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(stats,ensure_ascii=False))
