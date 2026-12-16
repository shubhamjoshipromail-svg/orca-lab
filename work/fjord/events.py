from pathlib import Path
import numpy as np,pandas as pd,json,hashlib,collections
from scipy import signal
out=Path('../../outputs/OrcaLab/fjord')
groups={'train':[3,12,85],'old-mixed':[9,23,31,65],'seen-date':[10,11,30],'primary':[39,44],'mixed':[17,58,60,61,57]}
catalog=json.load(open('catalog.json'))
def band(y):
 y=y.copy();y[:40]=0;y[-40:]=0
 f,_,m=signal.stft(y.T,20000,nperseg=512,noverlap=312,padded=False,boundary=None)
 m=abs(m[:,30:211])
 common=np.sort(m/(np.median(m,axis=1,keepdims=True)+1e-10),axis=0)[1]
 return float(np.median(f[30:211][common.argmax(0)]))
def stream(i,x,p,hb,df,n):
 last={};counts=collections.Counter()
 for r in df.itertuples():
  t=int(r.second)
  if t>=n:break
  if t<3 or not (hb[t]<.1 and r.tone_frames>=10 and r.sensitivity_deg<=10 and 75<=r.range_m<=3000):continue
  xy=p[t]+[r.x,r.y]
  candidates=[]
  for k,(s,y,a,d) in last.items():
   dt=t-s
   if dt<=20 and abs((r.azimuth-a+180)%360-180)<=min(6,1.5+np.degrees(5*dt/min(d,r.range_m))) and max(d,r.range_m)<1.8*min(d,r.range_m) and np.linalg.norm(xy-y)<=35+8*dt:candidates.append(k)
  key=candidates[0] if len(candidates)==1 else len(last)+1
  onset=key not in last or last[key][0]<t-1
  others=sorted([(v[0],k) for k,v in last.items() if k!=key and t-v[0]<=20],reverse=True)
  last[key]=(t,xy,r.azimuth,r.range_m);counts[key]+=1
  yield dict(i=i,t=t,key=key,count=counts[key],onset=onset,ambiguous=len(candidates)>1,others=[k for s,k in others],X=xy[0],Y=xy[1],bearing=r.azimuth,hb=hb[t],hz=band(x[t]),prior=band(x[t-1]))
def prepare(ids):
 summary=[];rows=[];screens=[];seen=set();dates={}
 for group,files in groups.items():
  for i in files:
   if i not in ids:continue
   date=catalog[i][2][:10];dates.setdefault(group,set()).add(date)
   q=[np.load(f'{i}{k}.npz') for k in 'ABCD']
   tm=str(q[0]['tm']).strip("b'")
   assert len(set(str(v['tm']) for v in q))==1 and tm.startswith(date)
   x=np.stack([v['x'] for v in q],1).reshape(180,20000,4)
   for y in x.transpose(2,0,1):
    h=hashlib.sha256(y.tobytes()).hexdigest();assert h not in seen;seen.add(h)
   p=np.stack([v['pos'] for v in q],1)[:,:,:2].mean(1);assert np.isfinite(p).all()
   hb=np.r_[np.full(3,np.nan),np.max([np.load(f'{i}{k}.npz.npy')[:177] for k in 'ABCD'],axis=0)]
   assert len(hb)==180 and np.isfinite(hb[3:]).all()
   df=pd.read_csv(f'sources{i}.csv')
   neg=df[df['shift']==1];df=df[df['shift']==0].sort_values('second')
   def calc(n):return list(stream(i,x[:n],p[:n],hb[:n],df[df.second<n],n))
   ev=calc(180)
   for n in (45,90,135):assert calc(n)==[e for e in ev if e['t']<n]
   rows.extend(ev)
   for t,v in enumerate(hb):screens.append([i,t,v,'incomplete' if t<3 else 'veto' if v>=.1 else 'unflagged'])
   summary.append(dict(i=i,group=group,start=tm,file=catalog[i][2],flagged=int((hb>=.1).sum()),fits=len(df),offset_fits=len(neg),hits=len(ev),tracks=sum(e['count']==2 for e in ev),bouts=sum(e['onset'] for e in ev)))
 assert not (dates.get('primary',set())|dates.get('mixed',set())) & (dates.get('train',set())|dates.get('old-mixed',set())|dates.get('seen-date',set()))
 return rows,summary,screens
if __name__=='__main__':
 rows,summary,screens=prepare(sum(groups.values(),[]))
 pd.DataFrame(rows).to_csv(out/'events.csv',index=False)
 pd.DataFrame(summary).to_csv(out/'sessions.csv',index=False)
 pd.DataFrame(screens,columns=['id','second','max_humpback','status']).to_csv(out/'screen.csv',index=False)
 Path('events.json').write_text(json.dumps(rows))
