from geometry import *
with open('control.csv','w') as f:
 w=csv.writer(f);w.writerow('file second fit A3 B3 error_m'.split())
 with opened() as h:
  for name,i in zip(names,emits):
   y=np.load(name+'.npz')['x']
   for t in range(0,25,3):
    a=y[t*20000:(t+6)*20000];ans=candidate(a)
    if ans is None:w.writerow([name,t,0,0,0,'']);continue
    q,n=ans;u=support(a,q)
    tr=np.array([h['emissions/'+i].attrs[j] for j in 'xy'])
    w.writerow([name,t,n,*u,np.linalg.norm(q-tr)])
