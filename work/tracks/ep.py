from veto import *
import json
def runep(i):
 pool=[(f,a,b,k) for f,r in sorted(json.load(open('../chorus/events.json')).items()) if Path('../flac',f).exists() for a,b,k,t in r['events'] if t=='call' and .45<b-a<1.25]
 rng=np.random.default_rng(2014+i)
 def clip(index):
  f,a,b,k=pool[index];name=Path('../flac',f);sr=sf.info(name).samplerate
  y,_=sf.read(name,start=int(sr*a),stop=int(sr*b),always_2d=True)
  y=signal.resample_poly(y[:,0],fs,sr)
  y=signal.sosfilt(signal.butter(4,[1000,8200],fs=fs,btype='bandpass',output='sos'),y)
  return y*signal.windows.tukey(len(y),.2)/y.std()
 x,p=load(i);rows=[]
 for trial,t in enumerate(range(2,178,6)):
  noise=x[t*fs:(t+2)*fs]
  rms=np.median(np.std(signal.sosfilt(signal.butter(4,[1000,8200],fs=fs,btype='bandpass',output='sos'),noise,axis=0),axis=0))
  az=rng.uniform(0,360);angles=[az,(az+rng.uniform(45,315))%360]
  gains=rng.uniform(.7,1.3,(2,4));paths=[]
  for a in np.radians(angles):
   r=rng.uniform(150,950)
   dist=np.linalg.norm(p[t+1]-[r*np.sin(a),r*np.cos(a),-rng.uniform(5,55)],axis=1)
   paths.append((dist-dist.mean())/rng.uniform(1465,1475))
  names=rng.choice(len(pool),2,replace=False);s1,s2=map(clip,names)
  def mix(y,k,offset):
   at=(np.arange(N)[:,None]/fs-.88-paths[k]-offset)*fs+len(y)/2
   return gains[k]*np.interp(at,np.arange(len(y)),y,left=0,right=0)
  level=[0,6,12][trial%3];base=noise+rms*10**(level/20)*mix(s1,0,0)
  delay=rng.uniform(.06,.35);amp=rng.uniform(.45,.95)
  for mode in ['single','echo','two']:
   z=base.copy()
   if mode!='single':
    ref=signal.sosfilt(signal.butter(2,rng.uniform(3000,8000),fs=fs,output='sos'),s1) if mode=='echo' else s2
    z+=amp*rms*10**(level/20)*mix(ref,1,delay)
   hits=solutions(z,p[t+1])
   candidates=[(a,b) for a,b in itertools.combinations(hits,2) if wrap(a['az']-b['az'])>=30]
   def match(a,b):return min(max(wrap(a['az']-angles[j]),wrap(b['az']-angles[1-j])) for j in [0,1])<=8
   c=[(echo(z,a,b),match(a,b),similarity(a,b)) for a,b in candidates]
   rows.append([i,t,mode,level,delay,amp,*names,*angles,len(c),int(any(m for s,m,n in c)),int(any(n<.5 for s,m,n in c)),int(any(s<6 for s,m,n in c)),int(any(s<6 and m for s,m,n in c)),int(any(s<6 and n<.5 for s,m,n in c)),int(any(s<6 and n<.5 and m for s,m,n in c))])
 df=pd.DataFrame(rows,columns='id t mode level delay amp call1 call2 az1 az2 pairs matched waveform veto correct combined combined_correct'.split())
 df.to_csv(f'ep{i}.csv',index=False)
 if i==9:pd.DataFrame(pool,columns=['file','start','end','label']).to_csv('epclips.csv')
if __name__=='__main__':runep(int(sys.argv[1]))
