from fetch import *
with getfile() as f:
 g=f['recorders/Rec-A']
 for k in ['channels','track']:
  for n,h in g[k].items():print(n,h,getattr(h,'chunks',None),list(h) if isinstance(h,h5py.Group) else '')
