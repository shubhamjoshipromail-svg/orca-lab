import requests,hashlib,base64,concurrent.futures as cf,time,json,pathlib
from pathlib import Path
meta=json.load(open('events.json'))
root=Path('raw');root.mkdir(exist_ok=True)
def download(f):
 p=root/f
 u='https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/'+('smru/audio/lime-kiln/' if f.startswith('LK') else 'simres/audio/eastpoint/')+f
 for j in range(5):
  try:
   a=requests.head(u,timeout=40) if p.exists() else requests.get(u,timeout=120);a.raise_for_status()
   b=p.read_bytes() if p.exists() else a.content
   assert base64.b64encode(hashlib.md5(b).digest()).decode() in a.headers['x-goog-hash']
   if not p.exists():p.write_bytes(b)
   return f,hashlib.sha256(b).hexdigest(),len(b)
  except Exception as e:print(f,repr(e),flush=True);time.sleep(j*5+1)
 raise IOError(f)
with cf.ThreadPoolExecutor(6) as pool:
 files=list(pool.map(download,meta))
assert len(set(x[1] for x in files))==len(files)
json.dump(files,open('hashes.json','w'));print('verified',len(files),sum(x[2] for x in files),flush=True)
