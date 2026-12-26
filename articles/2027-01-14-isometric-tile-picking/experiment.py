"""Independently compare exact tile geometry with a real Godot headless result."""
from pathlib import Path
import json,math
R=Path(__file__).resolve().parent
j=json.loads((R/'godot-results.json').read_text())
w,h=j['size'];ox,oy=j['origin']
def project(i,k):return [ox+(i-k)*w/2,oy+(i+k)*h/2]
def inverse(x,y):
 a=(x-ox)/(w/2);b=(y-oy)/(h/2);u=(a+b)/2;v=(b-a)/2
 return [u,v]
def pick(x,y):return [math.floor(v+.5) for v in inverse(x,y)]
for z in j['centers']:
 assert project(*z['cell'])==z['local']
 assert z['roundtrip']==z['cell']
for z in j['points']+j['examples']:
 assert pick(*z['local'])==z['cell'],z
for z in j['examples']:
 z['continuous']=inverse(*z['local'])
 z['simple_box_contains_2_1']=64<=z['local'][0]<=192 and 96<=z['local'][1]<=160
tr=j['transform'];assert tr['correct']==pick(*tr['local']) and tr['wrong']==pick(*tr['global'])
assert len(j['centers'])==121 and len(j['points'])==484
res=dict(engine=j['engine'],size=j['size'],origin=j['origin'],layout=j['layout'],checked_centers=len(j['centers']),checked_points=len(j['points']),examples=j['examples'],transform=tr)
(R/'measurements.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print(res)
