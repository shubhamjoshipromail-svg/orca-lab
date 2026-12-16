import numpy as np
from scipy import signal
from scipy.io import wavfile
from PIL import Image
from pathlib import Path
o=Path('experiments/patches');o.mkdir(exist_ok=True)
d=np.load('experiments/patches.npz')
colors=np.array([[7,20,37],[30,64,95],[28,155,160],[255,197,99],[255,255,242]])
for i,t in zip(d['ids'],d['start']):
 s,x=wavfile.read(f'audio/{i}.wav');l=max(0,min(len(x)-6400,round(t*s)))
 a=x[l:l+6400].astype(float)
 _,_,z=signal.stft(a,s,nperseg=800,noverlap=720)
 db=20*np.log10(abs(z[12:332])+1e-9)
 v=np.clip((db-db.max()+44)/44,0,1)
 Image.fromarray(np.stack([np.interp(v[::-1],np.linspace(0,1,5),c) for c in colors.T],-1).astype('uint8')).resize((320,176)).save(o/f'{i}.jpg',quality=91)
 wavfile.write(o/f'{i}.wav',s,a.astype('int16'))
