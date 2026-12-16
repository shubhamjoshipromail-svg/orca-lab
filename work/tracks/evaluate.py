import numpy as np,pandas as pd,json
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
ids=[3,9,12,23,31,65,85]
meta=json.load(open('catalog.json'))
out=Path('../../outputs/OrcaLab/tracks')
def bearing(a,b):return abs((a-b+180)%360-180)
def link(d):
 tracks={};tags=[]
 for row in d.itertuples():
  candidates=[]
  for k,r in tracks.items():
   dt=row.second-r.second
   if dt>20:continue
   diff=bearing(row.azimuth,r.azimuth)
   if diff<=min(6,1.5+np.degrees(5*dt/min(row.range_m,r.range_m))) and max(row.range_m,r.range_m)/min(row.range_m,r.range_m)<1.8:
    candidates.append((diff,k))
  tag=candidates[0][1] if len(candidates)==1 else len(tracks)+1
  tracks[tag]=row;tags.append(tag)
 return tags
def extract(i):
 q=[np.load(f'{i}{k}.npz') for k in 'ABCD']
 hb=np.stack([np.load(f'{i}{k}.npz.npy') for k in 'ABCD'])
 assert hb.shape[0]==4 and hb.shape[1]>=177,hb.shape
 hb=hb[:,:177] # retain full 3.9124 s contexts only
 noise=np.log(np.stack([np.std(m['x'].reshape(180,-1),axis=1) for m in q]).mean(0)+1e-8)
 t=pd.DataFrame(dict(id=i,second=np.arange(180),level=noise,hb=np.r_[np.full(3,np.nan),hb.max(0)]))
 for k,s in zip('ABCD',hb):t['hb_'+k]=np.r_[np.full(3,np.nan),s]
 d=pd.read_csv(f'sources{i}.csv')
 t=t.merge(d[d['shift']==0],how='left',on=['id','second'])
 t['tone']=(t.tone_frames>=10)&(t.sensitivity_deg<=10)&t.range_m.between(75,3000)
 t['hit']=t.tone&(t.hb<.5)
 t['track']=0;t.loc[t.hit,'track']=link(t[t.hit])
 t['date']=meta[i][2][:10];t['startUTC']=str(q[0]['tm']).strip("b'")
 return t
def forecast(g,cut,rot=0):
 rows=[]
 for i,d in g.groupby('id'):
  a=np.zeros((4,180),int);lev=d.level.to_numpy()
  for b in d[d.tone&(d.hb<cut)].itertuples():
   a[int((b.azimuth+45+rot)%360//90),b.second]=1
  for k,x in enumerate(a):
   opp=a[(k+2)%4];adj=(a[(k+1)%4]+a[k-1])/2
   for t in range(24,175):
    if x[t-1]:continue
    rows.append([i,k,t,x[t],x[t-5:t-1].sum(),x[t-20:t-5].sum(),a[:,t-20:t-5].sum(),lev[t-5:t].mean(),opp[t-5:t-1].sum(),adj[t-5:t-1].sum(),opp[t+2:t+6].sum()])
 p=pd.DataFrame(rows,columns='id quadrant second y recent older group level opposite adjacent lead'.split())
 base=['recent','older','group','level']
 for i in ids:
  test=p.id==i;tr=p[~test]
  for k in ['own','opposite','adjacent','lead']:
   cols=base+([k] if k!='own' else [])
   model=LogisticRegression(C=.25,max_iter=1000).fit(tr[cols],tr.y)
   p.loc[test,'p_'+k]=model.predict_proba(p.loc[test,cols])[:,1]
 for k in ['own','opposite','adjacent','lead']:p['loss_'+k]=(p.y-p['p_'+k])**2
 scores=p.groupby('id')[[c for c in p if c.startswith('loss_')]].mean()
 scores['gain']=scores.loss_own-scores.loss_opposite
 print('Threshold, rotation',cut,rot,'events',p.y.sum(),'after opposite',p[p.opposite>0].y.sum(),'opportunities',(p.opposite>0).sum(),'positive days',(scores.gain>0).sum())
 print(scores.mean().round(7).to_dict())
 if cut==.5 and not rot:
  scores['onsets']=p.groupby('id').y.sum();scores['opportunities']=p[p.opposite>0].groupby('id').size().reindex(ids,fill_value=0);scores['coincidences']=p[p.opposite>0].groupby('id').y.sum().reindex(ids,fill_value=0)
  print(scores.round(6).to_string());scores.to_csv(out/'scores.csv');p.to_csv(out/'forecasts.csv',index=False)
if __name__=='__main__':
 g=pd.concat([extract(i) for i in ids],ignore_index=True)
 g.to_csv(out/'seconds.csv',index=False)
 print(g.groupby('id')[['tone','hit']].sum())
 print('HB',g.hb.ge(.5).sum(),'shared',g[g.tone].hb.ge(.5).sum())
 for c,r in [(.5,0),(.1,0),(.5,45),(1.01,0)]:forecast(g,c,r)
