from bench import *
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import normalize
from sklearn.metrics import roc_auc_score
df=pd.concat([pd.read_csv(k+'_effects.csv') for k in ('BP','RB','EP')],ignore_index=True)
assert len(df)==727
X=[]
for r in df.itertuples():
 x,s=sf.read('audio/'+r.id+'.wav',dtype='float32')
 stop=int(((r.end-r.start)*.25-.025)*s)
 assert stop>0
 X.append(crop(x[3000:3000+stop],s))
if not Path('prefix.npy').exists():np.save('prefix.npy',perch(np.stack(X)))
z=normalize(np.load('prefix.npy'));train=df.site=='BP'
m=LogisticRegression(C=1,class_weight='balanced',max_iter=1000).fit(z[train],df.label[train]=='S01')
df['score']=m.predict_proba(z)[:,1]
df[~train][['id','date','site','label','change','score']].to_csv('prefix_calls.csv',index=False)
out=[]
for site,g in df[~train].groupby('site'):
 y=g.label=='S01';p=g.score>=.5
 out.append([site,roc_auc_score(y,g.score),sum(p&y),sum(y),sum(p&~y),sum(~y),g.change[p].median(),g.change[y&p].median(),g.change[y&~p].median()])
 print(out[-1])
 print(g[p].groupby('date').change.agg(['size','median']))
pd.DataFrame(out,columns='site AUC hits positives false_alarms negatives predicted_median hits_median missed_median'.split()).to_csv('prefix.csv',index=False)
