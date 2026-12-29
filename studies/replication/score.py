"""Score frozen checkpoints on the common panels. No optimization."""
import sys
sys.path.insert(0,'../ssl2')
from learn import Encoder,torch,np,F
import pandas as pd
from pathlib import Path
torch.set_num_threads(2)
class Global(Encoder):
    def forward(self,x):
        x=x-x.mean((-2,-1),keepdim=True)
        x=x/(x.square().mean((-2,-1),keepdim=True)+1).sqrt()
        return F.avg_pool2d(self.net(x[:,None]),(2,6)).flatten(1)

def norm(x):
    v=x.astype(float)
    assert np.isfinite(v).all() and (np.linalg.norm(v,axis=-1)>0).all()
    return v/np.linalg.norm(v,axis=-1,keepdims=True)
def choice(s):
    ties=s==s.max(-1,keepdims=True)
    return ties/ties.sum(-1,keepdims=True)
def hit(p):
    return p.diagonal(axis1=-2,axis2=-1).mean(-1)
def compare(a,b):
    s=norm(a)@norm(b).swapaxes(-1,-2)
    return (hit(choice(s))+hit(choice(s.swapaxes(-1,-2))))/2

def score(z):
    # One group per file. Inputs A/B first with two donors, C/D last.
    q={k:v.reshape(-1,4,v.shape[-1]) for k,v in z.items()}
    pairs=dict(first='AB',last='CD',split='AD',mirror='CB',raw='EF',
         off='GH',offraw='IJ',offfirst='GP',offlast='QH',
         ind_first='KL',ind_last='MN',ind_split='KN')
    out=pd.DataFrame({k:compare(q[a],q[b]) for k,(a,b) in pairs.items() if a in q and b in q})
    out['copy']=(out['first']+out['last'])/2
    if 'K' in q:
        for name,b,shift in [('independent','N',1),('aligned','M',0),('rotated','O',1),('rotate2','R',2),('rotate3','S',3)]:
            p=choice(norm(q['K'])@norm(q[b]).transpose(0,2,1))
            out[name]=hit(p)
            if shift:out[name+'_decoy']=p[:,np.arange(4),(np.arange(4)+shift)%4].mean(1)
        out['ind_copy']=(out.ind_first+out.ind_last)/2
        out['offcopy']=(out.offfirst+out.offlast)/2
    return out
@torch.no_grad()
def encode(x,label):
    if label=='spectrum':return {k:v.mean(2) for k,v in x.items()}
    model=(Global if label.startswith('global') else Encoder)()
    model.load_state_dict(torch.load(label+'.pt',weights_only=True,map_location='cpu'))
    model.eval()
    return {k:torch.cat([model(a) for a in (torch.tensor(v).float()/3).split(96)]).numpy() for k,v in x.items()}
def alas(z):
    m=pd.read_csv('../overlap/marks.csv')
    records=[]
    for f,g in m.groupby('file'):
        q={k:v[g.index][None] for k,v in z.items()}
        a,b,d=[compare(q[i],q[j])[0] for i,j in ['AB','CD','AD']]
        n=len(g)
        records.append([f,g.utc_date.iloc[0],g.site.iloc[0],n,a,b,d,(a+b)/2])
    return pd.DataFrame(records,columns=['file','date','site','n','first','last','split','copy'])
if __name__=='__main__':
    root=Path('scored');root.mkdir(exist_ok=True)
    m=pd.read_csv('cohort.csv').drop_duplicates('id').reset_index(drop=True)[['id','file','site','sp','date']]
    x=dict(np.load('inputs.npz'))
    old={k:np.load('../overlap/'+v+'.npz')['spec'] for k,v in zip('ABCD',['query','same','endquery','last'])}
    for tag in ['spectrum','pad','tile']+[k+str(s) for s in range(201,211) for k in ['paired','global']]:
        target=root/(tag+'.csv')
        if target.exists():continue
        if tag in ('pad','tile'):
            if not Path(tag+'.npz').exists():continue
            v=dict(np.load(tag+'.npz'))
        else:
            if tag!='spectrum' and not Path(tag+'.pt').exists():continue
            v=encode(x,tag)
            alas(encode(old,tag)).to_csv(root/('old_'+tag+'.csv'),index=False)
        assert all(len(a)==len(m)*4 for a in v.values())
        m.join(score(v)).to_csv(target,index=False)
        print('scored',tag,flush=True)
