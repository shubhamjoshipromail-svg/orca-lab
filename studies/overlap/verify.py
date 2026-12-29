"""Archive and independent primary-score checks. Only numpy and pandas required."""
import numpy as np
import pandas as pd
import hashlib
m=pd.read_csv('marks.csv')
r=pd.read_csv('files.csv')
old=pd.read_csv('../robust/reserve.csv')
old=old[(old.end-old.start>=1.2)&old.site.ne('Field')&~old.file.str.startswith('671879205.')]
old=old[old.groupby('file').file.transform('size')>=2].sort_values(['file','start'])
assert old.sha256.tolist()==m.sha256.tolist()
assert not set(m.sha256)&set(pd.read_csv('../counter/marks.csv').sha256)
assert m.sha256.is_unique and len(m)==164 and m.utc_date.nunique()==37
assert (m.start>=m.groupby('file').end.shift().fillna(0)).all()
assert m.groupby('file').utc_date.nunique().eq(1).all()
assert len(r)==45*11*4 and not r.duplicated(['method','condition','file']).any()
for f,g in m.groupby('file'):
    assert g.BPvar.nunique()==g.LKvar.nunique()==len(g)
    assert np.array_equal(np.roll(g.wrong,-1),g.BPvar)
    assert g.BP.nunique()==g.LK.nunique()==1
for line in open('extraction.txt').read().splitlines()[1:]:
    k,h=line.split()
    a=np.load(k+'.npz')
    assert str(a['digest'])==h and a['spec'].shape==(164,48,48)
    assert a['perch'].shape==(164,1536) and np.isfinite(a['perch']).all()
for name,sha in (line.split() for line in open('hashes.txt')):
    assert hashlib.sha256(open(name,'rb').read()).hexdigest()==sha
# Independently recompute Euclidean 1NN on normalized vectors, both directions.
z=dict(np.load('primary.npz'))
a=pd.read_csv('contrast.csv').set_index('day')
check=[]
for f,g in m.groupby('file'):
    scores=[]
    for label in ['counter','spectrum']:
        def load(k):
            x=z[label+'_'+k][g.index].astype(float)
            if label=='spectrum':
                assert np.allclose(x,np.load(k+'.npz')['spec'][g.index].mean(axis=2))
            return x/np.sqrt((x**2).sum(axis=1))[:,None]
        q=load('query')
        for cond in ['same','last']:
            y=load(cond)
            dist=((q[:,None,:]-y[None,:,:])**2).sum(axis=-1)
            hit=sum(np.sum(d.argmin(1)==np.arange(len(g))) for d in (dist,dist.T))/2
            val=(hit-1)/(len(g)-1)
            assert abs(r.loc[(r.file==f)&(r.condition==cond)&(r.method==label),'adj'].item()-val)<1e-8
            scores.append(val)
    check.append([g.utc_date.iloc[0],np.dot(scores,[1,-1,-1,1])])
v=pd.DataFrame(check,columns=['day','d']).groupby('day').d.mean()
assert np.allclose(v,a.loc[v.index].interaction,atol=1e-8)
draws=pd.read_csv('donor_draws.csv')
assert len(draws)==17*2*45
w=draws.groupby(['trial','day','method'])[['same','last']].mean()
delta=(w.same-w['last']).unstack()
eff=(delta.counter-delta.spectrum).unstack()
assert np.allclose(eff.loc[0],v,atol=1e-8)
print('Independent primary replay passed',len(v),'dates. Random donor range',eff.mean(axis=1)[1:].agg(['min','max']).tolist())
s=pd.read_csv('summary.csv').set_index(['method','condition'])
for k,g in r.groupby(['method','condition']):
    assert np.allclose(g.groupby('day')[s.columns].mean().mean(),s.loc[k],atol=1e-8)
assert set(pd.read_csv('phase.csv').file)==set(m.file)==set(pd.read_csv('natural.csv').file)
assert (m.groupby('file').BPvar.nunique()==m.groupby('file').size()).all()
assert not set(m.utc_date)&set(pd.read_csv('../ssl2/training.csv').day)
