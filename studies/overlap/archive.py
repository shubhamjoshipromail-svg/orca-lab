from analyze import features,np
from pathlib import Path
import hashlib
v={k+'_'+c:d[c] for k,d in features() if k in ('counter','spectrum') for c in ('query','same','last')}
np.savez_compressed('primary.npz',**v)
with open('hashes.txt','w') as f:
    for p in sorted(Path('.').glob('*.npz'))+[Path('../counter/counter.pt'),Path('../ssl2/full.pt')]:
        print(p,hashlib.sha256(p.read_bytes()).hexdigest(),file=f)
