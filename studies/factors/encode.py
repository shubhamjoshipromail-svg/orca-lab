from model import Factor,stack,features,wave,torch,d,root,np,Path
from audio import keep,extra
import hashlib,pandas as pd,onnxruntime as ort
from scipy.signal import resample_poly

work=root.parents[2]/'work'
model=Factor()
model.load_state_dict(torch.load('factor.pt',map_location='cpu',weights_only=True))
model.eval()
opts=ort.SessionOptions()
opts.intra_op_num_threads=2
perch=ort.InferenceSession(str(root.parent/'pipeline/perch.onnx'),opts,providers=['CPUExecutionProvider'])

def baseline(x):
    y=resample_poly(x,4,5)
    pad=max(0,20480-len(y))
    z=np.pad(y,(pad//2,pad-pad//2),mode='reflect')
    start=(len(z)-20480)//2
    inp=np.pad(resample_poly(z[start:start+20480],2,1),59520)
    return perch.run(None,{'inputs':inp[None,:]})[0][0]

def read(path,r,sr):
    raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==r.sha256
    return resample_poly(np.frombuffer(raw,dtype='<i2').astype('f')/32768,20000,sr)

def save(tag,x,p=None):
    with torch.no_grad():
        batches=[model(*stack([features(v) for v in x[i:i+32]])) for i in range(0,len(x),32)]
        h,u,v=[torch.cat(a).numpy() for a in zip(*batches)]
    if p is None:p=np.stack([baseline(s) for s in x])
    np.savez_compressed(tag+'.npz',shape=h,envelope=u,context=v,perch=p,
                        length=np.log([len(a)/20000 for a in x])[:,None])
    print(tag,len(x),flush=True)

dev=np.vstack((np.load(root/'perch.npy')[122:],np.load(root/'extra_perch.npy')[:len(extra)]))[keep]
d[['id','date','site','label']].to_csv('dev.csv',index=False)
save('dev',[wave(i) for i in range(len(d))],dev)
lime=pd.read_csv('lime.csv')
save('lime',[read(work/'locked-lk'/f'{i.id}.pcm',i,250000) for i in lime.itertuples()])
a=pd.read_csv('../robust/reserve.csv')
a=a[(a.site=='MS')&a.file.str.startswith('671879205.')&a.population.isin(['AT1','GAT'])]
assert (a.bits==16).all() and (a.channels==1).all()
a.to_csv('ak.csv',index=False)
save('ak',[read(work/'uaf-reserve'/f'{i.file}.{i.clip}.pcm',i,i.sr) for i in a.itertuples()])
