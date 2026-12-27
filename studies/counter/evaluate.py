"""Regenerate both CNNs, compare with frozen Perch and spectral control."""
import sys,math
sys.path.insert(0,'../ssl2')
from learn import torch,Encoder,np
from score import unit,q,weights,retrieval
import pandas as pd
torch.set_num_threads(3)
def match(a,b):
    s=unit(a)@unit(b).T
    def acc(z):
        tied=z==z.max(1,keepdims=True)
        return (tied.diagonal()/tied.sum(1)).mean()
    return (acc(s)+acc(s.T))/2

def embed(model,x):
    with torch.no_grad():
        return torch.cat([model(v) for v in (torch.tensor(x).float()/3).split(64)]).numpy()

def sign(delta):
    n=int((abs(delta)>1e-10).sum())
    k=int((delta>1e-10).sum())
    return k,n,min(1.,2*sum(math.comb(n,i) for i in range(min(k,n-k)+1))/2**n)

def run():
    m=pd.read_csv('marks.csv')
    z=np.load('field.npz')
    x=z['spec']
    assert len(x)==len(m)*7==len(z['perch'])
    vec={'perch':z['perch'],'spectrum':x.mean(2)}
    for name,path in [('full','../ssl2/full.pt'),('counter','counter.pt')]:
        model=Encoder()
        model.load_state_dict(torch.load(path,map_location='cpu',weights_only=True))
        model.eval()
        vec[name]=embed(model,x)
    rows=[]
    for name,features in vec.items():
        v=features.reshape(7,len(m),-1).astype(float)
        for f,g in m.groupby('file'):
            n=len(g)
            assert n>=2 and g.BP.nunique()==g.LK.nunique()==1
            for label,i,j in [('natural',0,1),('primary',2,3),('minus6',4,5),('fingerprint',2,6)]:
                hit=match(v[i,g.index],v[j,g.index])
                rows.append([name,label,f,g.utc_date.iloc[0],n,hit,1/n,(hit-1/n)/(1-1/n)])
    r=pd.DataFrame(rows,columns=['model','condition','file','date','n','accuracy','chance','adjusted'])
    r.to_csv('by_file.csv',index=False,float_format='%.9f')
    day=r.groupby(['condition','model','date'])[['accuracy','chance','adjusted']].mean()
    summary=day.groupby(level=[0,1]).mean()
    summary.to_csv('scores.csv',float_format='%.9f')
    print(summary.round(4).to_string())
    t=day.adjusted.unstack('model')
    t['difference']=t.counter-t.perch
    t.to_csv('paired.csv',float_format='%.9f')
    print('primary date wins, non-ties, two-sided p',sign(t.loc['primary'].difference))
    dev={k:embed(model,u) for k,u in np.load('../ssl2/test.npz').items()}
    cols=['field','field_flip','field_both','field_mix','donor_only']
    result=retrieval(dev)[cols]
    base=pd.read_csv('../ssl2/results.csv').query("sample=='all'").set_index('model')[cols]
    base.loc['counter']=weights(q)@result.values
    base.to_csv('development.csv',float_format='%.8f')
    print(base.round(4).to_string())

if __name__=='__main__':
    run()
