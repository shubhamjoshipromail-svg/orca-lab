"""Secondary endpoint contrasts, no multiplicity-adjusted inference."""
import pandas as pd
import numpy as np
t=pd.read_csv('files.csv').groupby(['day','method','condition']).adj.mean().unstack([1,2])
rows=[]
for k in ['same','endcopy','last','lag600']:
    d=t['counter',k]-t['spectrum',k]
    lo,hi=np.quantile(np.random.default_rng(421).choice(d,(10000,len(d))).mean(axis=1),[.025,.975])
    rows.append([k,d.mean(),lo,hi])
print(pd.DataFrame(rows,columns=['condition','mean','lo','hi']).to_string(index=False))
pd.DataFrame(rows,columns=['condition','mean','lo','hi']).to_csv('endpoints.csv',index=False)
