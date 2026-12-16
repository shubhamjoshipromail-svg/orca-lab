"""7-channel development diagnostic. No labels or encounter outcomes."""
from calibration import *
from scipy.signal import find_peaks,windows
from scipy.fft import rfft,irfft
from itertools import combinations
def edges(y,indices):
 n=len(y)
 a=rfft(y*windows.tukey(n,.15)[:,None],n*2,axis=0)
 a/=np.maximum(np.abs(a),1e-9)
 freq=np.arange(n+1)*10000/n
 a[(freq<1200)|(freq>8200),:]=0
 E={}
 for i,j in indices:
  L=int((np.linalg.norm(P[j]-P[i])/1430+.03)*20000)
  c=np.abs(irfft(a[:,j]*a[:,i].conj()))
  z=np.r_[c[-L:],c[:L+1]]
  l=find_peaks(z,height=6*np.median(z),distance=80)[0]
  E[i,j]=(l[np.argsort(-z[l])[:3]]-L)/20000
 return E
train=list(combinations(fit,2));valid=[(i,j) for j in hold for i in fit]
grid=np.array(np.meshgrid(np.arange(3200,8500,10),np.arange(-3200,600,10))).reshape(2,-1).T
def times(x):return np.linalg.norm(np.c_[x,np.full(len(x),-15)][:,None,:]-P[None,:,:],axis=2)/1470
tg=times(grid)
def distances(t,E):
 return np.array([np.minimum.reduce([np.abs(t[...,j]-t[...,i]-lag) for lag in peaks]) if len(peaks) else np.full(t.shape[:-1],1.) for (i,j),peaks in E.items()])
def candidate(y):
 sub=y.copy();sub[:,hold]=0
 E=edges(sub,train)
 d=distances(tg,E)
 support=(d<=.012).sum(0)
 if support.max()<7:return None
 idx=np.argmin((np.minimum(d,.012)**2).sum(0)+(10-support))
 return grid[idx],int(support[idx])
def support(y,q):
 d=distances(times(q[None,:]),edges(y,valid)).reshape(2,5)
 return (d<=.012).sum(1)
if __name__=='__main__':
 with open('natural.csv','w') as f:
  w=csv.writer(f);w.writerow('file second x y fit A3 B3 offsetA offsetB'.split())
  for path in sorted(Path('.').glob('2023-12-*.npz')):
   if path.stem in names:continue
   y=np.load(path)['x']
   for t in range(0,25,3):
    a=y[t*20000:(t+6)*20000]
    ans=candidate(a)
    if ans is None:w.writerow([path.stem,t,'','',0,0,0,0,0]);continue
    q,n=ans;b=a.copy();k=(t+12)%25;b[:,hold]=y[k*20000:(k+6)*20000,hold]
    w.writerow([path.stem,t,*q,n,*support(a,q),*support(b,q)])
