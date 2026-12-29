"""Supplementary donor sensitivity. Regenerate waveforms from local source caches."""
from pathlib import Path
import sys
sys.path.insert(0,'../ssl2')
from learn import torch,Encoder,np
from prep import spectrum,resample_poly
import pandas as pd
from analyze import unit,choose
root=Path(sys.argv[1])
m=pd.read_csv('marks.csv')
bank=pd.read_csv('../swaps/donors.csv')
def norm(x):
    x=x.astype('f')
    x-=x.mean()
    return x/np.sqrt(np.mean(x*x))
def get(r):
    raw=(root/'uaf-reserve'/f'{r.file}.{r.clip}.pcm').read_bytes()
    x=np.frombuffer(raw,'<i2')
    return [norm(resample_poly(norm(z),2,3)) for z in (x[:14400],x[-14400:])]
a,b=np.stack([get(r) for r in m.itertuples()]).transpose(1,0,2)
noise={}
for r in bank.itertuples():
    with np.load(root/'units/crops'/(r.file+'.npz')) as f:
        noise[r.row]=norm(f['p'+str(r.row)][:9600])
model=Encoder()
model.load_state_dict(torch.load('../counter/counter.pt',weights_only=True,map_location='cpu'))
model.eval()
@torch.no_grad()
def vec(x):
    z=np.stack([spectrum(norm(v)*.03) for v in x])
    return unit(torch.cat([model(v) for v in (torch.tensor(z).float()/3).split(64)]).numpy()),unit(z.mean(2))
idx=m.groupby('file',sort=True).ngroup().values
groups=list(m.groupby('file'))
rows=[]
rng=np.random.default_rng(82)
for trial in range(17):
    def mix(site):
        keys=bank[bank.site==site].row.values
        keys=rng.choice(keys,len(groups)) if trial else np.resize(keys,len(groups))
        return np.stack([noise[i] for i in keys])[idx]
    u,v=mix('BP'),mix('LK')
    if trial%2:u,v=v,u
    features=vec(np.concatenate([a+u,a+v,b+v]))
    for label,z in zip(['counter','spectrum'],features):
        query,same,last=np.split(z,3)
        for f,g in groups:
            ix=g.index
            def score(y):
                h=query[ix]@y[ix].T
                return ((choose(h).trace()+choose(h.T).trace())/2-1)/(len(ix)-1)
            rows.append([trial,label,f,g.utc_date.iloc[0],score(same),score(last)])
    print(trial,flush=True)
pd.DataFrame(rows,columns=['trial','method','file','day','same','last']).to_csv('donor_draws.csv',index=False,float_format='%.10f')
