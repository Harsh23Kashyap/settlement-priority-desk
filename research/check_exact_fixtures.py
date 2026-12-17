"""Exhaustive exact zero-fee fixtures, separate from the positive-fee cohort."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import json
# Shared 0->1 bottleneck supports a short required cycle or a longer volume cycle.
edges=[(0,1,2,2),(1,0,2,2),(1,2,2,0),(2,3,2,0),(3,0,2,0)]
feasible=[]
for flow in product(range(3),repeat=5):
 balance=[Fraction(0)]*4
 for (s,t,u,l),x in zip(edges,flow):balance[s]+=x;balance[t]-=x
 if min(balance)<0:continue
 feasible.append((sum(flow),sum(min(x,e[3]) for x,e in zip(flow,edges)),flow))
vf=max(feasible,key=lambda z:(z[0],z[1]));cf=max(feasible,key=lambda z:(z[1],z[0]))
assert vf[:2]==(8,2) and cf[:2]==(4,4)
# Full lower bounds are feasible here and select the short cycle. This fixture
# deliberately differs from the source cohort, where all lower bounds fail.
assert any(all(x>=e[3] for x,e in zip(z[2],edges)) for z in feasible)
result={'passed':True,'enumerated_assignments':243,'feasible_assignments':len(feasible),'volume_first':vf,'coverage_first':cf,'note':'Exact integer zero-fee test fixture only; not part of positive-fee source cohort or endpoint.'}
Path(__file__).resolve().parents[1].joinpath('results/exact-fixture-check.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
