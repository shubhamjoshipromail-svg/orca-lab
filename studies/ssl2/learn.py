"""Fixed-step SimCLR training. Reads only spectrum data and source file identifiers."""
from pathlib import Path
import csv,sys,time
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

class Encoder(nn.Module):
    def __init__(self):
        super().__init__()
        layers=[]
        for i,j in [(1,24),(24,48),(48,96)]:
            layers.extend([nn.Conv2d(i,j,3,2,1,bias=False),nn.BatchNorm2d(j),nn.SiLU(),
                           nn.Conv2d(j,j,3,padding=1,bias=False),nn.BatchNorm2d(j),nn.SiLU()])
        self.net=nn.Sequential(*layers)
        self.project=nn.Sequential(nn.Linear(288,192),nn.BatchNorm1d(192),nn.SiLU(),nn.Linear(192,96))
    def forward(self,x):
        x=(x-x.mean(-1,keepdim=True))
        x=x/(x.square().mean((-2,-1),keepdim=True)+1).sqrt()
        # Preserve frequency position, pool across time.
        return F.avg_pool2d(self.net(x[:,None]),(2,6)).flatten(1)

def views(x,bank):
    n=len(x)
    def rand(*shape):return torch.rand((n,*shape),device=x.device)
    # Convert dB to natural log power, mix a separate training detection at 3-25 dB.
    scale=np.log(10)/10
    y=bank[torch.randint(len(bank),(n,),device=x.device)]
    def level(a):return (a*scale).logsumexp((1,2),keepdim=True)
    y=y+(level(x)-level(y))/scale-3-22*rand(1,1)
    u=torch.logaddexp(x*scale,y*scale)/scale
    u+=F.interpolate(14*(rand(1,6)-.5),size=48,mode='linear',align_corners=False).transpose(1,2)
    axis=torch.arange(48,device=x.device)[None,None,:]
    u=torch.gather(u,2,((axis+(rand(1,1)*9).long()-4)%48).expand(-1,48,-1))
    mask=(axis-48*rand(1,1)).abs()<4*rand(1,1)
    return torch.where(mask,u.mean(2,keepdim=True),u)

def train(size,bank,steps,device,seed=122):
    torch.manual_seed(seed)
    model=Encoder().to(device)
    if size=='small':torch.save(model.cpu().state_dict(),'init.pt')
    model.to(device)
    optimizer=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=.0001)
    schedule=torch.optim.lr_scheduler.CosineAnnealingLR(optimizer,steps)
    ids=torch.arange(512,device=device)
    targets=(ids+256)%512
    mask=torch.eye(512,dtype=torch.bool,device=device)
    epoch=[]
    start=time.time()
    for step in range(1,steps+1):
        indices=torch.randint(len(bank),(256,),device=device)
        augmented=views(bank[indices].repeat(2,1,1),bank)
        z=F.normalize(model.project(model(augmented)),dim=1)
        logits=(z@z.T/.15).masked_fill(mask,-1e5)
        # Repeated draws of the same example are not negatives.
        dup=indices.repeat(2)
        logits=logits.masked_fill((dup[:,None]==dup[None,:])&(ids[None,:]!=targets[:,None]),-1e5)
        loss=F.cross_entropy(logits,targets)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        optimizer.step()
        schedule.step()
        epoch.append(loss.detach())
        if step%(steps//15)==0:
            value=float(torch.stack(epoch).mean().item())
            assert np.isfinite(value)
            print(size,step,round(value,5),round(time.time()-start,1),flush=True)
            epoch=[]
    torch.save(model.cpu().state_dict(),size+'.pt')

if __name__=='__main__':
    device='cuda' if torch.cuda.is_available() else ('mps' if torch.backends.mps.is_available() else 'cpu')
    torch.set_num_threads(4)
    x=np.load('train.npz')['x']
    names=np.array([row['source'] for row in csv.DictReader(open('training.csv'))])
    assert len(x)==len(names)
    files=np.unique(names)
    small=np.isin(names,np.random.default_rng(122).permutation(files)[:191])
    steps=15*((len(x)+255)//256)
    print(device,len(files),len(x),int(small.sum()),steps,flush=True)
    for name,subset in [('small',x[small]),('full',x)]:
        train(name,torch.as_tensor(subset,device=device,dtype=torch.float32)/3,steps,device)
