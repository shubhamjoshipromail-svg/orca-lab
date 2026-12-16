import json,numpy as np,pandas as pd,torch,soundfile as sf,hashlib,os,shutil
from scipy import signal,ndimage
from pathlib import Path
from torch import nn
from sklearn.metrics import classification_report
from sequence import sequence
torch.set_num_threads(2);torch.manual_seed(725);np.random.seed(725)
meta=json.load(open('events.json'));classes=['call','whistle','click','gap']
for p in ['audio','plots','review']:Path(p).mkdir(exist_ok=True)
def features(x,s):
 # two views covering the same time bins, including ultrasonic transients
 x=x.astype('float32');x-=x.mean()
 x=signal.resample_poly(x,96000,s)
 t=x.reshape(64,960)
 z=np.abs(np.fft.rfft(t*np.hanning(960),axis=1))
 a=np.c_[z[:,3:99].reshape(64,48,2).mean(2),z[:,100:420].reshape(64,16,20).mean(2)]
 a=20*np.log10(a+1e-9);a-=np.median(a)
 b=a-np.median(a,axis=0)
 sub=x.reshape(64,16,60)
 c=np.max(abs(sub),axis=2);c=20*np.log10(1e-9+c);c-=np.median(c)
 return np.stack([a,b,np.tile(c,(1,4))]).transpose(0,2,1).clip(-45,45).astype('float32')/15
def cut(y,s,t):
 i=round(s*(t-.32));n=round(s*.64)
 return y[i:i+n].copy() if i>=0 and i+n<=len(y) else None
def load(f):
 y,s=sf.read('raw/'+f,dtype='float32');assert y.ndim==1 and s>=96000
 return y,s
def prep():
 X=[];rows=[];g=0
 for f,v in meta.items():
  y,s=load(f);a=v['events'];role=v['role'];last=None
  centers=np.arange(.55,len(y)/s-.55,1.13)
  gaps=[t for t in centers if all(t+.48<r[0] or t-.48>r[1] for r in a)]
  count=min(len(gaps),max(2,sum(bool(r[3]) for r in a)//2))
  for l,h,k,c in a+[(t-.32,t+.32,'gap','gap') for t in np.random.choice(gaps,count,replace=False)]:
   if not c:last=None;continue
   t=(l+h)/2;x=cut(y,s,t)
   if x is None or h<=l:last=None;continue
   id='C%05d'%len(X)
   if c=='call':
    if last is None or not(.1<=l-last[0]<=10 and last[1]<=min(l,t-.32)):g+=1
    last=(h,t+.32);group='B'+str(g)
   else:group='';last=None
   row=dict(id=id,file=f,day=v['day'],site='LK' if role=='external' else 'EP',role=role,start=l,end=h,type=k,truth=c,group=group,sha=hashlib.sha256(x.tobytes()).hexdigest(),overlap=any(max(u,t-.32)<min(w,t+.32) and (u,w)!=(l,h) for u,w,_,_ in a))
   rows.append(row);X.append(features(x.copy(),s))
  del y
 d=pd.DataFrame(rows);assert d.groupby('sha').role.nunique().max()==1 and d.groupby('day').role.nunique().max()==1
 d.to_csv('labels.csv',index=False);np.save('input.npy',np.array(X))
class Net(nn.Module):
 def __init__(self):
  super().__init__();layers=[];a=3
  for b in [16,32,48]:
   layers.extend([nn.Conv2d(a,b,3,padding=1),nn.BatchNorm2d(b),nn.GELU(),nn.MaxPool2d(2)]);a=b
  self.body=nn.Sequential(*layers,nn.AdaptiveAvgPool2d((3,2)),nn.Flatten(),nn.Linear(288,48))
  self.head=nn.Sequential(nn.GELU(),nn.Dropout(.25),nn.Linear(48,4))
 def forward(self,x):return self.head(self.body(x))
def fit():
 X=torch.tensor(np.load('input.npy'));d=pd.read_csv('labels.csv',keep_default_na=False,dtype={'day':str})
 Y=torch.tensor([classes.index(t) for t in d.truth]);ix=torch.tensor(np.where(d.role=='fit')[0]);w=torch.bincount(Y[ix]).float().rsqrt()
 m=Net();opt=torch.optim.AdamW(m.parameters(),lr=.002)
 for ep in range(16):
  for i in ix[torch.randperm(len(ix))].split(48):
   z=X[i].clone();j=np.random.randint(0,60);z[:,:,j:j+3]=0
   z+=.04*torch.randn_like(z);loss=nn.functional.cross_entropy(m(z),Y[i],weight=w);opt.zero_grad();loss.backward();opt.step()
  if ep%5==0:print('epoch',ep,float(loss.detach()),flush=True)
 m.eval();torch.save(m.state_dict(),'encoder.pt')
 with torch.no_grad():
  E=torch.cat([m.body(z) for z in X.split(64)]);P=m.head(E).softmax(-1).numpy()
 np.savez_compressed('events.npz',id=d.id.to_numpy(dtype=str),vectors=E.numpy(),probs=P)
 d['pred']=[classes[i] for i in P.argmax(1)];d['score']=P.max(1)
 d.to_csv('classified.csv',index=False)
 reports={}
 for role in ['test','external']:
  v=d[d.role==role];reports[role]=classification_report(v.truth,v.pred,labels=classes,output_dict=True,zero_division=0)
  print(role,reports[role]['macro avg'],flush=True)
 json.dump(reports,open('classification.json','w'))
 def bouts(role):
  return [[(r.id,r.type,E[r.Index].numpy()) for r in v.itertuples()] for k,v in d[(d.role==role)&(d.group!='')].groupby('group') if len(v)>1]
 train=bouts('fit');test=bouts('test')
 out=sequence(train,test,seed=725,H=32,epochs=12)
 from sklearn.linear_model import LogisticRegression
 from sklearn.preprocessing import StandardScaler
 from sklearn.pipeline import make_pipeline
 a=[(b[i-1][2],b[i][1]) for b in train for i in range(1,len(b))]
 lr=make_pipeline(StandardScaler(),LogisticRegression(C=.05,max_iter=500)).fit(np.stack([x for x,y in a]),[y for x,y in a])
 ix={b[i][0]:b[i-1][2] for b in test for i in range(2,len(b))}
 alt=out[out.model=='gru_audio'].copy();alt.model='last_audio'
 p=lr.predict_proba(np.stack([ix[i] for i in alt.id]));alt.pred=lr.classes_[p.argmax(1)];alt.correct=alt.pred==alt.truth
 alt.nll=[-np.log(.99*dict(zip(lr.classes_,u)).get(y,0)+.01/(len(lr.classes_)+1)) for u,y in zip(p,alt.truth)]
 out=pd.concat([out,alt]).merge(d[['id','file','day','group']],on='id');out.to_csv('forecast.csv',index=False)
 print(out.groupby('model')[['nll','correct']].mean(),flush=True)
if __name__=='__main__':
 if not Path('input.npy').exists():prep()
 fit()
