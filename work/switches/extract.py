from fetch import *
import numpy as np
a=947;b=a+30
with getfile() as f:
 g=f['recorders/Rec-'+sys.argv[1]]
 print(g['track/time'][a],f.attrs['sample_rate_hz'])
 pos=np.stack([g['track/'+k][a:b] for k in 'xyz'],1)
 print(pos[0])
 x=g['channels/Tetra-A'][a*100000:b*100000]
 print(x.shape,x.std(),np.isfinite(x).mean())
 np.savez(sys.argv[1]+'.npz',pos=pos,x=x)
