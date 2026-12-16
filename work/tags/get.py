import requests,hashlib,csv,concurrent.futures as cf,time,pathlib
rows=list(csv.DictReader(open('../../outputs/OrcaLab/exchange/tag_manifest.csv')))
def get(r):
 f=r['file']; p=pathlib.Path(f)
 if p.exists():return
 for j in range(5):
  try:
   a=requests.get(r['url'],timeout=90);print(f,a.status_code,len(a.content),flush=True)
   assert hashlib.md5(a.content).hexdigest()==r['checksum'][4:]
   p.write_bytes(a.content);return
  except Exception as e:print(e,flush=True);time.sleep(3+j*5)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as ex:list(ex.map(get,[r for r in rows if r['file'].endswith('.mat')]))
