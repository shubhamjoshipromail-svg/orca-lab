from fetch import *
import numpy as np,pandas as pd,soundfile as sf,glob,re,itertools
from scipy import signal,ndimage
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from collections import defaultdict
P=pathlib.Path
D=P('../discovery')
A=defaultdict(list)
def add(f,a,b,l,c):
 A[f].append((float(a),float(b),l.strip() if c.lower().strip() in ('high','h') else ''))
for file in [D/'BP.csv',D/'RB.csv','lk.csv']:
 for r in csv.DictReader(open(file)):add(r['filename'],r['start'],r['end'],r['call_type'],r['confidence'])
for file in glob.glob('../../../work/sim/*.txt'):
 for r in csv.DictReader(open(file,encoding='latin1'),delimiter='\t'):
  if r.get('Begin File'):add(r['Begin File'],r['Begin Time (s)'],r['End Time (s)'],r.get('Call Type') or '',r.get('Confidence') or '')
dev=pd.concat([pd.read_csv(D/f) for f in ['manifest.csv','external.csv']],ignore_index=True)
lk=pd.DataFrame([dict(id='LK'+str(i),site='LK',date=int(r['path'][:8]),label=r['call_type'],url=url+r['filename'],start=float(r['start']),end=float(r['end'])) for i,r in enumerate(csv.DictReader(open('lk.csv'))) if selected(r)])
S=20000
def rms(x):return np.sqrt(np.mean(x*x)+1e-18)
def unit(x):return x/(np.linalg.norm(x)+1e-10)
def features(x):
 f,t,z=signal.stft(x,S,nperseg=800,noverlap=600)
 t=t/(len(x)/S)
 p=ndimage.gaussian_filter(20*np.log10(abs(z)+1e-10),(.55,1.5))
 delta=[];patterns=[];peaks=[];strength=[]
 for a,b in [(400,1100),(1800,4100)]:
  m=(f>=a)&(f<b);v=p[m];h=v.max(0)-np.median(v,axis=0)
  delta.append(np.median(h[(t>=.75)&(t<.95)])-np.median(h[(t>=.25)&(t<.55)]))
  ix=np.abs(t[:,None]-np.linspace(.25,.55,20)).argmin(0)
  peaks.append(f[m][v[:,ix].argmax(0)]);strength.append(h[ix])
  q=np.array([v[:,(t>=j/10)&(t<(j+1)/10)].mean(1) for j in range(2,8)])
  q-=q.mean(0);q-=q.mean(1,keepdims=True);patterns.append(unit(q))
 return (*delta,*patterns,*peaks,*strength)
def item(r,x,mode):
 f=r.url.split('/')[-1];a,b=r.start,r.end
 prev=[l for s,e,l in A[f] if a-5<=s<a and re.fullmatch('S[0-9]+[a-z]*',l)]
 if mode=='raw' and r.label=='S01':assert any(abs(s-a)<.001 and l=='S01' for s,e,l in A[f]),r.id
 y=int(any(b<=s<b+5 and l=='S01' for s,e,l in A[f]))
 L=dict(BP=1800,RB=300,EP=299.99,LK=60)[r.site]
 return dict(id=r.id,site=r.site,date=r.date,label=r.label,file=f,start=a,end=b,dur=b-a,mode=mode,prev=prev.count('S01'),other=len(prev)-prev.count('S01'),target=y,eligible=a>=5 and b+5<=L,isolated=sum(s<b and e>a for s,e,l in A[f])==1,level=20*np.log10(rms(x[:3000])),**dict(zip('lo hi lp hp lf hf ls hs'.split(),features(x[3000:-3000]))))
def old():
 for r in dev.itertuples():
  x,s=sf.read(D/'audio'/(r.id+'.wav'));assert s==S
  yield item(r,x,'raw')
if not P('development.pkl').exists():pd.DataFrame(old()).to_pickle('development.pkl')
d=pd.read_pickle('development.pkl')
print(d.groupby(['site','label']).size(),flush=True)
P('audio').mkdir(exist_ok=True)
def fresh():
 for f,g in lk.groupby(lk.url.str.split('/').str[-1]):
  y,s=sf.read(root/f);assert s==250000
  y=signal.resample_poly(y,2,25)
  free=np.ones(len(y),bool)
  for a,b,l in A[f]:free[max(0,int(S*(a-.1))):int(S*(b+.1))]=False
  gaps=np.where(np.diff(np.r_[0,free,0]))[0].reshape(-1,2)
  for r in g.itertuples():
   a,b=round(r.start*S),round(r.end*S)
   if b+3000>len(y):
    nxt={"LK_20190825_162500_000.wav":"LK_20190825_162600_000.wav","LK_20190827_155700_000.wav":"LK_20190827_155800_000.wav"}[f]
    y=np.r_[y,signal.resample_poly(sf.read(root/nxt,frames=500000)[0],2,25)]
   x=np.pad(y,(3000,3000))[a:b+6000]
   sf.write('audio/'+r.id+'.wav',.85*x/max(abs(x)),S)
   yield item(r,x,'raw')
   for sign,name in [(1,'bright'),(-1,'dark')]:
    k=np.clip(np.log2(np.maximum(1,np.fft.rfftfreq(len(x),1/S))/500)/3,0,1)
    yield item(r,np.fft.irfft(np.fft.rfft(x)*10**(sign*k/2),n=len(x)),name)
   ok=[(i,j) for i,j in gaps if j-i>=len(x)]
   if ok:
    i,j=min(ok,key=lambda ij:min(abs(a-ij[1]),abs(b-ij[0])))
    start=i if i>=b else j-len(x)
    n=y[start:start+len(x)]
    for name,w in [('gap',n),('mix',x+n*rms(x[3000:-3000])/rms(n[3000:-3000]))]:
     yield dict(item(r,w,name),gap_start=start/S)
