from pathlib import Path
import numpy as np,pandas as pd,soundfile as sf
from scipy import ndimage as nd,signal
from itertools import permutations
import json
O=Path('experiments')
D=pd.read_csv('measurements.csv')
def detect(x):
 _,t,z=signal.stft(x,20000,nperseg=800,noverlap=600)
 db=20*np.log10(np.maximum(abs(z[12:332]),1e-9))
 base=np.median(db,axis=1,keepdims=True)
 a=nd.gaussian_filter(db-base,(.65,2))
 a-=np.median(a,axis=0)
 score=nd.gaussian_filter1d(a.max(axis=0),2)
 mask=nd.binary_closing(score>10,structure=np.ones(10),border_value=0)
 events=[(q.start,q.stop) for (q,) in nd.find_objects(nd.label(mask)[0]) if q.stop-q.start>=12]
 return score,events,np.maximum(a-4,0).reshape(80,4,-1).max(1).T
def iou(a,b,c,d):
 return max(0,min(b,d)-max(a,c))/max(b-a,d-c,max(b,d)-min(a,c))
events=[];clips={};patch=[];ids=[];days=[];times=[];metrics=[];synthetic=[]
rng=np.random.default_rng(77)
for name,g in D.groupby('Soundfile'):
 x,s=sf.read('recordings/'+name,dtype='float32',always_2d=True)
 x=signal.resample_poly(x.mean(1),20000,s)
 score,ev,A=detect(x)
 for l,h in ev:events.append([name,l/100,h/100,float(score[l:h].max())])
 pred=np.zeros(len(score),bool);ref=pred.copy()
 for l,h in ev:pred[l:h]=1
 combos=[]
 for r in g.itertuples():
  l=round(r.FileBeginSec*100);h=min(len(score),round(r.FileEndSec*100));ref[l:h]=1
  intervals=[]
  for j,(a,b) in enumerate(ev):
   v=iou(a,b,l,h)
   if v>=.5:combos.append((v,r.id,j))
   if min(h,b)>max(l,a):intervals.append([round(a/100-r.FileBeginSec,3),round(b/100-r.FileBeginSec,3)])
  rec=dict(events=intervals,score=np.rint(score[l:h]*10).astype(int).tolist())
  clips[str(r.id)]=rec
  valid=[(max(l,a),min(h,b)) for a,b in ev if min(h,b)-max(l,a)>=32]
  if not valid:continue
  starts=np.concatenate([np.arange(a,b-31) for a,b in valid])
  k=int(starts[np.argmax(np.convolve(score[l:h],np.ones(32),'valid')[starts-l])])
  u=A[k:k+32].reshape(4,8,80).mean(1)
  u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-7)
  patch.append(u/2);ids.append(r.id);days.append(r.day);times.append(round(k/100-r.FileBeginSec,4))
  rec['at']=times[-1]
 seen=set();taken=set()
 for v,i,j in sorted(combos,reverse=True):
  if i in seen or j in taken:continue
  seen.add(i);taken.add(j)
 metrics.append([name,len(g),len(ev),len(seen),ref.sum(),pred.sum(),(ref&pred).sum()])
 # Insert a known rising chirp into the first unmarked 2 s of each eligible file.
 gaps=np.flatnonzero(np.convolve(ref.astype(int),np.ones(200,dtype=int),'valid')==0)
 if len(gaps):
  a=gaps[0]*200;y=x[a:a+40000].copy()
  if len(y)==40000:
   t=np.arange(12000)/20000;freq=rng.uniform(900,4100)
   tone=signal.chirp(t,freq,.6,freq+650)*signal.windows.tukey(len(t),.1)
   before=detect(y)[1]
   y[14000:26000]+=tone*np.std(y)/np.std(tone)
   after=detect(y)[1]
   best=lambda e:max([iou(70,130,*q) for q in e]+[0])
   synthetic.append([name,best(before),best(after)])
pd.DataFrame(events,columns=['file','start_s','end_s','peak_db']).to_csv(O/'events.csv',index=False)
stats=pd.DataFrame(metrics,columns=['file','references','predictions','matched','reference_frames','prediction_frames','intersection'])
stats.to_csv(O/'event_scores.csv',index=False)
pd.DataFrame(synthetic,columns=['file','before_iou','after_iou']).to_csv(O/'injections.csv',index=False)
print(stats.iloc[:,1:].sum(),len(synthetic),(np.array(synthetic)[:,1:].astype(float)>=.5).sum(0),flush=True)
X=np.array(patch,dtype='f');days=np.array(days);ids=np.array(ids)
np.savez_compressed(O/'patches.npz',ids=ids,start=times,patch=X,days=days)
def sim(x,y):return x.reshape(len(x),-1)@y.reshape(len(y),-1).T
M=sim(X,X);M[days[:,None]==days]=-2
pairs=[]
for i in range(len(X)):
 js=np.argsort(-M[i])[:5]
 clips[str(ids[i])]['near']=[[int(ids[j]),round(float(M[i,j]),4)] for j in js]
 j=js[0];pairs.append([ids[i],times[i],ids[j],times[j],M[i,j],days[i],days[j],bool(M[j].argmax()==i)])
pd.DataFrame(pairs,columns='query start match match_start cosine day other_day mutual'.split()).sort_values('cosine',ascending=False).to_csv(O/'motifs.csv',index=False)
(O/'events.js').write_text('const eventsByID='+json.dumps(clips,separators=(',',':')))
test=days>='2020-09-29';q=X[test];g=X[~test]
scores=np.stack([sim(q[:,p],g).max(1) for p in permutations(range(4))])
null=np.array([np.median(scores[rng.integers(1,24,len(q)),np.arange(len(q))]) for _ in range(199)])
np.savez(O/'control.npz',scores=scores,null=null)
print(len(X),len(q),len(g),np.median(scores[0]),np.median(null),np.quantile(null,[.025,.975]),np.mean(scores[0]>scores[1:].mean(0)))
