from multi import *
from localize import run
from pathlib import Path
out=Path('../../outputs/OrcaLab/array')
chs=['A','B','C','Top']
def getarray(c):
 return np.stack([np.load(f'fjord_{k}_{c}.npy',mmap_mode='r') for k in 'ABCD'],axis=1)
def extract(c):
 x=signal.resample_poly(getarray(c),1,5,axis=0)
 ref,p=load(65)
 if c=='A':print('same',abs(x[fs:-fs]-ref[89*fs:137*fs]).max())
 d=run(65,x,p[88:138]);d['second']+=88;d['channel']=c
 d['admit']=(d.tone_frames>=10)&(d.sensitivity_deg<=10)&d.range_m.between(75,3000)
 d.to_csv(f'rep{c}.csv',index=False)
 rows=[]
 for t in range(90,136):
  for h in solutions(x[(t-88)*fs:(t-86)*fs],p[t+1]):
   rows.append([c,t,h['az'],h['radius'],h['rms'],h['frames']])
 pd.DataFrame(rows,columns='channel second azimuth range_m rms_ms frames'.split()).to_csv(f'two{c}.csv',index=False)
 print(c,d[d.second.isin([113,118])][['second','azimuth','range_m','tone_frames','admit']].round(2),flush=True)
def report():
 a=pd.concat([pd.read_csv(f'rep{c}.csv') for c in chs]);b=pd.concat([pd.read_csv(f'two{c}.csv') for c in chs])
 a.to_csv(out/'recovered.csv',index=False);b.to_csv(out/'longer.csv',index=False)
 d=pd.read_csv('sources65.csv');rows=[]
 for r in d[d.second.between(90,135)].itertuples():
  for c in chs:
   def match(df):
    subset=df[(df.second==r.second)&(df.channel==c)]
    if len(subset)==0:return np.nan,np.nan,False
    m=subset.iloc[wrap(subset.azimuth-r.azimuth).argmin()]
    return m.azimuth,wrap(m.azimuth-r.azimuth),bool(m.get('admit',m.get('frames',0)>=8))
   rows.append([r.second,c,r.azimuth,*match(a),*match(b)])
 s=pd.DataFrame(rows,columns='second channel original angle1 delta1 tonal1 angle2 delta2 tonal2'.split())
 s.to_csv(out/'matches.csv',index=False);print(s.round(2).to_string(index=False))
if __name__=='__main__':
 import time
 for c in chs:
  while not all(Path(f'fjord_{k}_{c}.npy').exists() for k in 'ABCD'):time.sleep(3)
  extract(c)
 report()
