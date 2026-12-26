import json, math
from pathlib import Path
P=Path(__file__).parent
def repeat_mod(base,n,m):
 assert n>=0 and m>0
 v=1%m;cnt=0
 for _ in range(n):
  v=(v*base)%m;cnt+=1
 return v,cnt
def square_mod(base,n,m):
 assert n>=0 and m>0
 result=1%m;power=base%m;squares=0;products=0;steps=[];remaining=n;i=0
 while remaining:
  bit=remaining&1;before=result;here=power
  if bit:
   result=(result*power)%m;products+=1
  remaining//=2
  after=None
  if remaining:
   power=(power*power)%m;squares+=1;after=power
  steps.append(dict(i=i,exponent=2**i,bit=bit,power=here,result_before=before,result_after=result,next_power=after))
  i+=1
 return dict(n=n,remainder=result,squares=squares,products=products,total=squares+products,steps=steps)
m=97;base=7
small=square_mod(base,13,m);big=square_mod(base,1_000_000,m)
normal,cnt=repeat_mod(base,1_000_000,m)
assert normal==big['remainder']==pow(base,1_000_000,m)==61
assert small['remainder']==pow(base,13,m)==38
assert big['squares']==19 and big['products']==7 and big['total']==26
checks=[]
for b,n,k in [(0,0,3),(0,3,7),(7,1,97),(-3,17,14),(7,20,1),(7,13,97)]:
 v=square_mod(b,n,k)['remainder'];assert v==pow(b,n,k);checks.append(dict(base=b,n=n,mod=k,remainder=v))
counts=[]
for n in [1,10,100,1_000,10_000,100_000,1_000_000]:
 v,c=repeat_mod(base,n,m);fast=square_mod(base,n,m);assert v==fast['remainder']==pow(base,n,m)
 counts.append(dict(n=n,naive=c,squaring=fast['total']))
digits=math.floor(1_000_000*math.log10(7))+1
# Separate verification only: check digit count with exact integer bounds,
# not used in either modular algorithm or counted multiplications.
full=7**1_000_000
assert 10**(digits-1)<=full<10**digits and full%97==normal
data=dict(base=base,mod=m,small=small,big=big,naive=dict(remainder=normal,multiplications=cnt),control=checks,counts=counts,decimal_digits=digits,exact_integer_digit_bounds_verified=True)
(P/'measurements.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
print(data['big']['remainder'],data['big']['total'],data['decimal_digits'],data['small']['steps'])
