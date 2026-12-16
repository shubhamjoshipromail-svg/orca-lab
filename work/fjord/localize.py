import itertools,numpy as np,pandas as pd,sys
from scipy import signal,fft
from scipy.optimize import least_squares
from scipy.ndimage import maximum_filter1d
from pathlib import Path
I,J=np.array(list(itertools.combinations(range(4),2))).T
fs=20000
def phase(x):
 y=fft.rfft(x*signal.windows.tukey(len(x),.08)[:,None],2*fs,axis=0)
 y/=np.maximum(abs(y),1e-12)
 y[:1600]=0;y[17001:]=0
 return y.astype('complex64')
def delays(y,p):
 c=abs(fft.irfft(y[:,I]*y[:,J].conj(),axis=0))
 m=np.minimum(fs-1,np.ceil((np.linalg.norm(p[I]-p[J],axis=1)+6)/1430*fs)).astype(int)
 l=[];s=[]
 for k,n in enumerate(m):
  v=np.r_[c[-n:,k],c[:n+1,k]]
  ix=signal.find_peaks(v,distance=16,height=4.2*np.std(np.r_[c[:1800,k],c[-1800:,k]]))[0]
  if not len(ix):return
  ix=ix[np.argsort(-v[ix])[:4]]
  l.append(ix-n);s.append(v[ix]/max(v[ix]))
 a=np.array(list(itertools.product(*l[:3])))
 e=a[:,[1,2,2]]-a[:,[0,0,1]]
 err=[];peaks=[];weight=np.prod(list(itertools.product(*s[:3])),axis=1)
 for j in range(3):
  z=abs(e[:,j,None]-l[j+3]);h=z.argmin(1);err.append(z.min(1));peaks.append(l[j+3][h]);weight*=s[j+3][h]
 err=np.max(err,axis=0)
 weight[err>16]=0
 if weight.max()<.23:return
 idx=weight.argmax()
 lag=np.r_[a[idx],np.array(peaks)[:,idx]]/20
 if max(abs(lag[3]+lag[5]-lag[4]),err[idx]/20)>.8:return
 return lag,weight[idx]
def fit(p,lag,z=-15,v=1.47):
 def residual(x):
  r=np.linalg.norm(p-[*x,z],axis=1)
  return (r[I]-r[J])/v-lag
 start=np.linalg.lstsq(p[J,:2]-p[I,:2],lag*v,rcond=None)[0]
 f=min((least_squares(residual,np.clip(x,-3999,3999),bounds=(-4000,4000),max_nfev=35) for x in [start*600,[0,0]]),key=lambda f:f.cost)
 return f.x,np.sqrt(f.cost/3)
def tonal(x,lag):
 # Compare aligned spectrogram ridges at the same frequency on at least 3 buoys.
 h=np.r_[0,-np.rint(lag[:3]*20).astype(int)];h-=min(h)
 n=fs-h.max()
 if n<4000:return 0,0
 u=np.stack([x[j:j+n,i] for i,j in enumerate(h)])
 _,_,z=signal.stft(u,fs,nperseg=512,noverlap=312,padded=False,boundary=None)
 z=abs(z[:,30:211,:])**2
 contrast=10*np.log10((z+1e-18)/(np.median(z,axis=1,keepdims=True)+1e-18))
 shared=np.sort(contrast,axis=0)[1]
 peak=shared.max(0);freq=shared.argmax(0)
 ok=(peak>17)
 contiguous=ok[1:]&ok[:-1]&(abs(np.diff(freq))<=4)
 return int(contiguous.sum()),round(float(np.median(peak)),2)
def run(i,x,pos,ctrl=0):
 out=[]
 for t in range(len(pos)):
  seg=x[t*fs:(t+1)*fs].copy();seg[-40:]=0
  if ctrl:seg=np.stack([x[((t+shift)%len(pos))*fs:((t+shift)%len(pos)+1)*fs,j] for j,shift in enumerate([0,19,47,73])],1)
  seg[-40:]=0; p=pos[t].copy();p[:,:2]-=p[:,:2].mean(0)
  ans=delays(phase(seg),p)
  if ans is None:continue
  lag,w=ans;xy,err=fit(p,lag)
  if err>2.5:continue
  ang=lambda a:float(np.degrees(np.arctan2(a[0],a[1]))%360)
  az=ang(xy)
  delta=max(abs((ang(fit(p,lag,z,v)[0])-az+180)%360-180) for z,v in [(-50,1.46),(-2,1.48)])
  tone,contrast=tonal(seg,lag)
  out.append([i,t,ctrl,*xy,az,np.linalg.norm(xy),err,delta,w,tone,contrast,*lag])
 return pd.DataFrame(out,columns='id second shift x y azimuth range_m rms_ms sensitivity_deg strength tone_frames contrast ab ac ad bc bd cd'.split())
def process(i):
 q=[np.load(f'{i}{k}.npz') for k in 'ABCD']
 assert len({str(m['tm']) for m in q})==1
 x=np.stack([v['x'] for v in q],1);p=np.stack([v['pos'] for v in q],1)
 d=pd.concat([run(i,x,p,s) for s in [0,1]])
 print(i,len(d),len(d[d.tone_frames>=10]),d['shift'].sum())
 d.to_csv(f'sources{i}.csv',index=False)
if __name__=='__main__':
 for i in sys.argv[1:]:process(i)
