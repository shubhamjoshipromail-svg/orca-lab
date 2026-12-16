import csv,collections,json,requests,concurrent.futures,hashlib,base64,time
from pathlib import Path
import soundfile as sf
from scipy.signal import resample_poly
w=Path('../../../work');files=collections.defaultdict(list)
root='https://storage.googleapis.com/noaa-passive-bioacoustic/'
prefix='dclde/2027/dclde_2027_killer_whales/simres/audio/'
cache=w/'flac';cache.mkdir(exist_ok=True)
objects=requests.get('https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o',params={'prefix':prefix}).json()['items']
lookup={i['name'].split('/')[-1]:i for i in objects}
for p in sorted((w/'sim').glob('*')):
 for r in csv.DictReader(open(p,encoding='latin-1'),delimiter='\t'):
  if r.get('Call Type') in ['S01','S04'] and r.get('Confidence','').lower()=='high':
   files[r['Begin File']].append(r)
files={f:g for f,g in files.items() if any(r['Call Type']=='S01' for r in g)}
print(len(files),sum(int(lookup[f]['size']) for f in files),flush=True)
def fetch(name):
 obj=lookup[name];dest=cache/name
 for j in range(5):
  try:
   if dest.exists():return
   r=requests.get(root+obj['name'],timeout=100);r.raise_for_status()
   assert base64.b64encode(hashlib.md5(r.content).digest()).decode()==obj['md5Hash']
   dest.write_bytes(r.content);print(name,flush=True);return
  except Exception as ex:print(name,ex,flush=True);time.sleep(2)
 raise RuntimeError(name)
with concurrent.futures.ThreadPoolExecutor(8) as e:list(e.map(fetch,files))
rows=[]
for name,g in sorted(files.items()):
 with sf.SoundFile(cache/name) as h:
  s=h.samplerate
  for r in g:
   a,b=[float(r[k+' Time (s)']) for k in ['Begin','End']]
   assert a>=0 and b-a>0 and b<=h.frames/s+.01,(name,a,b)
   l=round((a-.15)*s);u=round((b+.15)*s)
   h.seek(max(l,0));x=h.read(u-max(l,0),dtype='float32',always_2d=True).mean(1)
   import numpy as np
   x=np.pad(x,(max(0,-l),max(0,u-h.frames)))
   y=resample_poly(x,20000,s);id='EP'+str(len(rows)+1)
   sf.write('audio/'+id+'.wav',y,20000,subtype='FLOAT')
   rows.append((id,'EP',name[15:23],r['Call Type'],r['Pod'],root+lookup[name]['name'],a,b,r['Selection'],l<0 or u>h.frames))
with open('external.csv','w') as f:
 c=csv.writer(f);c.writerow('id site date label pod url start end selection edge'.split());c.writerows(rows)