if not P('test.pkl').exists():pd.DataFrame(fresh()).to_pickle('test.pkl')
z=pd.read_pickle('test.pkl')
perms=np.array(list(itertools.permutations(range(6))))
for band in ['l','h']:
 p=band+'p';templ=unit(np.stack(d.query("site=='BP' and label=='S01'")[p]).mean(0))
 ref=d.query("site!='BP' and label!='S01'")[p].map(lambda a:(templ*a).sum())
 cutoff=ref.quantile(.95);print('threshold',band,cutoff)
 def score(q):
  v=(q@templ.T)[perms,np.arange(6)].sum(1)
  return v[0],(v>=v[0]-1e-10).mean()
 z[band+'score'],z[band+'tail']=zip(*z[p].map(score))
 z[band+'hit']=(z[band+'score']>cutoff)&(z[band+'tail']<.05)
z['shift']=z.lo-z.hi
z['positive']=z['shift']>0
z['onlyL']=z.lhit&~z.hhit;z['onlyH']=z.hhit&~z.lhit
train=d.query("label=='S01' and eligible")
print('train',len(train),train.target.sum())
for m,cols in [('base',['dur','prev','other','level']),('bands',['dur','prev','other','level','lo','hi'])]:
 model=make_pipeline(StandardScaler(),LogisticRegression(C=.1)).fit(train[cols],train.target)
 z[m]=model.predict_proba(z[cols])[:,1]
 z[m+'Err']=(z[m]-z.target)**2
out=z.drop(columns='lp hp lf hf ls hs'.split())
out.to_csv('measurements.csv',index=False)
w=z.query("mode=='raw'")
c=w.query("label=='S01'")
g=c[c.eligible]
print(g.groupby('date').agg({'target':['size','sum'],'baseErr':'mean','bandsErr':'mean','base':'mean','bands':'mean'}).to_string())
print(g.groupby('date')[['baseErr','bandsErr']].mean().mean())
print(w.groupby(['label','date'])[['positive','lhit','hhit','onlyL','onlyH','isolated']].sum())
print(z.query("label=='S01'").groupby('mode').agg({'positive':['size','sum'],'shift':'median','lhit':'sum','hhit':'sum'}))
print('isolated',c[c.isolated].positive.agg(['size','sum']))
rng=np.random.default_rng(390)
def assess(v):
 v=v.reset_index(drop=True)
 groups=list(v.groupby('date').indices.values())
 X=pd.get_dummies(v.date,dtype=float).values
 Y=v[['lo','hi']].values
 for x in [X,np.c_[X,v.dur,v.level]]:
  a,b=(Y-x@np.linalg.lstsq(x,Y,rcond=None)[0]).T
  print('correlation',np.corrcoef(a,b)[0,1])
 def align(i):
  r=v.iloc[i]
  mul=np.clip(np.round(r.hf/r.lf),2,10)
  return np.mean(abs(r.hf-mul*r.lf)<=50)
 F,H,U,V=[np.stack(v[k]) for k in ['lf','hf','ls','hs']]
 mask=(U[:,None,:]>6)&(V[None,:,:]>6)
 hit=(abs(H[None,:,:]-F[:,None,:]*np.rint(H[None,:,:]/F[:,None,:]).clip(2,10))<=50)&mask
 rates=hit.sum(2)/np.maximum(mask.sum(2),1)
 assert np.all(mask.sum(2).diagonal()>0)
 a,b=(Y-X@np.linalg.lstsq(X,Y,rcond=None)[0]).T
 a,b=unit(a),unit(b)
 ix=np.arange(len(a));obs=a@b;actual=rates.diagonal().mean()
 null=[];harm=[]
 for _ in range(4999):
  j=ix.copy()
  for ids in groups:j[ids]=rng.permutation(ids)
  null.append(a@b[j]);harm.append(rates[ix,j].mean())
 print('perm p', (1+(np.abs(null)>=abs(obs)).sum())/5000,'harm',actual,np.mean(harm),(1+np.sum(np.array(harm)>=actual))/5000)
 for ids in groups:
  print(v.date.iloc[ids[0]],np.corrcoef(Y[ids].T)[0,1],rates.diagonal()[ids].mean(),rates[np.ix_(ids,ids)].mean(),v['shift'][ids].median())
assess(c)
print('isolated only')
assess(c[c.isolated])
