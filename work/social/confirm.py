# Frequency-specific agreement at the estimated lag, strongest physical peak only.
from process import read
from spatial import I,J
from scipy import fft,signal
import pandas as pd,numpy as np,zipfile,io
z=zipfile.ZipFile('FjordSignals.zip')
rows=[]
for i,g in pd.read_csv('waveforms.csv').groupby('id'):
 pos=np.stack([np.load(io.BytesIO(z.read(str(i)+k+'.npy'))) for k in 'ABCD'],1)
 for r in g.itertuples():
  if r.shift:continue
  x=read(z,r.name);p=pos[r.t]
  h=fft.rfft(x*signal.windows.tukey(20000,.1)[:,None],40000,axis=0)
  h/=np.maximum(abs(h),1e-9)
  lag=np.array([r.ab,r.ac,r.ad,r.bc,r.bd,r.cd])
  L=np.minimum(19999,np.ceil((np.linalg.norm(p[I]-p[J],axis=1)+6)*20000/1430)).astype(int)
  row=[r.name]
  for a,b in [(1200,3500),(3500,8000)]:
   y=h.copy();y[:a*2]=0;y[b*2:]=0
   c=abs(fft.irfft(y[:,I]*y[:,J].conj(),axis=0))
   ans=[]
   for j,m in enumerate(L):
    v=np.r_[c[-m:,j],c[:m+1,j]]
    ans.append(int(abs((v.argmax()-m)/20-lag[j])<2 and v.max()>6*np.median(v)))
   row.append(sum(ans))
  rows.append(row)
d=pd.DataFrame(rows,columns='name low high'.split());d.to_csv('bands.csv',index=False)
print(pd.crosstab(d.low,d.high))
