import csv,random,collections
from pathlib import Path
out=Path('../outputs/OrcaLab')
rows=list(csv.DictReader(open(out/'measurements.csv')))
assert len(rows)==1712
groups=collections.defaultdict(list)
for r in rows:groups[r['day'],r['review']].append(r)
rng=random.Random(94)
sel=[]
for g,a in sorted(groups.items()):
 print(g,len(a))
 for r in rng.sample(a,10):
  sel.append([r['id'],r['Soundfile'],r['FileBeginSec'],r['FileEndSec'],*['']*5])
rng.shuffle(sel)
with open(out/'audit_sample.csv','w') as f:
 w=csv.writer(f);w.writerow('id file start end call_present single_clear_call onset_s offset_s notes'.split());w.writerows(sel)
