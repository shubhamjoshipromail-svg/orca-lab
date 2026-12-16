# Descriptive diagnostic only. Preserve event times and spatial distribution,
# permute complete spatial observations within an excerpt and re-run linkage.
from events import *
import inspect
src=inspect.getsource(stream)
assert src.count('band(')==2
exec(src.replace('def stream','def replay').replace('hz=band(x[t]),prior=band(x[t-1])','hz=0,prior=0'))
ev=json.load(open('events.json'));rng=np.random.default_rng(22119)
rows=[]
for i in sum(groups.values(),[]):
 x=[e for e in ev if e['i']==i]
 d=pd.read_csv(f'sources{i}.csv');d=d[(d['shift']==0)&d.second.isin([e['t'] for e in x])].sort_values('second')
 orig=np.stack([np.load(f'{i}{k}.npz')['pos'] for k in 'ABCD'],1)[:,:,:2].mean(1)
 pos=orig[d.second.to_numpy(dtype=int)]
 times=d.second.to_numpy(dtype=int)
 class Table:
  def itertuples(self):return self.rows
 tab=Table();records=list(d.itertuples())
 def count(order):
  tab.rows=[records[k]._replace(second=t) for t,k in zip(times,order)]
  p=np.zeros((180,2));p[times]=pos[order]
  return sum(e['count']>=2 for e in replay(i,None,p,np.zeros(180),tab,180))
 n=len(d);obs=count(np.arange(n));assert obs==sum(e['count']>=2 for e in x)
 null=np.array([count(rng.permutation(n)) for _ in range(999)]) if n>=2 else np.zeros(999)
 rows.append(dict(id=i,hits=n,repeat_hits=obs,shuffled_mean=null.mean(),shuffled95=np.quantile(null,.95),fraction_ge=(1+(null>=obs).sum())/1000))
pd.DataFrame(rows).to_csv(out/'chance.csv',index=False)
