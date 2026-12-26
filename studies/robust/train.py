"""Fixed development experiment. No reserved clips are loaded."""
from audio import wave, mix, noisy, d, np, Path, root, pd, keep
import torch
from torch import nn
from torch.nn import functional as F
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import normalize, StandardScaler

torch.set_num_threads(3)
y=(d.label=='S01').to_numpy().astype(int)
t=np.log((d.end-d.start).to_numpy())
def spec(x):
    frames=np.lib.stride_tricks.sliding_window_view(x,512)[::100]
    power=abs(np.fft.rfft(frames*np.hanning(512),axis=1)[:,7:199])**2
    a=10*np.log10(1.e-10+power.reshape(-1,64,3).mean(2))
    a=np.clip((a-np.median(a,axis=0))/15,-2,2)
    return F.interpolate(torch.tensor(a.T.copy(),dtype=torch.float32)[None],size=64,mode='linear',align_corners=False)[0]

def net():
    blocks=[]
    for a,b in [(1,12),(12,24),(24,32)]:
        blocks.extend([nn.Conv2d(a,b,3,padding=1),nn.BatchNorm2d(b),nn.ReLU(),nn.MaxPool2d(2)])
    return nn.Sequential(*blocks,nn.AdaptiveAvgPool2d((4,2)),nn.Flatten(),nn.Linear(256,64),nn.ReLU(),nn.Linear(64,2))

def fit(tr,seed,X,N):
    torch.manual_seed(seed)
    rng=np.random.default_rng(seed)
    model=net()
    opt=torch.optim.AdamW(model.parameters(),lr=.002)
    pools=[np.flatnonzero(tr&(y==c)) for c in [0,1]]
    # Generate synthetic views from training signals only.
    aug={i:spec(mix(wave(i),rng,rng.uniform(-3,15))) for i in np.flatnonzero(tr)}
    for epoch in range(12):
        for step in range(int(np.ceil(tr.sum()/32))):
            ix=np.concatenate([rng.choice(p,16) for p in pools])
            a=torch.stack([aug[i] if rng.random()<.5 else X[i,0] for i in ix])[:,None]
            axis=torch.linspace(-1,1,64)
            h,w=torch.meshgrid(axis,axis,indexing='ij')
            grid=torch.stack((w,h),-1).repeat(len(ix),1,1,1)
            grid[:,:,:,0]+=(torch.rand(len(ix),1,1)-.5)*.4*(1-w*w)
            a=F.grid_sample(a,grid,align_corners=True)
            loss=F.cross_entropy(model(a),torch.tensor(y[ix]))
            opt.zero_grad()
            loss.backward()
            opt.step()
    model.eval()
    torch.save(model.state_dict(),f'encoder-{site}-{seed}.pt')
    with torch.no_grad():
        return [torch.cat([model[:-1](b) for b in x.split(64)]).numpy() for x in [X,N]]

def probe(x,n,tr,with_time):
    a,b=normalize(x.astype(float)),normalize(n.astype(float))
    mean=a[tr].mean(0)
    scale=np.sqrt(np.mean(np.sum((a[tr]-mean)**2,axis=1)))
    a,b=(a-mean)/scale,(b-mean)/scale
    if with_time:
        u=StandardScaler().fit(t[tr,None]).transform(t[:,None])
        a,b=[np.hstack([u,u**2,m]) for m in (a,b)]
    clf=LogisticRegression(C=1,class_weight='balanced',max_iter=2000,tol=1e-9)
    clf.fit(a[tr],y[tr])
    return np.stack([clf.predict_proba(m[~tr])[:,1] for m in (a,b)])

if __name__=='__main__':
    X,N=[torch.stack([spec(fn(i)) for i in range(len(d))])[:,None] for fn in (wave,noisy)]
    simple=[F.avg_pool2d(x,4).flatten(1).numpy() for x in (X,N)]
    rows=[]
    for site in sorted(d.site.unique()):
        tr=(d.site!=site).to_numpy()
        assert not set(d.date[tr])&set(d.date[~tr])
        features={'pooled':simple}
        for seed in [71,72,73]:
            print(site,seed,flush=True)
            features[str(seed)]=fit(tr,seed,X,N)
        for timed in [False,True]:
            pred={k:probe(*v,tr,timed) for k,v in features.items()}
            pred['cnn']=np.mean([pred[str(s)] for s in (71,72,73)],axis=0)
            for k,p in pred.items():
                for i,a,b in zip(np.flatnonzero(~tr),*p):
                    rows.append([d.id[i],k+('+time' if timed else ''),a,b])
    pd.DataFrame(rows,columns=['id','model','clean','noise']).to_csv('cnn.csv',index=False,float_format='%.10f')
