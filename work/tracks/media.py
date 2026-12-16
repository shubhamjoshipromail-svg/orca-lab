from evaluate import *
from scipy import signal
import soundfile as sf
import matplotlib.pyplot as plt
import time
for i in ids:
 f=Path(f'{i}C.npz')
 while not f.exists():time.sleep(3)
 x=np.load(f)['x']
 y=signal.sosfilt(signal.butter(4,450,btype='highpass',fs=20000,output='sos'),x)
 sf.write(out/f'{i}.wav',np.tanh(.4*y/(np.quantile(abs(y),.997)+1e-10)),20000)
 for k in range(3):
  _,_,z=signal.spectrogram(y[k*1200000:(k+1)*1200000],20000,nperseg=512,noverlap=312)
  z=10*np.log10(1e-15+z)
  z=z[:230]-np.median(z[:230],axis=1,keepdims=True)
  z=z[:,:5996].reshape(230,-1,4).max(2)
  plt.imsave(out/f'{i}-{k}.jpg',z,origin='lower',cmap='magma',vmin=-3,vmax=34)
 print(i,flush=True)
