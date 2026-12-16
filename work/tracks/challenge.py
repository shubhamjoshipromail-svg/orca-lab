from multi import *
root=out.parent/'discovery'
clips=pd.read_csv(root/'observations.csv')
def runtrials(i):
 rng=np.random.default_rng(4300+i)
 x,p=load(i)
 site='BP' if i in [3,65] else 'RB'
 pool=clips[(clips.site==site)&clips.duration.between(.45,1.25)].id.to_numpy()
 def call(name):
  y,s=sf.read(root/'audio'/(name+'.wav'));assert s==fs
  y=y[3000:-3000];y=signal.sosfilt(signal.butter(4,[1000,8200],fs=fs,btype='bandpass',output='sos'),y)
  return y*signal.windows.tukey(len(y),.2)/y.std()
 rows=[]
 for trial,t in enumerate(range(1,178,6)):
  noise=x[t*fs:(t+2)*fs]
  rms=np.median(np.std(signal.sosfilt(signal.butter(4,[1000,8200],fs=fs,btype='bandpass',output='sos'),noise,axis=0),axis=0))
  az=rng.uniform(0,360);angles=[az,(az+rng.uniform(45,315))%360]
  gains=rng.uniform(.8,1.2,(2,4));paths=[]
  for a in np.radians(angles):
   r=rng.uniform(150,950)
   dist=np.linalg.norm(p[t+1]-[r*np.sin(a),r*np.cos(a),-rng.uniform(5,55)],axis=1)
   paths.append((dist-dist.mean())/rng.uniform(1465,1475))
  names=rng.choice(pool,2,replace=False);s1,s2=map(call,names)
  def mix(y,k,offset):
   at=(np.arange(N)[:,None]/fs-.95-paths[k]-offset)*fs+len(y)/2
   return gains[k]*np.interp(at,np.arange(len(y)),y,left=0,right=0)
  level=[0,6,12][trial%3];base=noise+rms*10**(level/20)*mix(s1,0,0)
  for mode in ['single','echo','two']:
   z=base.copy()
   if mode!='single':z+=.75*rms*10**(level/20)*mix(s1 if mode=='echo' else s2,1,.2)
   hits=solutions(z,p[t+1])
   candidates=[(a,b) for a,b in itertools.combinations(hits,2) if wrap(a['az']-b['az'])>=30]
   def match(a,b):return min(max(wrap(a['az']-angles[j]),wrap(b['az']-angles[1-j])) for j in [0,1])<=8
   c=[(similarity(a,b),match(a,b),min(a['frames'],b['frames'])) for a,b in candidates]
   rows.append([i,t,site,mode,level,*names,*angles,len(hits),len(c),min([s for s,m,n in c],default=2),int(any(m for s,m,n in c)),int(any(s<.5 for s,m,n in c)),int(any(s<.5 and m for s,m,n in c)),int(any(s<.5 and n>=8 for s,m,n in c)),int(any(s<.5 and n>=8 and m for s,m,n in c))])
 df=pd.DataFrame(rows,columns='id t site mode level call1 call2 az1 az2 hits pairs min_similarity matched accepted correct tonal correct_tonal'.split())
 df.to_csv(f'trial{i}.csv',index=False)
 print(i,df.groupby('mode')[['matched','accepted','correct','tonal','correct_tonal']].sum(),flush=True)
if __name__=='__main__':runtrials(int(sys.argv[1]))
