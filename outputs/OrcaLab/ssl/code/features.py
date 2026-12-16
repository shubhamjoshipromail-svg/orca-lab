import numpy as np
from scipy import signal
def spect(x,s):
 y=signal.resample_poly(x,16000,s).astype('f')
 _,_,z=signal.stft(y,16000,nperseg=512,noverlap=352,nfft=512)
 a=(abs(z[8:248])**2).reshape(80,3,-1).mean(1)
 # 80 frequency bands, 10 ms frames. Normalize power before adding noise.
 return a/max(1e-14,a.mean())
def window(a,n=128):
 if a.shape[1]<n:
  a=np.pad(a,((0,0),(0,n-a.shape[1])),mode='reflect')
 mid=(a.shape[1]-n)//2
 return a[:,mid:mid+n]
