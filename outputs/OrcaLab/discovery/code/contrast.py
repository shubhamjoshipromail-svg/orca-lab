from pathlib import Path
import numpy as np,pandas as pd,soundfile as sf,sys
from scipy import signal,ndimage
def measure(x,s,shift=0):
 f,t,z=signal.stft(x,s,nperseg=800,noverlap=600)
 t=(t-.15-shift)/(len(x)/s-.3)
 p=20*np.log10(abs(z)+1e-10)
 p=ndimage.gaussian_filter(p,(.55,1.5))
 # strength of the most prominent ridge in a band relative to its local spectral background
 def ridge(l,h):
  b=p[(f>=l)&(f<h)]
  return b.max(0)-np.median(b,axis=0)
 low=ridge(400,1100);high=ridge(1800,4100)
 def parts(x):return [np.median(x[(t>=a)&(t<b)]) for a,b in [(.25,.55),(.75,.95)]]
 l,m=parts(low);h,j=parts(high)
 return [m-l-(j-h),l,m,h,j]
def run(site):
 d=pd.read_csv('manifest.csv').query('site==@site').copy()
 vals=[]
 for r in d.itertuples():
  x,s=sf.read(f'audio/{r.id}.wav')
  vals.append(measure(x,s)+[measure(x,s,k)[0] for k in [-.08,.08]])
 d[['change','early_low','late_low','early_high','late_high','minus80','plus80']]=vals
 d.to_csv(site+'_effects.csv',index=False)
 a=d[d.label=='S01']
 print(a.groupby('date').change.agg(['size','median','mean',lambda x:(x>0).mean()]))
 print(a.iloc[:,-7:].median(),d.groupby('label').change.agg(['size','median']))
 print(a.change.describe())
if __name__=='__main__':run(sys.argv[1])
