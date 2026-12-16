import pandas as pd,numpy as np,scipy.signal as sg,joblib
from pathlib import Path
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import roc_auc_score
from threadpoolctl import threadpool_limits
from separate import describe
def structure(x):
 # Distribution of changes in spectral concentration, level, ridges and autocorrelation.
 x=x/(np.std(x)+1e-12)
 feats=[]
 for n in [256,768]:
  f,t,a=sg.stft(x,20000,nperseg=n,noverlap=n-160,padded=False,boundary=None)
  for lo,hi in [(850,2500),(2500,7200),(850,7200)]:
   z=abs(a[(f>=lo)&(f<hi)])+1e-9
   lm=np.log(z);power=np.log(np.linalg.norm(z,axis=0))
   rel=lm-np.median(lm,axis=0)
   peak=rel.max(0)
   feats.extend([np.median(peak),np.std(peak),np.percentile(peak,95),np.std(power),np.std(np.diff(power)),np.mean(np.std(lm,axis=1)),np.max(np.std(lm,axis=1))])
   # Spectral evolution normalized by local energy
   e=z/np.linalg.norm(z,axis=0);p=e.argmax(0)
   for k in [1,4,12,25]:
    corr=(e[:,k:]*e[:,:-k]).sum(0)
    feats.extend([corr.mean(),corr.std(),np.mean(abs(p[k:]-p[:-k])<=1)])
 return np.r_[feats,describe(x)]
def power(y):return np.linalg.norm(np.fft.rfft(y)[1000:7200])
def fit():
 rng=np.random.default_rng(402);rows=[];feats=[]
 ref=pd.read_csv('../../outputs/OrcaLab/cadence/timing.csv')
 train=ref.site.isin(['EP','LK'])
 assert not set(ref.date[train])&set(ref.date[~train])
 backgrounds={}
 for i in [3,9,12,23,31,57,61]:
  src=f'../fjord/{i}A.npz';backgrounds[i]=(np.load(src)['x'].reshape(-1,20000),np.load(src+'.npy'))
 for r in ref.itertuples():
  x=np.load(Path('../units/crops')/(r.file+'.npz'))['x'+str(r.Index)]
  x=sg.resample_poly(x,5,4)
  if len(x)<6000:continue
  j=int(rng.integers(max(1,len(x)-19999)));v=x[j:j+20000]
  j=int(rng.integers(20001-len(v)));v=np.pad(v,(j,20000-len(v)-j))
  istrain=bool(train[r.Index])
  i=rng.choice([3,9,12,23,31,57]) if istrain else 61
  a,s=backgrounds[i]
  high=np.where(s>.7)[0]
  t=int(rng.choice(high) if len(high) and rng.random()<.65 else rng.integers(176))+2
  noise=a[t];db=rng.choice([-6,0,6])
  v=v*power(noise)/power(v)*10**(db/20)
  rand=np.fft.irfft(np.fft.rfft(v)*np.exp(1j*rng.uniform(-np.pi,np.pi,10001)))
  mix=noise+v
  full=np.fft.irfft(np.fft.rfft(mix)*np.exp(1j*rng.uniform(-np.pi,np.pi,10001)))
  for label,y in [('added',mix),('scrambled',noise+rand),('background',noise),('full_scramble',full)]:
   rows.append([r.Index,r.site,i,t,db,istrain,label]);feats.append(structure(y))
  if r.Index%100==0:print(r.Index,flush=True)
 d=pd.DataFrame(rows,columns='clip site id t db train condition'.split())
 X=np.asarray(feats);np.save('temporal.npy',X)
 m=ExtraTreesClassifier(n_estimators=320,min_samples_leaf=4,class_weight='balanced',random_state=42,n_jobs=3)
 m.fit(X[d.train],d.condition[d.train]=='added')
 joblib.dump(m,'temporal.pkl')
 d['score']=m.predict_proba(X)[:,1];d.to_csv('temporal.csv',index=False)
 for db,g in d[~d.train].groupby('db'):
  q=g.pivot(index='clip',columns='condition',values='score')
  print(db,len(q),(q>=.8).sum().to_dict(),np.mean(q.added>q.scrambled),roc_auc_score(g.condition=='added',g.score))
if __name__=='__main__':
 with threadpool_limits(1):fit()
