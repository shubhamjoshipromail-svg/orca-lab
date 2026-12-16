from localize import *
from remote import F
import h5py,json
name=json.load(open('catalog.json'))[57][2]
p,n=next(l.split() for l in open('r.txt') if name in l)
with h5py.File(F(p,int(n)),'r') as f:
 x=np.stack([signal.resample_poly(f['recorders/Rec-'+k+'/channels/Tetra-A'][12000000:21000000],1,5) for k in 'ABCD'],1)
pos=np.stack([np.load('57'+k+'.npz')['pos'][:90] for k in 'ABCD'],1)
a=run(57,x,pos);d=pd.read_csv('sources57.csv');b=d[(d.second<90)&(d['shift']==0)]
assert len(a)==3 and np.allclose(a.values.astype(float),b.values.astype(float))
print('PASS. Independently truncated 90 s raw recording. Matched three position estimates.')
