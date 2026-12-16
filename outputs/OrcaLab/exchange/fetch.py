import requests, csv, pathlib, concurrent.futures, base64, hashlib
root=pathlib.Path('../../../work/lime')
root.mkdir(parents=True,exist_ok=True)
url='https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/smru/audio/lime-kiln/'
def selected(r):
 return r['path'][:8] in ['20190817','20190822','20190825','20190827'] and r['confidence'] in ('H','High') and r['call_type'] in ('S01','S03','S04')
def get(f):
 p=root/f
 if p.exists() and p.stat().st_size==30000044:return
 for i in range(4):
  try:
   r=requests.get(url+f,timeout=70); r.raise_for_status()
   assert len(r.content)==30000044
   if 'md5=' in r.headers.get('x-goog-hash',''):assert base64.b64encode(hashlib.md5(r.content).digest()).decode() in r.headers['x-goog-hash']
   p.write_bytes(r.content); print(f,flush=True);return
  except Exception as e:print(f,repr(e),flush=True)
 raise ValueError(f)
if __name__=='__main__':
 files=sorted(set(r['filename'] for r in csv.DictReader(open('lk.csv')) if selected(r)))
 print(len(files))
 with concurrent.futures.ThreadPoolExecutor(6) as ex:list(ex.map(get,files))
