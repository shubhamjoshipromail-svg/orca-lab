import csv,base64,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
import soundfile as sf
o=Path('../outputs/OrcaLab')
a=list(csv.DictReader(open(o/'annotations.csv')))
r=list(csv.DictReader(open(o/'sources.csv')))
m=list(csv.DictReader(open(o/'measurements.csv')))
d=json.loads((o/'data.js').read_text()[10:])
assert len(a)==1730 and len(r)==191 and len(m)==len(d['rows'])==1712
for row in r:
 p=o/'recordings'/row['filename']
 assert base64.b64encode(hashlib.md5(p.read_bytes()).digest()).decode()==row['md5_base64']
f=np.load(o/'features.npz')
assert (f['ids']==[int(i['id']) for i in m]).all()
for k in ['perch','acoustic']:
 print(k,f[k].shape)
 assert np.isfinite(f[k]).all()
 assert all(m[j]['day']!=m[i]['day'] for i,x in enumerate(d['near'][k]['day']) for j,v in x)
for x in m:
 i=x['id'];assert abs(sf.info(o/f'audio/{i}.wav').duration-float(x['seconds']))<.0001
 for v in ['plots','detail']:Image.open(o/v/(i+'.jpg')).verify()
print('Verified all sources, windows, images, feature alignment, different-date filtering')
