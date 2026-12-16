from download import *
def get_piece(pair):
 f,i=pair; start=i*2000000;end=min(length[f],start+2000000)-1
 for _ in range(5):
  try:
   r=requests.get(url+f,headers={'Range':f'bytes={start}-{end}'},timeout=40)
   assert r.status_code==206 and len(r.content)==end-start+1
   return r.content
  except Exception:pass
 raise RuntimeError(pair)
files=sorted(set(r['filename'] for r in csv.DictReader(open('lk.csv')) if selected(r) and not (root/r['filename']).exists() and r['filename'].endswith('000.wav')))
length={};md={}
with concurrent.futures.ThreadPoolExecutor(10) as ex:
 for f,r in zip(files,ex.map(lambda f:requests.head(url+f,timeout=20),files)):
  length[f]=int(r.headers['Content-Length']);md[f]=r.headers['x-goog-hash']
 jobs={f:[ex.submit(get_piece,(f,i)) for i in range((length[f]+1999999)//2000000)] for f in files}
 for f in files:
  x=b''.join(t.result() for t in jobs[f])
  assert base64.b64encode(hashlib.md5(x).digest()).decode() in md[f]
  (root/f).write_bytes(x);print(f,flush=True)
