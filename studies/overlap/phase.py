"""Exploratory matched Fourier-magnitude control, applied before interference."""
from analyze import choose,unit,torch,Encoder,np,pd
from pathlib import Path
from prep import spectrum,resample_poly
import sys,hashlib
m=pd.read_csv('marks.csv')
def norm(x):
    x=x.astype('f')
    x-=x.mean()
    return x/np.std(x)
def prepare(root):
    def read(r):
        raw=(root/'uaf-reserve'/f'{r.file}.{r.clip}.pcm').read_bytes()
        assert hashlib.sha256(raw).hexdigest()==r.sha256
        return norm(resample_poly(norm(np.frombuffer(raw,'<i2')[:14400]),2,3))
    def noise(r):
        with np.load(root/'units/crops'/(r.file+'.npz')) as z:
            x=z['p'+str(r.row)][:9600]
        assert hashlib.sha256(x.tobytes()).hexdigest()==r.sha256
        return norm(x)
    bank={r.row:noise(r) for r in pd.read_csv('../swaps/donors.csv').itertuples()}
    bg=np.stack([bank[k] for k in m.LK])
    x=np.stack([read(r) for r in m.itertuples()])
    z=np.fft.rfft(x.astype(float))
    rng=np.random.default_rng(792)
    out=[]
    for j in range(8):
        phase=rng.uniform(0,2*np.pi,z.shape)
        phase[:,[0,-1]]=0
        v=np.fft.irfft(z*np.exp(1j*phase))
        assert np.allclose(abs(np.fft.rfft(v)),abs(z),atol=1e-9)
        out.append([spectrum(norm(u)*.03) for u in v.astype('f')+bg])
    np.savez_compressed('surrogates.npz',spec=np.array(out))
if len(sys.argv)>1:prepare(Path(sys.argv[1]))
model=Encoder()
model.load_state_dict(torch.load('../counter/counter.pt',map_location='cpu',weights_only=True))
model.eval()
@torch.no_grad()
def encode(x):
    return {'counter':unit(torch.cat([model(y) for y in (torch.tensor(x).float()/3).split(64)]).numpy()),'spectrum':unit(x.mean(2))}
q=encode(np.load('query.npz')['spec'])
rows=[]
for j,z in enumerate(np.load('surrogates.npz')['spec']):
    for k,v in encode(z).items():
        for f,g in m.groupby('file'):
            s=q[k][g.index]@v[g.index].T
            rows.append([k,j,f,g.utc_date.iloc[0],(choose(s).trace()+choose(s.T).trace())/2/len(g)])
d=pd.DataFrame(rows,columns=['method','draw','file','day','hit'])
d.to_csv('phase.csv',index=False,float_format='%.10f')
print(d.groupby(['method','draw','day']).hit.mean().groupby(level=[0,1]).mean().groupby(level=0).agg(['min','mean','max']))
