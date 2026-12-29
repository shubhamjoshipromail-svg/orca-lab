"""Build condition spectra from matched field recordings. All noise placement precedes feature extraction."""
import sys,hashlib,json
from pathlib import Path
sys.path.insert(0,'../ssl2')
import pandas as pd
from prep import np,spectrum,resample_poly
work=Path(sys.argv[1])
root=work/'paper-review/crops'
m=pd.read_csv('cohort.csv')
sel=json.load(open(root/'selection.json'))
assert m.id.nunique()==len(sel)==99 and m.sha256.nunique()==396
def load(key):
    return np.stack([np.load(root/f'{i}.npz')[key] for i in range(len(sel))])
x=load('on')
y=load('off')
assert x.shape==y.shape==(99,4,2,9600)
for i,g in m.groupby('id'):
    assert len(g)==4
    for row,v in zip(g.itertuples(),x[i]):
        assert row.sha256==hashlib.sha256(v.tobytes()).hexdigest()
        assert not any(row.off_start<b+.499999 and row.off_stop>a-.499999 for a,b in sel[i]['ranges'])
        assert abs(row.off_stop-row.off_start-row.stop+row.start)<1e-6
def norm(x):
    x=x.astype('f')
    x-=x.mean(axis=-1,keepdims=True)
    return x/x.std(axis=-1,keepdims=True)
d=pd.read_csv('../swaps/donors.csv')
def donor(r):
    with np.load(work/'units/crops'/(r.file+'.npz')) as f:
        z=f['p'+str(r.row)][:9600]
    assert hashlib.sha256(z.tobytes()).hexdigest()==r.sha256
    return norm(z)
don=pd.DataFrame({'id':np.arange(len(sel))})
banks=[]
for name in ['BP','LK']:
    g=d[d.site==name]
    ix=np.arange(len(sel))%len(g)
    don[name]=g.row.values[ix]
    banks.append(np.stack([donor(r) for r in g.itertuples()])[ix,None,:])
u,v=banks
# Exchange off-mark donors among different dates of the same site.
for site,g in m.drop_duplicates('id').groupby('site'):
    ids=g.id.values
    for k,j in [('U',1),('V',2)]:
        don.loc[ids,k]=np.roll(ids,j)
don=don.astype(int)
assert (don.U!=don.id).all() and (don.V!=don.id).all() and (don.U!=don.V).all()
don.to_csv('allocation.csv',index=False)
p=y[don.U.values,:,0];q=y[don.V.values,:,0]
first,last=x[:,:,0],x[:,:,1]
bg1,bg2=y[:,:,0],y[:,:,1]
conditions=dict(A=first+u,B=first+v,C=last+u,D=last+v,
  E=first,F=last,G=bg1+u,H=bg2+v,I=bg1,J=bg2,
  K=first+p,L=first+q,M=last+p,N=last+q,O=last+np.roll(p,1,axis=1),
  P=bg1+v,Q=bg2+u,R=last+np.roll(p,2,axis=1),S=last+np.roll(p,3,axis=1))
spec={}
for key,array in conditions.items():
    a=norm(array.reshape(-1,9600))*.03
    spec[key]=np.stack([spectrum(z) for z in a])
np.savez_compressed('inputs.npz',**spec)
print('spectra ready',flush=True)
if '--perch' in sys.argv:
    import onnxruntime as ort
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=2
    model=ort.InferenceSession(str(work/'perch.onnx'),opts,providers=['CPUExecutionProvider'])
    for mode in ['pad','tile']:
        z={}
        for name in 'ABCD':
            a=norm(conditions[name].reshape(-1,9600))*.03
            vv=[]
            for j in range(0,len(a),8):
                t=resample_poly(a[j:j+8],2,1,axis=1)
                data=np.pad(t,((0,0),(70400,70400)),mode='constant' if mode=='pad' else 'wrap')
                vv.append(model.run(None,{'inputs':data})[0])
            z[name]=np.vstack(vv)
            print(mode,name,flush=True)
        np.savez_compressed(mode+'.npz',**z)
