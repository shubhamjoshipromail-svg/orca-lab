"""One planned date contrast, plus descriptive controls. No fitting."""
import sys,math
sys.path.insert(0,'../ssl2')
from learn import torch,Encoder,np
import pandas as pd
torch.set_num_threads(3)
lags=['same','lag150','lag300','lag450','lag600','last']
pairs={k:('query',k) for k in lags}
pairs['endcopy']=('endquery','last')
pairs.update({k:('var',k) for k in ['independent','aligned','wrong','competing']})
def features():
    arrays={k:dict(np.load(k+'.npz')) for k in dict.fromkeys(t for pair in pairs.values() for t in pair)}
    yield 'spectrum',{k:d['spec'].mean(2) for k,d in arrays.items()}
    yield 'perch',{k:d['perch'] for k,d in arrays.items()}
    for name,path in [('counter','../counter/counter.pt'),('full','../ssl2/full.pt')]:
        model=Encoder()
        model.load_state_dict(torch.load(path,map_location='cpu',weights_only=True))
        model.eval()
        with torch.no_grad():
            yield name,{k:torch.cat([model(x) for x in (torch.tensor(d['spec']).float()/3).split(64)]).numpy() for k,d in arrays.items()}

def unit(x):
    v=np.linalg.norm(x.astype(float),axis=1,keepdims=True)
    assert (v>0).all()
    return x/v

def choose(a):
    t=a==a.max(1,keepdims=True)
    return t/t.sum(1,keepdims=True)

def scores(d):
    rows=[]
    for method,vec in features():
        z={k:unit(v) for k,v in vec.items()}
        for f,g in d.groupby('file'):
            n=len(g)
            ix=g.index.values
            for name,(a,b) in pairs.items():
                s=z[a][ix]@z[b][ix].T
                forward=choose(s)
                hit=forward.trace()/n
                if a!='var':hit=(hit+choose(s.T).trace()/n)/2
                decoy=forward[np.arange(n),(np.arange(n)+1)%n].mean()
                rows.append([method,name,f,g.site.iloc[0],g.utc_date.iloc[0],n,hit,1/n,(hit*n-1)/(n-1),decoy])
    return pd.DataFrame(rows,columns=['method','condition','file','site','day','n','hit','chance','adj','next_forward'])

def contrast(t):
    return (t['counter','same']-t['counter','last'])-(t['spectrum','same']-t['spectrum','last'])

def estimate(x):
    x=np.asarray(x)
    k=(x>1e-9).sum()
    n=(abs(x)>1e-9).sum()
    prob=min(1,2*sum(math.comb(n,j) for j in range(min(k,n-k)+1))/2**int(n))
    lo,hi=np.quantile(np.random.default_rng(421).choice(x,(10000,len(x))).mean(1),[.025,.975])
    return len(x),x.mean(),lo,hi,k,n-k,len(x)-n,prob

def report(r):
    day=r.groupby(['day','method','condition'])[['hit','chance','adj','next_forward']].mean()
    summary=day.groupby(level=[1,2]).mean()
    summary.to_csv('summary.csv',float_format='%.10f')
    print(summary.hit.unstack(0).round(4))
    t=day.adj.unstack([1,2])
    x=contrast(t)
    site=r.groupby('day').site.first()
    assert r.groupby('day').site.nunique().max()==1
    prev=pd.read_csv('../factors/ak.csv')
    grouped={'primary':x,'months':x.groupby(x.index.str[:7]).mean(),'distinct_dates':x[~x.index.isin(prev.utc_date)]}
    for s in sorted(site.unique()):
        grouped['only_'+s]=x[site==s]
        grouped['omit_'+s]=x[site!=s]
    t.to_csv('dates.csv',float_format='%.10f')
    pd.DataFrame(dict(site=site,interaction=x)).to_csv('contrast.csv',float_format='%.10f')
    audit=pd.DataFrame.from_dict({k:estimate(v) for k,v in grouped.items()},orient='index',
        columns=['n','mean','low','high','positive','negative','ties','sign_p'])
    audit.to_csv('audit.csv',float_format='%.10g')
    print(audit.round(5))
    print(summary.loc[(slice(None),['wrong','competing']),:].round(4))
if __name__=='__main__':
    r=scores(pd.read_csv('marks.csv'))
    r.to_csv('files.csv',index=False,float_format='%.10f')
    report(r)
