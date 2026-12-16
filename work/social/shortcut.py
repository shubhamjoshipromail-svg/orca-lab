"""Does the Pacific template screen recognize a call added to a fixed Norwegian scene?"""
from separate import *
import pandas as pd,joblib,soundfile as sf
from pathlib import Path
from sklearn.metrics import roc_auc_score
base=Path('../../outputs/OrcaLab/units')
m=joblib.load('shape.pkl')
rng=np.random.default_rng(57)
x=np.load('../fjord/61A.npz')['x'].reshape(180,-1)
score=np.load('../fjord/61A.npz.npy')
rows=[];X=[]
def power(y):
 a=np.fft.rfft(y);return np.linalg.norm(a[1100:7200])
for ix in pd.read_csv(base/'predictions.csv').query("site=='RB'").idx:
 v,r=sf.read(base/f'audio/{ix}.wav');v=sg.resample_poly(v,fs,r)
 start=np.clip(np.argmax(abs(v))-10000,0,max(0,len(v)-fs))
 v=v[start:start+fs];v=np.pad(v,(0,fs-len(v)))
 s=int(rng.choice(np.where(score>.7)[0]))+2
 noise=x[s]
 v*=power(noise)/power(v)
 shuffled=np.fft.irfft(np.fft.rfft(v)*np.exp(1j*rng.uniform(-np.pi,np.pi,len(v)//2+1)))
 for db in [-6,0,6]:
  for label,u in [('background',np.zeros_like(v)),('added',v),('scrambled',shuffled)]:
   X.append(describe(noise+u*10**(db/20)));rows.append([ix,s,db,label])
d=pd.DataFrame(rows,columns='clip t db condition'.split())
d['score']=m.predict_proba(X)[:,1]
d.to_csv('shortcut.csv',index=False)
for b,q in d.groupby('db'):
 w=q.pivot(index='clip',columns='condition',values='score')
 print(b,(w>=.8).sum().to_dict(),'paired',np.mean(w.added>w.background),np.mean(w.added>w.scrambled),flush=True)
