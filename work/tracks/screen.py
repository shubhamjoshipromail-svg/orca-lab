import os
os.environ['TF_NUM_INTRAOP_THREADS']='3'
import tensorflow as tf,numpy as np,soundfile as sf,scipy.signal as sig,glob,time
m=tf.saved_model.load('hb')
print(m.signatures['metadata']())
def screen(x):
 x=np.asarray(x,np.float32)
 sc=m.signatures['serving_default'](waveform=tf.constant(x[None,:,None]),context_step_samples=tf.constant(10000,tf.int64))['scores'].numpy().ravel()
 print(len(sc),np.quantile(sc,[0,.25,.5,.75,.9,1]),flush=True)
 return sc
for _ in range(1400):
 for f in sorted(glob.glob('[0-9]*[ABCD].npz')):
  if not os.path.exists(f+'.npy') and time.time()-os.stat(f).st_mtime>1:
   print(f);np.save(f+'.npy',screen(sig.resample_poly(np.load(f)['x'],1,2)))
 if len(glob.glob('*.npz.npy'))>=28:break
 time.sleep(3)
