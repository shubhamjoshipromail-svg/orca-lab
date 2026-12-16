from separate import *
import pandas as pd,io,zipfile,joblib,soundfile as sf
from pathlib import Path
def read(z,name):
 return sf.read(io.BytesIO(z.read(name+'.flac')),dtype='float32')[0]
def generate():
 z=zipfile.ZipFile('FjordSignals.zip');files=[n for n in z.namelist() if n.startswith('scan') and n.endswith('.csv')]
 assert len(files)==10
 d=pd.concat([pd.read_csv(z.open(n)) for n in files],ignore_index=True)
 d['name']=[f'{r.id}-{r.shift}-{r.t}' for r in d.itertuples()]
 d=d.merge(pd.read_csv(z.open('signals.csv')),on='name',validate='1:1')
 assert len(d)==len([n for n in z.namelist() if n.endswith('.flac')])
 feats=[];sep=[];audio=Path('layers');audio.mkdir(exist_ok=True)
 for r in d.itertuples():
  x=read(z,r.name)
  assert x.shape==(20000,4) and np.isfinite(x).all()
  raw,y,res,h=separate(x,[r.ab,r.ac,r.ad])
  assert np.max(abs(raw-y-res))<1e-6
  # Features from unmasked hydrophones only. Never treat filtering as class evidence.
  feats.extend(describe(v) for v in x.T)
  sep.append([len(raw)/fs,10*np.log10(np.mean(y*y)/np.mean(raw*raw)+1e-15),int(h[0])+40])
  sf.write(audio/(r.name+'.flac'),np.stack([raw,y,res],1)*.4,fs,subtype='PCM_24')
 m=joblib.load('shape.pkl')
 pred=m.predict_proba(np.array(feats))[:,1].reshape(-1,4)
 d[['duration','target_db','sample_offset']]=sep
 d[['shapeA','shapeB','shapeC','shapeD']]=pred
 d['shape_score']=np.median(pred,1)
 d.to_csv('waveforms.csv',index=False);print(d.groupby(['id','shift']).shape_score.agg(['count','median','max']))
if __name__=='__main__':generate()
