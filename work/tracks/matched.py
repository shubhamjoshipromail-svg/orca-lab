from veto import *
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
from scipy.ndimage import uniform_filter1d
root=out.parent/'discovery'
def spec(y):
 return signal.stft(y,fs,nperseg=500,noverlap=300,padded=False,boundary=None)[2][25:205]
def features(S):
 z=np.log(abs(S)**2+1e-16)
 a=z-uniform_filter1d(z,15,axis=0)
 profile=z.max(1);profile-=profile.mean()
 return np.r_[profile,a.mean(1),a.std(1),np.quantile(a,.95,axis=1)]
def read(y):
 y=signal.sosfilt(signal.butter(4,[1000,8200],fs=fs,btype='bandpass',output='sos'),y)
 return y*signal.windows.tukey(len(y),.2)/y.std()
def fitmodel():
 d=pd.read_csv(root/'observations.csv')
 d=d[d.label.isin(['S01','S04'])&d.duration.between(.45,1.25)]
 print('train',d.groupby(['site','label']).size())
 X=[]
 for f in d.id:
  y,s=sf.read(root/'audio'/(f+'.wav'));assert s==fs
  X.append(features(spec(read(y[3000:-3000]))))
 return make_pipeline(StandardScaler(),LogisticRegression(C=.01,class_weight='balanced',max_iter=2000)).fit(X,d.label=='S01')
def extract(r):
 f=Path('../flac',r.file);sr=sf.info(f).samplerate
 y,_=sf.read(f,start=int(sr*r.start),stop=int(sr*r.end),always_2d=True)
 return read(signal.resample_poly(y[:,0],fs,sr))
def align(z,h):
 delay=np.r_[0,-np.rint(h['lag'][:3]*20).astype(int)];delay-=min(delay)
 n=N-max(delay)
 S=np.stack([spec(z[d:d+n,k]) for k,d in enumerate(delay)])
 coherent=abs(S.mean(0))**2/(np.mean(abs(S)**2,0)+1e-16)
 return S.mean(0),S.mean(0)*np.maximum(.03,coherent)**2
def runassign():
 rng=np.random.default_rng(41821)
 model=fitmodel();score=lambda S:model.decision_function([features(S)])[0]
 d=pd.read_csv('epclips.csv')
 pairs=[]
 for f,g in d.groupby('file'):
  pa,pb=[rng.permutation(g.index[g.label==k]) for k in ['S01','S04']]
  pairs.extend(zip(pa,pb))
 rng.shuffle(pairs)
 p1,p4=zip(*pairs)
 print('Matched files',len(pairs))
 rows=[]
 for idx,i in enumerate([9,12,23,31,85]):
  x,p=load(i)
  for j in range(10):
   trial=idx*10+j;t=7+j*16
   if trial>=len(pairs):break
   names=[p1[trial],p4[trial]];rng.shuffle(names)
   clean=[extract(d.loc[k]) for k in names];truth=int(d.loc[names[0]].label=='S01')
   noise=x[t*fs:(t+2)*fs];z=noise.astype(float).copy()
   rms=np.median(np.std(signal.sosfilt(signal.butter(4,[1000,8200],fs=fs,btype='bandpass',output='sos'),noise,axis=0),axis=0))
   az=rng.uniform(0,360);angles=[az,(az+rng.uniform(45,315))%360]
   for k,a in enumerate(np.radians(angles)):
    r=rng.uniform(150,950)
    dist=np.linalg.norm(p[t+1]-[r*np.sin(a),r*np.cos(a),-rng.uniform(5,55)],axis=1)
    paths=(dist-dist.mean())/rng.uniform(1465,1475)
    at=(np.arange(N)[:,None]/fs-1-paths)*fs+len(clean[k])/2
    z+=rng.uniform(.7,1.3,(1,4))*rms*2*np.interp(at,np.arange(len(clean[k])),clean[k],left=0,right=0)
   chosen=None
   for a,b in itertools.combinations(solutions(z,p[t+1]),2):
    if wrap(a['az']-b['az'])>=30 and echo(z,a,b)<6:
     chosen=[a,b];break
   result=[i,t,*names,truth,*angles,*[score(spec(y)) for y in clean]]
   if chosen:
    order=min([[0,1],[1,0]],key=lambda o:sum(wrap(chosen[o[k]]['az']-angles[k]) for k in range(2)))
    hits=[chosen[n] for n in order]
    if all(wrap(h['az']-a)<=8 for h,a in zip(hits,angles)):
     parts=[align(z,h) for h in hits]
     def save(k,y):
      sf.write(out/f'm{trial}-{k}.wav',.92*y/(max(abs(y))+1e-12),fs)
     save('mix',signal.sosfilt(signal.butter(4,700,fs=fs,btype='highpass',output='sos'),z[:,2]))
     for idx2,h in enumerate(hits):
      save(idx2,h['beam']);save('ref'+str(idx2),clean[idx2])
     result.extend([h['az'] for h in hits]+[score(parts[k][c]) for c in range(2) for k in range(2)])
   rows.append(result+[np.nan]*(15-len(result)))
 a=pd.DataFrame(rows,columns='id t clipA clipB isS01_A trueA trueB cleanA cleanB azA azB beamA beamB maskA maskB'.split())
 a.to_csv(out/'samefile.csv',index=False)
 for k in ['clean','beam','mask']:
  u=a.dropna(subset=[k+'A']).copy()
  u['right']=(u[k+'A']>u[k+'B'])==u.isS01_A
  print(k,len(u),u.right.sum(),u.groupby('id').right.agg(['sum','size']))
if __name__=='__main__':runassign()
