from remote import *
import numpy as np,json,scipy.signal as sig
targets={65:5,31:345,23:115,9:710,12:900,85:40,3:2000}
def fetch(i,k):
 a=targets[i];b=a+180
 out=Path(f'{i}{k}.npz')
 if out.exists():return
 name=json.load(open('catalog.json'))[i][2]
 p,n=next(l.split() for l in open('r.txt') if name in l)
 with h5py.File(F(p,int(n)),'r') as f:
  g=f['recorders/Rec-'+k]; assert f.attrs['sample_rate_hz']==100000
  pos=np.stack([g['track/'+j][a:b] for j in 'xyz'],1)
  tm=str(g['track/time'][a]);print(i,k,tm,pos[0],flush=True)
  x=g['channels/Tetra-A'][a*100000:b*100000]
  assert len(x)==18000000 and np.isfinite(x).all()
  np.savez(out,x=sig.resample_poly(x,1,5),pos=pos,tm=tm)
 print(i,k,'OK',flush=True)
if __name__=='__main__':fetch(int(sys.argv[1]),sys.argv[2])
