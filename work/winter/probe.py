from remote import *
with h5py.File(F('emissions.hdf5',7566064002),'r') as f:
 print(list(f)[:6],list(f.attrs)[:10])
 g=f
 for _ in range(4):
  g=g[list(g)[0]]
  print(g.name,list(g.attrs)[:15],list(g)[:6] if isinstance(g,h5py.Group) else g.shape)
  if not isinstance(g,h5py.Group):break
