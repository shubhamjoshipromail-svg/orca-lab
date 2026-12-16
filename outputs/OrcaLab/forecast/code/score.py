import pandas as pd,numpy as np,glob,hashlib,json
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from scipy.special import expit
def fit(z):
 z=z.sort_values(['dep','t']).copy().reset_index(drop=True)
 train=z.dep.str.startswith('oo10');test=z.dep.str.startswith('oo14')
 assert (train|test).all() and z.dep.nunique()==5 and z.sha.is_unique
 assert (z['last']<z.t).all() and (z.groupby('dep').t.diff().dropna()>=60).all()
 assert set(z[train].file).isdisjoint(z[test].file)
 assert ((z.gain>=5).astype(int)==z.target).all()
 motion='rel spread slope trend activity jerk turn recent'.split()
 env='level flow fluct hf click peak'.split()
 voice='callAvg callMax callFrac'.split()
 models={'motion':motion,'baseline':motion+env,'combined':motion+env+voice,'calls':voice}
 z['constant']=z[train].target.mean()
 parameters={}
 for m,cols in models.items():
  assert not set(cols)&{'t','dep','file','sha','gain','target','last'}
  pipe=make_pipeline(StandardScaler(),LogisticRegression(C=.1,max_iter=1000))
  pipe.fit(z.loc[train,cols],z.loc[train,'target'])
  assert pipe[0].n_samples_seen_==train.sum()
  z[m]=pipe.predict_proba(z[cols])[:,1]
  w=pipe[1].coef_[0]/pipe[0].scale_;b=float(pipe[1].intercept_[0]-w@pipe[0].mean_)
  parameters[m]=dict(features=cols,weights=w.tolist(),intercept=b)
  assert np.allclose(expit(z[cols].values@w+b),z[m])
 Path('parameters.json').write_text(json.dumps(parameters,indent=2))
 z['role']=np.where(train,'fit','unseen')
 z.to_csv('predictions.csv',index=False)
 scores=[];rng=np.random.default_rng(9047)
 gains=[];controls=[]
 for dep,v in z[test].groupby('dep'):
  y=v.target.to_numpy()
  for m in ['constant',*models]:
   scores.append(dict(dep=dep,n=len(y),events=int(y.sum()),model=m,brier=np.mean((y-v[m])**2),auc=roc_auc_score(y,v[m]) if len(set(y))>1 else None))
  q=parameters['combined'];w=np.array(q['weights'])
  a=v[motion+env].values@w[:-3]+q['intercept'];b=v[voice].values@w[-3:]
  base=np.mean((y-v.baseline)**2)
  gains.append(base-np.mean((y-v.combined)**2))
  controls.append([base-np.mean((y-expit(a+np.roll(b,int(j))))**2) for j in rng.integers(2,len(v)-1,999)])
 s=pd.DataFrame(scores);s.to_csv('scores.csv',index=False);print(s.to_string(index=False))
 null=np.mean(controls,axis=0);gain=float(np.mean(gains))
 r=dict(fit=int(train.sum()),test=int(test.sum()),gain=gain,tail=float((1+sum(null>=gain))/1000),null95=float(np.quantile(null,.95)),passed=bool(min(gains)>0 and gain>np.quantile(null,.95)))
 Path('result.json').write_text(json.dumps(r));print(r)
if __name__=='__main__':
 files=sorted(Path().glob('oo*.ok'));assert len(files)==51
 clock=pd.concat(pd.read_csv(f.with_suffix('.clock')) for f in files)
 audit=[]
 for dep,v in clock.groupby('dep'):
  r=v.raw.corr(v.depth);print(dep,'pressure check',r);assert r>.95
  audit.append(dict(dep=dep,seconds=len(v)/2,pressure_corr=r))
 pd.DataFrame(audit).to_csv('alignment.csv',index=False)
 fit(pd.concat(pd.read_csv(f.with_suffix('.csv')) for f in files if f.with_suffix('.csv').stat().st_size>5))
