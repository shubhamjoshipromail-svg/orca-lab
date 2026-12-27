"""Extract non-overlapping background candidates from non-KW DFO files."""
from pathlib import Path
import sys,io,hashlib,base64,requests
sys.path.insert(0,'../ssl2')
from prep import spectrum,resample_poly,np
import pandas as pd,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
base='https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/'
p=Path(sys.argv[1])
if not p.exists():
    a=requests.get(base+'Annotations.csv',timeout=120)
    a.raise_for_status()
    p.write_bytes(a.content)
d=pd.read_csv(p,low_memory=False)
d=d[d.Provider=='DFO_CRP']
dates=set(pd.read_csv('../ssl2/training.csv').day)
def extract(pair):
    f,g=pair
    src='dfo_crp/audio/'+g.Dataset.iloc[0].lower()+'/'+f
    try:
        a=requests.get(base+src,timeout=60)
        a.raise_for_status()
        assert base64.b64encode(hashlib.md5(a.content).digest()).decode() in a.headers['x-goog-hash']
        x,s=sf.read(io.BytesIO(a.content),always_2d=True,dtype='float32')
        out=[]
        for t in np.linspace(2,len(x)/s-2,60):
            if ((g.FileBeginSec<t+1.6)&(g.FileEndSec>t-1)).any(): continue
            i=round(t*s)
            v=resample_poly(x[i:i+round(.6*s),0],16000,s)[:9600]
            if len(v)==9600 and np.std(v)>1e-8:
                out.append(([src,g.UTC.iloc[0][:10],i,s,hashlib.sha256(v.tobytes()).hexdigest()],spectrum(v)))
            if len(out)==16:break
        return out
    except Exception as e:
        print(f,str(e)[:80],flush=True)
        return []
groups=[(f,g) for f,g in d.groupby('Soundfile') if g.KW.eq(0).all() and g.FileOk.eq(True).all() and set(g.UTC.str[:10])<=dates]
print('eligible',len(groups),flush=True)
rng=np.random.default_rng(76)
rng.shuffle(groups)
groups.sort(key=lambda item:item[1].Dataset.iloc[0])
chosen=[]
for site in sorted(d.Dataset.unique()):
    chosen.extend([v for v in groups if v[1].Dataset.iloc[0]==site][:96])
with ThreadPoolExecutor(8) as pool:
    rows,values=zip(*(item for batch in pool.map(extract,chosen) for item in batch))
pd.DataFrame(rows,columns=['source','day','start','rate','sha256']).to_csv('ocean.csv',index=False)
np.savez_compressed('ocean.npz',x=values)
print(len(rows))
