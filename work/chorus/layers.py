import soundfile as sf,numpy as np
from scipy import signal,ndimage
from pathlib import Path
O=Path('../../outputs/OrcaLab/chorus')
x,s=sf.read(O/'bout.wav')
f,t,z=signal.stft(x,s,nperseg=768,noverlap=576)
a=np.abs(z);bed=np.minimum(a,np.quantile(a,.25,axis=1,keepdims=True))
tone=ndimage.median_filter(a,(1,11));pulse=ndimage.median_filter(a,(23,1))
w=(tone**2)/(tone**2+pulse**2+1e-16);b=bed/(a+1e-16);y=np.zeros(len(x))
for name,q in [('sustained',w*(1-b)),('transients',(1-w)*(1-b)),('bed',b)]:
 v=signal.istft(z*q,s,nperseg=768,noverlap=576)[1][:len(x)];y+=v
 sf.write(O/(name+'.wav'),v,s,subtype='PCM_16')
print(np.max(abs(y-x)))
