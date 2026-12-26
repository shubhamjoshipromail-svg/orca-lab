"""Replay every score from saved out-of-site predictions."""
import pandas as pd
import numpy as np
from pathlib import Path
s=Path('../../outputs/OrcaLab/discovery')
data=pd.concat([pd.read_csv(s/f) for f in ('manifest.csv','external.csv')],ignore_index=True)
data=data[data.label.isin(['S01','S04'])].copy()
data['duration']=data.end-data.start
data['truth']=(data.label=='S01').astype(int)
frames=[pd.read_csv(f+'.csv') for f in ['cnn','perch']]
base=pd.read_csv('predictions.csv')
frames.append(base[['id']].assign(model='duration',clean=base.length,noise=base.length))
table=pd.concat(frames,ignore_index=True).merge(data,on='id',validate='many_to_one')
rows=[]
for (name,site),group in table.groupby(['model','site']):
    assert set(group.id)==set(data.id[data.site==site]) and group.id.is_unique
    for condition in ['clean','noise']:
        assert group[condition].between(0,1).all()
        error=(group.truth-group[condition])**2
        brier=error.groupby([group.label,group.date]).mean().groupby(level=0).mean().mean()
        rank=[]
        for _,q in group.groupby('date'):
            a,b=q[q.truth==1],q[q.truth==0]
            delta=np.log(a.duration.to_numpy())[:,None]-np.log(b.duration.to_numpy())
            diff=a[condition].to_numpy()[:,None]-b[condition].to_numpy()
            good=abs(delta)<=np.log(1.10)
            if good.any():
                rank.append(np.mean((diff[good]>0)+.5*(diff[good]==0)))
        rows.append([name,site,condition,brier,np.mean(rank)])
out=pd.DataFrame(rows,columns=['model','site','condition','brier','matched_rank'])
assert len(out)==78
print(out.groupby(['model','condition'])[['brier','matched_rank']].mean().unstack().round(4))
print(out.pivot(index='model',columns=['condition','site'],values='brier').round(4))
out.to_csv('scores.csv',float_format='%.9f',index=False)
