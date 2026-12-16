import torch
from torch import nn
import torch.nn.functional as F
class Net(nn.Module):
 def __init__(self):
  super().__init__()
  layers=[]
  for a,b in [(1,16),(16,32),(32,64)]:
   layers.extend([nn.Conv2d(a,b,3,stride=2,padding=1,bias=False),nn.BatchNorm2d(b),nn.SiLU(),nn.Conv2d(b,b,3,padding=1,bias=False),nn.BatchNorm2d(b),nn.SiLU()])
  self.backbone=nn.Sequential(*layers)
  self.fc=nn.Linear(64*5,128)
  self.head=nn.Sequential(nn.BatchNorm1d(128),nn.SiLU(),nn.Linear(128,64))
 def frames(self,x):
  a=torch.log(x+1e-5)
  a=a-a.mean(dim=-1,keepdim=True)
  a=a/torch.sqrt(a.square().mean((1,2),keepdim=True)+.05)
  y=self.backbone(a[:,None])
  return self.fc(F.avg_pool2d(y,(2,1)).flatten(1,2).transpose(1,2))
 def forward(self,x):return self.frames(x).mean(1)
