"""Verify scientific seals and the complete public application projection."""
from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parents[1]
seals=json.loads((root/'science-seals.json').read_text())
for name,digest in seals.items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
original=json.loads((root/'results/diagnostic.json').read_text())
projected=json.loads((root/'site/data/cases.json').read_text())
assert original['summary']==projected['summary']
assert len(original['cases'])==len(projected['cases'])==256
for a,b in zip(original['cases'],projected['cases']):
 for key,value in a.items():assert b[key]==(str(value) if key=='scale_price_raw' else value),(a['id'],key)
 assert len(b['bounds'])==b['assets']*(b['assets']-1)
 assert all(isinstance(p,int) and p<2**53 for p in b['prices_raw'])
 for bound in b['bounds']:
  for k in ['lower','upper']:assert 0<=bound[k]<2**53
 for f in b['native']['flow']:assert 0<=f*1024<2**53 and f*1024==int(f*1024)
for name,digest in json.loads((root/'site/data/hashes.json').read_text()).items():assert hashlib.sha256((root/'site/data'/name).read_bytes()).hexdigest()==digest
for name in ['independent-check','source-bounds-check','exact-fixture-check','fresh-native-replay-check']:assert json.loads((root/f'results/{name}.json').read_text())['passed']
print(f'{len(seals)} science seals unchanged; all256 application cases preserve all scientific fields; exact native fixed-point data safely representable; four independent check reports pass.')
