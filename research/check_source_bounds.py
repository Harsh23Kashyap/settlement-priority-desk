"""Independent integer scan of raw offers, separate from the source trie."""
from pathlib import Path
import csv,json
root=Path(__file__).resolve().parents[1];checked=0;offer_total=0
for offers_path in sorted((root/'results/native').glob('*-offers.csv')):
 with offers_path.open() as f:offers=list(csv.DictReader(f))
 ids=[(o['owner'],o['offer_id']) for o in offers];assert len(set(ids))==len(ids)
 offer_total+=len(offers)
 stem=offers_path.name.removesuffix('-offers.csv')
 for d in [0,1,10,50]:
  with (root/f'results/native/{stem}-d{d}-prices.csv').open() as f:p={int(r['asset']):int(r['price_raw']) for r in csv.DictReader(f)}
  with (root/f'results/native/{stem}-d{d}-bounds.csv').open() as f:bounds=list(csv.DictReader(f))
  for b in bounds:
   s,t=int(b['sell']),int(b['buy']);upper=(p[s]<<24)//p[t];lower=upper-(upper>>10)
   selected=[o for o in offers if int(o['sell'])==s and int(o['buy'])==t]
   lo=sum(int(o['amount']) for o in selected if int(o['min_price_raw'])<=lower)
   hi=sum(int(o['amount']) for o in selected if int(o['min_price_raw'])<=upper)
   assert (lo,hi)==(int(b['lower']),int(b['upper'])),(stem,d,s,t,lo,hi,b)
   checked+=1
result={'passed':True,'source_books':64,'source_offers':offer_total,'integer_orderbook_bound_pairs':checked,'method':'Independent scan of every exported offer at integer quote thresholds, without source trie or analyzer imports; unique owner/offer IDs checked.'}
(root/'results/source-bounds-check.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
