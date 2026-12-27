"""Numerical identity tests for weighted probes plus archive integrity checks."""
from score import *
import hashlib
def check_math():
    rng=np.random.default_rng(44)
    x=unit(rng.normal(size=(74,33)))
    y=np.tile([-1,1],37)
    tr=np.arange(len(x))<50
    te=~tr
    weights=rng.uniform(.25,1,size=len(x))
    actual=probe(x,y,tr,te,weights)
    w=weights[tr]/weights[tr].sum()
    centered=x-w@x[tr]
    _,_,basis=np.linalg.svd(centered[tr]*np.sqrt(w[:,None]),full_matrices=False)
    for idx,k in enumerate([16,33]):
        a=centered@basis[:k].T
        a/=np.sqrt(w@(a[tr]**2).sum(1))
        v=a[tr].T*(w*len(w))
        beta=np.linalg.solve(v@a[tr]+np.eye(k),v@y[tr])
        assert np.array_equal(((a[te]@beta>=0)==(y[te]>=0)),actual[:,idx])
    assert np.isclose(weights_for_test().sum(),1)

def weights_for_test():
    w=weights(q)
    assert np.allclose(pd.Series(w).groupby([q.site,q.current]).sum(),1/14)
    return w

def check_training():
    train=pd.read_csv('training.csv')
    dates=pd.to_datetime(train.day)
    for day in pd.to_datetime(pd.concat([q.date,d.date]).astype(str)):
        assert (dates.sub(day).abs().dt.days>7).all()
    assert train.sha256.is_unique and set(train.sha256).isdisjoint(set(q.sha256)|set(d.sha256))
    assert train.source.str.startswith('dfo_crp/audio/').all()
    within=train.groupby('source').start_sample.shift(-1)-train.stop_sample
    assert (within.dropna()>=0).all()
    x=np.load('train.npz')['x']
    assert x.shape==(len(train),48,48) and x.dtype==np.uint8
    hashed=lambda data:{hashlib.sha256(u.tobytes()).digest() for u in data}
    v=np.load('test.npz')
    assert hashed(x).isdisjoint(hashed(v['field'])|hashed(v['donor']))
    print('windows, files, dates, rates',len(x),train.source.nunique(),train.day.nunique(),train.rate.unique())
    print('unique spectra',len(hashed(x)))
    print(train.groupby(train.source.str.split('/').str[2]).agg({'source':'nunique','day':'nunique','rate':'size'}))

if __name__=='__main__':
    check_math()
    check_training()
    if Path('observations.csv').exists():
        obs=pd.read_csv('observations.csv')
        totals=pd.read_csv('results.csv').set_index(['sample','model'])
        for key,g in obs.groupby(['sample','model']):
            assert g.row.is_unique
            assert set(g.row)==set(q.row if key[0]=='all' else q.row[q.current.isin(subset)])
            assert np.allclose(weights(g)@g[totals.columns].values,totals.loc[key].values,atol=1e-6)
        print('Scores checked')
