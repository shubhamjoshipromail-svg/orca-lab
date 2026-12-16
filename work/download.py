import json,csv,requests,hashlib,base64,concurrent.futures,pathlib
from pathlib import Path
files={i['name'].split('/')[-1]:i for i in json.load(open('files.json'))['items']}
names=sorted(set(r['Soundfile'] for r in csv.DictReader(open('../outputs/srkw_candidates.csv')) if r['Provider']=='OrcaSound'))
print(len(names),len(set(names)-files.keys()),list(set(names)-files.keys())[:4])
Path('wav').mkdir(exist_ok=True)
def get(n):
 if n not in files:return
 f=files[n];p=Path('wav',n)
 if p.exists():return
 for k in range(4):
  try:
   r=requests.get('https://storage.googleapis.com/noaa-passive-bioacoustic/'+f['name'],timeout=60)
   r.raise_for_status()
   assert base64.b64encode(hashlib.md5(r.content).digest()).decode()==f['md5Hash']
   p.with_suffix('.tmp').write_bytes(r.content);p.with_suffix('.tmp').rename(p);return
  except Exception as e:print(e)
with concurrent.futures.ThreadPoolExecutor(8) as pool:list(pool.map(get,['ModifiedAnnotations.csv']+names))
