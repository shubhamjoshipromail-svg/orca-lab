from scan36 import *
from scipy.ndimage import median_filter,maximum_filter1d
from scipy.signal import butter,sosfiltfilt
with open('attenuate36.csv','w') as out:
 w=csv.writer(out);w.writerow('file t removed_fraction fit A3 B3 x y shift_m'.split())
 for f,x in clips():
  rows=[r for r in csv.DictReader(open('wide36.csv')) if r['file']==f and r['x']]
  if not rows:continue
  h=sosfiltfilt(butter(4,[4000,9000],fs=20000,btype='band',output='sos'),x,axis=0)
  e=np.sqrt((h.reshape(-1,40,7)**2).mean(1))
  cut=maximum_filter1d(e>5*median_filter(e,size=(101,1)),size=7,axis=0)
  y=x*(1-cut.repeat(40,axis=0))
  for r in rows:
   t=int(r['t']);a=y[t*20000:(t+6)*20000];v=candidate(a)
   row=[f,t,cut[t*500:(t+6)*500].mean()]
   if v is not None:
    q,m=v;row.extend([m,*support(a,q),*q,np.linalg.norm(q-[float(r['x']),float(r['y'])])])
   w.writerow(row);out.flush()
