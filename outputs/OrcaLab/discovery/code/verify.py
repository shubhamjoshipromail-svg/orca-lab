import pandas as pd,numpy as np,hashlib
from pathlib import Path
from datetime import datetime
import soundfile as sf
from scipy.spatial.distance import cdist
import csv,json
d=pd.concat([pd.read_csv(s+'_effects.csv') for s in ['BP','RB','EP']],ignore_index=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert len(d)==727 and len(d.id.unique())==len(d)
d['sha256']=[sha('audio/'+i+'.wav') for i in d.id]
assert d.sha256.nunique()==len(d)
assert all(abs(sf.info('audio/'+r.id+'.wav').duration-(r.end-r.start+.3))<.001 for r in d.itertuples())
assert d.groupby(['url','start','end']).size().max()==1
assert not set(d.url.str.split('/').str[-1]).intersection(set(pd.read_csv('../measurements.csv').Soundfile))
d[['id','site','sha256']].to_csv('checksums.csv',index=False)
a=d[d.label=='S01'].copy()
a['high_delta']=a.late_high-a.early_high
a['low_delta']=a.late_low-a.early_low
a['pass']=a.change>0
g=a.groupby(['site','date']).agg(n=('id','size'),positive=('pass','sum'),delta=('change','median'),upper=('high_delta','median'),lower=('low_delta','median'),minus80=('minus80','median'),plus80=('plus80','median'))
g['passed']=(g.delta>0)&(g.upper<0)&(g.minus80>0)&(g.plus80>0)
g.to_csv('all_dates.csv')
print(g.round(2).to_string())
for site,h in a.groupby('site'):
 h=h.sort_values('date').copy()
 h['period']=(pd.to_datetime(h.date.astype(str)).diff().dt.days>3).cumsum()
 print(site,'periods at >3 day break',h.groupby('period').change.median().round(2).tolist())
 # Keep one call per 30 second block to reduce repeated sampling of bouts.
 few=h.sort_values(['url','start']).groupby(['url',h.start//30]).first()
 print('blocks',len(few),few.groupby('date').change.median().round(2).tolist())
print('confirmatory',g.loc[['EP','RB']].sum(numeric_only=True).iloc[:2].to_dict())
if Path('orca.npy').exists():
 b=pd.read_csv('observations.csv')
 v=np.load('input.npz')
 for k in ['aves','orca','perch']:
  x=np.load(k+'.npy');x=x/np.linalg.norm(x,axis=1,keepdims=True)
  idx=(x[122:]@x[:122].T).argmax(1)
  assert (b[k].to_numpy()==v['labels'][idx]).all()
  assert np.isfinite(x).all()
 print('all model labels verified')
