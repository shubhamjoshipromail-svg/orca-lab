import requests,xml.etree.ElementTree as ET,concurrent.futures,hashlib
from pathlib import Path
base='https://acoustic-sandbox.s3.amazonaws.com/'
out=Path('../outputs/OrcaLab/discovery/aws');files=[]
for p in ['2017-09-05-SRKW/LK_20170905_250kHz_SMRU/','2020-06-26-SRKW-Lpod/20200626-1800-1900_local-smru-lime-kiln/']:
 t=ET.fromstring(requests.get(base,params={'prefix':p}).content)
 a=[x for x in t.findall('{*}Contents') if x[0].text.endswith('.wav')]
 for i in [len(a)//4,len(a)//2,3*len(a)//4]:
  x=a[i];files.append((x[0].text,x.find('{*}ETag').text.strip('"')))
def get(info):
 name,h=info;f=out/name.split('/')[-1]
 if not f.exists():
  r=requests.get(base+name,timeout=120);r.raise_for_status();assert r.headers['ETag'].strip(chr(34))==h and len(r.content)==int(r.headers['Content-Length']) and r.content[:4]==b'RIFF';f.write_bytes(r.content)
 print(name,h,flush=True)
with concurrent.futures.ThreadPoolExecutor(5) as e:list(e.map(get,files))
