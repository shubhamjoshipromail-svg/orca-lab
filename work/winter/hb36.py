import os
os.environ['TF_NUM_INTRAOP_THREADS']='3'
import tensorflow as tf
from scan36 import *
m=tf.saved_model.load('../tracks/hb')
print(m.signatures['metadata'](),flush=True)
with open('hb36.csv','w') as out:
 w=csv.writer(out);w.writerow(['file','group','t','score'])
 loc=list(csv.DictReader(open('local36.csv')))
 wide=list(csv.DictReader(open('wide36.csv')))
 for f,x in clips():
  for g,k in [('A',0),('B',4)]:
   sec=set(int(r['t']) for r in loc if r['file']==f and r['count']=='1' and r['group']==g and r['shift']=='0')
   for r in wide:
    if r['file']==f and r['x']:sec.update(range(int(r['t']),int(r['t'])+6))
   if not sec:continue
   tt=sorted(sec)
   y=resample_poly(x[:,k:k+3],1,2,axis=0)
   z=np.vstack([y[max(0,t-3)*10000:max(0,t-3)*10000+40000].T for t in tt])
   a=np.concatenate([m.signatures['serving_default'](waveform=tf.constant(b[:,:,None]),context_step_samples=tf.constant(10000,tf.int64))['scores'].numpy().ravel() for b in np.array_split(z,1+len(z)//16)])
   for t,s in zip(tt,a.reshape(len(tt),3)):w.writerow([f,g,t,max(s)])
   out.flush()
