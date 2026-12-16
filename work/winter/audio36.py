from scan36 import *
from scipy.signal import spectrogram
from PIL import Image
out=Path('../../outputs/OrcaLab/bearings');out.mkdir(exist_ok=True)
for f,x in clips():
 for g,j in [('A',0),('B',4)]:
  y=x[:,j];sf.write(out/(f+g+'.wav'),y*.82/max(abs(y)),20000)
  F,T,S=spectrogram(y,20000,nperseg=512,noverlap=112)
  S=10*np.log10(1e-18+S)
  z=np.clip((S-np.median(S,axis=1,keepdims=True)+4)/25,0,1)[::-1]
  rgb=np.stack([np.interp(z,[0,.35,.7,1],c) for c in [[4,19,83,255],[18,67,210,209],[32,96,186,108]]],axis=-1)
  Image.fromarray(rgb.astype('uint8')).resize((1200,210)).save(out/(f+g+'.jpg'),quality=88)
