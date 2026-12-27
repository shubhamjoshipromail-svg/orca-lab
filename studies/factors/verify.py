"""Independent replay from published probabilities, no audio or ML runtime."""
import numpy as np
import pandas as pd

targets=pd.read_csv('scores.csv',index_col=0)
dev=pd.read_csv('dev.csv')
lk=pd.read_csv('lime.csv')
ak=pd.read_csv('ak.csv')
assert len(dev)==605 and len(lk)==127 and len(ak)==151
assert set(lk.date).isdisjoint(dev.date)
assert lk.sha256.is_unique and ak.sha256.is_unique
assert ak.file.str.startswith('671879205.').all() and ak.site.eq('MS').all()
assert ak.groupby('file').population.nunique().max()==1
assert ak.groupby('file').utc_date.nunique().max()==1
for name in ['lime','ak']:
    p=pd.read_csv(name+'_pred.csv')
    if name=='lime':
        assert np.array_equal(p.y,lk.label.eq('S01').astype(int))
        assert np.array_equal(p.date,lk.date)
    else:
        f=ak.groupby('file').first()
        assert np.array_equal(p.y,f.population.eq('AT1').astype(int))
        assert np.array_equal(p.date,f.utc_date)
    assert p[targets.index].apply(lambda col:col.between(0,1).all()).all()
    for key in targets.index:
        avg=np.mean([np.mean([np.mean((a[key]-c)**2) for _,a in g.groupby('date')])
                     for c,g in p.groupby('y')])
        assert abs(avg-targets.loc[key,name])<1e-7
    with np.load(name+'.npz') as features:
        for k,n in [('shape',64),('perch',1536),('length',1),('envelope',6),('context',8)]:
            assert features[k].shape==(len(lk if name=='lime' else ak),n)
            assert np.isfinite(features[k]).all()
print('Factor scores and manifests verified')
