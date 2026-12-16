from pathlib import Path
import json,zipfile,wave
import pandas as pd,numpy as np
out=Path('../../outputs/OrcaLab/social')
data=json.loads((out/'data.js').read_text()[8:-1])
assert len(data['events'])==598 and len(data['pairs'])==3
for r in data['events']:
 for j in range(3):
  p=out/'clips'/f"{r['name']}-{j}"
  assert p.with_suffix('.jpg').stat().st_size>1000
  with wave.open(str(p)+'.wav') as w:assert w.getframerate()==20000 and abs(w.getnframes()/20000-r['duration'])<1e-5
assert zipfile.ZipFile(out/'audit.zip').testzip() is None
d=pd.read_csv('humpback.csv')
assert d[['id','buoy']].drop_duplicates().shape[0]==20 and not d.duplicated(['id','buoy','start']).any()
assert len(d)==4*(301+137+169+8+472)
print(len(d),'contexts, 1794 audio previews and 1794 images verified')
print(data['summary'],data['counts'])
print(pd.DataFrame(data['pairs'])[['first','second','gap','lower_m','allowed_m','hb','distinct']])
