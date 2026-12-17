from pathlib import Path
import shutil,json,hashlib
r=Path(__file__).resolve().parents[1];out=r/'_site'
if out.exists():shutil.rmtree(out)
out.mkdir()
files=['index.html','app.mjs','style.css','data/cases.json','data/hashes.json']+[str(p.relative_to(r/'site')) for p in sorted((r/'site/fonts').rglob('*')) if p.is_file()]
for name in files:
 p=r/'site'/name;q=out/name;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
(out/'.nojekyll').write_text('')
manifest={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*')) if p.is_file()}
(out/'publication-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Allowlisted',len(manifest),'runtime files plus publication manifest')
