"""Check feature dimensions, reference selection, alignment and reported scores."""
from score import np,pd,dtw
from functools import lru_cache
rng=np.random.default_rng(728)
x=rng.normal(size=(2,6,48))
x/=np.linalg.norm(x,axis=-1,keepdims=True)
y=rng.normal(size=(3,8,48))
y/=np.linalg.norm(y,axis=-1,keepdims=True)
for i,row in enumerate(dtw(x,y)):
    for j,value in enumerate(row):
        @lru_cache(None)
        def cost(a,b):
            if min(a,b)<0:return float('inf')
            prior=0 if a==b==0 else min(cost(a-1,b),cost(a,b-1),cost(a-1,b-1))
            return prior+1-x[i,a]@y[j,b]
        assert np.isclose(value,cost(5,7))
assert np.allclose(np.diag(dtw(x,x)),0)
q=pd.read_csv('queries.csv').set_index('row')
b=pd.read_csv('donors.csv').set_index('row')
assert len(q)==240 and len(b)==18
for s in ['BP','LK']:
    assert b.loc[q[s]].site.eq(s).all()
    counts=q[s].value_counts()
    assert counts.max()-counts.min()<=1
with np.load('vectors.npz') as v:
    for name in ('field','fieldBP','fieldLK','proxy','proxyBP','proxyLK','donor'):
        for method,shape in [('perch',(1536,)),('shape',(64,)),('dtw',(29,48))]:
            a=v[name+'_'+method]
            assert a.shape==((len(b) if name=='donor' else len(q)),*shape)
            assert np.isfinite(a).all()
p=pd.read_csv('panels.csv')
assert len(p)==200
for label in sorted(q.current.unique()):
    assert q.loc[p[label]].current.eq(label).all()
    assert (q.loc[p[label]].site.to_numpy()!=p.query_site.to_numpy()).all()
r=pd.read_csv('per_query.csv')
s=pd.read_csv('summary.csv',index_col=0)
for method,g in r.groupby('model'):
    assert set(g.row)==set(q.index) and g.row.is_unique
    for key in s.columns:
        if pd.isna(s.loc[method,key]):continue
        assert g[key].between(0,1).all()
        m=g.groupby(['site','current','date'])[key].mean()
        assert np.isclose(m.groupby(level=[0,1]).mean().groupby(level=0).mean().mean(),s.loc[method,key])
    if method!='duration':
        for name in ['field','proxy']:
            assert (g[name+'_both']+g[name+'_flip']<=1+1e-8).all()
            assert (g[name+'_both']<=g[name+'_mean']+1e-8).all()
print('DTW, donors, panels and weighted scores verified')
