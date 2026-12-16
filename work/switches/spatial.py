import numpy as np
from scipy import signal
import soundfile as sf,itertools,pandas as pd
from pathlib import Path
out=Path('../../outputs/OrcaLab/switches')
q=[np.load(k+'.npz') for k in 'ABCD']
p=np.stack([v['pos'] for v in q],1)
x=np.stack([v['x'] for v in q],1)
np.savez_compressed(out/'WhaleSonic.npz',pressure_Pa=x,xyz_m=p,sample_rate=100000)
r=signal.resample_poly(x,1,5,axis=0)
for j,k in enumerate('ABCD'):
 a=signal.sosfilt(signal.butter(4,300,fs=20000,btype='highpass',output='sos'),r[:,j]);sf.write(out/(k+'.wav'),.96*a/max(abs(a)),20000)
pairs=list(itertools.combinations(range(4),2))
D=np.stack([np.linalg.norm(p[:,i]-p[:,j],axis=1) for i,j in pairs],1)
print(D.min(),D.max())
freq=np.fft.rfftfreq(40000,1/20000); rows=[]
for t in range(30):
 X=np.fft.rfft(r[t*20000:(t+1)*20000]*signal.windows.tukey(20000,.25)[:,None],40000,axis=0)
 X/=np.maximum(abs(X),1e-12);X[(freq<800)|(freq>8500)]=0;rows.append(X)
def score(shifts):
 results=[]
 for t in range(30):
  y=np.stack([rows[(t+s)%30][:,i] for i,s in enumerate(shifts)],1)
  lag={}
  for (i,j),d in zip(pairs,D[t]):
   a=np.fft.fftshift(np.fft.irfft(y[:,i]*y[:,j].conj()))
   m=int((d+6)/1430*20000)
   lag[i,j]=(abs(a[20000-m:20001+m]).argmax()-m)/20
  err=[abs(lag[i,j]+lag[j,k]-lag[i,k]) for i,j,k in itertools.combinations(range(4),3)]
  results.append([t,*lag.values(),min(err),max(err)])
 return np.array(results)
s=score([0]*4);print(s[s[:,-2]<2]);pd.DataFrame(s,columns=['second','AB_ms','AC_ms','AD_ms','BC_ms','BD_ms','CD_ms','best_triangle_ms','worst_triangle_ms']).to_csv(out/'delays.csv',index=False)
rng=np.random.default_rng(73)
n=np.array([(score(rng.choice(30,4,replace=False))[:,-2:]<2).sum(0) for i in range(49)])
print('real',(s[:,-2:]<2).sum(0),'control',n.mean(0),n.max(0))
