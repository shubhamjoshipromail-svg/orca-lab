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
 if ((weight>=.7*weight[idx])&(np.max(abs(a-a[idx]),axis=1)>40)).any():return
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
import csv,os
def search(i,x,P,path,shift):
 sh=np.array([0,19,47,73])*shift
 n=len(P);count=np.zeros(6,int)
 with open(path,'w') as out:
  w=csv.writer(out);w.writerow('id t shift x y az dist rms sens weight frames contrast ux uy uncertainty ab ac ad bc bd cd'.split())
  for t in range(n):
   count[0]+=1
   ix=(t+sh)%n
   p=P[ix,np.arange(4)].copy()
   if not np.isfinite(p).all():continue
   center=p[:,:2].mean(0);p[:,:2]-=center
   seg=np.stack([x[k][s*fs:(s+1)*fs] for k,s in enumerate(ix)],1)
   seg[-40:]=0;seg[:40]=0
   ans=delays(phase(seg),p)
   if ans is None:continue
   count[1]+=1
   lag,weight=ans
   tone,con=tonal(seg,lag)
   if tone<10:continue
   count[2]+=1
   xy,err=fit(p,lag)
   if err>2.5:continue
   count[3]+=1
   dist=np.linalg.norm(xy)
   if not 75<=dist<=3000:continue
   count[4]+=1
   ang=lambda a:float(np.degrees(np.arctan2(*a))%360)
   alt=[fit(p,lag,z,v)[0] for z,v in [(-50,1.46),(-2,1.48)]]
   delta=max(abs((ang(vec)-ang(xy)+180)%360-180) for vec in alt)
   if delta>10:continue
   count[5]+=1
   w.writerow([i,t,shift,*(xy+center),ang(xy),dist,err,delta,weight,tone,con,*xy,max(np.linalg.norm(q-xy) for q in alt),*lag])
 return count.tolist()
def stream(i):
 x=[np.load(str(i)+k+'.audio.npy',mmap_mode='r') for k in 'ABCD']
 stamps=np.stack([np.load(str(i)+k+'.stamp.npy') for k in 'ABCD'])
 assert (stamps==stamps[0]).all()
 P=np.stack([np.load(str(i)+k+'.npy') for k in 'ABCD'],1)
 assert P.shape==(1500,4,3) and all(len(m)==30000000 for m in x)
 print('SCANNED',i,stamps[0,0],*[search(i,x,P,f'scan{i}-{s}.csv',s) for s in [0,1]],flush=True)
if __name__=='__main__':
 for i in sys.argv[1:]:stream(i)
