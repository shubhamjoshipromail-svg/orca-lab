import numpy as np,pandas as pd
from link import length
d=pd.read_csv('tracks.csv')
rng=np.random.default_rng(440)
rows=[]
for (scope,i,s),q in d.groupby(['scope','id','shift']):
 if s:continue
 # Keep retained visits. Rotate source times in recording-relative 60 s blocks.
 seq=[]
 for a in q.sort_values('t').itertuples():
  if seq and a.track==seq[-1][-1].track and a.t==seq[-1][-1].t+1:seq[-1].append(a)
  else:seq.append([a])
 # Matched source timing control within a minute. Only anchors and targets with established tracks.
 # Shift all visits of a target track together, keep burst structure modulo minute.
 visits=[r[0] for r in seq if r[0].visits>=3 and r[0].uncertainty<80]
 null=np.zeros(500,dtype=int);actual=0;routes=[]
 offsets={(r.track,r.t//60):rng.integers(0,60,size=500) for r in visits}
 for a in visits:
  for b in visits:
   if a.t//60!=b.t//60 or a.track==b.track or length(a,b)<=75+a.uncertainty+b.uncertainty:continue
   dt=b.t-a.t
   if 1<=dt<=5:actual+=1;routes.append((a.name,b.name))
   # Common offset assigned to each source in that block
   null+=((dt+offsets[b.track,b.t//60]-offsets[a.track,a.t//60])%60>=1)&((dt+offsets[b.track,b.t//60]-offsets[a.track,a.t//60])%60<=5)
 rows.append([scope,i,len(visits),actual,null.mean(),np.percentile(null,95)])
pd.DataFrame(rows,columns='scope id visits close_ordered_pairs null_mean null95'.split()).to_csv('timing.csv',index=False)
