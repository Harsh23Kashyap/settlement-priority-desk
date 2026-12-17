from pathlib import Path
import gzip,hashlib,json
root=Path(__file__).resolve().parents[1];target=root/'results/lp-certificates.json'
if not target.exists():
 data=gzip.decompress(target.with_suffix('.json.gz').read_bytes())
 expected=json.loads((root/'science-seals.json').read_text())['results/lp-certificates.json']
 assert hashlib.sha256(data).hexdigest()==expected
 target.write_bytes(data)
print('Certificate body present; run research/verify.py to check all seals.')
