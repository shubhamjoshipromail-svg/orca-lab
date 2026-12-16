from features import *
import csv,soundfile as sf,sys,hashlib
if sys.argv[1]=='base':
 train=[];noise=[]
 for r in csv.DictReader(open('../measurements.csv')):
  x,s=sf.read('../audio/'+r['id']+'.wav',dtype='float32')
  train.append(window(spect(x,s)))
 for f,day,start in np.load('../experiments/background.npz')['info']:
  with sf.SoundFile('../recordings/'+f) as h:
   s=h.samplerate;h.seek(round(float(start)*s))
   x=h.read(2*s,always_2d=True,dtype='float32').mean(1)
   noise.append(window(spect(x,s)))
 np.savez('base.npz',train=train,noise=noise)
else:
 a=[]
 with sf.SoundFile('aws/train.flac') as h:
  print(h.frames,h.samplerate)
  for x in h.blocks(blocksize=round(h.samplerate*1.28),dtype='float32'):
   if len(x)==round(h.samplerate*1.28):a.append(window(spect(x,h.samplerate)))
 assert len(a)>780
 b=np.load('base.npz')
 np.savez('train.npz',X=np.concatenate([b['train'],a]),noise=b['noise'])
 print('base',len(b['train']),'aws',len(a),'background',len(b['noise']))
