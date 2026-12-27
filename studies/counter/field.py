"""Prepare Alaska test inputs once after freezing checkpoint. No raw audio published."""
import sys,hashlib
from pathlib import Path
import pandas as pd
import numpy as np
import onnxruntime as ort
sys.path.insert(0,'../ssl2')
from prep import spectrum,resample_poly
work=Path(sys.argv[1])
def norm(x):
    x=x.astype('f')
    x=x-x.mean()
    rms=np.mean(x*x)**.5
    assert rms>1e-10
    return x/rms

def parts(r):
    raw=(work/'uaf-reserve'/f'{r.file}.{r.clip}.pcm').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==r.sha256
    if r.bits==24:
        b=np.frombuffer(raw,np.uint8).reshape(-1,3).astype(np.int32)
        a=(b[:,0]+256*b[:,1]+65536*b[:,2])<<8
    else:
        assert r.bits==16
        a=np.frombuffer(raw,'<i2')
    x=a.reshape(-1,r.channels)[:,0]
    n=round(.6*r.sr)
    assert len(x)>=2*n
    return [norm(resample_poly(norm(u),16000,r.sr)) for u in [x[:n],x[-n:]]]

def donor(r):
    with np.load(work/'units/crops'/(r.file+'.npz')) as z:
        x=z['p'+str(r.row)][:9600]
    assert hashlib.sha256(x.tobytes()).hexdigest()==r.sha256
    return norm(x)

df=pd.read_csv('../robust/reserve.csv').query("site=='Field' and population=='SAR'")
df=df[~df.utc_date.isin(pd.read_csv('../factors/ak.csv').utc_date)&(df.end-df.start>=1.2)]
df=df[df.groupby('file').file.transform('size')>=2].sort_values(['file','start']).reset_index(drop=True)
assert df.sha256.is_unique and (df.start>=df.groupby('file').end.shift().fillna(0)).all()
assert set(df.utc_date).isdisjoint(pd.read_csv('../ssl2/training.csv').day)
assert df.groupby('file').utc_date.nunique().eq(1).all()
bank=pd.read_csv('../swaps/donors.csv')
idx=df.groupby('file',sort=True).ngroup().values
bg=[]
for site in ['BP','LK']:
    g=bank[bank.site==site]
    df[site]=g.row.to_numpy()[idx%len(g)]
    bg.append(np.stack([donor(r) for r in g.itertuples()])[idx%len(g)])
a,b=np.stack([parts(r) for r in df.itertuples()]).transpose(1,0,2)
df.to_csv('marks.csv',index=False)
inputs=[a,b,a+bg[0],b+bg[1],a+10**.3*bg[0],b+10**.3*bg[1],a+bg[1]]
x=np.stack([norm(u)*.03 for v in inputs for u in v]).astype('f')
spec=np.stack([spectrum(u) for u in x])
assert len({u.tobytes() for u in spec})==len(spec)
opt=ort.SessionOptions()
opt.intra_op_num_threads=3
session=ort.InferenceSession(str(work/'perch.onnx'),opt,providers=['CPUExecutionProvider'])
p=[]
for i in range(0,len(x),8):
    u=resample_poly(x[i:i+8],2,1,axis=1)
    p.append(session.run(None,{'inputs':np.pad(u,((0,0),(70400,70400)))})[0])
np.savez_compressed('field.npz',spec=spec,perch=np.vstack(p))
print(len(df),df.file.nunique(),df.utc_date.nunique())
