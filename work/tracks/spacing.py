import json,pandas as pd,numpy as np
from pathlib import Path
O=Path('../../outputs/OrcaLab/cadence')
def analyze(hi=False,limit=10,onset=False):
 rows=[]
 for site,day,f,a in json.load(open('../switches/calls.json')):
  last=-1
  for i,(s,e,k,h) in enumerate(a[:-1]):
   bad=s<last;last=max(last,e)
   b,u,m,g=a[i+1]
   if bad or not k or not m or hi and not(h and g) or not 0<=b-e<=limit or e<=s or u<=b or i+2<len(a) and u>a[i+2][0]:continue
   rows.append([site,day,f,k,m,s,e,b,b-e,b-s,int(m!=k)])
 d=pd.DataFrame(rows,columns='site date file current subsequent start end after gap ioi switch'.split())
 measure='ioi' if onset else 'gap'
 stats=[]
 for key,x in d.groupby(['site','date','file','current']):
  if x.switch.nunique()!=2:continue
  a=x[x.switch==1][measure].to_numpy();b=x[x.switch==0][measure].to_numpy()
  diff=a[:,None]-b
  stats.append([*key,len(a),len(b),np.median(a),np.median(b),np.mean((diff>0)+.5*(diff==0))])
 z=pd.DataFrame(stats,columns='site date file current switches repeats median_switch median_repeat probability'.split())
 m=z.groupby(['site','date']).probability.mean().reset_index()
 q=m.groupby('date').probability.mean().to_numpy()-.5
 rng=np.random.default_rng(629)
 sim=(rng.choice([-1,1],(50000,len(q)))@q)/len(q)
 print(hi,limit,measure,len(d),len(z),len(q),z.switches.sum(),z.repeats.sum(),round(q.mean()+.5,4),round((1+sum(abs(sim)>=abs(q.mean())-1e-12))/50001,4))
 print(m.groupby('site').probability.agg(['mean','size']))
 if not hi and limit==10 and not onset:
  d.to_csv(O/'timing.csv',index=False);z.to_csv(O/'matched.csv',index=False)
analyze();analyze(True);analyze(limit=5);analyze(onset=True)
