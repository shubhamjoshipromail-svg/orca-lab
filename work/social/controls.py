import pandas as pd,numpy as np
d=pd.read_csv('events.csv');c=pd.read_csv('counts.csv')
out=[]
for scope in ['all','unflagged','candidate']:
 for i in [17,58,60,65,84,0]:
  z=c[c.scope==scope]
  if i:z=z[z.id==i]
  a,b=[z[z['shift']==s].detections.sum() for s in (0,1)]
  out.append([scope,i,a,b,b/a if a else np.nan, bool(a and b<=a*.05)])
pd.DataFrame(out,columns='scope deployment real rotated ratio control_eligible'.split()).to_csv('controls.csv',index=False)
# Movement sensitivity. Requiring a physical speed cap with zero localization slack.
import link
orig=link.gate
link.gate=lambda a,b: orig(a,b) and link.length(a,b)<=8*(b.t-a.t)
stats=[]
for scope in ['all','unflagged','candidate']:
 for i,g in d[d['shift']==0].groupby('id'):
  if scope=='unflagged':g=g[g.status!='flagged']
  if scope=='candidate':g=g[g.status=='candidate']
  if len(g):
   q=g.merge(link.link(g),on='name')
   stats.append([scope,i,q[q.visits>=3].track.nunique(),len(link.timing(q))])
pd.DataFrame(stats,columns='scope id strict_tracks strict_switches'.split()).to_csv('strict.csv',index=False)
