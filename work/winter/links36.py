import numpy as np,pandas as pd
from itertools import combinations
rng=np.random.default_rng(36)
def links(t,a):
 if len(t)<3:return []
 return [(int(t[i]),int(t[j]),int(t[k])) for i,j,k in combinations(range(len(t)),3) if t[k]-t[i]<=5 and max(abs((a[u]-a[v]+180)%360-180) for u,v in [(i,j),(j,k),(i,k)])<=4]
d=pd.read_csv('local36.csv')
print(d.groupby('shift')['count'].value_counts())
rows=[]
for (f,g,s),z in d[d['count']==1].groupby(['file','group','shift']):
 t=z.t.to_numpy();a=z.angle.to_numpy()
 matches=links(t,a)
 null=[len(links(np.sort(rng.choice(60,len(t),replace=False)),rng.permutation(a))) for j in range(199)] if len(t)>=3 else [0]
 rows.append([f,g,s,len(t),len(matches),np.mean(null),str(matches)])
out=pd.DataFrame(rows,columns='file group shift seconds triples shuffle_mean matches'.split())
print(out.groupby('shift')[['seconds','triples','shuffle_mean']].sum())
print(out[out.triples>0].iloc[:,:6])
out.to_csv('links36.csv',index=False)
w=pd.read_csv('wide36.csv');print(w.fit.value_counts(),w.dropna())
