from features import *
from net import *
from pathlib import Path
import re,json,csv,hashlib,soundfile as sf,onnxruntime as ort
O=Path('evaluation');O.mkdir(exist_ok=False)
torch.set_num_threads(3)
def load():
 net=Net()
 net.load_state_dict(torch.load('weights/final.pt',map_location='cpu',weights_only=True));net.eval()
 return net
net=load();op=ort.SessionOptions();op.intra_op_num_threads=1
perch=ort.InferenceSession('../pipeline/perch.onnx',op,providers=['CPUExecutionProvider'])
def audio(x,s):
 x=signal.resample_poly(x,16000,s)
 h=20480
 if len(x)<h:x=np.pad(x,((h-len(x))//2,(h-len(x)+1)//2),mode='reflect')
 a=(len(x)-h)//2
 return x[a:a+h].astype('f')
def encode(x):
 a=np.stack([window(spect(v,16000)) for v in x])
 with torch.inference_mode():
  result={}
  for size in [32,64,128]:
   l=(128-size)//2
   result['ssl'+str(size*10)]=net(torch.tensor(a[:,:,l:l+size])).numpy()
 result['perch']=np.stack([perch.run(None,{'inputs':np.pad(signal.resample_poly(v,2,1),59520)[None,:]})[0][0] for v in x])
 return result
folder=Path('../../../work/catalog')
G=[];gy=[];gname=[]
for i,r in enumerate(json.load(open(folder/'index.json'))['calls']):
 p=folder/f'{i}.wav'
 if not p.is_file():continue
 x,s=sf.read(p,dtype='float32',always_2d=True)
 G.append(audio(x.mean(1),s));gy.append(r['call_type']);gname.append(r['filename'])
assert len(G)==122
gy=np.array(gy)
h=sf.SoundFile('aws/test.wav');s=h.samplerate
def clip(a,b):
 h.seek(round(a*s));return audio(h.read(round((b-a)*s),dtype='float32',always_2d=True).mean(1),s)
Q=[];qy=[];starts=[];ok=np.ones(int(h.frames/s*100),bool)
for row in csv.reader(open('aws/test.txt'),delimiter='\t'):
 if not row or row[0]=='\\':continue
 a,b=map(float,row[:2]);ok[max(0,int(a*100)-30):int(b*100)+30]=False
 label=row[2].strip() if len(row)>2 else ''
 m=re.match(r'^(S\d+[iv]*)\b',label)
 if not m or any(k in label.lower() for k in ['?','overlap','sequence']) or m[1] not in gy:continue
 Q.append(clip(a,b));qy.append(m[1]);starts.append(a)
qy=np.array(qy);Q=np.array(Q)
rng=np.random.default_rng(915)
candidates=np.flatnonzero(np.convolve(ok.astype(int),np.ones(128,int),'valid')==128)
noise_starts=rng.choice(candidates,len(Q),replace=False)/100
B=np.stack([clip(a,a+1.28) for a in noise_starts])
pink=np.fft.irfft(np.fft.rfft(rng.normal(size=Q.shape))/np.sqrt(np.maximum(np.fft.rfftfreq(Q.shape[1]),.001))).astype('f')
def mix(x,b):
 return (x+b*np.linalg.norm(x,axis=1,keepdims=True)/np.maximum(1e-9,np.linalg.norm(b,axis=1,keepdims=True))).astype('f')
def norm(x):return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9)
assert len(set(hashlib.sha256(x.tobytes()).digest() for x in list(G)+list(Q)))==len(G)+len(Q)
print(len(Q),np.unique(qy,return_counts=True),flush=True)
ref=encode(G)
records=[];stored=dict(truth=qy,labels=gy,query=Q,starts=starts,noise_starts=noise_starts,noise=B)
for condition,x in [('original',Q),('gap',mix(Q,B)),('pink',mix(Q,pink))]:
 enc=encode(x)
 if condition=='original':baseline=enc
 for model,v in enc.items():
  sim=norm(v)@norm(ref[model]).T;j=sim.argmax(1);pred=gy[j]
  selfid=(norm(v)@norm(baseline[model]).T).argmax(1)
  stored[model+'_gallery']=ref[model];stored[condition+'_'+model]=v
  print(condition,model,(pred==qy).sum(),(selfid==np.arange(len(Q))).sum(),flush=True)
  for k in range(len(Q)):records.append([condition,model,k,starts[k],qy[k],pred[k],gname[j[k]],float(sim[k,j[k]]),int(selfid[k])])
with open(O/'predictions.csv','w') as f:
 w=csv.writer(f);w.writerow('condition model index start truth predicted neighbor cosine retrieved'.split());w.writerows(records)
np.savez_compressed(O/'scores.npz',**stored)
