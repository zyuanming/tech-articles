from pathlib import Path
import tempfile,shutil,subprocess,time,json,statistics,graphlib,sys
P=Path(__file__).parent
dur={'A':3,'B':2,'C':4,'D':2,'E':2,'F':1}
deps={'A':[],'B':[],'C':['A'],'D':['A'],'E':['B'],'F':['C','D','E']}
def sched(dur,deps,p):
 t=0;used={};finished=set();running=[];rows=[]
 while len(finished)<len(dur):
  for id in sorted(dur):
   if len(running)>=p:break
   if id not in used and set(deps[id])<=finished:
    w=min(set(range(p))-{w for end,w,id in running});used[id]=1;end=t+dur[id];running.append((end,w,id));rows.append(dict(id=id,worker=w,start=t,end=end))
  if not running:raise ValueError('cycle or unresolvable')
  t=min(x[0] for x in running);finished.update(x[2] for x in running if x[0]==t);running=[x for x in running if x[0]>t]
 return dict(makespan=t,events=rows)
model={str(p):sched(dur,deps,p) for p in (1,2,4,8)}
splitdur={k:v for k,v in dur.items() if k!='C'}|{'C1':2,'C2':2}
splitdeps={k:v for k,v in deps.items() if k!='C'}|{'C1':['A'],'C2':['A'],'F':['C1','C2','D','E']}
split=sched(splitdur,splitdeps,4)
# Kahn batches via standard library, and independent cycle example
top=graphlib.TopologicalSorter(deps);top.prepare();layers=[]
while top.is_active():
 ready=top.get_ready();layers.append(list(ready));top.done(*ready)
cyclic=dict(deps);cyclic['A']=['C']
try:list(graphlib.TopologicalSorter(cyclic).static_order());raise AssertionError('cycle undetected')
except graphlib.CycleError as e:cycle=list(e.args[1])
actual={}
for p in (1,2,4):
 trials=[]
 for j in range(3):
  with tempfile.TemporaryDirectory() as td:
   td=Path(td)
   for n in ('worker.py','Makefile'):shutil.copy(P/n,td/n)
   start=time.monotonic_ns()
   subprocess.run(['make','--no-print-directory',f'-j{p}'],cwd=td,check=True,capture_output=True)
   end=time.monotonic_ns()
   es=[json.loads(x) for x in (td/'events.jsonl').read_text().splitlines()]
   rows=[]
   for k in dur:
    a,b=[next(x['time_ns'] for x in es if x['id']==k and x['event']==kind) for kind in ('start','end')]
    rows.append(dict(id=k,start_ms=(a-start)/1e6,end_ms=(b-start)/1e6))
   assert len(es)==12 and all((td/f'{x}.done').exists() for x in dur)
   by={x['id']:x for x in rows}
   assert all(by[x]['start_ms']>=by[y]['end_ms'] for x in deps for y in deps[x])
   intervals=sorted([(r['start_ms'],1) for r in rows]+[(r['end_ms'],-1) for r in rows])
   n=peak=0
   for _,diff in intervals:n+=diff;peak=max(peak,n)
   assert peak<=p
   trials.append(dict(wall_ms=(end-start)/1e6,rows=rows,peak=peak))
 actual[str(p)]=dict(trials=trials,median_ms=statistics.median(x['wall_ms'] for x in trials))
(P/'experiment.json').write_text(json.dumps(dict(durations=dur,deps=deps,model=model,split=split,split_durations=splitdur,split_deps=splitdeps,topological_batches=layers,cycle=cycle,make_version=subprocess.check_output(['make','--version'],text=True).splitlines()[0],unit_ms=150,actual=actual,python=sys.version.split()[0]),ensure_ascii=False,indent=2)+'\n')
print('model',[(p,x['makespan']) for p,x in model.items()],'split',split['makespan'],'actual medians',[(p,x['median_ms']) for p,x in actual.items()])
