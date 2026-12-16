from process import *
from contrast import structure
from threadpoolctl import threadpool_limits
with threadpool_limits(1):
 z=zipfile.ZipFile('FjordSignals.zip');m=joblib.load('temporal.pkl')
 d=pd.read_csv('waveforms.csv')
 X=np.stack([structure(y) for name in d.name for y in read(z,name).T])
 s=m.predict_proba(X)[:,1].reshape(-1,4)
 d['temporal']=np.median(s,1)
 print(d.groupby('id').temporal.agg(['size','mean','max']))
 d.to_csv('comparison.csv',index=False)
