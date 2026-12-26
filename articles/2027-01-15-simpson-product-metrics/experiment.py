from fractions import Fraction as F
from pathlib import Path
import json
R=Path(__file__).resolve().parent
# Hypothetical one-person-one-observation product rollout.
counts={'A':{'新用户':[9,100],'老用户':[500,1000]},'B':{'新用户':[100,1000],'老用户':[54,100]}}
groups=['新用户','老用户']
rates={v:{g:F(*row) for g,row in c.items()} for v,c in counts.items()}
totals={v:[sum(k[0] for k in c.values()),sum(k[1] for k in c.values())] for v,c in counts.items()}
overall={v:F(*row) for v,row in totals.items()}
weights={v:{g:F(counts[v][g][1],totals[v][1]) for g in groups} for v in counts}
assert all(rates['B'][g]>rates['A'][g] for g in groups) and overall['A']>overall['B']
assert all(sum(weights[v][g]*rates[v][g] for g in groups)==overall[v] for v in counts)
def standardize(old_weight):
 return {v:(1-old_weight)*rates[v]['新用户']+old_weight*rates[v]['老用户'] for v in counts}
target=F(1,2); standardized=standardize(target)
assert standardized=={'A':F(59,200),'B':F(8,25)}
scan=[]
for p in range(101):
 v=standardize(F(p,100))
 assert v['B']>v['A']
 scan.append(dict(old_share=p,**{k:float(r) for k,r in v.items()}))
data=dict(counts=counts,totals=totals,rates={v:{g:float(r) for g,r in d.items()} for v,d in rates.items()},overall={v:float(x) for v,x in overall.items()},weights={v:{g:float(r) for g,r in d.items()} for v,d in weights.items()},standardized={v:float(x) for v,x in standardized.items()},scan=scan,standard_target_old=float(target))
(R/'measurements.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print(totals,overall,standardized)
