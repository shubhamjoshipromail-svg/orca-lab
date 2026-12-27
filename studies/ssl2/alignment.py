"""Recompute selected records from raw crops to check the cached representation order."""
from pathlib import Path
import sys,os,hashlib
import numpy as np,pandas as pd
from scipy.signal import resample_poly
import onnxruntime as ort
from prep import spectrum

sys.path[:0]=[str(Path(x).resolve()) for x in ('../swaps','../factors','../../outputs/OrcaLab/discovery/code')]
from tonal import proxy
from model import torch,features,stack,Factor
def unit(x):return (x/np.sqrt(np.mean(x.astype(float)**2))).astype('f')
root=Path(sys.argv[1] if len(sys.argv)>1 else '../..').resolve()
q=pd.read_csv('../swaps/queries.csv')
d=pd.read_csv('../swaps/donors.csv').set_index('row',drop=False)
def read(r,k):
    with np.load(root/'work/units/crops'/(r.file+'.npz')) as f:a=f[k+str(r.row)]
    start=(len(a)-9600)//2 if k=='x' else 0
    a=a[start:start+9600]
    assert hashlib.sha256(a.tobytes()).hexdigest()==r.sha256
    return a

m=Factor()
m.load_state_dict(torch.load('../factors/factor.pt',map_location='cpu',weights_only=True))
m.eval()
o=ort.SessionOptions()
o.intra_op_num_threads=1
p=ort.InferenceSession(str(root/'outputs/OrcaLab/pipeline/perch.onnx'),o,providers=['CPUExecutionProvider'])
old=dict(np.load('../swaps/vectors.npz'))
aves=dict(np.load('aves.npz'))
test=dict(np.load('test.npz'))
allx=[]
for key in test:
    src=d.reset_index(drop=True) if key=='donor' else q
    for i in [0,len(src)//2,len(src)-1]:
        r=src.iloc[i]
        if key=='donor':a=read(r,'p')
        else:
            a=read(r,'x')
            if key.startswith('proxy'):a=proxy(a)
            if key[-2:] in ['LK','BP']:a=unit(a)+unit(read(d.loc[r[key[-2:]]],'p'))
        a=unit(a)*.03
        assert np.array_equal(spectrum(a),test[key][i])
        allx.append((key,i,a))
x=np.stack([a for k,i,a in allx])
os.chdir('../../outputs/OrcaLab/discovery')
import bench
bench.w=root/'work'
with torch.inference_mode():
    z={'aves':bench.aves(x),'shape':m(*stack([features(resample_poly(a,5,4)) for a in x]))[0].numpy()}
    z['perch']=p.run(None,{'inputs':np.pad(resample_poly(x,2,1,axis=1),((0,0),(70400,70400)))})[0]
for name,v in z.items():
    ref=np.stack([aves[k][i] if name=='aves' else old[k+'_'+name][i] for k,i,_ in allx])
    cos=(v*ref).sum(1)/(np.linalg.norm(v,axis=1)*np.linalg.norm(ref,axis=1))
    print(name,len(cos),cos.min())
    assert cos.min()>.9999
