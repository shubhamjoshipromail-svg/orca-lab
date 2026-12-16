from localize import *
import inspect
src=inspect.getsource(phase).replace('2*fs','4*fs').replace('1600','3200').replace('17001','34001')
exec(src)
for i in [9,31]:
 q=[np.load(f'{i}{k}.npz') for k in 'ABCD']
 x=np.stack([v['x'] for v in q],1);p=np.stack([v['pos'] for v in q],1)
 z=[]
 for shift in [0,1]:
  for t in range(179):
   seg=x[t*fs:(t+2)*fs]
   if shift:seg=np.stack([np.roll(x[:,k],j*fs)[t*fs:(t+2)*fs] for k,j in enumerate([0,19,47,73])],1)
   P=p[t].copy();P[:,:2]-=P[:,:2].mean(0)
   r=delays(phase(seg),P)
   if r is None:continue
   loc,err=fit(P,r[0])
   if err<=2.5:z.append([i,t,shift,*loc,err])
 print(i,len(z),sum(v[2] for v in z),np.max(np.linalg.norm(p[:,I]-p[:,J],axis=2)))
 pd.DataFrame(z,columns='id start shift x y rms_ms'.split()).to_csv(f'long{i}.csv',index=False)
