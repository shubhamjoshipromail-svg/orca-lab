from acoustic import *
import glob,csv,collections,pandas as pd,soundfile as sf
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
D=Path('../../outputs/OrcaLab')
def data(ep):
 ann=collections.defaultdict(list)
 if ep:
  for f in glob.glob('../sim/*.txt'):
   for r in csv.DictReader(open(f,encoding='latin1'),delimiter='\t'):
    if r.get('Begin File'):ann[r['Begin File']].append((float(r['Begin Time (s)']),float(r['End Time (s)'])))
  m=pd.read_csv(D/'discovery/external.csv');m['file']=m.url.str.split('/').str[-1]
 else:
  for r in csv.DictReader(open(D/'exchange/lk.csv')):ann[r['filename']].append((float(r['start']),float(r['end'])))
  m=pd.read_csv(D/'exchange/audit.csv')
 for file,g in m.groupby('file'):
  with sf.SoundFile(('../flac/' if ep else '../lime/')+file) as f:
   s=f.samplerate
   neg=[t for t in np.arange(.5,len(f)/s-.5,.5) if not any(a<t+.4 and b>t-.4 for a,b in ann[file])]
   pos=[(r.start+r.end)/2 for r in g.itertuples() if r.end-r.start>=.5 and r.end<len(f)/s]
   x=[]
   for t in pos:
    if not neg:break
    u=min(neg,key=lambda v:abs(t-v));neg.remove(u)
    for a in [t,u]:
     f.seek(round((a-.25)*s));x.append(f.read(s//2))
   if x:yield acoustic(np.stack(x),s)
def dataset(ep):
 X=np.concatenate(list(data(ep)))
 return X,np.arange(len(X))%2==0
X,y=dataset(True);Z,t=dataset(False)
sc=StandardScaler().fit(X)
model=LogisticRegression(C=.05).fit(sc.transform(X),y)
w=model.coef_[0]/sc.scale_;w=np.r_[w,model.intercept_[0]-w@sc.mean_]
p=prob(Z,w)
print('Train EP',len(y),'Check LK',len(t),'AUC',roc_auc_score(t,p),'paired',np.mean(p[::2]>p[1::2]),'p>.8',np.mean(p[t]>.8),np.mean(p[~t]>.8))
np.savetxt('weights.txt',w)
