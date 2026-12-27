"""Recreate exact mixtures from the previous archive and embed using AVES2."""
import sys,hashlib,os
from pathlib import Path
import pandas as pd
from prep import spectrum,np
sys.path.insert(0,str(Path('../swaps').resolve()))
from tonal import proxy
root=Path(sys.argv[1] if len(sys.argv)>1 else '../..').resolve()
def unit(x):
    return (x/np.sqrt(np.mean(x.astype(float)**2))).astype('f')
def read(row,kind):
    with np.load(root/'work/units/crops'/(row.file+'.npz')) as data:
        x=data[kind+str(row.row)]
    start=0 if kind=='p' else (len(x)-9600)//2
    x=x[start:start+9600]
    assert hashlib.sha256(x.tobytes()).hexdigest()==row.sha256
    return x
q=pd.read_csv('../swaps/queries.csv')
d=pd.read_csv('../swaps/donors.csv')
donors={r.row:read(r,'p') for r in d.itertuples()}
calls=[read(r,'x') for r in q.itertuples()]
conds={'donor':list(donors.values())}
for name,fg in [('field',calls),('proxy',[proxy(x) for x in calls])]:
    conds[name]=fg
    for site in ['BP','LK']:
        conds[name+site]=[unit(x)+unit(donors[i]) for x,i in zip(fg,q[site])]
clips={k:np.stack([unit(v)*.03 for v in vs]) for k,vs in conds.items()}
np.savez_compressed('test.npz',**{k:np.stack([spectrum(v) for v in vs]) for k,vs in clips.items()})
import torch
folder=Path('../../outputs/OrcaLab/discovery').resolve()
sys.path.insert(0,str(folder/'code'))
here=Path.cwd()
os.chdir(folder)
import bench
bench.w=root/'work'
assert hashlib.sha256((bench.w/'av.safetensors').read_bytes()).hexdigest()=='e34db5a8951f28f4d90cb06b396f4a4e716dd79e48a54e672017d832804868d7'
with torch.inference_mode():
    x=bench.aves(np.concatenate(list(clips.values())))
assert x.shape==(1458,1280)
np.savez_compressed(here/'aves.npz',**dict(zip(clips,np.split(x,np.cumsum([len(v) for v in clips.values()])[:-1]))))
