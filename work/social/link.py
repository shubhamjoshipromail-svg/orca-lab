import pandas as pd,numpy as np
from collections import defaultdict
from pathlib import Path
def vet():
 d=pd.read_csv('comparison.csv')
 h=pd.read_csv('humpback.csv').set_index(['id','buoy','start']).score.to_dict()
 assert h and all(np.isfinite(list(h.values())))
 d['hb']=[max(h[r.id,k,max(0,min(1496,j))] for k,t in zip('ABCD',[r.a,r.b,r.c,r.d]) for j in [t-3,t-1]) for r in d.itertuples()]
 d['status']=np.select([d.hb>=.1,d.shape_score>=.8],['flagged','candidate'],'uncertain')
 return d
def length(a,b):return np.hypot(a.x-b.x,a.y-b.y)
def gate(a,b):
 dt=b.t-a.t
 return 0<dt<=10 and length(a,b)<=35+8*dt and length(a,b)<=max(12,a.uncertainty+b.uncertainty)+8*dt and max(a.uncertainty,b.uncertainty)<80
def link(g):
 # Never assign to two plausible histories. Break both on conflict.
 last={};counts=defaultdict(int);n=0;out=[];pairs=[]
 for b in g.sort_values('t').itertuples():
  last={k:a for k,a in last.items() if b.t-a.t<=10}
  choices=[k for k,a in last.items() if gate(a,b)]
  if len(choices)>1:
   for k in choices:last.pop(k)
   out.append([b.name,-1,0,1]);continue
  if not choices:n+=1;k=n
  else:k=choices[0]
  if k not in last or b.t-last[k].t>=2:counts[k]+=1
  last[k]=b;out.append([b.name,k,counts[k],0])
 return pd.DataFrame(out,columns='name track visits conflict'.split())
def timing(g):
 # Group adjacent seconds, require a different established source with no intervening detection.
 g=g.sort_values('t')
 runs=[]
 for r in g.itertuples():
  if runs and runs[-1][-1].track==r.track and runs[-1][-1].t+1==r.t:runs[-1].append(r)
  else:runs.append([r])
 trips=[]
 for x,y in zip(runs,runs[1:]):
  a,b=x[-1],y[0]
  dt=b.t-a.t
  if a.track==b.track or min(a.visits,b.visits)<3 or dt>5 or max(a.uncertainty,b.uncertainty)>=80:continue
  if length(a,b)<=max(75,35+8*dt+a.uncertainty+b.uncertainty):continue
  trips.append([a.name,b.name,dt,length(a,b)])
 return trips
def analyze(d):
 results=[];trans=[];counts=[]
 for label in ['all','unflagged','candidate']:
  for (i,s),sub in d.groupby(['id','shift']):
   g=sub if label=='all' else sub[sub.status!='flagged'] if label=='unflagged' else sub[sub.status=='candidate']
   if not len(g):continue
   q=g.merge(link(g),on='name');q['scope']=label;results.append(q)
   tr=timing(q);trans.extend([[label,i,s,*r] for r in tr])
   counts.append([label,i,s,len(q),q.conflict.sum(),q[q.visits>=3].track.nunique(),len(tr)])
 pd.concat(results).to_csv('tracks.csv',index=False)
 pd.DataFrame(trans,columns='scope id shift first second gap distance'.split()).to_csv('switches.csv',index=False)
 c=pd.DataFrame(counts,columns='scope id shift detections ambiguous established switches'.split())
 c.to_csv('counts.csv',index=False);print(c.to_string(index=False))
if __name__=='__main__':
 d=vet();d.to_csv('events.csv',index=False);analyze(d)
