import numpy as np,scipy.signal as sg
from scipy.ndimage import gaussian_filter,uniform_filter1d
fs=20000
def separate(seg,lag):
 # Delay trim to common time, with 50 microsecond sample resolution
 h=np.r_[0,-np.rint(np.asarray(lag[:3])*20).astype(int)];h-=h.min()
 n=len(seg)-h.max()-80
 u=np.stack([seg[j+40:j+40+n,i] for i,j in enumerate(h)])
 f,t,S=sg.stft(u,fs,nperseg=512,noverlap=384)
 M=abs(S);eps=max(M.max()*1e-8,1e-12)
 band=(f>850)&(f<8200)
 # spatial phase concentration and shared tonal excess
 relative=M/(np.median(M[:,band,:],axis=1,keepdims=True)+eps)
 shared=np.sort(relative,axis=0)[1]
 coh=abs((S/(M+eps)).mean(0))**2
 mask=np.clip((gaussian_filter(coh,(1,.85))-.24)/.40,0,1)
 mask*=np.clip((shared-1.6)/4,0,1)*band[:,None]
 mask=gaussian_filter(mask,(.6,1.1))
 # Residual is defined relative to A.
 # Delay and sum with a soft spatial postfilter.
 avg=S.mean(0)
 gain=np.clip(gaussian_filter(coh,(2,1.5))*1.2+mask*.2,.55,1.)
 y=sg.istft(avg*gain,fs,nperseg=512,noverlap=384)[1][:n]
 return u[0],y,u[0]-y,h
def describe(x):
 # Tonal shape, normalized to reduce recorder shortcuts
 f,t,S=sg.stft(x,fs,nperseg=512,noverlap=312,boundary=None,padded=False)
 s=abs(S[28:180]);p=s.max(0);ix=np.where(p>p.max()*.12)[0]
 if len(ix)<5:return np.zeros(21)
 peak=s.argmax(0);bins=peak[ix]
 step=abs(np.diff(bins))[np.diff(ix)==1]
 if not len(step):step=np.array([100])
 norm=s[:,ix]/(s[:,ix].sum(0)+1e-12)
 return np.r_[np.histogram(bins,bins=np.arange(0,161,16))[0]/len(ix),np.percentile(bins,[10,50,90]),np.percentile(step,[25,50,75]),np.mean(step<=3),np.mean(step>10),np.std(bins),np.median(norm.max(0)),np.median((norm**2).sum(0))]
