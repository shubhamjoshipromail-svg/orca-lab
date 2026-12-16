import requests,csv,struct,concurrent.futures,io,hashlib,random,time
from pathlib import Path
from collections import defaultdict
import numpy as np,soundfile as sf
from scipy.signal import resample_poly
out=Path('audio');out.mkdir(exist_ok=True)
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
rows=[];headers={}
for site,folder in [('BP','boundarypass'),('RB','straitofgeorgia_globus-robertsbank')]:
 groups=defaultdict(list)
 for j,r in enumerate(csv.DictReader(open(site+'.csv'))):
  if r['kw_ecotype']=='SRKW' and r['confidence']=='High' and r['call_type'] in {'S01','S04','S42','S44','S16','S19','S10','S02i','S18','S17','S36'}:
   url=root+folder+'/'+r['filename']
   groups[r['path'][:8],r['call_type']].append((site+str(j),site,r['path'][:8],r['call_type'],r['pod'],url,float(r['start']),float(r['end'])))
 for (_,k),a in sorted(groups.items()):rows+=a if k=='S01' else random.Random(79).sample(a,min(4,len(a)))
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
with open('manifest.csv','w') as f:
 w=csv.writer(f);w.writerow('id site date label pod url start end'.split());w.writerows(rows)
print(len(rows),flush=True)
with concurrent.futures.ThreadPoolExecutor(9) as e:
 for f in concurrent.futures.as_completed([e.submit(header,u) for u in set(r[5] for r in rows)]):
  if f.exception():print('header',f.exception(),flush=True)
 for f in concurrent.futures.as_completed([e.submit(load,r) for r in rows]):
  if f.exception():print('load',f.exception(),flush=True)
