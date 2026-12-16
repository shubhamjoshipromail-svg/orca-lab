import numpy as np
from scipy import signal,ndimage
def acoustic(x,s):
 # One 0.5 s example per row. Only use the current sample interval.
 y=signal.resample_poly(x,16000,s,axis=1)
 v=np.lib.stride_tricks.sliding_window_view(y,640,axis=1)[:,::320,:]
 spec=20*np.log10(1e-10+abs(np.fft.rfft(v*np.hanning(640))))
 spec=ndimage.gaussian_filter(spec,(0,0,0.65))
 res=[]
 for l,h in [(400,1100),(1100,1800),(1800,4100),(4100,6500)]:
  a=spec[:,:,l//25:h//25]
  b=a-np.median(a,axis=2,keepdims=True)
  amp=b.max(2)
  res.extend([amp.mean(1),amp.std(1),np.mean(amp>12,1),np.mean(np.abs(np.diff(b.argmax(2),axis=1))<=2,1),np.mean(b>10,(1,2)),np.std(b.mean(1),1),np.mean(np.std(b,axis=1),1)])
 return np.stack(res,axis=1)
def prob(x,w):
 from scipy.special import expit
 return expit(x@w[:-1]+w[-1])
