from pathlib import Path
import pandas as pd,numpy as np
from sklearn.metrics import roc_auc_score
import soundfile as sf,json
from scipy.signal import resample_poly
from scipy.stats import rankdata
stats=[]
d=pd.concat([pd.read_csv('RB_effects.csv'),pd.read_csv('EP_effects.csv')],ignore_index=True)
aws=pd.read_csv('aws_windows.csv')
keys=[]
for k in ['perch','aves','orca']:
 if not Path(f'probe_{k}.csv').exists():continue
 keys.append(k)
 p=pd.read_csv(f'probe_{k}.csv')
 assert np.array_equal(p.id,d.id)
 d[k]=p.ranking_score
 a=pd.read_csv('aws_'+k+'.csv');assert (a.file==aws.file).all() and (a.start==aws.start).all()
 aws[k]=a.score
 for s,g in d.groupby('site'):
  y=g.label=='S01';h=g[k]>=.5
  stats.append([k,s,roc_auc_score(y,g[k]),int((y&h).sum()),int(y.sum()),int((~y&h).sum()),int((~y).sum()),g.change[y].median(),g.change[y&h].median()])
r=pd.DataFrame(stats,columns='model site auc found positives false_alarms negatives median_all median_selected'.split())
r.to_csv('transfer.csv',index=False)
print(r.round(3).to_string(index=False))
d.to_csv('transfer_observations.csv',index=False)
aws['mean_rank']=np.mean([rankdata(aws[k])/len(aws) for k in keys],axis=0)
aws.to_csv('aws_review.csv',index=False)
clips=[]
for j,(filename,g) in enumerate(aws.groupby('file')):
 w=g.loc[g.mean_rank.idxmax()];x,s=sf.read('aws/'+filename,dtype='float32')
 assert len(x)>s*59
 t=int(w.start)
 y=resample_poly(x[max(0,t-1)*s:(t+3)*s],20000,s)
 sf.write('listen/aws'+str(j)+'.wav',y*.8/max(1e-8,abs(y).max()),20000)
 clips.append([filename,t,j])
Path('transfer.js').write_text('const scores='+r.to_json(orient='records')+';const listens='+json.dumps(clips)+';')
