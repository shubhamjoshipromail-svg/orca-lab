from models.residual_encoder import ResidualEncoder,DefaultEncoderOpts
from models.residual_decoder import ResidualDecoder,DefaultDecoderOpts
from models.latent import Latent,DefaultLatentOpts
from torch import nn
import torch,numpy as np,soundfile as sf,time
from scipy.signal import resample_poly
from pathlib import Path
torch.set_num_threads(3)
def model():
 return nn.Sequential(ResidualEncoder(dict(DefaultEncoderOpts,conv_kernel_size=5,dropout_prob_encoder=0)),Latent(dict(DefaultLatentOpts,in_channels=512,latent_channels=512,latent_kernel_size=5)),ResidualDecoder(dict(DefaultDecoderOpts,conv_kernel_size=5,output_stride=1,dropout_prob_decoder=0)))
def crop(x,s):
 y=resample_poly(x,16000,s)
 pad=max(0,20480-len(y));y=np.pad(y,(pad//2,pad-pad//2),mode='reflect')
 a=(len(y)-20480)//2
 return y[a:a+20480]
def spec(x):
 a=torch.stft(x,1536,160,window=torch.hann_window(1536),return_complex=True).abs()[:,48:560,:128]
 a=a.reshape(-1,256,2,128).square().mean(2).clamp_min(1e-10).log()
 a=(a-a.amin((1,2),keepdim=True))/(a.amax((1,2),keepdim=True)-a.amin((1,2),keepdim=True)+1e-8)
 return a.transpose(1,2).unsqueeze(1).contiguous()
if __name__=='__main__':
 torch.manual_seed(90)
 device='mps'
 net=model().to(device)
 print(sum(p.numel() for p in net.parameters()),flush=True)
 x=spec(torch.randn(2,20480)).to(device);z=net(x)[0];print(z.shape,flush=True);z.mean().backward()
 a=torch.tensor(np.stack([crop(*sf.read(p,dtype='float32')) for p in sorted(Path('../audio').glob('*.wav'))]))
 X=torch.cat([spec(x) for x in a.split(48)])
 print(X.shape,flush=True)
 opt=torch.optim.Adam(net.parameters(),lr=.0004)
 start=time.time()
 for epoch in range(5):
  loss=[]
  for idx in torch.randperm(len(X)).split(8):
   u=X[idx].to(device);v=net(u)[0];err=(u-v).square().mean()
   opt.zero_grad();err.backward();opt.step();loss.append(err.detach());
   if len(loss)%25==1:print(epoch,len(loss),err.item(),time.time()-start,flush=True)
  print(epoch,torch.stack(loss).mean().item(),time.time()-start,flush=True)
  torch.save(net.state_dict(),'orca.pt')
