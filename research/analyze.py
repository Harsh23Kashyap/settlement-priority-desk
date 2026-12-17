"""Continuous settlement diagnostic; the native rounded settlement stays separate."""
from pathlib import Path
import csv,json,re,hashlib
import numpy as np
from scipy.optimize import linprog
root=Path(__file__).resolve().parents[1]
assert json.loads((root/'results/collection-status.json').read_text())['terminal']
output=root/'results/diagnostic.json'
assert not output.exists(), 'First analysis is immutable'
rows=[];certificates=[]
for path in sorted((root/'results/native').glob('*-bounds.csv')):
 key=path.name.removesuffix('-bounds.csv')
 seed,assets,count,delta=map(int,re.fullmatch(r's(\d+)-a(\d+)-n(\d+)-d(\d+)',key).groups())
 with path.open() as f: books=list(csv.DictReader(f))
 with path.with_name(key+'-prices.csv').open() as f: prices=[int(r['price_raw']) for r in csv.DictReader(f)]
 m=len(books);scale=sum(prices[int(b['sell'])]*int(b['upper']) for b in books)
 assert scale>0
 cap=np.array([prices[int(b['sell'])]*int(b['upper'])/scale for b in books])
 req=np.array([prices[int(b['sell'])]*int(b['lower'])/scale for b in books])
 A=np.zeros((assets+m,2*m));rhs=np.zeros(assets+m)
 for e,b in enumerate(books):
  sell,buy=int(b['sell']),int(b['buy'])
  A[sell,e]=-1
  A[buy,e]=(prices[sell]-(prices[sell]>>15))/prices[sell]
  A[assets+e,e]=-1;A[assets+e,m+e]=1
 bounds=[(0,float(v)) for v in cap]+[(0,float(v)) for v in req]
 volume=np.r_[np.ones(m),np.zeros(m)];coverage=np.r_[np.zeros(m),np.ones(m)]
 def solve(label,objective,extra=None):
  matrix=A if extra is None else np.vstack([A,extra[0]])
  upper=rhs if extra is None else np.r_[rhs,extra[1]]
  result=linprog(-objective,A_ub=matrix,b_ub=upper,bounds=bounds,method='highs',options={'dual_feasibility_tolerance':1e-9,'primal_feasibility_tolerance':1e-9})
  if not result.success: raise RuntimeError((key,label,result.message))
  assert np.max(matrix@result.x-upper)<1e-7,(key,label)
  certificates.append({'case':key,'stage':label,'objective':(-objective).tolist(),'A':matrix.tolist(),'b':upper.tolist(),'lower':[a for a,b in bounds],'upper':[b for a,b in bounds],'x':result.x.tolist(),'fun':result.fun,'inequality_duals':result.ineqlin.marginals.tolist(),'lower_duals':result.lower.marginals.tolist(),'upper_duals':result.upper.marginals.tolist()})
  return result
 v=solve('volume',volume)
 vf=solve('volume_then_coverage',coverage,(-volume,-(float(volume@v.x)*(1-1e-9)-1e-10)))
 c=solve('coverage',coverage)
 cf=solve('coverage_then_volume',volume,(-coverage,-(float(coverage@c.x)*(1-1e-9)-1e-10)))
 q=sum(req)
 policies={}
 for name,res in [('volume',v),('volume_first',vf),('coverage_first',cf)]:
  policies[name]={'flow':[float(res.x[e]*scale/prices[int(b['sell'])]) for e,b in enumerate(books)],'volume':float(volume@res.x),'coverage':float(coverage@res.x),'coverage_fraction':float(coverage@res.x/q) if q else None}
 native_ok=all(b['status']=='ok' for b in books)
 native_flow=[float(b['native_flow']) for b in books] if native_ok else None
 native={'status':'ok' if native_ok else 'native_exception','flow':native_flow,'returned_tax':int(books[0]['native_tax']),'lower_feasible':bool(int(books[0]['lower_feasible']))}
 # Independently optimize the exact original native lower-bound policy.
 nb=[(float(req[e]) if native['lower_feasible'] else 0,float(cap[e])) for e in range(m)]+bounds[m:]
 baseline=linprog(-volume,A_ub=A,b_ub=rhs,bounds=nb,method='highs')
 assert baseline.success,(key,'native reference')
 native['continuous_reference_volume']=float(volume@baseline.x)
 if native_ok:
  native['rounded_volume']=sum(prices[int(b['sell'])]*f/scale for b,f in zip(books,native_flow))
  native['coverage_fraction']=sum(prices[int(b['sell'])]*min(f,int(b['lower']))/scale for b,f in zip(books,native_flow))/q if q else None
  native['volume_difference']=native['rounded_volume']-native['continuous_reference_volume']
 rows.append({'id':key,'seed':seed,'assets':assets,'requested_offers':count,'distortion_per_mille':delta,'required_normalized':float(q),'scale_price_raw':scale,'policies':policies,'native':native,'coverage_gain_pp':100*(policies['coverage_first']['coverage_fraction']-policies['volume_first']['coverage_fraction']) if q else None,'volume_cost_percent':100*(1-policies['coverage_first']['volume']/policies['volume_first']['volume']) if policies['volume_first']['volume'] else None})
 assert len(rows)<=256
 print(key,flush=True)
assert len(rows)==256
valid=[r for r in rows if r['coverage_gain_pp'] is not None]
gain=np.array([r['coverage_gain_pp'] for r in valid]);cost=np.array([r['volume_cost_percent'] for r in valid])
groups={}
for r in valid:groups.setdefault((r['seed'],r['assets'],r['requested_offers']),[]).append(r['coverage_gain_pp'])
keys=sorted(groups);rng=np.random.Generator(np.random.PCG64(318742));bootstrap=[]
for _ in range(10000):
 sample=rng.integers(0,len(keys),len(keys));bootstrap.append(np.mean([v for j in sample for v in groups[keys[j]]]))
summary={'cases':len(rows),'valid_coverage_cases':len(valid),'zero_requirement_cases':len(rows)-len(valid),'native_exceptions':sum(r['native']['status']!='ok' for r in rows),'coverage_gain_pp_mean':float(gain.mean()),'coverage_gain_pp_cluster_ci95':np.percentile(bootstrap,[2.5,97.5]).tolist(),'gain_tie_loss':[int(sum(gain>1e-6)),int(sum(abs(gain)<=1e-6)),int(sum(gain< -1e-6))],'volume_cost_percent_mean':float(cost.mean()),'volume_cost_percent_max':float(cost.max())}
for field in ['distortion_per_mille','assets','requested_offers']:
 summary[field]={str(value):{'n':len(sub),'gain_pp_mean':float(np.mean([r['coverage_gain_pp'] for r in sub])),'volume_cost_percent_mean':float(np.mean([r['volume_cost_percent'] for r in sub]))} for value in sorted(set(r[field] for r in valid)) if (sub:=[r for r in valid if r[field]==value])}
output.write_text(json.dumps({'summary':summary,'cases':rows},indent=2)+'\n')
(root/'results/lp-certificates.json').write_text(json.dumps(certificates,separators=(',',':'))+'\n')
print(json.dumps(summary,indent=2))
