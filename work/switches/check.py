import numpy as np,pandas as pd
p=pd.read_csv('predictions.csv')
p=p[p.have==1].copy()
p['changed']=p.run==0
for cols in [['site'],['date'],['date','current'],['file','current']]:
 groups=[]
 for _,g in p.groupby(cols):
  if g.changed.nunique()<2 or g.y.nunique()<2:continue
  groups.append((len(g),g.changed.sum(),g.y.sum(),(g.changed*g.y).sum()))
 n,c,y,t=np.array(groups).T
 sim=np.random.default_rng(729).hypergeometric(c,n-c,y,(20000,len(n))).sum(1)
 print(cols,len(n),sum(n),sum(t),sim.mean(),(1+(sim>=sum(t)).sum())/20001)
print(p.groupby('current').y.agg(['size','sum']).sort_values('size').tail())
