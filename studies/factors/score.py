"""Fixed scoring with no network or audio dependency."""
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression,Ridge
from sklearn.preprocessing import normalize
from sklearn.metrics import balanced_accuracy_score
from scipy.stats import spearmanr
from threadpoolctl import threadpool_limits
threadpool_limits(1)

groups={'length':['length'],'shape':['shape'],'timing':['length','envelope'],
        'context':['context'],'shape+time':['shape','length','envelope'],
        'all':['shape','length','envelope','context'],'perch':['perch'],
        'perch+duration':['perch','length'],'perch+time':['perch','length','envelope']}

def matrix(data,keys,tr):
    out=[]
    for k in keys:
        x=data[k].astype(float)
        if k!='length':x=normalize(x)
        x=x-x[tr].mean(0)
        x=x/max(1e-9,np.sqrt(np.sum(x[tr]**2,axis=1).mean()))
        out.extend([x,x*x] if k=='length' else [x])
    return np.hstack(out)

def clf():
    return LogisticRegression(C=1,class_weight='balanced',max_iter=2000,tol=1e-8)

def report(tag,g,z,splits):
    r=g[['date','y']].copy()
    for key in groups:r[key]=np.nan
    for tr,te in splits:
        if g.y[tr].nunique()!=2:continue
        assert not (tr&te).any()
        for key,cols in groups.items():
            x=matrix(z,cols,tr)
            r.loc[te,key]=clf().fit(x[tr],g.y[tr]).predict_proba(x[te])[:,1]
    r=r.loc[splits[0][1] if tag=='lime' else np.ones(len(g),bool)]
    print(tag,'eligible',len(r.dropna()),'of',len(r),'dates',r.dropna().date.nunique())
    r.to_csv(tag+'_pred.csv',index_label='row',float_format='%.10f')
    r=r.dropna()
    assert r.y.nunique()==2
    loss=r[list(groups)].sub(r.y,axis=0)**2
    return loss.groupby([r.y,r.date]).mean().groupby(level=0).mean().mean()

def load(name):
    return pd.read_csv(name+'.csv'),dict(np.load(name+'.npz',allow_pickle=False))

a,x=load('dev')
b,z=load('lime')
g=pd.concat([a,b],ignore_index=True)
g['y']=(g.label=='S01').astype(int)
data={k:np.vstack([x[k],z[k]]) for k in x}
tr=np.arange(len(g))<len(a)
assert set(a.date).isdisjoint(b.date)
out={'lime':report('lime',g,data,[(tr,~tr)])}
audit=[]
for name in ['perch','shape','context','timing']:
    pred=np.empty(len(a),dtype='U8')
    for day in a.date.unique():
        train=a.date.to_numpy()!=day
        v=matrix(x,groups[name],train)
        pred[~train]=clf().fit(v[train],a.site[train]).predict(v[~train])
    row=[name,balanced_accuracy_score(a.site,pred)]
    for c in [0,1]:
        fit=tr&(g.y.to_numpy()==c)
        test=~tr&(g.y.to_numpy()==c)
        v=matrix(data,groups[name],fit)
        target=data['length'].ravel()
        p=Ridge(alpha=1).fit(v[fit],target[fit]).predict(v[test])
        row.append(spearmanr(p,target[test]).statistic)
    audit.append(row)
diag=pd.DataFrame(audit,columns=['features','site_bal_acc','rho_S04','rho_S01'])
diag.to_csv('probes.csv',index=False,float_format='%.8f')
print(diag.round(4))
q,w=load('ak')
files=q.groupby('file',sort=True)
f=files[['utc_date','population']].first().reset_index()
f['date']=pd.to_datetime(f.utc_date)
f['y']=(f.population=='AT1').astype(int)
w={k:np.stack([v[ix].mean(0) for ix in files.indices.values()]) for k,v in w.items()}
splits=[((f.date-day).abs().dt.days.to_numpy()>7,(f.date==day).to_numpy()) for day in f.date.unique()]
out['ak']=report('ak',f,w,splits)
scores=pd.DataFrame(out)
scores.to_csv('scores.csv',float_format='%.8f')
print(scores.round(5))
