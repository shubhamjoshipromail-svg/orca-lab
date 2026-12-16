import numpy as np,pandas as pd, soundfile as sf, onnxruntime as ort, time
from pathlib import Path
from scipy import signal
from PIL import Image
out=Path('../outputs/OrcaLab');out.mkdir(exist_ok=True)
for p in ['audio','plots']: (out/p).mkdir(exist_ok=True)
Path('arrays').mkdir(exist_ok=True)
df=pd.read_csv('../outputs/srkw_candidates.csv').query("Provider=='OrcaSound'").reset_index(drop=True)
df['id']=df.index+1
keys=['Soundfile','FileBeginSec','FileEndSec']
df['canonical']=df.groupby(keys).id.transform('min')
df.to_csv(out/'annotations.csv',index=False)
df=df.drop_duplicates(keys)
o=ort.SessionOptions();o.intra_op_num_threads=4
model=ort.InferenceSession('perch.onnx',o,providers=['CPUExecutionProvider'])
colors=np.array([[7,20,37],[30,64,95],[28,155,160],[255,197,99],[255,255,242]])
def process(path,rows):
 y,s=sf.read(path,dtype='float32',always_2d=True);y=y.mean(1)
 assert s>=16600 and np.isfinite(y).all()
 a=rows.FileBeginSec.to_numpy();b=rows.FileEndSec.to_numpy()
 for r in rows.itertuples():
  i=r.id;dst=Path(f'arrays/{i}.npz')
  if dst.exists():continue
  l,h=round(s*r.FileBeginSec),round(s*r.FileEndSec)
  x=y[l:h]
  assert len(x)>0
  overlap=int(((a<r.FileEndSec)&(b>r.FileBeginSec)).sum()-1)
  bg=np.r_[y[max(0,l-s):l],y[h:h+s]]
  contrast=10*np.log10((np.mean(x*x)+1e-12)/((np.mean(bg*bg) if len(bg) else 0)+1e-12))
  z=signal.resample_poly(x,20000,s)
  f,t,p=signal.spectrogram(z,20000,nperseg=800,noverlap=700,window='hann')
  p=p[12:332].astype(float)
  db=10*np.log10(p+1e-18)
  img=np.clip((db-db.max()+60)/60,0,1)
  im=Image.fromarray(np.stack([np.interp(img[::-1],np.linspace(0,1,5),c) for c in colors.T],-1).astype('uint8'))
  im.resize((480,200)).save(out/f'plots/{i}.jpg',quality=87)
  bands=p.reshape(80,4,-1).mean(1)
  v=np.maximum(np.log1p(bands/(np.percentile(bands,20,axis=1,keepdims=True)+1e-18))-2,0)
  acoustic=np.stack([u.mean(1) for u in np.array_split(v,24,axis=1)]).ravel()
  sf.write(out/f'audio/{i}.wav',z*(.84/max(abs(z).max(),1e-8)),20000)
  w=signal.resample_poly(x,32000,s)
  n=int(np.ceil(len(w)/160000));pad=n*160000-len(w)
  w=np.pad(w,(pad//2,pad-pad//2)).reshape(n,-1)
  perch=model.run(None,{'inputs':w})[0].mean(0)
  peak=f[12:332][p.mean(1).argmax()]
  np.savez(dst,perch=perch,acoustic=acoustic.astype('f'),stats=[s,len(x)/s,contrast,overlap,int(h>len(y)),np.mean(abs(x)>=.999),peak,np.sqrt(np.mean(x*x))])
groups=dict(list(df.groupby('Soundfile')))
while groups:
 for name in list(groups):
  path=Path('wav',name)
  if path.exists():
   process(path,groups.pop(name));print(len(groups),name,flush=True)
 if groups:time.sleep(2)
