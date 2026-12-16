exec(open('../tracks/screen.py').read().split('for _ in range(1400)')[0])
from localize import *
from remote import F
from lib import url,auth
import h5py,json
i=57;a=120;t=60
name=json.load(open('catalog.json'))[i][2];p,n=next(l.split() for l in open('r.txt') if name in l)
xs=[]
with h5py.File(F(p,int(n)),'r') as f:
 for k in 'ABCD':
  raw=f['recorders/Rec-'+k+'/channels/Tetra-A'][a*100000:(a+t)*100000]
  short=sig.resample_poly(raw,1,5)
  full=np.load(f'{i}{k}.npz')['x']
  assert np.array_equal(full[:len(short)-40],short[:-40])
  peak=0
  ref=np.load(f'{i}{k}.npz.npy')
  pred=screen(sig.resample_poly(short,1,2))[:t-3]
  assert len(pred)==t-3 and ((pred<.1)==(ref[:t-3]<.1)).all()
  print('PASS',k,'guarded samples identical, max score error',max(abs(pred-ref[:t-3])))
  xs.append(short)
pos=np.stack([np.load(f'{i}{k}.npz')['pos'][:t] for k in 'ABCD'],1)
r=run(i,np.stack(xs,1),pos);d=pd.read_csv(f'sources{i}.csv');d=d[(d.second<t)&(d['shift']==0)]
assert np.allclose(d.values.astype(float),r.values.astype(float))
print('PASS raw audio prefix, array estimates',len(r))
