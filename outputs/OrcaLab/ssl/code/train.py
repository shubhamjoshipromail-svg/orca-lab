import numpy as np,time,sys
from net import *
torch.manual_seed(123);torch.set_num_threads(4)
device='mps' if torch.backends.mps.is_available() else 'cpu'
if device=='mps':torch.mps.manual_seed(123)
d=np.load('train.npz');X=torch.tensor(d['X'],device=device);B=torch.tensor(d['noise'],device=device)
model=Net().to(device); print(device,len(X),sum(p.numel() for p in model.parameters()),flush=True)
opt=torch.optim.AdamW(model.parameters(),lr=.002)
sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,20)
def view(x):
 n=len(x)
 rand=lambda *s:torch.rand(*s,device=device)
 b=B[torch.randint(len(B),(n,),device=device)]
 x=x/(x.mean((1,2),keepdim=True)+1e-7)+b*10**(rand(n,1,1)*1.8-1.4)
 x=x*torch.exp(F.interpolate(rand(n,1,8)*2,size=80,mode='linear').transpose(1,2))
 x=x.masked_fill((torch.arange(128,device=device)[None,None,:]-rand(n,1,1)*128).abs()<6,.01)
 return x.masked_fill((torch.arange(80,device=device)[None,:,None]-rand(n,1,1)*80).abs()<3,.01)
start=time.time()
for e in range(20):
 hist=[]
 for idx in torch.randperm(len(X),device=device).split(96):
  if len(idx)<4:continue
  x=X[idx];n=len(x)
  z=F.normalize(model.head(model(torch.cat((view(x),view(x))))),dim=1)
  a=torch.arange(n*2,device=device)
  logits=(z@z.T)/.12-100*torch.eye(n*2,device=device)
  target=(a+n)%(2*n);loss=F.cross_entropy(logits,target)
  opt.zero_grad();loss.backward();opt.step()
  hist.append(torch.stack((loss.detach(),(logits.argmax(1)==target).float().mean())))
 sched.step()
 print(e+1,*torch.stack(hist).mean(0).cpu().tolist(),round(time.time()-start,2),flush=True)
torch.save(model.cpu().state_dict(),'weights/final.pt')
