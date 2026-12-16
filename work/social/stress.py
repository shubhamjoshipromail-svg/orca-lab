from separate import *
import soundfile as sf,pandas as pd
from pathlib import Path
from spatial import delays,phase
from itertools import combinations
rng=np.random.default_rng(81)
def sisdr(y,x):
 q=x*(np.sum(x*y)/np.sum(x*x))
 return 10*np.log10((np.sum(q*q)+1e-12)/(np.sum((y-q)**2)+1e-12))
def band(x):return sg.sosfiltfilt(sg.butter(4,[1100,7200],fs=fs,btype='band',output='sos'),x,axis=0)
q=[np.load(f'../fjord/61{k}.npz') for k in 'ABCD']
P=np.stack([m['pos'] for m in q],1);x=np.stack([m['x'] for m in q],1)
score=np.load('../fjord/61A.npz.npy')
base=Path('../../outputs/OrcaLab/units')
idx=pd.read_csv(base/'predictions.csv').query("site=='RB'").idx.to_numpy()
rows=[]
chosen=rng.choice(idx,60,replace=False)
for j,ix in enumerate(np.setdiff1d(idx,chosen)):
 t=rng.choice(np.where(score>.7)[0])+2
 noise=x[t*fs:(t+1)*fs].astype(float)
 p=P[t];p=p-p.mean(0)
 pos=np.r_[rng.uniform(-500,500,2),-10]
 tau=np.linalg.norm(p-pos,axis=1)/1470
 lag=np.rint((tau-tau.min())*fs).astype(int)
 if lag.max()>11000:continue
 y,r=sf.read(base/f'audio/{ix}.wav')
 y=sg.resample_poly(y,fs,r)
 n=fs-lag.max()-200
 k=np.clip(np.argmax(abs(y))-n//2,0,max(0,len(y)-n));y=y[k:k+n]*sg.windows.tukey(min(len(y),n),.1)
 src=np.stack([np.pad(y,(a+100,fs-a-100-len(y))) for a in lag],1)
 # Independent gains, fractional residual delay, one reflection at each buoy.
 for c in range(4):
  col=src[:,c].copy()
  shifted=np.interp(np.arange(fs)+rng.uniform(-.5,.5),np.arange(fs),col)
  src[:,c]=rng.uniform(.65,1.35)*(shifted-.65*np.roll(shifted,rng.integers(60,600)))
 src*=band(noise).std()/band(src).std()
 lags=np.array([lag[a]-lag[b] for a,b in combinations(range(4),2)])/20
 for db in [-12,-6,0,6]:
  target=src*10**(db/20);mix=noise+target
  detected=delays(phase(mix),p)
  for method,lg in [('known',lags),('estimated',None if detected is None else detected[0])]:
   row=[ix,t,db,method]
   if lg is not None:
    raw,clean,other,h=separate(mix,lg)
    assert np.allclose(raw,clean+other)
    ref=band(target[h[0]+40:h[0]+40+len(raw),0])
    row.extend([np.max(abs(lg-lags)),sisdr(band(raw),ref),sisdr(band(clean),ref)])
   rows.append(row)
d=pd.DataFrame(rows,columns='clip t db mode error_ms original separated'.split())
d['gain']=d.separated-d.original;d.to_csv('stress.csv',index=False)
print(d.groupby(['db','mode']).agg({'clip':'size','gain':['median','count'],'error_ms':lambda s:(s<=2).sum()}))
