from possible import *
import soundfile as sf
from scipy import signal,ndimage
from functools import lru_cache
O=root/'cadence';O.mkdir(exist_ok=True)
@lru_cache(None)
def clip(site,f,id,s,e,k):
 if site in ('BP','RB'):
  key=ref.get((f,round(s,3),k))
  path=root/'discovery/audio'/(key+'.wav') if key else Path('triples',f+'_'+id+'.wav')
  y,sr=sf.read(path);assert sr==20000
  return y[3000:3000+round((e-s)*sr)]
 path=Path('../flac' if site=='EP' else '../lime',f)
 sr=sf.info(path).samplerate
 y,_=sf.read(path,start=round(s*sr),stop=round(e*sr),always_2d=True)
 return signal.resample_poly(y[:,0],20000,sr)
@lru_cache(None)
def features(site,f,id,s,e,k):
 y=clip(site,f,id,s,e,k)
 assert abs(len(y)-20000*(e-s))<10
 _,_,z=signal.stft(y,20000,nperseg=500,noverlap=400,padded=False,boundary=None)
 l=20*np.log10(abs(z[10:190])+1e-13)
 profile=l.mean(1)
 contrast=l-ndimage.uniform_filter1d(l,15,axis=0)
 v=np.maximum(contrast-4,0)
 v=ndimage.gaussian_filter(v,(1,2))
 grid=np.linspace(0,v.shape[1]-1,24)
 v=np.stack([np.interp(grid,np.arange(len(a)),a) for a in v])
 return [v-v.mean(1,keepdims=True),profile-profile.mean(),np.log(e-s)]
def groups():
 g=[]
 for site,day,f,k,a in sequences():
  if g and g[-1][2]==f and g[-1][-1][-2:]==a[:2]:g[-1][-1].append(a[-1])
  else:g.append((site,day,f,k,a))
 return g
def sim(q):
 v=np.stack(q).reshape(len(q),-1)
 if v.shape[1]==1:return -abs(v-v.T)
 v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-10)
 return v@v.T
def contrast(m,o):
 a,b,c=o[:,:-2],o[:,1:-1],o[:,2:]
 return (m[a,b]+m[b,c])/2-m[a,c]
def test(groups,feat=0,disjoint=False,high=False):
 rng=np.random.default_rng(20753);stats={};rows=[]
 lookup={f:a for _,_,f,a in json.load(open('../switches/calls.json'))}
 for site,day,f,k,a in groups:
  if high and any(not lookup[f][int(r[0])][3] for r in a):continue
  m=sim([features(site,f,*r)[feat] for r in a])
  o=rng.random((10000,len(a))).argsort(1);o[0]=np.arange(len(a))
  vals=contrast(m,o)[:,::3 if disjoint else 1]
  stats.setdefault((site,day),[]).append(vals)
  if not disjoint:
   for j,v in enumerate(vals[0]):rows.append([site,day,f,k,a[j][1],len(a),j,v,m[j,j+1],m[j+1,j+2],m[j,j+2]])
 z=np.stack([np.hstack(q).mean(1) for q in stats.values()])
 v=z.mean(0);p=np.mean(abs(v)>=abs(v[0])-1e-12)
 print('dates',len(z),'triples',sum(a.shape[1] for q in stats.values() for a in q),'mean',round(v[0],5),'p',round(p,5),'positive',sum(z[:,0]>0),'sites',{s:round(float(z[[site==s for site,d in stats],0].mean()),5) for s in sorted(set(s for s,d in stats))},flush=True)
 return pd.DataFrame(rows,columns='site day file type start run_length index delta ab bc ac'.split())
if __name__=='__main__':
 g=groups()
 print('Runs',len(g),'calls',sum(len(r[-1]) for r in g))
 for k,q,kwargs in [('motion',g,{}),('spectrum',g,{'feat':1}),('duration',g,{'feat':2}),('S01',[r for r in g if r[3]=='S01'],{}),('high',g,{'high':True}),('disjoint',g,{'disjoint':True})]:
  print(k,end=' ');df=test(q,**kwargs)
  if k=='motion':df.to_csv(O/'triples.csv',index=False)
