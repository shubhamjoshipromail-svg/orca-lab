from scipy.spatial.distance import cdist
from pathlib import Path
import numpy as np,csv,json,hashlib
d=np.load('evaluation/scores.npz')
truth=d['truth'];labels=d['labels']
rows=list(csv.DictReader(open('evaluation/predictions.csv')))
assert len(rows)==12*len(truth)
scores=[];detail=[]
for model in ['ssl1280','perch','ssl320','ssl640']:
 for cond in ['original','gap','pink']:
  p=[x for x in rows if x['model']==model and x['condition']==cond]
  a=d[cond+'_'+model]
  j=cdist(a,d[model+'_gallery'],'cosine').argmin(1)
  v=cdist(a,d['original_'+model],'cosine').argmin(1)
  assert np.all(labels[j]==[r['predicted'] for r in p])
  assert np.all(v==[int(r['retrieved']) for r in p])
  y=labels[j]==truth
  macro=np.mean([y[truth==k].mean() for k in set(truth)])
  if cond=='original':ref=j
  same=int((labels[ref]==labels[j]).sum())
  scores.append([model,cond,int(y.sum()),len(y),round(float(macro),4),int((v==np.arange(len(y))).sum()),same])
  for k in sorted(set(truth)):detail.append([model,cond,k,int(y[truth==k].sum()),int((truth==k).sum())])
for name,header,vals in [('summary','model condition correct n macro_recall exact_clip_recovered label_retained',scores),('classes','model condition type correct n',detail)]:
 with open('evaluation/'+name+'.csv','w') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(vals)
print(*scores,sep='\n')
open('benchmark.js','w').write('const benchmarks='+json.dumps(scores)+';')
