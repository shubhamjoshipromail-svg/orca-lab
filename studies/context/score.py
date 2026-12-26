"""Paired retrieval audit. Run from this directory with numpy and pandas."""
from itertools import combinations, product
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(sys.argv[1] if len(sys.argv)>1 else '../..')/'outputs/OrcaLab/discovery'
METRICS = ['conflict','gallery','assignment']
MODELS = ['duration','perch','aves','orca']


def select(d):
    pairs = []
    for url,g in d.groupby('url'):
        eligible = []
        for a,b in product(g[g.label=='S01'].itertuples(),g[g.label=='S04'].itertuples()):
            gap = max(a.start,b.start)-min(a.end,b.end)
            if gap >= 0:
                eligible.append((-gap,a.id,b.id,a.Index,b.Index))
        if eligible:
            assert g.site.nunique()==g.date.nunique()==1
            gap,x,y,i,j = min(eligible)
            pairs.append(dict(site=g.site.iloc[0],date=g.date.iloc[0],s01=x,s04=y,
                              gap=-gap,i=i,j=j,url=url))
    return pd.DataFrame(pairs).sort_values(['site','date','url']).reset_index(drop=True)


def scores(s):
    # Row and column order S01, S04, S01, S04
    def win(x):
        return np.where(abs(x)<=1e-9,0.5,x>0)
    a = np.arange(4)
    positive = s[a,a^2]
    return [win(positive-s[a,a^1]).mean(),win(positive-s[a,a^3]).mean(),
            float(win(s[0,2]+s[1,3]-s[0,3]-s[1,2]))]


def evaluate(pairs,matrices):
    rows = []
    for a,b in combinations(pairs.itertuples(),2):
        if a.date==b.date:
            continue
        ix = [a.i,a.j,b.i,b.j]
        for name,m in matrices.items():
            rows.append([a.Index,b.Index,a.date,b.date,a.site+'-'+b.site,
                         'within' if a.site==b.site else 'cross',name,*scores(m[np.ix_(ix,ix)])])
    return pd.DataFrame(rows,columns=['left','right','d1','d2','sites','scope','model',*METRICS])


def aggregate(g):
    by_day = g.groupby(['sites','d1','d2'])[METRICS].mean()
    return by_day.groupby(level=0).mean().mean()


def summarize(t):
    rows = []
    for (scope,model),g in t.groupby(['scope','model']):
        dates = sorted(set(g.d1)|set(g.d2))
        vals = [aggregate(g[(g.d1!=day)&(g.d2!=day)]) for day in dates]
        for metric,score in aggregate(g).items():
            v = [x[metric] for x in vals]
            rows.append([scope,model,metric,len(g),len(dates),score,min(v),max(v)])
    return pd.DataFrame(rows,columns=['scope','model','metric','pairs','dates','score','drop_min','drop_max'])


def null(g):
    d = g.groupby(['sites','d1','d2'],as_index=False).assignment.mean()
    dates = sorted(set(d.d1)|set(d.d2))
    spins = np.array(list(product([1,-1],repeat=len(dates))))
    i,j = [[dates.index(day) for day in d[col]] for col in ('d1','d2')]
    w = 1/(d.groupby('sites').sites.transform('size')*d.sites.nunique())
    sims = .5 + (spins[:,i]*spins[:,j])@((d.assignment-.5)*w).to_numpy()
    assert abs(sims[0]-aggregate(g).assignment)<1e-9
    return pd.Series(sims.round(12)).value_counts().sort_index().rename_axis('score').reset_index(name='count')


def main():
    base,extra = [pd.read_csv(ROOT/f) for f in ('manifest.csv','external.csv')]
    d = pd.concat([base,extra],ignore_index=True)
    assert d.id.is_unique and (d.end>d.start).all()
    pairs = select(d)
    pairs.to_csv('pairs.csv',index_label='file',float_format='%.8f')
    duration = np.log((d.end-d.start).to_numpy())
    matrices = {'duration':-abs(duration[:,None]-duration)}
    for name in MODELS[1:]:
        a = np.load(ROOT/(name+'.npy'))[122:]
        b = np.load(ROOT/('extra_'+name+'.npy'))[:len(extra)]
        assert len(a)==len(base) and len(b)==len(extra)
        x = np.vstack((a,b)).astype(float)
        x /= np.linalg.norm(x,axis=1,keepdims=True)
        assert np.isfinite(x).all()
        matrices[name] = x@x.T
    t = evaluate(pairs,matrices)
    t.to_csv('trials.csv',index=False)
    bad = t.query("model=='duration' and assignment==0")[['left','right']]
    subset = t.merge(bad,on=['left','right'])
    subset.scope += '_duration_wrong'
    out = summarize(pd.concat([t,subset]))
    out.to_csv('summary.csv',index=False,float_format='%.9f')
    dist = null(t.query("scope=='cross' and model=='perch'"))
    dist.to_csv('null.csv',index=False)
    print(out.round(3).to_string(index=False))
    print(dist[dist.score>=aggregate(t.query("scope=='cross' and model=='perch'")).assignment-1e-9]['count'].sum(),dist['count'].sum())


if __name__=='__main__':
    main()
