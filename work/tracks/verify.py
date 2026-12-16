from localize import *
def secondpass(i):
 q=[np.load(f'{i}{k}.npz') for k in 'ABCD']
 x=np.stack([v['x'] for v in q],1)
 d=pd.read_csv(f'sources{i}.csv')
 rows=[]
 # Additional high-band diagnostic. Require a moving ridge at least 3 frequency bins wide and evidence across time on 3 sensors.
 for r in d.itertuples():
  if r.shift or r.tone_frames<10:continue
  seg=x[fs*r.second:fs*(r.second+1)]
  h=np.r_[0,-np.rint(np.array([r.ab,r.ac,r.ad])*20).astype(int)];h-=min(h)
  n=fs-h.max()
  u=np.stack([seg[j:j+n,k] for k,j in enumerate(h)])
  _,_,z=signal.stft(u,fs,nperseg=512,noverlap=312,padded=False,boundary=None)
  z=abs(z[:,52:211,:])**2
  shared=np.sort(10*np.log10((z+1e-18)/(np.median(z,axis=1,keepdims=True)+1e-18)),axis=0)[1]
  freq=shared.argmax(0)
  ok=shared.max(0)>17
  a=ok[1:]&ok[:-1]&(abs(np.diff(freq))<=4)
  dur=0
  for y in np.split(freq,np.where(~a)[0]+1):
   if len(y)>=8 and np.ptp(y)>=3:dur+=len(y)
  rows.append([i,r.second,dur])
 return pd.DataFrame(rows,columns=['id','second','movingFrames'])
if __name__=='__main__':
 from evaluate import *
 t=pd.read_csv(out/'seconds.csv')
 v=pd.concat([secondpass(i) for i in ids])
 t=t.merge(v,how='left',on=['id','second'])
 t['tone'] &= t.movingFrames>=8
 t['hit']=t.tone&(t.hb<.5)
 t['track']=0
 for i in ids:
  ix=(t.id==i)&t.hit
  t.loc[ix,'track']=link(t[ix])
 t.to_csv(out/'strict.csv',index=False)
 print(t.groupby('id')[['tone','hit']].sum())
 for i,d in t[t.hit].groupby('id'):
  print(i,list(zip(d.second,d.azimuth.round(1),d.track)))
 # Keep primary forecasts unchanged.
 if t[t.hit].id.nunique()>1:forecast(t,.5,360)
