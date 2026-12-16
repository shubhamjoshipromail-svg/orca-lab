from pathlib import Path
import numpy as np
from scipy import signal,ndimage
from scipy.io import wavfile
from PIL import Image
out=Path('../outputs/OrcaLab')
(out/'detail').mkdir(exist_ok=True)
colors=np.array([[7,20,37],[30,64,95],[28,155,160],[255,197,99],[255,255,242]])
for path in (out/'audio').glob('*.wav'):
 dest=out/f'detail/{path.stem}.jpg'
 if dest.exists():continue
 s,x=wavfile.read(path)
 f,t,p=signal.spectrogram(x.astype('f'),s,nperseg=800,noverlap=700,window='hann')
 p=p[12:332]
 log=10*np.log10(p+1e-12)
 detail=ndimage.gaussian_filter(log,(.65,1.7))
 detail-=np.median(detail,axis=1,keepdims=True)
 img=np.clip((detail-1)/19,0,1)
 im=Image.fromarray(np.stack([np.interp(img[::-1],np.linspace(0,1,5),c) for c in colors.T],-1).astype('uint8'))
 im.resize((480,200)).save(dest,quality=88)
