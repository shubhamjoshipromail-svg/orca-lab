"""Held-site development diagnostic. No test-time tuning or Alaska data."""
import sys
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import normalize, StandardScaler

root=Path(sys.argv[1] if len(sys.argv)>1 else '../..')/'outputs/OrcaLab/discovery'
a,b=[pd.read_csv(root/(name+'.csv')) for name in ('manifest','external')]
d=pd.concat([a,b],ignore_index=True)
x=np.vstack((np.load(root/'perch.npy')[122:],np.load(root/'extra_perch.npy')[:len(b)]))
keep=d.label.isin(['S01','S04'])
x=normalize(x[keep].astype(float))
d=d[keep].reset_index(drop=True)
y=(d.label=='S01').to_numpy().astype(int)
t=np.log((d.end-d.start).to_numpy())
rows=[]
for site in sorted(d.site.unique()):
    test=(d.site==site).to_numpy()
    tr=~test
    assert not set(d.date[test])&set(d.date[tr])
    z=x-x[tr].mean(0)
    z/=np.sqrt(np.mean(np.sum(z[tr]**2,axis=1)))
    u=StandardScaler().fit(t[tr,None]).transform(t[:,None])
    u=np.hstack([u,u**2])
    g=d[test]
    pairs=[]
    for day,q in g.groupby('date'):
        i=q.index[q.label=='S01'].to_numpy()
        j=q.index[q.label=='S04'].to_numpy()
        h,k=np.where(abs(t[i,None]-t[j])<=np.log(1.1))
        if len(h):pairs.append((i[h],j[k]))
    for model,m in [('length',u),('perch',z),('both',np.hstack([u,z]))]:
        clf=LogisticRegression(C=1,class_weight='balanced',max_iter=2000,tol=1e-9)
        clf.fit(m[tr],y[tr])
        p=clf.predict_proba(m)[:,1]
        d.loc[test,model]=p[test]
        loss=g.assign(error=(y[test]-p[test])**2).groupby(['label','date']).error.mean().groupby(level=0).mean().mean()
        rank=[np.mean((p[i]>p[j])+.5*(p[i]==p[j])) for i,j in pairs]
        rows.append([site,model,len(g),g.date.nunique(),loss,len(rank),sum(len(i) for i,j in pairs),np.mean(rank) if rank else np.nan])
s=pd.DataFrame(rows,columns='site model calls dates brier matched_dates pairs rank'.split())
print(s.round(5).to_string(index=False))
print(s.groupby('model')[['brier','rank']].mean().round(5))
s.to_csv('gate.csv',index=False,float_format='%.16g')
d[['id','site','date','label','length','perch','both']].to_csv('predictions.csv',index=False,float_format='%.16g')
