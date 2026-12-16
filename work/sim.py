import requests,concurrent.futures,io,csv,collections
from pathlib import Path
base='https://storage.googleapis.com/noaa-passive-bioacoustic/'
prefix='dclde/2027/dclde_2027_killer_whales/simres/'
def objects(p):
 return [i['name'] for i in requests.get('https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o',params={'prefix':prefix+p+'/'}).json()['items']]
files=objects('annotations');audio=objects('audio')
print(len(files),len(audio),files[:1],audio[:1],flush=True)
Path('sim').mkdir(exist_ok=True)
def get(f):
 p=Path('sim',f.split('/')[-1])
 if not p.exists():
  r=requests.get(base+f,timeout=50);r.raise_for_status();p.write_bytes(r.content)
 return list(csv.DictReader(io.StringIO(p.read_bytes().decode('latin-1'),newline=''),delimiter='\t'))
import json;json.dump(audio,open('sim_files.json','w'))
with concurrent.futures.ThreadPoolExecutor(6) as e:
 rows=[r for g in e.map(get,files) for r in g]
print(len(rows),collections.Counter(x.get('Call Type') for x in rows).most_common(18))
print(collections.Counter(x.get('Confidence') for x in rows))
print(collections.Counter(x['Begin File'][15:24] for x in rows if x.get('Call Type') in ('S01','S1')))
