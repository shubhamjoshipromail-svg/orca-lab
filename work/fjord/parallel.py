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
with h5py.File(F(p,int(n)),'r') as f:
 g=f['recorders/Rec-C/channels/Tetra-A']
 print(g.shape,g.chunks)
 from concurrent.futures import ThreadPoolExecutor
 bs=4194304
 blocks=set()
 for t in range(120,300):
  info=g.id.get_chunk_info_by_coord((t*100000,))
  blocks.update(range(info.byte_offset//bs*bs,info.byte_offset+info.size,bs))
 def fetch(i):
  f=F(p,int(n));f.seek(i);f.readinto(bytearray(1));print('ok',i)
 need=[i for i in blocks if not (Path(name+'.cache')/str(i)).exists()]
 print('need',need)
 with ThreadPoolExecutor(4) as pool:list(pool.map(fetch,need))
