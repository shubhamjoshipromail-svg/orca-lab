"""Post hoc control. Replay disjoint matching without any added backgrounds."""
import sys,hashlib
from pathlib import Path
import pandas as pd
from analyze import Encoder,torch,np,unit,choose
def prepare(root):
    from prep import resample_poly,spectrum
    import onnxruntime as ort
    def norm(x):
        x=x.astype('f')
        x-=x.mean()
        return x/np.sqrt((x*x).mean())
    def read(r):
        raw=(root/'uaf-reserve'/f'{r.file}.{r.clip}.pcm').read_bytes()
        assert hashlib.sha256(raw).hexdigest()==r.sha256
        x=np.frombuffer(raw,'<i2')
        return [norm(resample_poly(norm(v),2,3))*.03 for v in (x[:14400],x[-14400:])]
    x=np.vstack([read(r) for r in m.itertuples()])
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=4
    p=ort.InferenceSession(str(root/'perch.onnx'),opt,providers=['CPUExecutionProvider'])
    out=[]
    for j in range(0,len(x),8):
        u=resample_poly(x[j:j+8],2,1,axis=1)
        out.append(p.run(None,{'inputs':np.pad(u,((0,0),(70400,70400)))})[0])
    np.savez_compressed('natural.npz',perch=np.vstack(out),spec=np.stack([spectrum(v) for v in x]))
m=pd.read_csv('marks.csv')
if len(sys.argv)>1:prepare(Path(sys.argv[1]))
data=np.load('natural.npz')
features={'spectrum':data['spec'].mean(2),'perch':data['perch']}
with torch.no_grad():
    for method,path in [('counter','../counter/counter.pt'),('full','../ssl2/full.pt')]:
        model=Encoder()
        model.load_state_dict(torch.load(path,weights_only=True,map_location='cpu'))
        model.eval()
        features[method]=torch.cat([model(v) for v in (torch.tensor(data['spec']).float()/3).split(64)]).numpy()
rows=[]
for k,z in features.items():
    a,b=unit(z)[::2],unit(z)[1::2]
    for f,g in m.groupby('file'):
        s=a[g.index]@b[g.index].T
        hit=(choose(s).trace()+choose(s.T).trace())/(2*len(g))
        rows.append([k,f,g.utc_date.iloc[0],hit])
r=pd.DataFrame(rows,columns=['method','file','day','hit'])
r.to_csv('natural.csv',index=False,float_format='%.10f')
print(r.groupby(['method','day']).hit.mean().groupby(level=0).mean())
