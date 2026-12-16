import h5py
from remote import F
from pathlib import Path
class Trace(F):
 def readinto(self,b):
  missing=[i for i in range((self.pos//4194304)*4194304,self.pos+len(b),4194304) if not (self.d/str(i)).exists()]
  if missing:print('missing',missing);raise OSError()
  return super().readinto(b)
name=next(Path('.').glob('*cache')).name[:-6]
p,n=next(l.split() for l in open('r.txt') if name in l)
with h5py.File(Trace(p,int(n)),'r') as f:
 g=f['recorders/Rec-C/channels/Tetra-A']
 print(g.shape,g.chunks)
 try:x=g[12000000:30000000];print('complete')
 except:pass
