from pathlib import Path
import json,pandas as pd,numpy as np
from scipy.stats import binomtest
O=Path('experiments')
def norm(x):return x/np.maximum(1e-10,np.linalg.norm(x,axis=-1,keepdims=True))
def ranks(x,groups):
 assert np.isfinite(x).all() and np.all(np.linalg.norm(x,axis=1)>0)
 m=norm(x)@norm(x).T
 m[groups[:,None]==groups]=-3
 return np.argsort(-m,axis=1)
def catalog():
 d=pd.read_csv('catalog_perch.csv')
 c=np.load(O/'catalog.npz')
 assert np.array_equal(c['ids'],d['clip']) and len(d)==122
 y=d.label.to_numpy();mask=d.label.duplicated(keep=False).to_numpy()
 results={};rng=np.random.default_rng(100)
 for k,x in zip(['raw','filtered','residual'],c['vectors'].transpose(1,0,2)):
  j=ranks(x,np.arange(len(x)))
  hit=y[j[:,0]]==y
  d[k+'_nearest']=c['ids'][j[:,0]];d[k+'_correct']=hit
  top=(y[j[:,:5]]==y[:,None]).any(1)
  sh=[]
  for _ in range(1000):
   z=rng.permutation(y);sh.append(int((z[j[:,0]]==z).sum()))
  results[k]=[int(hit[mask].sum()),int(top[mask].sum()),float(np.mean(sh))]
 assert np.array_equal(d.hit,d.raw_correct)
 a=int((d.raw_correct&~d.filtered_correct).sum());b=int((~d.raw_correct&d.filtered_correct).sum())
 results['lost_gained']=[a,b]
 d.to_csv(O/'catalog_results.csv',index=False)
 print(results,flush=True)
 return results
if __name__=='__main__':
 results=catalog()
 d=pd.read_csv('measurements.csv');assert len(d)==1712
 base=np.load('features.npz');assert np.array_equal(base['ids'],d.id)
 rows=[];f=[];t=[];owner=[];viz={}
 for r in d.itertuples():
  with np.load(O/f'cache/{r.id}.npz') as a:
   v=a['v'];u=a['f'].astype('f');times=a['t']
  assert len(u)>0 and np.isfinite(u).all() and (times<r.seconds).all()
  owner.extend([r.id]*len(u));rows.append(v);f.extend(u);t.extend(times)
  viz[r.id]={'frames':np.round(times,4).tolist(),'changes':np.round(1-(norm(u)[1:]*norm(u)[:-1]).sum(1).astype(float),4).tolist()}
 np.savez_compressed(O/'frames.npz',ids=owner,time=t,embedding=np.array(f,dtype='e'),whole_ids=d.id,whole=rows)
 results['frames']=len(f)
 day=d.day.to_numpy();fn=d.Soundfile.to_numpy()
 field=[]
 for k,x in [('raw',base['perch']),('filtered',np.array(rows))]:
  j=ranks(x,fn)[:,0];assert (fn[j]!=fn).all()
  d[k+'_other_file']=d.id.to_numpy()[j]
  field.append(float((day[j]==day).mean()))
  other=ranks(x,day)[:,:4]
  for i,r in enumerate(d.id):viz[r][k]=d.id.to_numpy()[other[i]].tolist()
 d[['id','day','Soundfile','raw_other_file','filtered_other_file']].to_csv(O/'date_results.csv',index=False)
 results['field']=field
 b=np.load(O/'background.npz');bgday=b['info'][:,1]
 results['background']=[len(bgday)]+[float((bgday[ranks(x,np.arange(len(x)))[:,0]]==bgday).mean()) for x in b['vectors'].transpose(1,0,2)]
 results['background'].append(float(np.mean(((bgday[:,None]==bgday).sum(1)-1)/(len(bgday)-1))))
 (O/'perch.js').write_text('const perchByID='+json.dumps(viz,separators=(',',':')))
 (O/'results.json').write_text(json.dumps(results,indent=2))
 print(results)
