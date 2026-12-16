from pathlib import Path
import pandas as pd,json,numpy as np,shutil
out=Path('../../outputs/OrcaLab/forecast')
for f in 'predictions.csv scores.csv alignment.csv parameters.json result.json'.split():shutil.copyfile(Path('results')/f,out/f)
d=pd.read_csv(out/'predictions.csv')
r=json.loads((out/'result.json').read_text())
s=pd.read_csv(out/'scores.csv')
w=d[d.role=='unseen']
assert len(w)==r['test'] and len(d)-len(w)==r['fit'] and d.sha.is_unique
assert (d.t>d['last']).all() and (d.groupby('dep').t.diff().dropna()>=60).all()
for i,g in w.groupby('dep'):
 for model in s.model.unique():
  b=((g.target-g[model])**2).mean();assert abs(b-s[(s.dep==i)&(s.model==model)].brier.item())<1e-10
print(d.groupby('dep').agg({'target':['size','sum'],'callMax':'mean','callFrac':'mean'}))
print(s,r)
print(pd.read_csv(out/'alignment.csv'))
(out/'data.js').write_text('const rows='+w.to_json(orient='records',double_precision=7)+',scores='+s.to_json(orient='records')+',result='+json.dumps(r))
