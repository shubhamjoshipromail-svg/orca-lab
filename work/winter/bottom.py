from remote import *
import numpy as np,soundfile as sf,scipy.signal as sig
def crop(name,offset):
 p,n=next(line.split() for line in open('bottom.txt') if name in line)
 dst=Path(name+'.npz')
 if dst.exists():return
 with sf.SoundFile(F(p,int(n))) as f:
  assert f.samplerate==200000 and f.channels==7
  start=offset-3
  assert f.seek(start*200000)==start*200000
  data=[]
  for _ in range(6):
   s=f.read(1000000,dtype='float32');assert s.shape==(1000000,7)
   data.append(sig.resample_poly(s,1,10,axis=0))
  y=np.vstack(data);assert np.isfinite(y).all()
  np.savez(dst,x=y,start=start)
  print(name,y.shape,y.std(0),flush=True)
if __name__=='__main__':crop(sys.argv[1],int(sys.argv[2]))
