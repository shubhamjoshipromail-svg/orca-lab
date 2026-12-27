"""Build fixed listening conditions and extract features. Pass a data root as argv[1]."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path('../factors').resolve()))
from model import Factor,features,stack,torch,root,np
import pandas as pd
from scipy.signal import stft,istft,resample_poly
import onnxruntime as ort

work=root.parents[2]/'work'
d=pd.read_csv(root.parent/'cadence/timing.csv')
train=pd.concat([pd.read_csv(root/x) for x in ('manifest.csv','external.csv')])
train=train[train.label.isin(['S01','S04'])]
train['file']=train.url.str.split('/').str[-1]
annotations={f:e for s,b,f,e in json.load(open(work/'switches/calls.json'))}
def read(r,k):
    with np.load(work/'units/crops'/(r.file+'.npz')) as buf:
        return buf[k+str(r.Index)]
def rms(x):
    return np.sqrt(np.mean(x.astype(float)**2))
def unit(x):
    assert rms(x)>1e-10
    return (x/rms(x)).astype('f')
def digest(x):
    return hashlib.sha256(x.tobytes()).hexdigest()
rng=np.random.default_rng(812)
q=d[(d.end-d.start>=.6)&d.site.isin(['EP','RB'])&~d.current.isin(['S01','S04'])]
counts=pd.crosstab(q.current,q.site)
q=q[q.current.isin(counts.index[counts.min(axis=1)>=3])]
calls={}
seen=set()
for r in q.itertuples():
    overlap=(train.file==r.file)&(train.start<r.end)&(train.end>r.start)
    if overlap.any():continue
    x=read(r,'x')
    a=(len(x)-9600)//2
    assert a>=0
    x=x[a:a+9600]
    if digest(x) not in seen:
        calls[r.Index]=x
        seen.add(digest(x))
q=q.loc[list(calls)].copy()
q['sha256']=[digest(x) for x in calls.values()]
print(pd.crosstab(q.current,q.site),flush=True)
assert pd.crosstab(q.current,q.site).min().min()>0
donors={}
for site in ('BP','LK'):
    taken=set()
    bank={}
    for r in d[d.site==site].itertuples():
        if r.file in taken or r.start<1:continue
        if any(a<r.start-.1 and b>r.start-1 for a,b,*_ in annotations[r.file]):continue
        x=read(r,'p')[:9600]
        if len(x)!=9600 or rms(x)<1e-8 or digest(x) in seen:continue
        bank[r.Index]=x
        seen.add(digest(x))
        taken.add(r.file)
    ids=np.resize(list(bank),len(q))
    rng.shuffle(ids)
    q[site]=ids
    donors.update(bank)
    print(site,len(bank),flush=True)
q.to_csv('queries.csv',index_label='row')
don=d.loc[list(donors)].copy()
don['sha256']=[digest(x) for x in donors.values()]
don.to_csv('donors.csv',index_label='row')
def proxy(x):
    f,t,z=stft(x,16000,nperseg=512,noverlap=384)
    a=np.abs(z)
    mask=(a>np.roll(a,1,axis=0))&(a>np.roll(a,-1,axis=0))&(f[:,None]>=300)&(f[:,None]<=6200)
    peaks=np.argsort(-a*mask,axis=0)[:3]
    keep=np.zeros_like(mask)
    keep[peaks,np.arange(len(t))]=True
    keep &= mask
    return istft(z*keep,16000,nperseg=512,noverlap=384)[1][:len(x)]

# Shape and DTW receive the same sample interval as Perch.
def dtw_features(x):
    frames=np.lib.stride_tricks.sliding_window_view(x,640)[::320]
    mag=np.abs(np.fft.rfft(frames*np.hanning(640),axis=1))[:,12:252]
    z=np.log(mag.reshape(len(frames),48,5).mean(2)+1e-9)
    z-=np.median(z,axis=0)
    return (z/np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1e-8)).astype('f')

m=Factor()
m.load_state_dict(torch.load('../factors/factor.pt',map_location='cpu',weights_only=True))
m.eval()
opt=ort.SessionOptions()
opt.intra_op_num_threads=3
p=ort.InferenceSession(str(root.parent/'pipeline/perch.onnx'),opt,providers=['CPUExecutionProvider'])
out={}
def encode(tag,X):
    X=np.stack([unit(x)*.03 for x in X])
    out[tag+'_dtw']=np.stack([dtw_features(x) for x in X])
    with torch.no_grad():
        out[tag+'_shape']=torch.cat([m(*stack([features(resample_poly(x,5,4)) for x in X[i:i+32]]))[0] for i in range(0,len(X),32)]).numpy()
    z=[]
    for i in range(0,len(X),8):
        u=resample_poly(X[i:i+8],2,1,axis=1)
        z.append(p.run(None,{'inputs':np.pad(u,((0,0),(70400,70400)))})[0])
    out[tag+'_perch']=np.vstack(z)
    assert out[tag+'_perch'].shape==(len(X),1536)
    print(tag,len(X),flush=True)
    np.savez('vectors.npz',**out)

encode('donor',donors.values())
for name,X in [('field',list(calls.values())),('proxy',[proxy(x) for x in calls.values()])]:
    encode(name,X)
    for site in ('BP','LK'):
        encode(name+site,[unit(x)+unit(donors[i]) for x,i in zip(X,q[site])])
