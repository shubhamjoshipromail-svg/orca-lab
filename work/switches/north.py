from pathlib import Path
import requests,hashlib,json,concurrent.futures as cf
z=json.load(open('orca.json'))
files=sorted(z['files'],key=lambda x:x['size'])
def part(a,start=0,length=None):
 p=Path(a['key']+('.head' if length else ''))
 if p.exists():return
 u='https://zenodo.org/records/7657352/files/'+a['key']
 r=requests.get(u,headers={'Range':f'bytes={start}-{start+length-1}'} if length else {},timeout=90)
 r.raise_for_status()
 if length:assert r.status_code==206
 else:assert 'md5:'+hashlib.md5(r.content).hexdigest()==a['checksum']
 p.write_bytes(r.content);print(p,len(r.content),flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as ex:list(ex.map(lambda a:part(a,0,131072 if a['size']>1e8 else None),files[:4]))
