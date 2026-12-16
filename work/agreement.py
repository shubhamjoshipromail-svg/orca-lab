import json, numpy as np,pandas as pd
from pathlib import Path
out=Path('../outputs/OrcaLab')
j=json.loads((out/'data.js').read_text().split('=',1)[1])
df=pd.DataFrame(j['rows'])
a,p=[np.array([[v[0] for v in row] for row in j['near'][k]['day']]) for k in ['acoustic','perch']]
def shared(x):
 return (a[:,:,None]==x[:,None,:]).any((1,2))
def compare(x):
 return (a[:,:,None]==x[:,None,:]).sum()/len(a)
rng=np.random.default_rng(817)
groups=list(df.groupby(['day',df.seconds.round(1),'review']).indices.values())
def shuffled():
 idx=np.arange(len(p))
 for g in groups:idx[g]=rng.permutation(g)
 return compare(p[idx])
null=np.array([shuffled() for _ in range(200)])
print('top12 shared queries',shared(p).sum(),'avg shared',compare(p),'null mean',null.mean(),'null interval',np.quantile(null,[.025,.975]),'movable',sum(len(g) for g in groups if len(g)>1))
c=[]
for i in range(len(a)):
 for k in set(a[i])&set(p[i]):
  x,y=df.iloc[i],df.iloc[k]
  if x.review or y.review or x.fixed or y.fixed:continue
  u=list(a[i]).index(k)+1;v=list(p[i]).index(k)+1
  c.append([x.id,y.id,u,v,x.day,y.day,x.contrast,y.contrast,u+v])
t=pd.DataFrame(c,columns='query match acoustic_rank perch_rank day1 day2 contrast1 contrast2 rank_sum'.split()).sort_values('rank_sum')
print(t.head(10).to_string(index=False));t.to_csv(out/'pairs.csv',index=False)
