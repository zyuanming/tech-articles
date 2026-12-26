from pathlib import Path
import json,time,platform,sys
R=Path(__file__).resolve().parent
# All clock changes here are injected into a pure test function; no OS time changes.
def remain(start,now,duration):
 return max(0,duration-(now-start))
def replay(name,offsets,total=10):
 rows=[]
 for real,offset in offsets:
  wall=100+real+offset;mono=real
  rows.append(dict(real=real,wall=wall,mono=mono,offset=offset,wall_remaining=remain(100,wall,total),mono_remaining=remain(0,mono,total)))
 return dict(name=name,duration=total,rows=rows)
points=[(0,0),(2,0),(4,0),(4,-6),(6,-6),(8,-6),(10,-6),(12,-6),(16,-6)]
back=replay('back',points)
forward=replay('forward',[(0,0),(2,0),(4,0),(4,6),(6,6),(8,6),(10,6)])
assert back['rows'][3]['wall_remaining']==12 and back['rows'][3]['mono_remaining']==6
assert next(r['real'] for r in back['rows'] if r['wall_remaining']==0)==16
assert next(r['real'] for r in forward['rows'] if r['wall_remaining']==0)==4
assert next(r['real'] for r in forward['rows'] if r['mono_remaining']==0)==10
ticks=[0,1,2,6,7,10]
delayed=[dict(real=s,callback_decrement=max(0,10-i),deadline=remain(0,s,10)) for i,s in enumerate(ticks)]
assert delayed[-1]['callback_decrement']==5 and delayed[-1]['deadline']==0
# A conceptual machine suspend interval from t=2 to t=7; this is not hardware sleep test.
suspend=[dict(real=t,continuous=t,awake=t-max(0,min(t,7)-2),continuous_remaining=remain(0,t,10),awake_remaining=remain(0,t-max(0,min(t,7)-2),10)) for t in [0,2,7,10,15]]
assert suspend[3]['awake_remaining']==5
data=dict(back=back,forward=forward,delayed=delayed,suspend=suspend)
(R/'simulations.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
if '--simulate-only' not in sys.argv:
 wall0=time.time_ns();mono0=time.monotonic_ns();boot0=time.clock_gettime_ns(time.CLOCK_BOOTTIME) if hasattr(time,'CLOCK_BOOTTIME') else None
 samples=[]
 for i in range(5):
  if i:time.sleep(0.1)
  wall,mono=time.time_ns(),time.monotonic_ns()
  boot=time.clock_gettime_ns(time.CLOCK_BOOTTIME) if boot0 is not None else None
  samples.append(dict(i=i,wall_elapsed_ns=wall-wall0,mono_elapsed_ns=mono-mono0,boot_elapsed_ns=boot-boot0 if boot is not None else None))
 assert all(b['mono_elapsed_ns']>=a['mono_elapsed_ns'] for a,b in zip(samples,samples[1:]))
 result=dict(python=sys.version.split()[0],system=platform.system(),clock_info={n:vars(time.get_clock_info(n)) for n in ['time','monotonic']},requested_sleep_seconds=0.1,samples=samples)
 (R/'actual-clock.json').write_text(json.dumps(result,indent=2)+'\n')
 print(result)
