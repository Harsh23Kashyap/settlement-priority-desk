"""Collect the prospectively fixed source-native cohort once; fail closed."""
from pathlib import Path
import subprocess, json, hashlib, time
root=Path(__file__).resolve().parents[1]
out=root/'results/native'
out.mkdir(parents=True,exist_ok=True)
assert not list(out.glob('*.csv')), 'Do not overwrite first outcomes'
records=[]
for seed in range(1001,1017):
 for assets in (8,10):
  for count in (128,1024):
   key=f's{seed}-a{assets}-n{count}'
   start=time.time()
   with (out/f'{key}.log').open('wb') as log:
    result=subprocess.run([str(root/'qa/export_native'),str(seed),str(assets),str(count)],cwd=root/'sources/upstream',stdout=log,stderr=subprocess.STDOUT)
   records.append({'key':key,'exit_code':result.returncode,'seconds':time.time()-start})
   (root/'results/collection-status.json').write_text(json.dumps({'terminal':False,'books':records},indent=2)+'\n')
   print(key,result.returncode,flush=True)
   if result.returncode: raise SystemExit(result.returncode)
files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('*.csv'))}
assert len(files)==64*9,len(files)
(root/'results/collection-status.json').write_text(json.dumps({'terminal':True,'books':records,'csv_hashes':files},indent=2)+'\n')
