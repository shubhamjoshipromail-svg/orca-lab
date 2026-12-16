"""Recompute key results from numeric artifacts without importing the analysis or UI."""
import numpy as np,pandas as pd,hashlib,json
from pathlib import Path
from scipy.spatial.distance import cdist
from scipy.io import wavfile
o=Path('experiments')
r=json.load(open(o/'results.json'))
c=np.load(o/'catalog.npz')
labels=pd.read_csv('catalog_perch.csv').set_index('clip').loc[c['ids'],'label'].to_numpy()
for key,x in zip(('raw','filtered','residual'),c['vectors'].transpose(1,0,2)):
 d=cdist(x,x,'cosine');np.fill_diagonal(d,np.inf)
 assert [(labels[d.argsort()[:,:k]]==labels[:,None]).any(1).sum() for k in (1,5)]==r[key][:2]
a=pd.read_csv('measurements.csv')
f=np.load(o/'frames.npz')
assert np.array_equal(a.id,f['whole_ids'])
assert len(f['embedding'])==r['frames'] and np.isfinite(f['embedding']).all()
assert set(f['ids'])==set(a.id)
for i,x in enumerate([np.load('features.npz')['perch'],f['whole']]):
 d=cdist(x,x,'cosine');s=a.Soundfile.to_numpy();d[s[:,None]==s]=np.inf
 assert np.isclose(np.mean(a.day.to_numpy()[d.argmin(1)]==a.day),r['field'][i])
for k in a.itertuples():
 rate,x=wavfile.read(o/f'reduced/{k.id}.wav')
 assert abs(len(x)/rate-k.seconds)<.0001
p=np.load(o/'patches.npz')
assert len(set(p['ids']))==len(p['ids'])
days=p['days'];z=p['patch'].reshape(len(days),-1).astype(float)
v=z@z.T;v[days[:,None]==days]=-np.inf
peers=pd.read_csv(o/'motifs.csv').set_index('query').loc[p['ids']]
assert np.allclose(peers.cosine,v.max(1),atol=1e-5)
assert (peers.day!=peers.other_day).all()
assert all((o/f'patches/{i}.jpg').exists() for i in p['ids'])
q=days>='2020-09-29'
assert np.allclose(v[q][:,~q].max(1),np.load(o/'control.npz')['scores'][0],atol=1e-5)
print('Verified catalog scores, field date scores, embeddings, all filtered durations and cross-date matches.')
