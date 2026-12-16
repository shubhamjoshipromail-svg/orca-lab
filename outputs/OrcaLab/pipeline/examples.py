import csv,json,numpy as np
from pathlib import Path
o=Path('experiments')
p=np.load(o/'patches.npz')
change={i:float(1-4*np.dot(x[0],x[-1])) for i,x in zip(p['ids'],p['patch'])}
a=[(int(r['query']),int(r['match']),float(r['cosine'])) for r in csv.DictReader(open(o/'motifs.csv')) if r['mutual']=='True' and int(r['query'])>int(r['match'])]
a.sort(key=lambda r:-(min(change[r[0]],change[r[1]])*r[2]**3))
print(a[:8])
(o/'examples.js').write_text('const examples='+json.dumps([i for i,j,k in a]))
