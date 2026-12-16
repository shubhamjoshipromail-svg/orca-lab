from get import *
p,n=next(l.split() for l in open('r.txt') if '2023-12-29--11-00' in l)
with h5py.File(F(p,int(n)),'r') as f:
 g=f['recorders/Rec-A']
 print(list(g),list(g.attrs))
 print(list(f['metadata']))
 for h in [g,g['channels'],g['channels/Tetra-A']]:
  for k,v in h.attrs.items():print(k,str(v)[:180])
