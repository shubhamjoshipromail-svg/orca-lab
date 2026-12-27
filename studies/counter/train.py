"""Reuse the entire SSL2 optimizer, augmentations, seed and encoder."""
import sys
sys.path.insert(0,'../ssl2')
import learn
from learn import torch,np,F
import pandas as pd

def paired(x,bank):
    n=len(x)//2
    # Ordered pair sampled uniformly without replacement within each positive.
    a=torch.randint(len(noise),(n,),device=x.device)
    b=(a+torch.randint(1,len(noise),(n,),device=x.device))%len(noise)
    y=noise[torch.cat([a,b])]
    def rand(*shape):return torch.rand((2*n,*shape),device=x.device)
    scale=np.log(10)/10
    def level(a):return (a*scale).logsumexp((1,2),keepdim=True)
    y=y+(level(x)-level(y))/scale-20*rand(1,1)
    u=torch.logaddexp(x*scale,y*scale)/scale
    u+=F.interpolate(14*(rand(1,6)-.5),size=48,mode='linear',align_corners=False).transpose(1,2)
    axis=torch.arange(48,device=x.device)[None,None,:]
    u=torch.gather(u,2,((axis+(rand(1,1)*9).long()-4)%48).expand(-1,48,-1))
    mask=(axis-48*rand(1,1)).abs()<4*rand(1,1)
    return torch.where(mask,u.mean(2,keepdim=True),u)

if __name__=='__main__':
    torch.set_num_threads(4)
    device='cuda' if torch.cuda.is_available() else ('mps' if torch.backends.mps.is_available() else 'cpu')
    def load(f): return torch.tensor(np.load(f+'.npz')['x'],device=device,dtype=torch.float32)/3
    noise=load('ocean')
    fg=load('../ssl2/train')
    a,b=pd.read_csv('ocean.csv'),pd.read_csv('../ssl2/training.csv')
    assert len(noise)==len(a) and len(fg)==len(b)==16467
    assert a.sha256.is_unique and set(a.day)<=set(b.day)
    for col in ['source','sha256']:assert set(a[col]).isdisjoint(b[col])
    print(device,len(a),a.source.nunique(),a.day.nunique(),flush=True)
    learn.views=paired
    learn.train('counter',fg,975,device)
