import numpy as np
from scipy.signal import stft,istft

def proxy(x):
    f,t,z=stft(x,16000,nperseg=512,noverlap=384)
    a=np.abs(z)
    mask=(a>np.roll(a,1,axis=0))&(a>np.roll(a,-1,axis=0))&(f[:,None]>=300)&(f[:,None]<=6200)
    peaks=np.argsort(-a*mask,axis=0)[:3]
    keep=np.zeros_like(mask)
    keep[peaks,np.arange(len(t))]=True
    keep &= mask
    return istft(z*keep,16000,nperseg=512,noverlap=384)[1][:len(x)]

