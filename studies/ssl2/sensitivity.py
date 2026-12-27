"""Descriptive sensitivity of paired model differences to reweighting query dates."""
import numpy as np
import pandas as pd
obs=pd.read_csv('observations.csv')
rng=np.random.default_rng(612)
dates=sorted(obs.date.unique())
weights=rng.exponential(size=(5000,len(dates)))
rows=[]
keys=['field','field_flip','field_both','site16','donor16']
for sample,z in obs.groupby('sample'):
    means=z.groupby(['site','current','date','model'])[keys].mean()
    for left,right in [('full','perch'),('full','small'),('full','init'),('shape','perch'),('aves','perch')]:
        delta=means.xs(left,level='model')-means.xs(right,level='model')
        res=[]
        for _,g in delta.groupby(level=['site','current']):
            w=weights[:,[dates.index(d) for d in g.index.get_level_values('date')]]
            res.append((w/w.sum(1,keepdims=True))@g.to_numpy())
        sims=np.mean(res,axis=0)
        full=delta.groupby(level=['site','current']).mean().mean()
        for j,k in enumerate(keys):
            rows.append([sample,left,right,k,full[k],*np.quantile(sims[:,j],[.025,.975])])
o=pd.DataFrame(rows,columns=['sample','left','right','metric','difference','p025','p975'])
o.to_csv('date_sensitivity.csv',index=False,float_format='%.8f')
print(o.query("sample=='all' and left=='full'").round(4).to_string(index=False))
