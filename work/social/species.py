from separate import *
import pandas as pd,soundfile as sf
from pathlib import Path
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import roc_auc_score
import joblib
base=Path('../../outputs/OrcaLab/units')
rows=[]
for r in pd.read_csv(base/'predictions.csv').itertuples():
 x,rate=sf.read(base/f'audio/{r.idx}.wav')
 x=sg.resample_poly(x,fs,rate)
 if len(x)<6000:continue
 j=max(0,min(len(x)-fs,int(abs(x).argmax())-fs//2))
 rows.append([r.site,str(r.idx),1,*describe(x[j:j+fs])])
# Pseudo-negative mixed scenes with strong humpback scores on disjoint dates.
for i in [3,9,10,11,12,23,30,31,39,44,57,61]:
 for k in 'ABCD':
  src=f'../fjord/{i}{k}.npz'
  x=np.load(src)['x'];scores=np.load(src+'.npy')
  for t in np.where(scores>.7)[0]:
   if t+4>180:continue
   z=x[t*fs:(t+4)*fs].reshape(4,fs)
   u=z[np.argmax(np.std(np.diff(z),axis=1))]
   rows.append([str(i),k+str(t),0,*describe(u)])
df=pd.DataFrame(rows);df.to_csv('reference.csv',index=False)
test=df[0].isin(['RB','61'])
print(df.groupby(0).size(),flush=True)
m=ExtraTreesClassifier(n_estimators=200,min_samples_leaf=4,class_weight='balanced',random_state=43)
m.fit(df.loc[~test,3:].values,df.loc[~test,2])
s=m.predict_proba(df.loc[test,3:].values)[:,1];y=df.loc[test,2].values
print('Reference only',roc_auc_score(y,s),'recall',np.mean(s[y==1]>=.8),'false positive proxy',np.mean(s[y==0]>=.8))
joblib.dump(m,'shape.pkl')
