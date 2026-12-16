from em import *
import numpy as np,json
with opened() as f:
 s=f['emissions/2023-11-26--11-32-46/channels/speaker']
 print(type(s),getattr(s,'shape',None),str(dict(s.attrs))[:900],flush=True)
 if hasattr(s,'keys'):print(list(s))
 else:np.save('reference.npy',s[:])
