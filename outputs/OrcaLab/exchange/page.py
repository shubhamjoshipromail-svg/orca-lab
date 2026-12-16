from pathlib import Path
from PIL import Image
import numpy as np, soundfile as sf,pandas as pd,json
from scipy import signal
z=pd.read_csv('measurements.csv')
w=z[z['mode']=='raw'].copy()
w['mixed']=w.id.map(z[z['mode']=='mix'].set_index('id')['shift'])
w['gap']=w.id.map(z[z['mode']=='gap'].set_index('id')['shift'])
Path('plots').mkdir(exist_ok=True)
for k in w.id:
 x,s=sf.read('audio/'+k+'.wav')
 f,t,y=signal.stft(x,s,nperseg=800,noverlap=720)
 m=(f>=0)&(f<=5000)
 p=20*np.log10(abs(y[m][::-1])+1e-7)
 q=np.clip((p-np.percentile(p,99.8)+50)/52,0,1)
 pal=np.array([[5,17,33],[13,39,61],[26,82,104],[50,165,169],[163,237,200],[255,223,130],[255,249,219]])
 Image.fromarray(np.uint8(np.stack([np.interp(q,np.linspace(0,1,len(pal)),c) for c in pal.T],axis=2))).save('plots/'+k+'.png')
Path('calls.js').write_text('const calls='+w.to_json(orient='records',double_precision=5))
