from get import *
def read(k,channel):
 out=Path(f'fjord_{k}_{channel}.npy')
 if out.exists():return
 p,n=next(l.split() for l in open('r.txt') if '2023-12-29--11-00' in l)
 with h5py.File(F(p,int(n)),'r') as f:
  g=f['recorders/Rec-'+k]
  ch=g['channels/Tetra-'+channel]
  assert f.attrs['sample_rate_hz']==100000
  print(k,channel,g['track/time'][93],list(ch.attrs),flush=True)
  x=ch[9300000:14300000]
  assert len(x)==5000000 and np.isfinite(x).all()
  np.save(out,x)
  print(k,channel,'OK',np.std(x),flush=True)
if __name__=='__main__':read(*sys.argv[1:])
