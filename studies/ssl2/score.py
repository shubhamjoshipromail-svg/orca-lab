"""Use the exact reference panels of the original swaps study."""
import pandas as pd,numpy as np
from pathlib import Path
from threadpoolctl import threadpool_limits
threadpool_limits(1)
base=Path('../swaps')
q=pd.read_csv(base/'queries.csv')
d=pd.read_csv(base/'donors.csv').set_index('row')
panels=pd.read_csv(base/'panels.csv')
labels=sorted(q.current.unique())
counts=q.groupby(['site','current']).date.nunique().unstack()
subset=counts.columns[counts.min()>=2].tolist()
models=['perch','shape','aves','init','small','full']

def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)

def weights(g):
    # Equal site > class > date > query mass.
    keys=['site','current','date']
    w=1/g.groupby(keys).row.transform('size')/g.groupby(keys[:2]).date.transform('nunique')/g.groupby('site').current.transform('nunique')
    return w.to_numpy()/w.sum()

def load(model):
    if model in ('perch','shape'):
        with np.load(base/'vectors.npz') as v:
            return {k.split('_')[0]:v[k] for k in v.files if k.endswith('_'+model)}
    return dict(np.load(model+'.npz'))

def retrieval(v):
    results=[]
    for site,g in q.groupby('site'):
        ids=panels.loc[panels.query_site==site,labels].to_numpy()
        ix=pd.Series(q.index,index=q.row).loc[ids.ravel()].to_numpy().reshape(ids.shape)
        assert (q.site.to_numpy()[ix]!=site).all()
        assert (q.current.to_numpy()[ix]==np.array(labels)).all()
        gallery=unit(v['field'])
        y=np.array([labels.index(c) for c in g.current])[:,None]
        def predict(a):
            return (unit(a)@gallery.T)[:,ix].argmax(2)
        r=pd.DataFrame(index=g.index)
        only=predict(v['donor'])
        r['donor_only']=np.mean([(only[d.index.get_indexer(g[s])]==y).mean(1) for s in ['BP','LK']],0)
        for k in ['field','proxy']:
            a,b,c=[predict(v[k+s][g.index]) for s in ('','BP','LK')]
            r[k]=(a==y).mean(1)
            r[k+'_flip']=(b!=c).mean(1)
            r[k+'_from_original']=.5*((b!=a).mean(1)+(c!=a).mean(1))
            r[k+'_both']=((b==y)&(c==y)).mean(1)
            r[k+'_mix']=.5*((b==y).mean(1)+(c==y).mean(1))
        results.append(r)
    return pd.concat(results).sort_index()

def probe(x,y,tr,te,w):
    # Weighted PCA via dual Gram matrix. The full-width ridge uses the same kernel.
    w=w[tr]/w[tr].sum()
    mean=w@x[tr]
    a=(x[tr]-mean)*np.sqrt(w[:,None])
    b=x[te]-mean
    ev,u=np.linalg.eigh(a@a.T)
    ux=b@a.T@u
    uy=u.T@(np.sqrt(w)*y[tr])
    out=[]
    for k in (16,len(ev)):
        eig=ev[-k:].clip(0)
        pred=ux[:,-k:]@(uy[-k:]/(eig+max(1e-10,eig.sum()/len(w))))
        out.append((pred>=0)==(y[te]>=0))
    return np.stack(out,axis=1)

def probes(v,g):
    g=g.reset_index()
    ids=g['index'].to_numpy()
    def train_weights(tr):
        w=np.zeros(len(g))
        w[tr]=weights(g.loc[tr])
        return w
    x=unit(v['field'][ids].astype(float))
    y=np.where(g.site=='EP',1.,-1.)
    r=np.zeros((len(g),2))
    for day in g.date.unique():
        te=(g.date==day).to_numpy()
        assert g.site[~te].nunique()==2
        r[te]=probe(x,y,~te,te,train_weights(~te))
    out=pd.DataFrame(r,columns=['site16','site_full'],index=ids)
    # Both backgrounds of a query are entirely in or out. For a held pair, exclude
    # all training pairs sharing the foreground day OR either of the two donor days.
    n=len(g)
    z=unit(np.vstack([v['fieldBP'][ids],v['fieldLK'][ids]]).astype(float))
    target=np.repeat([1.,-1.],n)
    days=g[['date']].copy()
    for k in ['BP','LK']:days[k]=d.loc[g[k],'date'].to_numpy()
    days=days.astype('int64')
    r=np.zeros((n,2))
    for key,indices in days.groupby(['date','BP','LK']).groups.items():
        tr=~days.isin(list(key)).any(axis=1).to_numpy()
        assert tr.sum()>=2 and set(days[tr].values.ravel()).isdisjoint(key)
        te=days.index.isin(indices)
        pred=probe(z,target,np.tile(tr,2),np.tile(te,2),np.tile(train_weights(tr),2))
        r[te]=pred.reshape(2,-1,2).mean(0)
    out[['donor16','donor_full']]=r
    return out

if __name__=='__main__':
    rows=[]
    for name in models:
        print(name,flush=True)
        v=load(name)
        ref=retrieval(v)
        if name in ['perch','shape']:
            old=pd.read_csv(base/'per_query.csv').query('model==@name').set_index('row').loc[q.row]
            for k in ref.columns:
                if k.endswith('_from_original'):continue
                assert np.allclose(old['donor_mean' if k=='donor_only' else 'field_mean' if k=='field_mix' else 'proxy_mean' if k=='proxy_mix' else k],ref[k])
        for sample,g in [('all',q),('supported',q[q.current.isin(subset)])]:
            r=g[['row','site','date','current']].join(ref).join(probes(v,g))
            r['model']=name
            r['sample']=sample
            rows.append(r)
    z=pd.concat(rows,ignore_index=True)
    z.to_csv('observations.csv',index=False,float_format='%.6f')
    day=z.drop(columns='row').groupby(['sample','model','site','current','date']).mean()
    site=day.groupby(level=[0,1,2,3]).mean().groupby(level=[0,1,2]).mean()
    site.to_csv('direction.csv',float_format='%.8f')
    overall=site.groupby(level=[0,1]).mean()
    overall.to_csv('results.csv',float_format='%.8f')
    print(overall[['field','field_flip','field_both','site16','donor16']].round(4).to_string())
