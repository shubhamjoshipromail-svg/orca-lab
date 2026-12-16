from scan36 import *
from scipy.signal import butter,sosfiltfilt
with open('refine36.csv','w') as out:
 w=csv.writer(out);w.writerow('file t x y band fit A3 B3 offsetA offsetB'.split())
 for f,x in clips():
  rows=[r for r in csv.DictReader(open('wide36.csv')) if r['file']==f and r['x'] and min(int(r['A3']),int(r['B3']))>=2]
  if not rows:continue
  for row in rows:
   q=np.array([float(row[k]) for k in ['x','y']]);lag=times(q[None])[0];lag-=lag[0]
   for t in range(int(row['t']),int(row['t'])+6):
    idx=np.rint((t+lag)*20000).astype(int)
    if min(idx)<0 or max(idx)+20000>len(x):continue
    a=np.array([x[j:j+20000,i] for i,j in enumerate(idx)]).T
    for lo,hi in [(1200,3500),(3500,8200)]:
     z=rfft(a*windows.tukey(20000,.1)[:,None],40000,axis=0)
     z/=np.maximum(abs(z),1e-9);z[:lo*2]=0;z[hi*2:]=0
     def match(u,v):
      c=abs(irfft(u*v.conj()));c=np.r_[c[-2000:],c[:2001]]
      return int(abs(c.argmax()-2000)<=240 and c.max()>6*np.median(c))
     def count(j):return sum(match(z[:,i],z[:,j]) for i in fit)
     b=np.array([x[(j+260000)%1200000+np.arange(20000) if (j+260000)%1200000<1180000 else (j+260000+np.arange(20000))%1200000,i] for i,j in enumerate(idx)]).T
     zz=rfft(b*windows.tukey(20000,.1)[:,None],40000,axis=0);zz/=np.maximum(abs(zz),1e-9);zz[:lo*2]=0;zz[hi*2:]=0
     w.writerow([f,t,*q,lo,sum(match(z[:,i],z[:,j]) for i,j in train),*map(count,hold),*[sum(match(z[:,i],zz[:,j]) for i in fit) for j in hold]])
