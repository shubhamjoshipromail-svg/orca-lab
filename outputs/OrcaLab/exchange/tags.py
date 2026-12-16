from pathlib import Path
import json,requests,pandas as pd,hashlib
def record(i):
 p=Path('../../../work/z%d.json'%i)
 return (json.loads(p.read_text()) if p.exists() else requests.get('https://zenodo.org/api/records/'+str(i),timeout=30).json())['files']
index=[]
for i in [13308835,13328931,13333019]:
 for f in record(i):
  name=f['key']
  if name=='foraging_data.csv':
   u='https://zenodo.org/records/13308835/files/'+name
   raw=requests.get(u,timeout=30).content
   assert 'md5:'+hashlib.md5(raw).hexdigest()==f['checksum']
   Path(name).write_bytes(raw)
  else:index.append(dict(deployment=name[:9],file=name,bytes=f['size'],checksum=f['checksum'],url=f'https://zenodo.org/records/{i}/files/{name}'))
d=pd.read_csv('foraging_data.csv').query("population=='SRKW'")
v=pd.DataFrame(index).query('deployment in @d.deployment.values').sort_values('file')
v.to_csv('tag_manifest.csv',index=False)
print(v.groupby('deployment').agg({'file':'size','bytes':'sum'}),v.bytes.sum())
print(d.groupby('deployment').agg({'divenum':'size','kindet':'sum','bzsounds':'sum'}))
