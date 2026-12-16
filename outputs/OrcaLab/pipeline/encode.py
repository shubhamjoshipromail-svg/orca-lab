"""Run from OrcaLab root. Mode field or catalog, optional shard number and count."""
from pathlib import Path
import onnx,onnxruntime as ort,numpy as np,soundfile as sf,sys,json,csv,time
from scipy import signal,ndimage
out=Path('experiments');out.mkdir(exist_ok=True)
def session():
 m=onnx.load('pipeline/perch.onnx')
 m.graph.output.append(onnx.helper.make_tensor_value_info('spatial_embedding',onnx.TensorProto.FLOAT,None))
 o=ort.SessionOptions();o.intra_op_num_threads=1
 return ort.InferenceSession(m.SerializeToString(),o,providers=['CPUExecutionProvider'])
def reduce(x,s):
 f,t,z=signal.stft(x,s,nperseg=int(s*.04),noverlap=int(s*.03))
 p=abs(z)**2
 floor=np.percentile(p,30,axis=1,keepdims=True)
 gain=np.sqrt(np.clip(1-2.5*floor/(p+1e-18),.015,1))
 gain=ndimage.gaussian_filter(gain,(1,1))
 y=signal.istft(z*gain,s,nperseg=int(s*.04),noverlap=int(s*.03))[1][:len(x)]
 return y.astype('f')
def run(x,s):
 w=signal.resample_poly(x,32000,s)
 pad=(-len(w))%160000
 vals,grid=model.run(None,{'inputs':np.pad(w,(pad//2,pad-pad//2)).reshape(-1,160000)})
 assert grid.shape[1:]==(16,4,1536),grid.shape
 assert np.allclose(grid.mean((1,2)),vals,atol=1e-5)
 times=(np.arange(len(grid)*16)+.5)*.3125-pad//2/32000
 keep=(times>=0)&(times<len(x)/s)
 return vals.mean(0),grid.mean(2).reshape(-1,1536)[keep],times[keep]
if __name__=='__main__':
 model=session();start=time.time()
 if sys.argv[1]=='field':
  shard,count=map(int,sys.argv[2:4]);cache=out/'cache';cache.mkdir(exist_ok=True)
  (out/'reduced').mkdir(exist_ok=True)
  for j,r in enumerate(list(csv.DictReader(open('measurements.csv')))[shard::count]):
   i=r['id'];dst=cache/(i+'.npz')
   if dst.exists():continue
   s=int(float(r['rate']));x,_=sf.read('recordings/'+r['Soundfile'],start=round(s*float(r['FileBeginSec'])),stop=round(s*float(r['FileEndSec'])),always_2d=True,dtype='float32')
   y=reduce(x.mean(1),s);v,f,t=run(y,s)
   a=signal.resample_poly(y,20000,s)
   sf.write(out/'reduced'/(i+'.wav'),a*.84/max(1e-8,abs(a).max()),20000)
   np.savez(dst,v=v,f=f.astype('e'),t=t)
   if j%30==0:print(j,time.time()-start,flush=True)
 else:
  folder=Path(sys.argv[2]);ids=[];vectors=[]
  for j,r in enumerate(json.load(open(folder/'index.json'))['calls']):
   p=folder/f'{j}.wav'
   if not p.exists():continue
   x,s=sf.read(p,dtype='float32',always_2d=True);x=x.mean(1);y=reduce(x,s)
   vectors.append([run(z,s)[0] for z in (x,y,x-y)])
   ids.append(r['filename'])
   if j%20==0:print(j,time.time()-start,flush=True)
  np.savez(out/'catalog.npz',ids=ids,vectors=vectors)
