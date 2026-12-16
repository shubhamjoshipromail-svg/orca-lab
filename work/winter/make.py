import json
from calibration import *
import soundfile as sf
out=Path('../../outputs/OrcaLab/winter')
clips=[]
for path in sorted(Path('.').glob('2023*.npz')):
 a=np.load(path);x=a['x'];assert x.shape==(600000,7)
 j=path.stem
 sf.write(out/(j+'.wav'),x[:,3]*.75/(np.max(abs(x[:,3]))+1e-9),20000)
 clips.append(dict(name=j,start=int(a['start']),known=j in names))
data={k:list(csv.DictReader(open(k+'.csv'))) for k in ['control','natural','calibration','profile','sim']}
(out/'data.js').write_text('const recordings='+json.dumps(dict(clips=clips,**data)))
