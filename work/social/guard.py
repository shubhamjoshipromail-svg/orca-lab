"""Integrity checks and causal association-prefix guard. Species contexts are retrospective."""
import zipfile,io,hashlib,json
from link import *
with zipfile.ZipFile('FjordSignals.zip') as z:
 assert z.testzip() is None
 signals=pd.read_csv(z.open('signals.csv'))
 assert len(signals)==signals.name.nunique()
 hashes={hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.endswith('.flac')}
 assert len(hashes)==len(signals)
 for i in [17,58,60,65,84]:
  a=np.stack([np.load(io.BytesIO(z.read(str(i)+k+'.stamp.npy'))) for k in 'ABCD'])
  assert a.shape==(4,1500) and (a==a[0]).all() and (np.diff(a)==np.timedelta64(1,'s')).all()
  assert np.isfinite([np.load(io.BytesIO(z.read(str(i)+k+'.npy'))) for k in 'ABCD']).all()
g=pd.read_csv('events.csv') if Path('events.csv').is_file() else pd.read_csv('comparison.csv')
n=0
for i,s in g.groupby('id'):
 s=s.sort_values('t')
 assert s.utc.is_unique and len(s[s['shift']>0])==0
 for subset in ([s,s[s.hb<.1],s[s.status=='candidate']] if 'status' in g.columns else [s]):
  r=link(subset)
  for t in [300,600,900,1200]:
   p=link(subset[subset.t<t])
   assert p.values.tolist()==r.iloc[:len(p)].values.tolist()
   n+=1
print('PASS',len(hashes),'unique FLAC hashes, 20 complete receiver clocks and',n,'tracker prefix tests')
