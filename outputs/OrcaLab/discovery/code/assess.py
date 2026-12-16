import numpy as np,pandas as pd
from sklearn.mixture import GaussianMixture
from scipy.stats import binomtest
from pathlib import Path
from scipy.spatial.distance import cdist
import hashlib,soundfile as sf
d=pd.concat([pd.read_csv(s+'_effects.csv') for s in ['BP','RB']])
assert d.id.nunique()==len(d)==447
d['high_delta']=d.late_high-d.early_high
d['low_delta']=d.late_low-d.early_low
d['duration']=d.end-d.start
d['positive']=d.change>0
d['hash']=[hashlib.sha256(Path('audio',i+'.wav').read_bytes()).hexdigest() for i in d.id]
assert d.hash.nunique()==len(d)
s=d.query("label=='S01'").copy()
stats=s.groupby(['site','date']).agg(n=('id','size'),positive=('positive','sum'),delta=('change','median'),upper=('high_delta','median'),lower=('low_delta','median'),minus80=('minus80','median'),plus80=('plus80','median'))
stats.to_csv('dates.csv');print(stats.round(2))
for site in ['BP','RB']:
 a=s[s.site==site]
 print(site,a[['change','high_delta','low_delta']].median().round(2).to_dict())
 controls=d[(d.site==site)&(d.label!='S01')&d.date.isin(a.date)]
 print('same date control',len(controls),controls.change.median())
 for day,x in a.groupby('date'):
  b=controls[controls.date==day]
  print(day,len(b),b.change.median(),x.pod.unique())
# Descriptor-only subtype check on development site.
x=s.query("site=='BP'").change.to_numpy()[:,None]
for k in [1,2]:
 g=GaussianMixture(k,random_state=43,n_init=20).fit(x);print('BIC',k,g.bic(x),g.means_.flatten())
if Path('perch.npy').exists():
 g=np.load('input.npz')['labels'];d['supported']=d.label.isin(g)
 summary=[]
 for k in ['perch','aves','orca']:
  if not Path(k+'.npy').exists():continue
  z=np.load(k+'.npy')
  assert z.shape[0]==len(d)+len(g)
  dist=cdist(z[len(g):],z[:len(g)],'cosine');assert np.isfinite(dist).all()
  d[k]=g[dist.argmin(1)]
  for site in ['BP','RB','all']:
   a=d[d.supported & ((d.site==site)|(site=='all'))]
   y=a.label==a[k];j=a.label=='S01';v=a[k]=='S01'
   summary.append([k,site,len(a),int(y.sum()),y.mean(),y.groupby(a.label).mean().mean(),int((j&v).sum()),int(j.sum()),int((~j&v).sum()),int((~j).sum())])
 out=pd.DataFrame(summary,columns='model site n correct accuracy macro_recall S01_true_positives S01_total S01_false_positives other_total'.split())
 out.to_csv('benchmark.csv',index=False)
 print(out.round(3).to_string(index=False))
 d.to_csv('observations.csv',index=False)
