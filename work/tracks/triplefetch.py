import requests,csv,struct,concurrent.futures,io,hashlib,random,time
from pathlib import Path
from collections import defaultdict
import numpy as np,soundfile as sf
from scipy.signal import resample_poly
out=Path('triples');out.mkdir(exist_ok=True)
root='https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/vfpa/audio/'
def get(url,l,h):
 for j in range(5):
  try:
   r=requests.get(url,headers={'Range':f'bytes={l}-{h-1}'},timeout=40)
   assert r.status_code==206 and len(r.content)==h-l and r.headers['Content-Range'].startswith(f'bytes {l}-'),(r.status_code,r.headers.get('Content-Range'))
   return r.content
  except Exception as e:
   if j==4:raise
   time.sleep(1)
def header(url):
 d=get(url,0,4096);pos=d.index(b'data')
 fmt,ch,s,_,stride,bits=struct.unpack_from('<HHIIHH',d,20)
 assert fmt==1 and ch==1,(fmt,ch,url)
 headers[url]=(pos+8,s,stride,bits)
def load(item):
 id,site,day,label,pod,url,a,b=item
 f=out/(id+'.wav')
 if f.exists():return
 offset,s,stride,bits=headers[url]
 start=max(0,round((a-.15)*s));end=round((b+.15)*s)
 data=get(url,offset+start*stride,min(offset+end*stride,57600044) if id=='RB1350' else offset+end*stride)
 y=sf.read(io.BytesIO(data),samplerate=s,channels=1,format='RAW',subtype=f'PCM_{bits}',endian='LITTLE',dtype='float32')[0]
 y=resample_poly(y,20000,s)
 sf.write(f,y,20000,subtype='FLOAT')
from possible import sequences,ref
headers={};rows={}
for site,day,f,k,a in sequences():
 if site not in ('RB','BP'):continue
 url=root+('boundarypass' if site=='BP' else 'straitofgeorgia_globus-robertsbank')+'/'+f
 for id,s,t,_ in a:
  if (f,round(s,3),k) in ref:continue
  name=f+'_'+id
  rows[name]=(name,site,day,k,None,url,s,t)
print(len(rows),flush=True)
with concurrent.futures.ThreadPoolExecutor(5) as ex:
 list(ex.map(header,set(r[5] for r in rows.values())))
 list(ex.map(load,rows.values()))
