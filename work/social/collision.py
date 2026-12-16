# Oracle detection stress test for association alone, no audio.
import numpy as np,pandas as pd
from link import link
rng=np.random.default_rng(211)
rows=[]
for case in ['parallel','crossing']:
 for sigma in [5,20,50]:
  for rep in range(100):
   data=[]
   for t in range(32):
    if rng.random()<.25:continue
    whale=rng.integers(2)
    q=np.array([2*t,100*whale]) if case=='parallel' else np.array([(t-16)*4*(2*whale-1),0])
    data.append([str(t),t,*rng.normal(q,sigma),sigma,whale])
   d=pd.DataFrame(data,columns='name t x y uncertainty whale'.split())
   q=d.merge(link(d),on='name');n=wrong=0
   for g in q[q.track>0].groupby('track'):
    v=g[1]
    if v.visits.max()<3:continue
    n+=1;wrong+=v.whale.nunique()>1
   rows.append([case,sigma,rep,n,wrong,q.conflict.sum()])
d=pd.DataFrame(rows,columns='case sigma rep established mixed conflicts'.split())
d.to_csv('collision.csv',index=False)
print(d.groupby(['case','sigma'])[['established','mixed','conflicts']].sum())
