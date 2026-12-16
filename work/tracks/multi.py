from localize import *
import soundfile as sf
out=Path('../../outputs/OrcaLab/overlap')
ids=[3,9,12,23,31,65,85]
N=2*fs
def wrap(a):return abs((a+180)%360-180)
def load(i):
 q=[np.load(f'{i}{k}.npz') for k in 'ABCD']
 x=np.stack([v['x'] for v in q],1);p=np.stack([v['pos'] for v in q],1)
 p[:,:,:2]-=p[:,:,:2].mean(1,keepdims=True)
 return x,p
def solutions(x,p):
 y=fft.rfft(x*signal.windows.tukey(N,.1)[:,None],2*N,axis=0)
 y/=np.maximum(abs(y),1e-12);y[:3200]=0;y[34001:]=0
 c=abs(fft.irfft((y[:,I]*y[:,J].conj()).astype('complex64'),axis=0))
 m=np.minimum(N-1,np.ceil((np.linalg.norm(p[I]-p[J],axis=1)+7)/1430*fs)).astype(int)
 l=[];s=[]
 for k,n in enumerate(m):
  v=np.r_[c[-n:,k],c[:n+1,k]];v=v/(np.sqrt(np.mean(v*v))+1e-15)
  ix=signal.find_peaks(v,distance=12,height=4.2)[0]
  if not len(ix):return []
  ix=ix[np.argsort(-v[ix])[:10]]
  l.append(ix-n);s.append(v[ix])
 a=np.array(list(itertools.product(*l[:3])))
 e=a[:,[1,2,2]]-a[:,[0,0,1]]
 err=[];peaks=[];weight=np.prod(list(itertools.product(*s[:3])),axis=1).astype(float)
 for j in range(3):
  z=abs(e[:,j,None]-l[j+3]);h=z.argmin(1);err.append(z.min(1));peaks.append(l[j+3][h]);weight*=s[j+3][h]
 weight[np.max(err,axis=0)>10]=0
 hits=[]
 for idx in np.argsort(-weight)[:20]:
  if weight[idx]**(1/6)<5:break
  lag=np.r_[a[idx],np.array(peaks)[:,idx]]/20
  if abs(lag[3]+lag[5]-lag[4])>.5:continue
  if any(sum(abs(lag-h['lag'])<1.5)>=2 for h in hits):continue
  xy,rms=fit(p,lag);rad=np.linalg.norm(xy);az=np.degrees(np.arctan2(*xy))%360
  if rms>2.5 or not 75<=rad<=3000 or any(wrap(az-h['az'])<15 for h in hits):continue
  h=np.r_[0,-np.rint(lag[:3]*20).astype(int)];h-=min(h)
  n=N-h.max()
  u=np.stack([x[j:j+n,i] for i,j in enumerate(h)])
  _,_,z=signal.stft(u,fs,nperseg=512,noverlap=312,padded=False,boundary=None)
  z=abs(z[:,52:211,:])**2
  shared=np.sort(10*np.log10((z+1e-18)/(np.median(z,axis=1,keepdims=True)+1e-18)),axis=0)[1]
  freq=shared.argmax(0);ok=shared.max(0)>17
  mask=ok[1:]&ok[:-1]&(abs(np.diff(freq))<=4)
  frames=[]
  for seg in np.split(np.arange(len(freq)),np.where(~mask)[0]+1):
   if len(seg)>=8 and np.ptp(freq[seg])>=3:frames.extend(seg)
  b=np.mean(u,axis=0)
  b=signal.sosfilt(signal.butter(4,[1000,8200],fs=fs,btype='bandpass',output='sos'),b)
  hits.append(dict(az=az,radius=rad,rms=rms,peak=weight[idx]**(1/6),lag=lag,frames=len(frames),beam=b))
  if len(hits)==4:break
 return hits
def similarity(a,b):
 x=a['beam'];y=b['beam']
 return float(max(abs(signal.correlate(x,y,method='fft')))/(np.linalg.norm(x)*np.linalg.norm(y)+1e-15))
def analyze(i):
 x,p=load(i);rows=[];pairs=[]
 for shift in [0,1]:
  z=np.stack([np.roll(x[:,k],j*fs*shift) for k,j in enumerate([0,19,47,73])],1)
  for t in range(179):
   hits=solutions(z[t*fs:(t+2)*fs],p[t+1])
   for k,h in enumerate(hits):
    rows.append([i,t,shift,k,h['az'],h['radius'],h['rms'],h['peak'],h['frames'],*h['lag']])
   for a,b in itertools.combinations(range(len(hits)),2):
    u,v=hits[a],hits[b]
    pairs.append([i,t,shift,a,b,wrap(u['az']-v['az']),min(u['frames'],v['frames']),similarity(u,v)])
 pd.DataFrame(rows,columns='id t shift rank az radius rms peak frames ab ac ad bc bd cd'.split()).to_csv(f'multi{i}.csv',index=False)
 pd.DataFrame(pairs,columns='id t shift a b separation minframes similarity'.split()).to_csv(f'pair{i}.csv',index=False)
 print(i,len(rows),len(pairs),flush=True)
if __name__=='__main__':analyze(int(sys.argv[1]))
