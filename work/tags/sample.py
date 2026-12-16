from get import *
def part(r,start,n):
 t=time.time();end=min(start+n,int(r['bytes']))-1
 for j in range(5):
  try:
   a=requests.get(r['url'],headers={'Range':f'bytes={start}-{end}'},timeout=45)
   assert a.status_code==206 and len(a.content)==end-start+1 and a.headers['Content-Range'].startswith(f'bytes {start}-{end}/'),a.status_code
   return a.content
  except Exception as e:print('retry',r['file'],start,e,flush=True);time.sleep(4*(j+1))
 raise ValueError
def sample(r):
 p=pathlib.Path(r['file']+'.start')
 if not p.exists():p.write_bytes(part(r,0,240000))
if __name__=='__main__':
 with cf.ThreadPoolExecutor(5) as ex:list(ex.map(sample,[r for r in rows if r['file'].endswith('.dtg')]))
