from net import *
from features import *
import csv,json,soundfile as sf
from scipy.signal import find_peaks
torch.set_num_threads(4)
net=Net();net.load_state_dict(torch.load('weights/final.pt',map_location='cpu',weights_only=True));net.eval()
data=list(csv.DictReader(open('../measurements.csv')))
ids=np.array([int(r['id']) for r in data]);days=np.array([r['day'] for r in data])
X=np.load('base.npz')['train'];ui={int(i):{} for i in ids}
stored={'ids':ids};top=[]
with torch.inference_mode():
 for n in [32,64,128]:
  a=(128-n)//2
  z=torch.cat([net(v) for v in torch.tensor(X[:,:,a:a+n]).split(64)])
  stored['z'+str(n*10)]=z.numpy()
  z=F.normalize(z,dim=1).numpy();s=z@z.T;s[days[:,None]==days]=-2
  j=np.argsort(-s)[:,:4];top.append(j[:,0])
  for i,k in enumerate(ids):ui[k][str(n*10)]=ids[j[i]].tolist()
 # Native-length frames. No reflection padding.
 frame=[];owners=[];cuts=[]
 for i,k in enumerate(ids):
  x,s=sf.read(f'../audio/{k}.wav',dtype='float32')
  t=torch.tensor(spect(x,s))[None]
  u=net.frames(t)[0];frame.append(u.numpy());owners.extend([k]*len(u))
  h=1-F.cosine_similarity(u[:-1],u[1:],dim=1).numpy()
  peaks=find_peaks(h,distance=3,prominence=.04)[0]
  peaks=[j for j in peaks if h[j]>np.median(h)+1.5*np.median(abs(h-np.median(h))) and j>=1 and j<len(h)-2]
  ui[k]['edges']=[round((j+.5)*.08,3) for j in peaks]
  ui[k]['distance']=np.round(h.astype(float),4).tolist()
  cuts.append(len(peaks))
np.savez_compressed('field.npz',**stored,frames=np.concatenate(frame),owners=owners)
print('total frames',len(owners),'edges',sum(cuts),'stable',np.sum((top[0]==top[1])&(top[1]==top[2])),'of',len(ids))
open('scale.js','w').write('const scaleData='+json.dumps(ui,separators=(',',':'))+';')
