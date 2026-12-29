"""Re-train identical paired architecture changing only temporal centering."""
import sys,os
sys.path[:0]=['../counter','../ssl2']
import train,learn
from learn import torch,np,F
class Global(learn.Encoder):
    def forward(self,x):
        x=x-x.mean((-2,-1),keepdim=True)
        x=x/(x.square().mean((-2,-1),keepdim=True)+1).sqrt()
        return F.avg_pool2d(self.net(x[:,None]),(2,6)).flatten(1)
base=learn.Encoder
torch.set_num_threads(4)
device='cuda' if torch.cuda.is_available() else ('mps' if torch.backends.mps.is_available() else 'cpu')
def load(p):return torch.tensor(np.load(p+'.npz')['x'],device=device,dtype=torch.float32)/3
train.noise=load('../counter/ocean')
x=load('../ssl2/train')
learn.views=train.paired
print(device,torch.__version__,flush=True)
for seed in map(int,sys.argv[1:]):
    for name,cls in [('paired',base),('global',Global)]:
        learn.Encoder=cls
        tag=name+str(seed)
        if not os.path.exists(tag+'.pt'): learn.train(tag,x,975,device,seed=seed)
