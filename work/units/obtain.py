from pathlib import Path
import numpy as np,pandas as pd,requests,io,struct,hashlib,base64,concurrent.futures as cf,time
import soundfile as sf
from scipy.signal import resample_poly
out=Path('../../outputs/OrcaLab/units')
a=pd.read_csv(out.parent/'cadence/timing.csv')
base='https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/'
folders={'EP':'simres/audio/eastpoint/','LK':'smru/audio/lime-kiln/','BP':'vfpa/audio/boundarypass/','RB':'vfpa/audio/straitofgeorgia_globus-robertsbank/'}
cache=Path('crops');cache.mkdir(exist_ok=True)
def fetch(g):
 f=g.file.iloc[0];site=g.site.iloc[0];u=base+folders[site]+f
 dst=cache/(f+'.npz')
 if dst.exists():return
 def get(b=None):
  r=requests.get(u,headers={'Range':'bytes=%d-%d'%b} if b else {},timeout=120);r.raise_for_status()
  if b:assert r.status_code==206 and r.headers['Content-Range'].startswith('bytes %d-'%b[0])
  else:assert base64.b64encode(hashlib.md5(r.content).digest()).decode() in r.headers['x-goog-hash']
  return r.content
 if site in ('EP','LK'):
  path=Path('../flac' if site=='EP' else '../lime',f)
  src=sf.SoundFile(path if path.exists() else io.BytesIO(get()))
  sr=src.samplerate
 else:
  d=get((0,4095));pos=d.index(b'data')+8;fmt,ch,sr,_,step,bits=struct.unpack_from('<HHIIHH',d,20);assert fmt==1 and ch==1
 buf={}
 for ix,r in g.iterrows():
  b=round(sr*r.start);l=max(0,b-sr);e=round(sr*r.end)
  if site in ('EP','LK'):
   src.seek(l);y=src.read(e-l,always_2d=True)[:,0]
  else:y=sf.read(io.BytesIO(get((pos+l*step,pos+e*step-1))),samplerate=sr,channels=1,format='RAW',subtype=f'PCM_{bits}',endian='LITTLE')[0]
  assert len(y)==e-l and np.isfinite(y).all()
  for k,v in [('x',y[b-l:]),('p',y[:b-l])]:
   buf[k+str(ix)]=resample_poly(v,16000,sr).astype('f') if len(v) else np.empty(0,'f')
 np.savez(dst,**buf);print(site,len(g),f,flush=True)
def task(g):
 for i in range(4):
  try:return fetch(g)
  except Exception as e:print('ERROR',g.file.iloc[0],repr(e),flush=True);time.sleep(2+i)
 raise RuntimeError(g.file.iloc[0])
if __name__=='__main__':
 groups=[g for _,g in a.groupby('file')]
 import random;random.Random(41).shuffle(groups)
 with cf.ThreadPoolExecutor(5) as ex:list(ex.map(task,groups))
