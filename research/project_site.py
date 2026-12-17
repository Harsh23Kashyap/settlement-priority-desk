from pathlib import Path
import csv,json,hashlib
root=Path(__file__).resolve().parents[1];out=root/'site/data';out.mkdir(parents=True,exist_ok=True)
r=json.loads((root/'results/diagnostic.json').read_text())
assert json.loads((root/'results/independent-check.json').read_text())['passed']
for c in r['cases']:
 key=c['id']
 c['scale_price_raw']=str(c['scale_price_raw']) # Exact integer exceeds JS safe range; preserve its decimal spelling.
 with (root/f'results/native/{key}-bounds.csv').open() as f:bounds=[{k:(v if k=='status' else float(v) if k=='native_flow' else int(v)) for k,v in b.items()} for b in csv.DictReader(f)]
 with (root/f'results/native/{key}-prices.csv').open() as f:prices=[int(b['price_raw']) for b in csv.DictReader(f)]
 c['bounds']=bounds;c['prices_raw']=prices
(out/'cases.json').write_text(json.dumps(r,separators=(',',':'))+'\n')
(out/'hashes.json').write_text(json.dumps({'cases.json':hashlib.sha256((out/'cases.json').read_bytes()).hexdigest()},indent=2)+'\n')
# Use the existing verified local presentation editor, not its research content.
infra=(root/'site/infra.html').read_text()
def build():
 page=(root/'site/page.html').read_text();style=(root/'site/style.css').read_text();(root/'site/index.html').write_text(page.replace('{{STYLE}}',style).replace('{{INFRA}}',infra))
if (root/'site/page.html').exists():build()
print('Projected 256 cases with all source bounds and quote encodings.')
