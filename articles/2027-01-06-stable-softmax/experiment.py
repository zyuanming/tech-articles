from pathlib import Path
import json, numpy as np
from scipy.special import softmax, log_softmax
P=Path(__file__).parent
def safe_data(v):
 if isinstance(v,np.ndarray):return [safe_data(x) for x in v.tolist()]
 if isinstance(v,list):return [safe_data(x)for x in v]
 f=float(v)
 if np.isnan(f):return 'NaN'
 if np.isposinf(f):return '+Inf'
 if np.isneginf(f):return '-Inf'
 return f
def trial(a):
 with np.errstate(over='ignore',invalid='ignore',divide='ignore',under='ignore'):
  e=np.exp(a);d=e.sum();naive=e/d;z=a-a.max();ez=np.exp(z);den=ez.sum();stable=ez/den
 return dict(input=safe_data(a),exp=safe_data(e),naive_sum=safe_data(d),naive=safe_data(naive),shift=safe_data(z),shift_exp=safe_data(ez),shift_sum=safe_data(den),stable=safe_data(stable))
main32=trial(np.array([1000,1001,1002],dtype=np.float32));main64=trial(np.array([1000,1001,1002],dtype=np.float64))
small=trial(np.array([0,1,2],dtype=np.float32))
den_over=trial(np.array([88,88,88],dtype=np.float32))
tests={}
for name,dt,values in [('float32',np.float32,[0,1,2,80,88,89,1000]),('float64',np.float64,[0,1,2,700,709,710,1000])]:
 with np.errstate(over='ignore'):tests[name]=[dict(x=x,exp=safe_data(np.exp(dt(x)))) for x in values]
lost=trial(np.array([1e8,1e8+1,1e8+2],dtype=np.float32))
extreme=trial(np.array([-3e38,3e38],dtype=np.float32))
assert extreme['shift']==['-Inf',0.]
ul=np.array([0,-1000],dtype=np.float64)
with np.errstate(divide='ignore',under='ignore'): log_naive=np.log(softmax(ul))
log_direct=log_softmax(ul)
batch=np.array([[0,1,2],[2,1,0]],dtype=np.float64)
row=softmax(batch,axis=1);all_=softmax(batch,axis=None)
assert main32['naive']==['NaN']*3 and main64['naive']==['NaN']*3
assert main32['stable']==small['stable'] and np.allclose(main32['stable'],softmax(np.array([1000,1001,1002],dtype=np.float32)))
assert den_over['naive']==[0.0]*3 and den_over['naive_sum']=='+Inf'
assert lost['input']==[100000000.0]*3 and safe_data(log_naive)==[0.,'-Inf'] and safe_data(log_direct)==[0.,-1000.]
assert np.allclose(row.sum(axis=1),[1,1]) and np.allclose(all_.sum(axis=1),[.5,.5])
stats=dict(numpy=np.__version__,scipy=__import__('scipy').__version__,main_float32=main32,main_float64=main64,small_float32=small,denominator_overflow=den_over,exp_samples=tests,lost_float32=lost,extreme_finite_float32=extreme,log_underflow=dict(input=safe_data(ul),probabilities=safe_data(softmax(ul)),log_of_probs=safe_data(log_naive),log_softmax=safe_data(log_direct)),batch=dict(input=safe_data(batch),axis_1=safe_data(row),axis_none=safe_data(all_),row_sums=safe_data(row.sum(axis=1)),global_row_sums=safe_data(all_.sum(axis=1))))
(P/'measurements.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
print(main32,den_over,lost,stats['log_underflow'])
