import json,requests,concurrent.futures as cf,glob,struct
files={a['key']:a for f in ['../z13333019.json','../z13328931.json'] for a in json.load(open(f))['files']}
def fetch(k):
 url=files[k]['links']['self']
 import pathlib
 p=pathlib.Path(k+'.head')
 if not p.exists():
  r=requests.get(url,headers={'Range':'bytes=0-4095'},timeout=35);assert r.status_code==206,r.status_code;p.write_bytes(r.content)
 b=p.read_bytes();print(k,b[:16].hex(),int.from_bytes(b[34:38],'big'),int.from_bytes(b[50:54],'big')/1000,flush=True)
names=[]
for d in ['oo09_237','oo11_224','oo11_244','oo11_248']:
 for dep in sorted(set(k[:9] for k in files if k.startswith(d))):
  a=sorted(k for k in files if k.startswith(dep));names+=sorted({a[0],a[-1]})
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(fetch,names))
