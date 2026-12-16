import numpy as np,pandas as pd,tempfile,os,json
from score import fit
from pathlib import Path
rng=np.random.default_rng(100)
rows=[]
for dep in ['oo10_261m','oo10_264m','oo10_265m','oo14_263m','oo14_264m']:
 for j in range(40):
  a=rng.normal(size=17)
  rows.append(dict(dep=dep,file=dep+'.dtg',t=45+60*j,last=44+60*j,sha=dep+str(j),gain=10*(j%2),target=j%2,**dict(zip('rel spread slope trend activity jerk turn recent level flow fluct hf click peak callAvg callMax callFrac'.split(),a))))
z=pd.DataFrame(rows)
with tempfile.TemporaryDirectory() as tmp:
 cwd=os.getcwd();os.chdir(tmp)
 fit(z);a=Path('parameters.json').read_text();p=pd.read_csv('predictions.csv')
 # Changes to unseen labels must never affect a prediction or any learned parameters.
 m=z.dep.str.startswith('oo14')
 z.loc[m,'gain']=10-z.loc[m,'gain'];z.loc[m,'target']=1-z.loc[m,'target']
 fit(z);assert a==Path('parameters.json').read_text()
 assert p[['combined','baseline']].equals(pd.read_csv('predictions.csv')[['combined','baseline']])
 z.loc[m,'flow']+=10000
 fit(z);assert a==Path('parameters.json').read_text()
 for k,v in [('sha',z.sha.iloc[0]),('last',99999),('t',44)]:
  q=z.copy();q.loc[1,k]=v
  try:fit(q)
  except AssertionError:continue
  raise RuntimeError(k)
 os.chdir(cwd)
 print('PASS • held-out labels do not affect weights or predictions • held-out covariates cannot change training scaling or coefficients • duplicates, overlapping periods and future inputs rejected')
