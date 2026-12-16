from sequence import *
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import classification_report
O=Path('../../outputs/OrcaLab/chorus')
d=pd.read_csv(O/'classified.csv',keep_default_na=False,dtype={'day':str})
E=np.load(O/'events.npz');assert (d.id==E['id']).all()
def bouts(role):
 return [[(r.id,r.type,E['vectors'][r.Index]) for r in v.itertuples()] for k,v in d[(d.role==role)&(d.group!='')].groupby('group') if len(v)>1]
train=bouts('fit');test=bouts('test')
z=sequence(train,test,seed=725,H=32,epochs=12)
orig=pd.read_csv(O/'forecast.csv')
q=z.merge(orig,on=['model','id']);print('size',len(q),'delta',abs(q.nll_x-q.nll_y).max(),'pred changes',sum(q.pred_x!=q.pred_y))
print('train',len(train),sum(len(b)-1 for b in train))
a=[(b[i-1][2],b[i][1]) for b in train for i in range(1,len(b))]
lr=make_pipeline(StandardScaler(),LogisticRegression(C=.05,max_iter=500)).fit(np.stack([x for x,y in a]),[y for x,y in a])
ix={b[i][0]:b[i-1][2] for b in test for i in range(2,len(b))}
alt=orig[orig.model=='last_audio'];p=lr.predict_proba(np.stack([ix[i] for i in alt.id]))
print('lr delta',max(abs(np.array([-np.log(.99*dict(zip(lr.classes_,u)).get(y,0)+.01/(len(lr.classes_)+1)) for u,y in zip(p,alt.truth)])-alt.nll)))
for role in ['fit','test','external']:
 g=d[d.role==role];print(role,pd.crosstab(g.truth,g.pred))
X=E['vectors'];a=d.role=='fit'
clf=make_pipeline(StandardScaler(),LogisticRegression(C=.1,class_weight='balanced',max_iter=2000)).fit(X[a],d.truth[a])
np.savez(O/'recalibrated.npz',mu=clf[0].mean_,sd=clf[0].scale_,classes=clf.classes_,weights=clf[1].coef_,bias=clf[1].intercept_)
d['readout']=clf.predict(X);d['confidence']=clf.predict_proba(X).max(1)
for role in ['test','external']:
 g=d[d.role==role];print(role,classification_report(g.truth,g.readout,digits=3))
d.to_csv(O/'audited.csv',index=False)
print(orig.query("model=='gru'").context.value_counts())
print(orig.query("model=='gru' and truth!='S04'").to_string())
