import json,numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction import DictVectorizer
from sklearn.metrics import roc_auc_score
data=json.load(open('calls.json'))
test={'BP','RB'}
days={d for s,d,f,a in data if s in test}
assert not {f for s,d,f,a in data if s in test}&{f for s,d,f,a in data if s not in test}
def evaluate(high=False,limit=10):
 rows=[]
 for site,d,f,a in data:
  if site not in test and d in days:continue
  past=[];end=-1
  for i,(b,e,k,h) in enumerate(a):
   overlap=b<end;end=max(end,e)
   if overlap or not k or (high and not h) or e<=b:
    past=[];continue
   if past and b-past[-1][1]>limit:past=[]
   run=1
   for x in reversed(past):
    if x[2]!=k:break
    run+=1
   prev=past[-4:];labels=[x[2] for x in prev]+[k]
   features=dict(have=int(bool(prev)),gap=np.log1p(b-prev[-1][1]) if prev else 0,run=np.log(run),prior=prev[-1][2] if prev else '-',changes=sum(u!=v for u,v in zip(labels,labels[1:])),depth=len(prev))
   past.append((b,e,k))
   if i+1==len(a):continue
   nb,ne,nk,nh=a[i+1]
   if nk and (nh or not high) and 0<=nb-e<=limit and ne>nb and (i+2==len(a) or ne<=a[i+2][0]):
    rows.append(dict(site=site,date=d,file=f,end=e,current=k,duration=np.log(e-b),**features,next=nk,y=int(k!=nk)))
 df=pd.DataFrame(rows);tr=df[~df.site.isin(test)];te=df[df.site.isin(test)].copy()
 assert set(tr.date).isdisjoint(te.date)
 te['constant']=tr.y.mean()
 for name,cols in [('type',['current']),('base',['current','duration']),('history',['current','duration',*features])]:
  v=DictVectorizer()
  m=LogisticRegression(C=.1,max_iter=2000).fit(v.fit_transform(tr[cols].to_dict('records')),tr.y)
  te[name]=m.predict_proba(v.transform(te[cols].to_dict('records')))[:,1]
 print('High only',high,'gap',limit,'train',len(tr),tr.date.nunique(),'test',len(te),te.date.nunique())
 te['gain']=(te.base-te.y)**2-(te.history-te.y)**2
 for s,g in [('all',te),*te.groupby('site')]:
  z=g.groupby('date').gain.mean().values
  ci=np.quantile(np.random.default_rng(174).choice(z,(10000,len(z))).mean(1),[.025,.975])
  print(s,len(g),g.y.sum(),len(z),(z>0).sum(),np.round([z.mean(),*ci],5),'Brier',np.round([((g[c]-g.y)**2).mean() for c in ['constant','type','base','history']],4),'AUC',np.round([roc_auc_score(g.y,g[c]) if g.y.nunique()>1 else np.nan for c in ['base','history']],3))
 if not high and limit==10:te.to_csv('predictions.csv',index=False)
evaluate()
evaluate(True)
evaluate(False,5)
