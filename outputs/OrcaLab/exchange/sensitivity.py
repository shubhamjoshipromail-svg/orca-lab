import pandas as pd, numpy as np
z=pd.read_pickle('test.pkl')
w=pd.read_csv('audit.csv')
for mode,v in z[z.label=='S01'].groupby('mode'):
 for strict in [False,True]:
  if strict:v=v[v.id.isin(w[w.strict].id)]
  y=v[['lo','hi']]-v.groupby('date')[['lo','hi']].transform('mean')
  print(mode,strict,len(v),round(y.lo.corr(y.hi),3))
v=w[w.label=='S01']
print(v.groupby('date').agg({'lo':'median','hi':'median','shift':'median'}))
print(w[(w.label=='S01')&w.eligible&w.lhit&w.hhit&w.strict][['id','lscore','hscore','date']])
for mode,sub in z[z.label=='S01'].groupby('mode'):
 obs=[];off=[]
 for _,v in sub.groupby('date'):
  f,h,u,t=[np.stack(v[k]) for k in ['lf','hf','ls','hs']]
  mask=(u[:,None,:]>6)&(t[None,:,:]>6)
  hit=(abs(h[None,:,:]-f[:,None,:]*np.rint(h[None,:,:]/f[:,None,:]).clip(2,10))<=50)&mask
  rate=hit.sum(2)/np.where(mask.sum(2)>0,mask.sum(2),np.nan)
  obs.extend(rate.diagonal());off.extend(np.nanmean(rate,axis=1))
 print(mode,'harmonics, shuffled',np.nanmean(obs),np.nanmean(off))
