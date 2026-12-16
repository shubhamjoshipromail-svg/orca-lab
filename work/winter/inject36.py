from scan36 import *
from scipy.signal import butter,sosfilt
sos=butter(4,[1200,8200],fs=20000,btype='band',output='sos')
def rms(y):return sosfilt(sos,y,axis=0).std(0)
base=Path('../../outputs/OrcaLab/units')
calls=[r['idx'] for r in csv.DictReader(open(base/'predictions.csv')) if r['current']=='S01']
rng=np.random.default_rng(1523)
with open('inject36.csv','w') as out:
 w=csv.writer(out);w.writerow('file t clip snr echo fit A3 B3 error_m'.split())
 for path in sorted(Path('.').glob('2023-12-*.npz')):
  if path.stem in names:continue
  for t,y in enumerate(np.load(path)['x'].reshape(-1,120000,7)):
   q=rng.uniform([4300,-2300],[7200,-400])
   delay=times(q[None])[0];starts=np.rint((delay-delay.min()+.55)*20000).astype(int)
   idx=rng.choice(calls);z,r=sf.read(base/'audio'/(idx+'.wav'));assert r==16000
   z=resample_poly(z,5,4)[:40000];z/=rms(z)
   for echo in [0,1]:
    mix=np.zeros_like(y)
    for j,i in enumerate(starts):
     mix[i:i+len(z),j]=z
     if echo:
      for m in range(5):
       h=i+rng.integers(40,1500)
       mix[h:h+len(z),j]+=z*rng.choice([-1,1])*.8
    mix*=rms(y)/rms(mix[starts.min():starts.max()+len(z)])*np.sqrt(len(z)/(starts.max()-starts.min()+len(z)))
    for level in [-20,-10,0,10]:
     a=y+10**(level/20)*mix
     ans=candidate(a);row=[path.stem,t*6,idx,level,echo]
     if ans is not None:
      p,n=ans;row.extend([n,*support(a,p),np.linalg.norm(p-q)])
     w.writerow(row)
