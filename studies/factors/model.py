"""Supervised factor encoder. Inputs are mono float PCM at 20 kHz."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'robust'))
from train import spec,net,torch,nn,F,wave,d,y,t,root,np,mix
import soundfile as sf

def features(x):
    frames=np.lib.stride_tricks.sliding_window_view(x,512)[::100]
    p=np.abs(np.fft.rfft(frames*np.hanning(512),axis=1)[:,7:199])**2
    p=p.reshape(-1,32,6).mean(2)
    levels=np.log(p+1e-10)
    profile=np.median(levels,0)
    profile=(profile-profile.mean())/3
    env=np.log(p.mean(1)+1e-10)
    env=np.interp(np.linspace(0,len(env)-1,32),np.arange(len(env)),env)
    return [spec(x)[None],torch.tensor((env-env.mean())/3).float(),torch.tensor(profile).float()]

def stack(rows):
    return [torch.stack(v) for v in zip(*rows)]

class Factor(nn.Module):
    def __init__(self):
        super().__init__()
        self.shape=net()[:-1]
        self.label=nn.Linear(64,2)
        self.length=nn.Linear(64,2)
        self.time=nn.Sequential(nn.Linear(32,16),nn.Tanh(),nn.Linear(16,6))
        self.cont=nn.Sequential(nn.Linear(32,16),nn.Tanh(),nn.Linear(16,8))
        self.env=nn.Linear(6,8)
        self.profile=nn.Linear(8,32)

    def forward(self,x,e,p):
        return self.shape(x),self.time(e),self.cont(p)

def fit():
    torch.manual_seed(71)
    rng=np.random.default_rng(71)
    X=stack([features(wave(i)) for i in range(len(d))])
    A=stack([features(mix(wave(i),rng,rng.uniform(-3,15))) for i in range(len(d))])
    context=[]
    for row in d.itertuples():
        raw,s=sf.read(root/'audio'/(row.id+'.wav'),dtype='float32')
        assert s==20000
        context.append(features(np.r_[raw[:3000],raw[-3000:]])[2])
    target=torch.stack(context)
    dt=torch.tensor(t.copy()).float()
    pools=[np.flatnonzero(y==c) for c in range(2)]
    for idx in pools:
        dt[idx]=(dt[idx]-dt[idx].mean())/dt[idx].std()
    m=Factor()
    opt=torch.optim.AdamW(m.parameters(),lr=.002)
    for epoch in range(12):
        losses=[]
        for _ in range(19):
            ix=np.concatenate([rng.choice(p,16) for p in pools])
            c=torch.tensor(y[ix]).repeat(2)
            xx,ee,pp=[torch.cat([a[ix],b[ix]]) for a,b in zip(X,A)]
            h,u,v=m(xx,ee,pp)
            # Identity forward, gradient reversed at 0.1 for shape only.
            rev=1.1*h.detach()-.1*h
            dur=m.length(rev).gather(1,c[:,None]).flatten()
            loss=(F.cross_entropy(m.label(h),c)+.25*F.mse_loss(dur,dt[ix].repeat(2))
                  +.5*(1-F.cosine_similarity(*h.chunk(2))).mean()
                  +F.mse_loss(m.env(u),ee.reshape(-1,8,4).mean(2))
                  +F.mse_loss(m.profile(v),target[ix].repeat(2,1)))
            opt.zero_grad()
            loss.backward()
            opt.step()
            losses.append(loss.item())
        print(epoch+1,round(np.mean(losses),6),flush=True)
    torch.save(m.state_dict(),'factor.pt')

if __name__=='__main__':
    fit()
