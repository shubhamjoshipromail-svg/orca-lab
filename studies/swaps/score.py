"""Rebuild nearest-reference tests using only archived vectors and manifests."""
import numpy as np
import pandas as pd

def dtw(x,y):
    # Full monotone paths, fixed endpoints, unit steps, no length penalty.
    n,m=x.shape[1],y.shape[1]
    costs=np.maximum(0,1-(x.reshape(-1,48)@y.reshape(-1,48).T))
    costs=costs.reshape(len(x),n,len(y),m).transpose(1,3,0,2).copy()
    for i in range(n):
        for j in range(m):
            if i and j:
                costs[i,j]+=np.minimum(np.minimum(costs[i-1,j],costs[i,j-1]),costs[i-1,j-1])
            elif i:costs[i,j]+=costs[i-1,j]
            elif j:costs[i,j]+=costs[i,j-1]
    return costs[-1,-1]

def distance(x,y,model):
    if model=='dtw':
        return np.vstack([dtw(x[i:i+24],y) for i in range(0,len(x),24)])
    def unit(z):return z/np.linalg.norm(z,axis=1,keepdims=True)
    return 1-unit(x)@unit(y).T

def panels(g,rng):
    cols=[]
    for label,h in g.groupby('current',sort=True):
        days=[v.index.to_numpy() for _,v in h.groupby('date')]
        cols.append([rng.choice(days[rng.integers(len(days))]) for _ in range(100)])
    return np.array(cols).T

def main():
    q=pd.read_csv('queries.csv')
    donors=pd.read_csv('donors.csv')
    assert q.sha256.is_unique and donors.file.is_unique and not set(q.file)&set(donors.file)
    vec=dict(np.load('vectors.npz',allow_pickle=False))
    assert all(np.isfinite(v).all() for v in vec.values())
    labels=sorted(q.current.unique())
    assert len(labels)==7
    rng=np.random.default_rng(91)
    results=[]
    panel_rows=[]
    for site,g in q.groupby('site'):
        gallery=q[q.site!=site].reset_index(drop=True)
        assert not set(g.date)&set(gallery.date)
        ref=panels(gallery,rng)
        panel_rows.extend([[site,i,*gallery.row.to_numpy()[r]] for i,r in enumerate(ref)])
        truth=np.array([labels.index(k) for k in g.current])[:,None]
        for model in ['shape','perch','dtw','duration']:
            original=vec['field_'+model][q.site!=site] if model!='duration' else None
            def predict(x):
                if model=='duration':
                    cost=np.abs(np.log((g.end-g.start).to_numpy())[:,None]-np.log((gallery.end-gallery.start).to_numpy()))
                else:cost=distance(x,original,model)
                return cost[:,ref].argmin(axis=2)
            if model=='duration':
                # Reference only, using original annotation lengths unavailable to audio methods.
                a={'field':predict(None)}
            else:
                a={k:predict(vec[k+'_'+model][g.index]) for k in ('field','fieldBP','fieldLK','proxy','proxyBP','proxyLK')}
                background=predict(vec['donor_'+model])
                for s in ['BP','LK']:
                    a['only'+s]=background[donors.set_index('row').index.get_indexer(g[s])]
            vals={k:(p==truth).mean(1) for k,p in a.items()}
            if model!='duration':
                for k in ['field','proxy']:
                    u,v=a[k+'BP'],a[k+'LK']
                    vals[k+'_flip']=(u!=v).mean(1)
                    vals[k+'_both']=((u==truth)&(v==truth)).mean(1)
                    vals[k+'_mean']=.5*(vals[k+'BP']+vals[k+'LK'])
                vals['donor_mean']=.5*(vals['onlyBP']+vals['onlyLK'])
            result=g[['row','date','site','current']].copy()
            result['model']=model
            results.append(result.assign(**vals))
    pd.DataFrame(panel_rows,columns=['query_site','panel',*labels]).to_csv('panels.csv',index=False)
    r=pd.concat(results)
    r.to_csv('per_query.csv',index=False,float_format='%.6f')
    group=['model','site','current','date']
    bytype=r.drop(columns='row').groupby(group).mean().groupby(level=[0,1,2]).mean()
    bytype.to_csv('by_type.csv',float_format='%.8f')
    sites=bytype.groupby(level=[0,1]).mean()
    sites.to_csv('by_site.csv',float_format='%.8f')
    summary=sites.groupby(level=0).mean()
    summary.to_csv('summary.csv',float_format='%.8f')
    print(summary.T.round(4))
    print(sites[['field','field_flip','proxy_flip','proxy_both']].round(4))
if __name__=='__main__':main()
