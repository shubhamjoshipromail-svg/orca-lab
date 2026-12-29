"""Prepare the planned conditions and stream fixed Perch features in batches."""
import sys, hashlib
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
    assert np.std(x)>1e-10
    return x/np.sqrt(np.mean(x*x))

def donor(r):
    with np.load(work/'units/crops'/(r.file+'.npz')) as data:
        x=data['p'+str(r.row)][:9600]
    assert hashlib.sha256(x.tobytes()).hexdigest()==r.sha256
    return norm(x)

def parts(r):
    raw=(work/'uaf-reserve'/f'{r.file}.{r.clip}.pcm').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==r.sha256
    assert (r.bits,r.sr,r.channels)==(16,24000,1)
    x=np.frombuffer(raw,'<i2')
    assert len(x)>=28800
    return [norm(resample_poly(norm(x[i:i+14400]),2,3)) for i in (0,3600,7200,10800,14400,len(x)-14400)]

m=pd.read_csv('../robust/reserve.csv')
m=m[(m.site!='Field')&~m.file.str.startswith('671879205.')&(m.end-m.start>=1.2)]
m=m[m.groupby('file').file.transform('size')>=2].sort_values(['file','start']).reset_index(drop=True)
assert (len(m),m.file.nunique(),m.utc_date.nunique())==(164,45,37)
assert (m.start>=m.groupby('file').end.shift().fillna(0)).all()
assert m.sha256.is_unique and not set(m.sha256)&set(pd.read_csv('../ssl2/training.csv').sha256)
bank=pd.read_csv('../swaps/donors.csv')
g=m.groupby('file',sort=True)
idx=g.ngroup().values
bg={}
for site in ['BP','LK']:
    d=bank[bank.site==site]
    z=np.stack([donor(r) for r in d.itertuples()])
    for key,i in [(site,idx),(site+'var',idx+g.cumcount().values)]:
        bg[key]=z[i%len(z)]
        m[key]=d.row.to_numpy()[i%len(z)]
m['wrong']=g.BPvar.transform(lambda s:np.roll(s,1))
shift=g.cumcount().groupby(m.file).transform(lambda s:np.roll(s.index.values,1)).values
assert np.array_equal(m.BPvar.values[shift],m.wrong) and (m.wrong!=m.BPvar).all()
m.to_csv('marks.csv',index=False)
x=np.stack([parts(r) for r in m.itertuples()]).transpose(1,0,2)
conditions={'query':x[0]+bg['BP'],'endquery':x[-1]+bg['BP']}
for label,v in zip(['same','lag150','lag300','lag450','lag600','last'],x):
    conditions[label]=v+bg['LK']
conditions.update(var=x[0]+bg['BPvar'],independent=x[-1]+bg['LKvar'],
                  aligned=x[-1]+bg['BPvar'],wrong=x[-1]+bg['BPvar'][shift],
                  competing=x[0]+bg['BPvar'][shift])
opt=ort.SessionOptions()
opt.intra_op_num_threads=4
session=ort.InferenceSession(str(work/'perch.onnx'),opt,providers=['CPUExecutionProvider'])
print('Perch',hashlib.sha256((work/'perch.onnx').read_bytes()).hexdigest(),flush=True)
for name,y in conditions.items():
    target=Path(name+'.npz')
    y=np.stack([norm(u)*.03 for u in y])
    digest=hashlib.sha256(y.tobytes()).hexdigest()
    if target.exists():
        assert str(np.load(target)['digest'])==digest
        continue
    z=[]
    for i in range(0,len(y),8):
        u=resample_poly(y[i:i+8],2,1,axis=1)
        z.append(session.run(None,{'inputs':np.pad(u,((0,0),(70400,70400)))})[0])
    np.savez_compressed(target,spec=np.stack([spectrum(v) for v in y]),perch=np.vstack(z),digest=digest)
    print(name,digest,flush=True)
