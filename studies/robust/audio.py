import numpy as np
import pandas as pd
from pathlib import Path
import sys,soundfile as sf
from scipy.signal import resample_poly

root=Path(sys.argv[1] if len(sys.argv)>1 else '../..')/'outputs/OrcaLab/discovery'
base,extra=[pd.read_csv(root/(n+'.csv')) for n in ['manifest','external']]
d=pd.concat([base,extra],ignore_index=True)
keep=d.label.isin(['S01','S04'])
d=d[keep].reset_index(drop=True)

def wave(i):
    r=d.iloc[i]
    x,s=sf.read(root/'audio'/(r.id+'.wav'),dtype='float32')
    assert s==20000
    return x[3000:3000+round((r.end-r.start)*s)]

def mix(x,rng,db=0):
    f=np.fft.rfftfreq(len(x),1/20000)
    n=np.fft.irfft(np.fft.rfft(rng.normal(size=len(x)))/np.sqrt(f.clip(50)),n=len(x))
    return (x+n*np.sqrt(np.mean(x*x)/np.mean(n*n))*10**(-db/20)).astype('f')

def noisy(i):
    return mix(wave(i),np.random.default_rng(700000+i))

if __name__=='__main__':
    import onnxruntime as ort
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=2
    m=ort.InferenceSession(str(root.parent/'pipeline/perch.onnx'),opts,providers=['CPUExecutionProvider'])
    def encode(x):
        y=resample_poly(x,4,5)
        pad=max(0,20480-len(y))
        z=np.pad(y,(pad//2,pad-pad//2),mode='reflect')
        start=(len(z)-20480)//2
        inp=np.pad(resample_poly(z[start:start+20480],2,1),59520)
        return m.run(None,{'inputs':inp[None,:]})[0][0]
    z=np.vstack((np.load(root/'perch.npy')[122:],np.load(root/'extra_perch.npy')[:len(extra)]))[keep]
    for i in range(0,len(d),50):
        y=encode(wave(i))
        assert y@z[i]/np.linalg.norm(y)/np.linalg.norm(z[i])>.9999
    v=[]
    for i in range(len(d)):
        v.append(encode(noisy(i)))
        if i%100==0: print(i,flush=True)
    np.savez('noisy.npz',z=v,ids=d.id.to_numpy(str))
