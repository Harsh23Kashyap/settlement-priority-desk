"""Reconstruct every LP from native CSV, then check primal/dual certificates.
Does not import the analyzer or invoke its optimization routine.
"""
from pathlib import Path
import csv,json
from fractions import Fraction
import numpy as np
root=Path(__file__).resolve().parents[1]
report=json.loads((root/'results/diagnostic.json').read_text())
cases={r['id']:r for r in report['cases']}
certs=json.loads((root/'results/lp-certificates.json').read_text())
assert len(certs)==1024
worst={'primal':0.,'stationarity':0.,'duality_gap':0.};checked=0;rounding_rows=[]
for key,r in cases.items():
 with (root/f'results/native/{key}-bounds.csv').open() as f: books=list(csv.DictReader(f))
 with (root/f'results/native/{key}-prices.csv').open() as f: quotes={int(b['asset']):int(b['price_raw']) for b in csv.DictReader(f)}
 n=r['assets'];m=n*(n-1);assert len(books)==m
 scale=sum(quotes[int(b['sell'])]*int(b['upper']) for b in books)
 caps=np.array([float(Fraction(quotes[int(b['sell'])]*int(b['upper']),scale)) for b in books]);req=np.array([float(Fraction(quotes[int(b['sell'])]*int(b['lower']),scale)) for b in books])
 B=np.zeros((n+m,2*m))
 for j,b in enumerate(books):
  s,t=int(b['sell']),int(b['buy']);assert s!=t
  B[s,j]=-1.;B[t,j]=float(Fraction(quotes[s]-(quotes[s]//32768),quotes[s]));B[n+j,j]=-1.;B[n+j,m+j]=1.
 stage={c['stage']:c for c in certs if c['case']==key};assert len(stage)==4
 for name,c in stage.items():
  A=np.array(c['A']);b=np.array(c['b']);x=np.array(c['x']);obj=np.array(c['objective']);lo=np.array(c['lower']);hi=np.array(c['upper']);y=np.array(c['inequality_duals']);l=np.array(c['lower_duals']);u=np.array(c['upper_duals'])
  assert np.array_equal(A[:n+m],B)
  assert np.array_equal(hi,np.r_[caps,req]);assert not np.any(lo)
  expected_obj=np.r_[np.zeros(m),-np.ones(m)] if name in ('coverage','volume_then_coverage') else np.r_[-np.ones(m),np.zeros(m)]
  assert np.array_equal(obj,expected_obj)
  assert np.all(y<=1e-8) and np.all(l>=-1e-8) and np.all(u<=1e-8)
  primal=max(0.,float(np.max(A@x-b)),float(np.max(lo-x)),float(np.max(x-hi)))
  stationary=float(np.max(abs(obj-A.T@y-l-u)))
  dual_gap=abs(float(obj@x-(b@y+lo@l+hi@u)))
  assert primal<1e-7 and stationary<1e-7 and dual_gap<1e-7,(key,name,primal,stationary,dual_gap)
  if name.startswith('volume_then') or name.startswith('coverage_then'):
   first=stage['volume' if name.startswith('volume_then') else 'coverage'];o=np.array(first['objective']);first_opt=-first['fun']
   assert np.array_equal(A[-1],o)
   assert abs(b[-1]+first_opt*(1-1e-9)-1e-10)<1e-14
  assert abs(obj@x-c['fun'])<1e-10
  for k,v in [('primal',primal),('stationarity',stationary),('duality_gap',dual_gap)]:worst[k]=max(worst[k],v)
  checked+=1
 # Exact rational reconstruction of the native rounded 1/1024 flows.
 if r['native']['status']=='ok':
  supply=[0]*n;ceil_per_book=[0]*n;demand=[0]*n;tax=r['native']['returned_tax']
  for b in books:
   s,t=int(b['sell']),int(b['buy']);f=Fraction(float(b['native_flow']))*1024;assert f.denominator==1
   raw=int(f);supply[s]+=raw;ceil_per_book[s]+=(raw+1023)//1024
   demand[t]+=(raw*quotes[s])//quotes[t]
   assert raw>=0 and raw<=int(b['upper'])*1024+1
  required=[(d-((d+(1<<tax)-1)//(1<<tax)))//1024 for d in demand]
  aggregate_margin=[(s+1023)//1024-q for s,q in zip(supply,required)]
  clearing_margin=[s-q for s,q in zip(ceil_per_book,required)]
  assert min(aggregate_margin)>=0 and min(clearing_margin)>=0,(key,aggregate_margin)
  rounding_rows.append({'case':key,'tax':tax,'minimum_aggregate_margin_units':min(aggregate_margin),'minimum_per_book_ceil_margin_units':min(clearing_margin)})
result={'passed':True,'cases':len(cases),'lp_certificates':checked,'worst_normalized_residuals':worst,'native_exact_rounding_cases':len(rounding_rows),'native_rounding':rounding_rows,'limits':'Floating primal/dual certificates at explicit tolerance; exact integer native rounding check. Continuous alternative policies are not executed settlements.'}
(root/'results/independent-check.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='native_rounding'},indent=2))
