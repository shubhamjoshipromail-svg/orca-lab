# Post hoc negative controls, no use for selecting a checkpoint.
from net import *
from features import *
import json,soundfile as sf,csv
from pathlib import Path
from scipy.spatial.distance import cdist
torch.set_num_threads(2)
d=np.load('evaluation/scores.npz')
g=[];gy=[]
for i,r in enumerate(json.load(open('../../../work/catalog/index.json'))['calls']):
 p=Path('../../../work/catalog')/f'{i}.wav'
 if not p.exists():continue
 x,s=sf.read(p,dtype='float32',always_2d=True);x=signal.resample_poly(x.mean(1),16000,s)
 pad=max(0,20480-len(x));x=np.pad(x,(pad//2,pad-pad//2),mode='reflect')
 a=(len(x)-20480)//2
 g.append(x[a:a+20480]);gy.append(r['call_type'])
assert (gy==d['labels']).all()
q=d['query'];b=d['noise'];noise=q+b*np.linalg.norm(q,axis=1,keepdims=True)/np.linalg.norm(b,axis=1,keepdims=True)
a=np.stack([window(spect(x,16000)) for x in list(g)+list(q)+list(noise)])
def check(z):
 g=z[:122];s,t=np.split(z[122:],2)
 return [int((d['labels'][cdist(x,g,'cosine').argmin(1)]==d['truth']).sum()) for x in [s,t]]+[int((cdist(t,s,'cosine').argmin(1)==np.arange(28)).sum())]
v=np.log(a+1e-5);rows=[['spectral',*check((v-v.mean(-1,keepdims=True)).reshape(len(v),-1))]]
for seed in range(5):
 torch.manual_seed(seed)
 with torch.no_grad():rows.append([f'random{seed}',*check(Net().eval()(torch.tensor(a)).numpy())])
print(rows)
with open('evaluation/controls.csv','w') as f:
 w=csv.writer(f);w.writerow('model original gap identity'.split());w.writerows(rows)
