from localize import *
import inspect,soundfile as sf
out=Path('../../outputs/OrcaLab/tracks')
d=pd.read_csv(out/'strict.csv')
print(d[(d.id==65)&d.second.isin([113,118])][['second','azimuth','range_m','rms_ms','sensitivity_deg','movingFrames','hb','tone_frames','strength']].round(4))
q=[np.load(f'65{k}.npz') for k in 'ABCD']
x=np.stack([v['x'] for v in q],1);p=np.stack([v['pos'] for v in q],1)
src=inspect.getsource(phase)
for lo,hi in [(800,8500),(800,3000),(3000,8500),(2000,8500)]:
 exec(src.replace('1600',str(2*lo)).replace('17001',str(2*hi+1)))
 for t in [113,118]:
  P=p[t].copy();P[:,:2]-=P[:,:2].mean(0)
  r=delays(phase(x[t*fs:(t+1)*fs]),P)
  if r is None: print(lo,hi,t,'no closure');continue
  xy,e=fit(P,r[0]);print(lo,hi,t,round(np.degrees(np.arctan2(*xy))%360,1),round(e,3))
y,s=sf.read(out/'65.wav');sf.write(out/'review.wav',y[110*s:122*s],s)
