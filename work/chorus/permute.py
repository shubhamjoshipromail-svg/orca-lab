from sequence import *
from itertools import permutations
from pathlib import Path
torch.set_num_threads(1);O=Path('../../outputs/OrcaLab/chorus')
d=pd.read_csv(O/'classified.csv',keep_default_na=False);E=np.load(O/'events.npz')['vectors']
ck=torch.load('sequence.pt',weights_only=False,map_location='cpu')
v=ck['vocab'];mapid={k:i for i,k in enumerate(v)}
net=SeqGRU(len(v),H=ck['H']);net.load_state_dict(ck['models']['gru']);net.eval()
f=pd.read_csv(O/'forecast.csv').query("model=='gru'").set_index('id')
out=[]
for group,g in d[(d.role=='test')&(d.group!='')].groupby('group'):
 for i in range(2,len(g)):
  r=g.iloc[i];prev=g.iloc[:i]
  assert r.id in f.index and prev.end.max()<r.start
  x=(E[prev.index]-ck['mu'])/ck['sd'];ty=np.array([mapid.get(t,len(v)-1) for t in prev.type])
  ix=np.array([list(p)+[i-1] for p in permutations(range(i-1))])
  with torch.no_grad():
   logits,h=net(torch.tensor(x[ix]),torch.tensor(ty[ix]),torch.full((len(ix),),i))
   losses=-logits.log_softmax(-1)[:,mapid.get(r.type,len(v)-1)].numpy()
  assert abs(losses[0]-f.loc[r.id,'nll'])<2e-5
  out.append([r.id,r.day,group,len(ix),len(set(ty[:-1]))>1,float(losses.mean()-losses[0])])
q=pd.DataFrame(out,columns=['id','day','group','permutations','label_can_change','gain']);print(q.groupby('day').agg({'gain':['size','mean'],'label_can_change':'sum'}))
q.to_csv(O/'order_audit.csv',index=False);a=q.groupby('group').gain.agg(['size','sum']).values
z=a[np.random.default_rng(438).integers(len(a),size=(10000,len(a)))].sum(1)
print(len(q),len(q[q.permutations>1]),q.gain.mean(),np.percentile(z[:,1]/z[:,0],[2.5,97.5]))
