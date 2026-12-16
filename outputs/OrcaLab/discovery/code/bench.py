from orcafeat import *
import csv,sys,json,pandas as pd
from scipy.spatial.distance import cdist
D=pd.read_csv('manifest.csv')
w=Path('../../../work')
def prepare():
 g=[];labels=[]
 for i,r in enumerate(json.load(open(w/'catalog/index.json'))['calls']):
  p=w/f'catalog/{i}.wav'
  if not p.exists():continue
  x,s=sf.read(p,dtype='float32',always_2d=True);g.append(crop(x.mean(1),s));labels.append(r['call_type'])
 assert len(g)==122
 for r in D.itertuples():
  x,s=sf.read('audio/'+r.id+'.wav',dtype='float32')
  g.append(crop(x[3000:3000+round((r.end-r.start)*s)],s))
 assert np.isfinite(g).all()
 np.savez('input.npz',x=g,labels=labels,ids=D.id.to_numpy(str))
def aves(x):
 from safetensors.torch import load_file
 from torchvision.models import efficientnet_b0
 net=efficientnet_b0(weights=None,num_classes=12279)
 net.load_state_dict({k[6:]:v for k,v in load_file(str(w/'av.safetensors')).items()},strict=True)
 net.eval()
 fr=torch.linspace(0,8000,401);pts=700*(10**(torch.linspace(0,2595*np.log10(1+8000/700),130)/2595)-1)
 dif=pts[1:]-pts[:-1];slope=pts[None,:]-fr[:,None]
 fb=torch.minimum(-slope[:,:-2]/dif[:-1],slope[:,2:]/dif[1:]).clamp_min(0)
 out=[]
 for u in torch.tensor(x).split(16):
  z=torch.stft(u,800,160,window=torch.hann_window(800),return_complex=True).abs().square()
  a=torch.log(fb.T@z+1e-6)
  a=(a-a.amin((1,2),True))/(a.amax((1,2),True)-a.amin((1,2),True)+1e-8)
  out.append(net.features(a[:,None].repeat(1,3,1,1)).mean((2,3)))
 return torch.cat(out).numpy()
def perch(x):
 import onnxruntime as ort
 o=ort.SessionOptions();o.intra_op_num_threads=1
 m=ort.InferenceSession('../pipeline/perch.onnx',o,providers=['CPUExecutionProvider'])
 return np.stack([m.run(None,{'inputs':np.pad(resample_poly(v,2,1),59520)[None,:]})[0][0] for v in x])
def orca(x):
 m=model();m.load_state_dict(torch.load('orca.pt',map_location='cpu',weights_only=True));m.eval()
 return torch.cat([m[1](m[0](spec(u)))[1].flatten(1) for u in torch.tensor(x).split(12)]).numpy()
if __name__=='__main__':
 if sys.argv[1]=='prep':prepare();sys.exit()
 inp=np.load('input.npz');assert np.array_equal(D.id,inp['ids'])
 k=sys.argv[1]
 with torch.inference_mode():z={'aves':aves,'perch':perch,'orca':orca}[k](inp['x'])
 assert np.isfinite(z).all()
 np.save(k+'.npy',z)
 print(k,z.shape)
