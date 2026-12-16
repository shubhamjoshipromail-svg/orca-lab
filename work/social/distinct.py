"""Direct pair-delay change diagnostic. No positions from the localization solver used in the bound."""
import numpy as np,pandas as pd,io,zipfile,itertools
z=zipfile.ZipFile('FjordSignals.zip')
d=pd.read_csv('events.csv').query('shift==0')
I,J=np.array(list(itertools.combinations(range(4),2))).T
rows=[]
for i,g in d.groupby('id'):
 P=np.stack([np.load(io.BytesIO(z.read(str(i)+k+'.npy'))) for k in 'ABCD'],1)
 # Use all detections, so screening out intermediate sounds cannot create a pair.
 g=g.sort_values('t')
 for a,b in zip(g.itertuples(),g.iloc[1:].itertuples()):
  gap=b.t-a.t
  if not 1<=gap<=5:continue
  diff=np.abs(np.array([getattr(a,k)-getattr(b,k) for k in ['ab','ac','ad','bc','bd','cd']]))
  motion=np.linalg.norm(P[b.t]-P[a.t],axis=1)
  # Allow 12 ms total change error and an extra 6 metres per pair of moving receivers
  lb=((diff-12)*1.45-motion[I]-motion[J]-6)/2
  bound=max(min(lb[0],lb[5]),min(lb[1],lb[4]),min(lb[2],lb[3]))
  # At 10m/s include a full second for event timing plus 3s for propagation difference.
  rows.append([i,a.name,b.name,gap,bound,10*(gap+4),bound>10*(gap+4),max(a.hb,b.hb),min(a.shape_score,b.shape_score),min(a.temporal,b.temporal)])
q=pd.DataFrame(rows,columns='id first second gap lower_m allowed_m distinct hb shape_min temporal_min'.split())
q['screen']=np.select([q.hb>=.1,q.shape_min>=.8],['flagged','review'],'uncertain')
q.to_csv('distinct.csv',index=False)
print(q.groupby(['id','screen']).distinct.agg(['size','sum']))
print(q[q.distinct].sort_values('hb').head(5))
