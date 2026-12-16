from sample import *
def piece(arg):
 r,i=arg;p=pathlib.Path(r['file']+'.'+str(i))
 if not p.exists():p.write_bytes(part(r,i,4000000))
 print(p,flush=True)
with cf.ThreadPoolExecutor(5) as ex:
 for r in [r for r in rows[::-1] if r['file'].endswith('.mat')]:
  f=pathlib.Path(r['file'])
  if f.exists():continue
  a=[(r,i) for i in range(0,int(r['bytes']),4000000)]
  list(ex.map(piece,a));x=b''.join(pathlib.Path(str(f)+'.'+str(i)).read_bytes() for _,i in a)
  assert hashlib.md5(x).hexdigest()==r['checksum'][4:];f.write_bytes(x)
