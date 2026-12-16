from em import *
import numpy as np,yaml,csv
from scipy.signal import resample_poly,correlate
from scipy.optimize import least_squares
P=np.array([v['position_m'] for v in yaml.safe_load(open('channels.yaml'))['channels'].values()])
names=['2023-11-26--11-40-00','2023-12-02--04-50-00','2023-12-22--07-40-00']
emits=['2023-11-26--11-41-54','2023-12-02--04-58-02','2023-12-22--07-49-33']
fit=[0,1,3,4,5];hold=[2,6]
def solve(t,p,speed=1470):
 def err(q):return np.linalg.norm(p-[*q,-4],axis=1)/speed-t
 f=min([least_squares(err,z,bounds=([-1500,-6500],[12500,5000])) for z in (p[:,:2].mean(0),p[0,:2],p[-1,:2])],key=lambda z:z.cost)
 return np.r_[f.x,-4]
def locate(y,ref):
 # known emission UTC, estimate each absolute propagation time
 tt=[];snr=[]
 for z in y.T:
  a=np.abs(correlate(z,ref,mode='valid',method='fft'))[60000:160000]
  tt.append(a.argmax()/20000);snr.append(float(a.max()/(np.median(a)+1e-14)))
 t=np.array(tt);q=solve(t[fit],P[fit])
 r=1000*(np.linalg.norm(P-q,axis=1)/1470-t)
 return q,t,r,snr
if __name__=='__main__':
 ref=resample_poly(np.load('reference.npy'),1,5)
 with opened() as f,open('calibration.csv','w') as out:
  w=csv.writer(out);w.writerow('utc est_x est_y gps_x gps_y horizontal_error_m rms_fit_ms excluded_A3_ms excluded_B3_ms min_peak_ratio'.split())
  for name,i in zip(names,emits):
   q,t,r,snr=locate(np.load(name+'.npz')['x'],ref)
   a=f['emissions/'+i].attrs;truth=np.array([a[k] for k in 'xyz'])
   row=[i,*q[:2],*truth[:2],np.linalg.norm(q[:2]-truth[:2]),np.sqrt(np.mean(r[fit]**2)),*r[hold],min(snr)]
   w.writerow(row);print(i,'measured s',t.round(3),'GPS expected', (np.linalg.norm(P-truth,axis=1)/1470).round(3),'error m',row[5],flush=True)
