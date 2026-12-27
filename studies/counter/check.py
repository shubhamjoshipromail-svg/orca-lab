"""Check manifests and recompute pooled scores independently."""
import numpy as np
import pandas as pd
o=pd.read_csv('ocean.csv')
t=pd.read_csv('../ssl2/training.csv')
m=pd.read_csv('marks.csv')
prev=pd.read_csv('../factors/ak.csv')
assert len(o)==3014 and o.sha256.is_unique and set(o.day)<=set(t.day)
assert not set(o.source)&set(t.source) and not set(o.sha256)&set(t.sha256)
assert (o.groupby('source').start.diff().dropna()>=9600).all()
assert len(m)==56 and m.file.nunique()==16 and m.utc_date.nunique()==11
assert set(m.site)=={'Field'} and set(m.population)=={'SAR'}
assert not set(m.utc_date)&(set(prev.utc_date)|set(t.day))
assert m.sha256.is_unique and (m.end-m.start>=1.2).all()
d=pd.read_csv('../swaps/donors.csv')
for site in ['BP','LK']:
    assert set(m[site])<=set(d[d.site==site].row)
    assert m.groupby('file')[site].nunique().eq(1).all()
def hashes(x):
    return {v.tobytes() for v in x}
bg=hashes(np.load('ocean.npz')['x'])
test=hashes(np.load('field.npz')['spec'])
assert len(bg)==len(o) and len(test)==len(m)*7
assert not bg&test and not (bg|test)&hashes(np.load('../ssl2/train.npz')['x'])
r=pd.read_csv('by_file.csv')
assert len(r)==16*16 and not r.duplicated(['file','model','condition']).any()
assert np.allclose(1/r.n,r.chance)
assert np.allclose((r.n*r.accuracy-1)/(r.n-1),r.adjusted,atol=1e-8)
for s in pd.read_csv('scores.csv').itertuples():
    a=r[(r.model==s.model)&(r.condition==s.condition)]
    w=1/a.groupby('date').file.transform('size')/11
    assert len(a)==16 and np.isclose(w.sum(),1)
    assert np.allclose(w@a[['accuracy','chance','adjusted']],[s.accuracy,s.chance,s.adjusted])
print('Checked archives, dates, donors and date-weighted scores')
