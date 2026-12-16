from calibration import *
def blindtime(T,speed):
 # The source emission time is unavailable. Remove the common offset.
 def err(q):
  r=np.linalg.norm(P[fit]-[*q,-4],axis=1)/speed-T
  return r-r.mean()
 sols=[least_squares(err,z,bounds=([-1500,-6500],[12500,5000])) for z in [P[0,:2],P[4,:2],P[3,:2]]]
 sol=min(sols,key=lambda z:z.cost)
 return np.r_[sol.x,-4]
if __name__=='__main__':
 ref=resample_poly(np.load('reference.npy'),1,5)
 with opened() as f,open('profile.csv','w') as dst:
  w=csv.writer(dst);w.writerow('utc est_x est_y error_m excluded_A3_ms excluded_B3_ms speed_span_m'.split())
  for name,i in zip(names,emits):
   _,t,_,_=locate(np.load(name+'.npz')['x'],ref)
   q=blindtime(t[fit],1470)
   a=f['emissions/'+i].attrs;truth=np.array([a[k] for k in 'xyz'])
   r=1000*(np.linalg.norm(P-q,axis=1)/1470-t);r-=r[fit].mean()
   spread=np.linalg.norm(blindtime(t[fit],1460)-blindtime(t[fit],1480))
   w.writerow([i,*q[:2],np.linalg.norm(q[:2]-truth[:2]),*r[hold],spread])
