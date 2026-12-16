import numpy as np,pandas as pd,soundfile as sf
from scipy import signal,ndimage
from sklearn.metrics import classification_report
from sklearn.ensemble import ExtraTreesClassifier
from pathlib import Path
import joblib
O=Path('../../outputs/OrcaLab/chorus')
d=pd.read_csv(O/'classified.csv',keep_default_na=False)
def feat(x):
 x=x.astype(float);x-=x.mean();x/=np.max(abs(x))+1e-12
 out=[]
 def stats(b):
  out.extend([np.mean(b),np.std(b),*np.percentile(b,[5,25,50,75,95]),np.mean(abs(np.diff(b)))])
 for a in (x,signal.sosfilt(signal.butter(3,4500,fs=24000,btype='highpass',output='sos'),x)):
  y=a.reshape(-1,24)
  q=np.linalg.norm(y,axis=1)
  stats(20*np.log10(q/(np.median(q)+1e-10)+1e-8));stats(np.max(abs(y),axis=1)/(q+1e-8))
  pk=signal.find_peaks(q,height=3*(np.median(q)+1e-9),distance=3)[0]
  out.extend([len(pk),np.sum(q>6*np.median(q)),np.std(np.diff(pk)) if len(pk)>2 else 0])
 f,t,z=signal.stft(x,24000,nperseg=768,noverlap=576,boundary=None)
 p=20*np.log10(abs(z)+1e-10)
 for a,b in [(300,1200),(1200,2400),(2400,5000),(5000,10000),(300,10000)]:
  u=p[(f>=a)&(f<b)]
  v=u-np.median(u,axis=0)
  stats(v.max(0));stats((v>10).mean(0));stats(np.abs(np.diff(v.argmax(0))))
  stats(np.std(v,axis=0));stats(np.median(u,axis=0)-np.median(p,axis=0))
  stats((v[:,1:]*v[:,:-1]).mean(0))
  stats(np.mean(abs(np.diff(u,axis=1)),axis=0))
  out.extend([np.std(v.mean(1)),np.mean(np.abs(np.diff(v.argmax(0)))<=2)])
 return out
def cache():
 rows=[];ids=[]
 for f,g in d.groupby('file'):
  if g.role.iloc[0]=='fit':
   if not Path('../flac',f).exists():continue
   src=sf.SoundFile('../flac/'+f)
  for r in g.itertuples():
   if r.role=='fit':
    s=src.samplerate;src.seek(round(s*((r.start+r.end)/2-.32)));x=signal.resample_poly(src.read(round(.64*s),dtype='float32'),24000,s)
    x=np.round(x*.84/max(max(abs(x)),1e-8)*32768)/32768
   else:x=sf.read(O/'audio'/(r.id+'.wav'))[0]
   rows.append(feat(x));ids.append(r.id)
  if g.role.iloc[0]=='fit':src.close()
 np.savez('features.npz',features=rows,ids=ids)
if __name__=='__main__':
 if not Path('features.npz').exists():cache()
 v=np.load('features.npz');m=d.set_index('id').loc[v['ids']];X=v['features'];fit=m.role=='fit'
 clf=ExtraTreesClassifier(n_estimators=300,class_weight='balanced',random_state=317,min_samples_leaf=2,n_jobs=3).fit(X[fit],m.truth[fit])
 print(m[fit].truth.value_counts())
 m['refined']=clf.predict(X);m['refined_score']=clf.predict_proba(X).max(1)
 for role in ['test','external']:
  g=m[m.role==role];print(role,classification_report(g.truth,g.refined,digits=3))
 m.to_csv(O/'refined.csv');joblib.dump(clf,O/'acoustics.joblib',compress=3)
