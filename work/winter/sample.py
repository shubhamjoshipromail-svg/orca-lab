from lib import *
import soundfile as sf,io,numpy as np,scipy.signal as sig
def get(name,size):
 p,n=next(line.split() for line in open('bottom.txt') if name in line)
 dst=Path(name+'.part')
 if not dst.exists():
  r=requests.get(url+p,auth=auth,headers={'Range':f'bytes=0-{size-1}'},timeout=120)
  assert r.status_code==206 and len(r.content)==size
  dst.write_bytes(r.content)
 f=sf.SoundFile(io.BytesIO(dst.read_bytes()));print(name,f.channels,f.samplerate,len(f),flush=True)
 assert f.channels==7 and f.samplerate==200000
 return f
if __name__=='__main__':
 f=get('2023-11-26--11-40-00',4000000)
 print(f.read(100).shape)
