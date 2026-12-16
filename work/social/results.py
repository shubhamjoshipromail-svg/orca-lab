"""Export selected clips and surrounding species checks. Inputs from spatial.py."""
from pathlib import Path
import zipfile,sys,io,csv,hashlib
import numpy as np, soundfile as sf,scipy.signal as sg
def encode(z,name,x):
 a=io.BytesIO()
 scale=max(float(abs(x).max()),1e-9)*1.01
 sf.write(a,x/scale,20000,format='FLAC',subtype='PCM_16')
 z.writestr(name+'.flac',a.getvalue())
 return scale
def pack(ids):
 with zipfile.ZipFile('FjordSignals.zip','w') as z,open('signals.csv','w') as out:
  w=csv.writer(out);w.writerow(['name','utc','scale','a','b','c','d'])
  for i in ids:
   x=[np.load(str(i)+k+'.audio.npy',mmap_mode='r') for k in 'ABCD']
   for k in 'ABCD':
    for suffix in ['.npy','.stamp.npy']:z.write(str(i)+k+suffix)
   stamps=np.load(str(i)+'A.stamp.npy')
   for s in [0,1]:
    file=f'scan{i}-{s}.csv';z.write(file)
    for r in csv.DictReader(open(file)):
     t=int(r['t']);q=(t+s*np.array([0,19,47,73]))%1500
     name=f'{i}-{s}-{t}'
     a=encode(z,name,np.stack([m[j*20000:(j+1)*20000] for m,j in zip(x,q)],1))
     w.writerow([name,stamps[t],a,*q])
   print('PACKED',i,z.fp.tell(),flush=True)
  out.flush();z.write('signals.csv')
 print('SIZE',Path('FjordSignals.zip').stat().st_size,hashlib.file_digest(open('FjordSignals.zip','rb'),'sha256').hexdigest(),flush=True)
def screen(ids,model):
 import tensorflow as tf
 m=tf.saved_model.load(model).signatures['serving_default']
 def run(a):
  pred=m(waveform=tf.constant(a[:,:,None]),context_step_samples=tf.constant(10000,tf.int64))['scores'].numpy()
  return pred.reshape(len(a),-1)
 with open('humpback.csv','w') as out:
  w=csv.writer(out);w.writerow('id buoy start score'.split())
  for i in ids:
   for k in 'ABCD':
    x=sg.resample_poly(np.load(str(i)+k+'.audio.npy'),1,2)
    # Unique 3.9124 s contexts sampled once per two seconds around each event.
    ix='ABCD'.index(k);ts=set()
    for s in [0,1]:
     for r in csv.DictReader(open(f'scan{i}-{s}.csv')):
      t=(int(r['t'])+s*[0,19,47,73][ix])%1500
      ts.update(max(0,min(1496,j)) for j in [t-3,t-1])
    ts=sorted(ts)
    for j in range(0,len(ts),32):
     tt=ts[j:j+32];a=np.stack([x[t*10000:t*10000+40000] for t in tt])
     b=run(a);assert b.shape==(len(a),1) and np.isfinite(b).all()
     for t,v in zip(tt,b):w.writerow([i,k,t,v[0]])
    print('SCREEN',i,k,len(ts),flush=True);out.flush()
