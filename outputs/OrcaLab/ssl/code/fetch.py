from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests,os,hashlib
url='https://acoustic-sandbox.s3.amazonaws.com/2021_9_12_OS_YearsBestVocalPassby/hallo-annotation-test-SRKW/OS_9_12_2021_10_08_00_SV'
p=Path('aws/test.wav');p.touch()
size=317535208
def fetch(a):
 b=min(a+3999999,size-1)
 for _ in range(5):
  try:
   r=requests.get(url+'.wav',headers={'Range':f'bytes={a}-{b}'},timeout=80)
   assert r.status_code==206 and len(r.content)==b-a+1 and r.headers['Content-Range']==f'bytes {a}-{b}/{size}'
   return r.content
  except Exception as ex:print(ex,flush=True)
 raise RuntimeError(a)
with ThreadPoolExecutor(8) as pool,p.open('ab') as f:
 for c in pool.map(fetch,range(p.stat().st_size,size,4000000)):
  f.write(c);f.flush()
assert p.stat().st_size==size
if not Path('aws/test.txt').exists():Path('aws/test.txt').write_bytes(requests.get(url+'.txt').content)
print(hashlib.sha256(p.read_bytes()).hexdigest())
