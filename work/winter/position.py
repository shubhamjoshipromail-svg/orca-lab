from em import *
import numpy as np
with opened() as f:
 for i in ['2023-11-26--11-41-54','2023-12-02--04-58-02','2023-12-22--07-49-33']:
  g=f['emissions/'+i];print(i,list(g),str(dict(g.attrs))[:500],flush=True)
  for k in list(g)[:8]:
   t=g[k]; print(k,list(t)[:7] if hasattr(t,'keys') else t.shape,list(t.attrs)[:10],flush=True)
